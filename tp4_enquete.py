"""TP4 - L'interro a fuite : comparaison d'empreintes OpenCV et dechiffrement Vigenere."""

import argparse
import hashlib
import json
import os
import re
import cv2
import numpy as np

from cryptobox import vigenere_dechiffrer

SEUIL_COUPABLE = 0.60
EXTENSIONS_IMAGES = (".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp")

MESSAGE_VOLE_TEAM14 = """GHW VRDGQ, OF UCRVQ, OF UEXMX, YL CUFYZ
MMLEW. PM MUKEQGQ YKV CUYQFDG. LH GAXW GSW
VTOTCREI."""


def score_et_position(trace, empreinte):
    """Compare la trace (centre apres rotation -60..+60 par pas de 3) a une empreinte."""
    if empreinte.shape == (632, 440):
        empreinte = empreinte[:560, :]
    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    e = cv2.resize(empreinte, None, fx=0.5, fy=0.5)
    h, w = t.shape
    y0, y1 = h // 4, 3 * h // 4
    x0, x1 = w // 4, 3 * w // 4
    ch, cw = y1 - y0, x1 - x0

    if e.shape[0] < ch or e.shape[1] < cw:
        raise ValueError(
            f"Empreinte trop petite ({e.shape[1]}x{e.shape[0]}) pour le patch centre ({cw}x{ch})."
        )

    meilleur = -1.0
    meilleur_angle = 0
    meilleur_loc = (0, 0)

    for angle in range(-60, 61, 3):
        mat = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
        rot = cv2.warpAffine(t, mat, (w, h), borderMode=cv2.BORDER_REPLICATE)
        centre = rot[y0:y1, x0:x1]
        res = cv2.matchTemplate(e, centre, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(res)
        if max_val > meilleur:
            meilleur = float(max_val)
            meilleur_angle = angle
            meilleur_loc = max_loc

    rect_orig = (meilleur_loc[0] * 2, meilleur_loc[1] * 2, cw * 2, ch * 2)
    return meilleur, meilleur_angle, rect_orig


def score(trace, empreinte):
    """Retourne uniquement le meilleur score de correlation normalisee."""
    meilleur, _, _ = score_et_position(trace, empreinte)
    return meilleur


def _lire_image(chemin, flags):
    """Lit une image y compris si le chemin contient des caracteres Unicode sous Windows."""
    donnees = np.fromfile(chemin, dtype=np.uint8)
    if donnees.size == 0:
        return None
    return cv2.imdecode(donnees, flags)


def _ecrire_image(chemin, image):
    """Enregistre une image PNG/JPG en supportant les chemins Unicode sous Windows."""
    ext = os.path.splitext(chemin)[1] or ".png"
    ok, buf = cv2.imencode(ext, image)
    if not ok:
        raise IOError(f"Impossible d'encoder l'image : {chemin}")
    buf.tofile(chemin)


def _parser_nom_suspect(nom_fichier, metadata):
    """Extrait (team, cle) depuis cles.json ou le nom de fichier."""
    if nom_fichier in metadata:
        entry = metadata[nom_fichier]
        return str(entry.get("team", nom_fichier)), str(entry["cle"]).upper()

    stem = os.path.splitext(nom_fichier)[0].strip()
    # Ex: "Team 15 · clé MUSCADE", "Team14(vous)·cléVANILLE", "Team 34 clé GLYCINE"
    m_team = re.match(
        r"^(?:team[_\-\s]*)?(\d+)(?:\s*\((?:vous|nous)\))?[_\-\s·.]*(?:cl[eé][_\-\s]*)?([A-Za-z]+)$",
        stem,
        re.IGNORECASE,
    )
    if m_team:
        nous = " (nous)" if "(vous)" in stem.lower() or "(nous)" in stem.lower() else ""
        return f"Team {m_team.group(1)}{nous}", m_team.group(2).upper()

    # Ex: "clé ACACIA", "clé OLIVIER", "clé SAPIN"
    m_cle = re.match(r"^cl[eé][_\-\s]+([A-Za-z]+)$", stem, re.IGNORECASE)
    if m_cle:
        return "Team ?", m_cle.group(1).upper()

    return stem, ""


def _priorite_nom(nom_fichier, metadata):
    """Prefere un nom contenant Team + cle (ou une entree dans cles.json) en cas de doublon."""
    if nom_fichier in metadata:
        return 3
    team, cle = _parser_nom_suspect(nom_fichier, metadata)
    if team.startswith("Team ") and team != "Team ?" and cle:
        return 2
    if cle:
        return 1
    return 0


def charger_suspects(dossier_suspects):
    """Charge les empreintes uniques (dedupliquees par SHA-256 et Team+cle) sans traces 300x300."""
    meta_path = os.path.join(dossier_suspects, "cles.json")
    metadata = {}
    if os.path.isfile(meta_path):
        with open(meta_path, "r", encoding="utf-8") as f:
            metadata = json.load(f)

    par_hash = {}
    for nom in sorted(os.listdir(dossier_suspects)):
        if not nom.lower().endswith(EXTENSIONS_IMAGES):
            continue
        chemin = os.path.join(dossier_suspects, nom)
        if not os.path.isfile(chemin):
            continue
        with open(chemin, "rb") as f:
            digest = hashlib.sha256(f.read()).hexdigest()
        emp = _lire_image(chemin, cv2.IMREAD_GRAYSCALE)
        if emp is None or emp.shape == (300, 300):
            continue
        est_natif = 1 if emp.shape == (560, 440) else 0
        prio = (_priorite_nom(nom, metadata), est_natif)
        if digest not in par_hash or prio > par_hash[digest][0]:
            par_hash[digest] = (prio, nom, chemin, digest[:12], est_natif)

    # Evite de compter deux fois la meme Team+cle (ex: image originale 560x440 + capture d'ecran)
    par_identite = {}
    suspects = []
    for prio, nom, chemin, h_court, est_natif in par_hash.values():
        team, cle = _parser_nom_suspect(nom, metadata)
        identite = (team, cle) if team != "Team ?" and cle else None
        if identite is None:
            suspects.append((nom, team, cle, chemin, h_court))
            continue
        if identite not in par_identite or (est_natif, prio[0]) > par_identite[identite][0]:
            par_identite[identite] = ((est_natif, prio[0]), (nom, team, cle, chemin, h_court))

    for _, item in par_identite.values():
        suspects.append(item)
    return suspects


def annoter_coupable(chemin_empreinte, chemin_trace, rect_orig, angle, score_val, team, cle, sortie):
    """Genere une planche cote a cote : empreinte du coupable annotee et trace tournee alignee."""
    emp_bgr = _lire_image(chemin_empreinte, cv2.IMREAD_COLOR)
    trace_gray = _lire_image(chemin_trace, cv2.IMREAD_GRAYSCALE)
    if emp_bgr is None or trace_gray is None:
        raise FileNotFoundError("Impossible de relire les images pour l'annotation.")

    eh, ew = emp_bgr.shape[:2]
    if (eh, ew) == (632, 440):
        emp_bgr = emp_bgr[:560, :]
        eh = 560
    x, y, w, h = rect_orig
    cv2.rectangle(emp_bgr, (x, y), (x + w, y + h), (40, 200, 40), 3)

    # Rotation de la trace au meilleur angle trouve et encadrement du patch central compare
    th, tw = trace_gray.shape[:2]
    mat = cv2.getRotationMatrix2D((tw / 2, th / 2), angle, 1)
    trace_rot = cv2.warpAffine(trace_gray, mat, (tw, th), borderMode=cv2.BORDER_REPLICATE)
    trace_bgr = cv2.cvtColor(trace_rot, cv2.COLOR_GRAY2BGR)
    cv2.rectangle(trace_bgr, (tw // 4, th // 4), (3 * tw // 4, 3 * th // 4), (40, 200, 40), 3)

    # Assemblage dans un canevas propre avec bandeaux de titre et legende sans rognage
    pad = 24
    header_h = 46
    footer_h = 48
    gap = 28
    panel_h = max(eh, th)
    canvas_w = pad + ew + gap + tw + pad
    canvas_h = header_h + panel_h + footer_h
    canvas = np.full((canvas_h, canvas_w, 3), (22, 27, 34), dtype=np.uint8)

    ey = header_h + (panel_h - eh) // 2
    ty = header_h + (panel_h - th) // 2
    canvas[ey:ey + eh, pad:pad + ew] = emp_bgr
    canvas[ty:ty + th, pad + ew + gap:pad + ew + gap + tw] = trace_bgr

    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(canvas, f"Empreinte : {team} (cle {cle})", (pad, 30), font, 0.65, (230, 237, 243), 2, cv2.LINE_AA)
    cv2.putText(canvas, f"Trace tournee ({angle:+d} deg)", (pad + ew + gap, 30), font, 0.65, (230, 237, 243), 2, cv2.LINE_AA)

    footer_txt = f"Score TM_CCOEFF_NORMED = {score_val:.4f} (seuil {SEUIL_COUPABLE:.2f}) | Zone : x={x}, y={y}, {w}x{h}px"
    (tw_txt, _), _ = cv2.getTextSize(footer_txt, font, 0.50, 1)
    fx = max(pad, (canvas_w - tw_txt) // 2)
    cv2.putText(canvas, footer_txt, (fx, canvas_h - 17), font, 0.50, (80, 220, 100), 1, cv2.LINE_AA)

    dossier_sortie = os.path.dirname(sortie)
    if dossier_sortie:
        os.makedirs(dossier_sortie, exist_ok=True)
    _ecrire_image(sortie, canvas)
    return sortie


def analyser_enquete(chemin_trace, dossier_suspects, message_chiffre, sortie_annotation=None, masquer_flag=False):
    """Execute la comparaison complete, detecte le coupable et dechiffre le message."""
    trace = _lire_image(chemin_trace, cv2.IMREAD_GRAYSCALE)
    if trace is None:
        raise FileNotFoundError(f"Trace introuvable ou illisible : {chemin_trace}")

    suspects = charger_suspects(dossier_suspects)
    if not suspects:
        raise ValueError(f"Aucune image de suspect trouvee dans : {dossier_suspects}")

    resultats = []
    for nom, team, cle, chemin, h_court in suspects:
        emp = _lire_image(chemin, cv2.IMREAD_GRAYSCALE)
        if emp is None:
            raise FileNotFoundError(f"Empreinte illisible : {chemin}")
        sc, angle, rect = score_et_position(trace, emp)
        resultats.append({
            "fichier": nom,
            "team": team,
            "cle": cle,
            "hash": h_court,
            "chemin": chemin,
            "score": sc,
            "angle": angle,
            "rect": rect,
        })

    resultats.sort(key=lambda r: r["score"], reverse=True)
    meilleur = resultats[0]
    coupable = meilleur if meilleur["score"] > SEUIL_COUPABLE else None

    print(f"Nombre de suspects uniques compares : {len(resultats)} | Seuil : {SEUIL_COUPABLE:.2f}")
    print("-" * 76)
    for r in resultats:
        statut = "COUPABLE" if r["score"] > SEUIL_COUPABLE else "-"
        cle_aff = r["cle"] if r["cle"] else "(inconnue)"
        print(f"{r['team']:<16} | cle={cle_aff:<12} | score={r['score']:.4f} | angle={r['angle']:+3d} | {statut}")
    print("-" * 76)

    if coupable is None:
        print("Aucun score > 0.60 : piege du faux doigt -> reponse : INCONNU")
        return resultats, None, "INCONNU", None

    if not coupable["cle"]:
        raise ValueError(f"Cle Vigenere manquante pour {coupable['fichier']}.")

    texte_clair = vigenere_dechiffrer(message_chiffre, coupable["cle"])
    match_code = re.search(r"LE\s+CODE\s+EST\s+([A-Z0-9]+)", texte_clair)
    code = match_code.group(1) if match_code else ""

    print(f"Coupable identifie : {coupable['team']} (cle={coupable['cle']}, score={coupable['score']:.4f}, angle={coupable['angle']:+d} deg)")
    if masquer_flag and code:
        texte_aff = texte_clair.replace(code, "********")
        print(f"Message dechiffre  :\n{texte_aff}")
        print("Code extrait       : ******** (masque)")
    else:
        print(f"Message dechiffre  :\n{texte_clair}")
        if code:
            print(f"Code extrait       : {code} -> BSD{{{code}}}")

    if len(resultats) > 1:
        second = resultats[1]
        print(
            f"2e meilleur score  : {second['team']} (cle={second['cle'] or '?'}, "
            f"score={second['score']:.4f}, ecart={coupable['score'] - second['score']:.4f})"
        )

    if sortie_annotation:
        annoter_coupable(
            coupable["chemin"],
            chemin_trace,
            coupable["rect"],
            coupable["angle"],
            coupable["score"],
            coupable["team"],
            coupable["cle"],
            sortie_annotation,
        )
        print(f"Empreinte annotee  : {sortie_annotation}")

    return resultats, coupable, texte_clair, code


def main():
    parser = argparse.ArgumentParser(description="Enquete TP4 - Empreintes OpenCV & Vigenere")
    parser.add_argument("--trace", default=os.path.join("tp4_images", "trace.png"))
    parser.add_argument("--suspects", default=os.path.join("tp4_images", "suspects"))
    parser.add_argument("--annot", default=os.path.join("screenshots", "tp4_coupable_annote.png"))
    parser.add_argument("--masquer-flag", action="store_true", help="Masque le code final dans la sortie")
    args = parser.parse_args()
    try:
        analyser_enquete(args.trace, args.suspects, MESSAGE_VOLE_TEAM14, args.annot, args.masquer_flag)
    except (ValueError, FileNotFoundError, IsADirectoryError, PermissionError, OSError, json.JSONDecodeError) as err:
        print(f"[Erreur] {err}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()

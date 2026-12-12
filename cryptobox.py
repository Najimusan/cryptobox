

import hashlib
import itertools
import os
import sys
import tempfile
import unicodedata

ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


# ---------- Cesar ----------
def cesar_chiffrer(m, k):
    return "".join(ALPHA[(ALPHA.index(c) + k) % 26] for c in m)

def cesar_dechiffrer(c, k):
    return cesar_chiffrer(c, -k)

def cesar_brute_force(c):
    """Retourne la liste (k, texte) pour les 25 cles."""
    return [(k, cesar_dechiffrer(c, k)) for k in range(1, 26)]


# ---------- Substitution ----------
def subst_chiffrer(m, cle):
    return "".join(cle[ALPHA.index(c)] for c in m)

def subst_dechiffrer(c, cle):
    return "".join(ALPHA[cle.index(x)] for x in c)


# ---------- Transposition par colonnes ----------
def _ordre_colonnes(mot):
    # indices des colonnes triees par lettre (stable si lettres repetees)
    return sorted(range(len(mot)), key=lambda i: (mot[i], i))

def transp_chiffrer(m, mot):
    n = len(mot)
    while len(m) % n:
        m += "X"
    lignes = [m[i:i + n] for i in range(0, len(m), n)]
    return "".join("".join(l[j] for l in lignes) for j in _ordre_colonnes(mot))

def transp_dechiffrer(c, mot):
    n = len(mot)
    h = len(c) // n                      # nombre de lignes
    cols = {}
    for rang, j in enumerate(_ordre_colonnes(mot)):
        cols[j] = c[rang * h:(rang + 1) * h]
    return "".join(cols[j][i] for i in range(h) for j in range(n))


# ---------- Vigenere (TP2 Partie A) ----------
def normaliser_texte(texte):
    """Passe en majuscules et retire les accents en conservant espaces et ponctuation."""
    texte = texte.replace("œ", "oe").replace("Œ", "OE").replace("æ", "ae").replace("Æ", "AE")
    decomp = unicodedata.normalize("NFD", texte.upper())
    return "".join(ch for ch in decomp if unicodedata.category(ch) != "Mn")


def _vigenere_transformer(texte, cle, sens=1):
    """Applique Vigenere (sens=1 pour chiffrer, -1 pour dechiffrer) selon les conventions du TP."""
    cle_propre = "".join(ch for ch in normaliser_texte(cle) if "A" <= ch <= "Z")
    if not cle_propre:
        raise ValueError("La cle doit contenir au moins une lettre A-Z.")
    texte_norm = normaliser_texte(texte)
    res = []
    idx = 0
    for ch in texte_norm:
        if "A" <= ch <= "Z":
            decalage = ALPHA.index(cle_propre[idx % len(cle_propre)])
            res.append(ALPHA[(ALPHA.index(ch) + sens * decalage) % 26])
            idx += 1
        else:
            res.append(ch)
    return "".join(res)


def vigenere_chiffrer(m, cle):
    """Chiffre un message m avec la cle Vigenere."""
    return _vigenere_transformer(m, cle, sens=1)


def vigenere_dechiffrer(c, cle):
    """Dechiffre un message c avec la cle Vigenere."""
    return _vigenere_transformer(c, cle, sens=-1)


# ---------- Casseur de Vigenere (TP2 Partie B) ----------
def _extraire_lettres(texte):
    """Extrait uniquement les lettres A-Z normalisees d'un texte."""
    return [ch for ch in normaliser_texte(texte) if "A" <= ch <= "Z"]


def vigenere_casser(c, longueur):
    """Retrouve la cle de longueur donnee par analyse frequentielle (lettre max = E)."""
    if longueur <= 0:
        raise ValueError("La longueur de la cle doit etre strictement positive.")
    lettres = _extraire_lettres(c)
    rang_e = ALPHA.index("E")
    cle = []
    for col_idx in range(longueur):
        colonne = lettres[col_idx::longueur]
        if not colonne:
            raise ValueError("Texte chiffre trop court pour cette longueur de cle.")
        plus_freq = max(ALPHA, key=colonne.count)
        decalage = (ALPHA.index(plus_freq) - rang_e) % 26
        cle.append(ALPHA[decalage])
    return "".join(cle)


def _indice_coincidence_moyen(lettres, longueur):
    """Calcule l'indice de coincidence moyen sur les colonnes de longueur donnee."""
    ics = []
    for col_idx in range(longueur):
        colonne = lettres[col_idx::longueur]
        n = len(colonne)
        if n > 1:
            ic = sum(colonne.count(ch) * (colonne.count(ch) - 1) for ch in ALPHA) / (n * (n - 1))
            ics.append(ic)
    return sum(ics) / len(ics) if ics else 0.0


def vigenere_trouver_longueur(c, l_min=2, l_max=10):
    """Retourne la plus petite longueur de cle dans [l_min, l_max] donnant un IC francais."""
    lettres = _extraire_lettres(c)
    scores = {l: _indice_coincidence_moyen(lettres, l) for l in range(l_min, l_max + 1)}
    ic_max = max(scores.values())
    seuil = max(0.06, ic_max * 0.85)
    for l in range(l_min, l_max + 1):
        if scores[l] >= seuil:
            return l
    return max(scores, key=scores.get)


def vigenere_casser_auto(c, l_min=2, l_max=10):
    """Estime la plus petite longueur probable dans [l_min, l_max] puis retrouve la cle."""
    longueur = vigenere_trouver_longueur(c, l_min=l_min, l_max=l_max)
    cle = vigenere_casser(c, longueur)
    return cle, longueur


# ---------- RSA jouet (TP3 Partie A) ----------
def puissance_mod(m, e, n):
    """Calcule (m ** e) mod n a la main sans pow() ni bibliotheque RSA."""
    if n <= 0:
        raise ValueError("Le module n doit etre strictement positif.")
    if e < 0:
        raise ValueError("L'exposant doit etre positif ou nul.")
    r = 1
    m = m % n
    for _ in range(e):
        r = (r * m) % n
    return r


def _est_premier(n):
    """Retourne True si l'entier n est premier."""
    if n < 2:
        return False
    for k in range(2, int(n ** 0.5) + 1):
        if n % k == 0:
            return False
    return True


def rsa_verifier_e(e, phi):
    """Verifie que 1 < e < phi et qu'aucun nombre de 2 a e ne divise a la fois e et phi."""
    if not (1 < e < phi):
        raise ValueError(f"L'exposant public e={e} doit verifier 1 < e < phi ({phi}).")
    for k in range(2, e + 1):
        if e % k == 0 and phi % k == 0:
            raise ValueError(f"e={e} et phi={phi} partagent le diviseur {k}.")


def rsa_trouver_d(e, phi):
    """Cherche d = 1, 2, 3... tel que (e * d) mod phi == 1."""
    d = 1
    while (e * d) % phi != 1:
        d += 1
        if d >= phi:
            raise ValueError("Impossible de trouver d pour ce couple (e, phi).")
    return d


def rsa_fabriquer_cles(p, q, e):
    """Calcule (n, phi, d) a partir de p, q premiers distincts et e."""
    if not _est_premier(p) or not _est_premier(q):
        raise ValueError(f"p={p} et q={q} doivent etre des nombres premiers.")
    if p == q:
        raise ValueError("p et q doivent etre distincts.")
    n = p * q
    phi = (p - 1) * (q - 1)
    rsa_verifier_e(e, phi)
    d = rsa_trouver_d(e, phi)
    return n, phi, d


def rsa_chiffrer_nombre(m, e, n):
    """Chiffre un entier m avec la cle publique (n, e)."""
    return puissance_mod(m, e, n)


def rsa_dechiffrer_nombre(c, d, n):
    """Dechiffre un entier c avec la cle privee (n, d)."""
    return puissance_mod(c, d, n)


def rsa_chiffrer_mot(mot, e, n):
    """Chiffre chaque lettre A-Z d'un mot separement (A=0..Z=25, n > 25)."""
    if n <= 25:
        raise ValueError("Il faut n > 25 pour chiffrer des lettres A..Z.")
    mot_norm = normaliser_texte(mot)
    if not mot_norm or any(ch not in ALPHA for ch in mot_norm):
        raise ValueError("Le mot ne doit contenir que des lettres A-Z.")
    return [rsa_chiffrer_nombre(ALPHA.index(ch), e, n) for ch in mot_norm]


def rsa_dechiffrer_mot(nombres, d, n):
    """Dechiffre une suite d'entiers en lettres A-Z (A=0..Z=25, n > 25)."""
    if n <= 25:
        raise ValueError("Il faut n > 25 pour dechiffrer des lettres A..Z.")
    if not nombres:
        raise ValueError("Veuillez fournir au moins un nombre a dechiffrer.")
    lettres = []
    for bloc in nombres:
        m = rsa_dechiffrer_nombre(bloc, d, n)
        if not 0 <= m < 26:
            raise ValueError(f"Valeur dechiffree hors alphabet A..Z : {m}")
        lettres.append(ALPHA[m])
    return "".join(lettres)


def rsa_factoriser(n):
    """Trouve les facteurs p et q de n en essayant les diviseurs 2, 3, 4..."""
    for diviseur in range(2, n):
        if n % diviseur == 0:
            return diviseur, n // diviseur
    raise ValueError(f"Aucun diviseur trouve pour n={n}.")


def rsa_casser(n, e, nombres):
    """Casse RSA jouet a partir de (n, e) : factorise n, calcule phi et d, puis dechiffre."""
    p, q = rsa_factoriser(n)
    _, phi, d = rsa_fabriquer_cles(p, q, e)
    mot = rsa_dechiffrer_mot(nombres, d, n)
    return p, q, phi, d, mot


# ---------- Empreintes SHA-256 (TP3 Partie B) ----------
def sha256_texte(texte):
    """Calcule l'empreinte SHA-256 hexadecimale d'un texte UTF-8."""
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def sha256_fichier(chemin):
    """Calcule l'empreinte SHA-256 hexadecimale d'un fichier lu par blocs binaires."""
    if not chemin:
        raise ValueError("Le chemin du fichier ne peut pas etre vide.")
    empreinte = hashlib.sha256()
    with open(chemin, "rb") as fichier:
        for bloc in iter(lambda: fichier.read(65536), b""):
            empreinte.update(bloc)
    return empreinte.hexdigest()


def sha256_comparer_fichiers(chemin1, chemin2):
    """Compare deux fichiers via SHA-256 : retourne (identiques, hash1, hash2)."""
    h1 = sha256_fichier(chemin1)
    h2 = sha256_fichier(chemin2)
    return h1 == h2, h1, h2


def sha256_bruteforce_4lettres(empreinte):
    """Teste AAAA..ZZZZ jusqu'a trouver le mot de passe ayant l'empreinte SHA-256 donnee."""
    cible = empreinte.strip().lower()
    if len(cible) != 64 or any(ch not in "0123456789abcdef" for ch in cible):
        raise ValueError("L'empreinte SHA-256 doit contenir exactement 64 caracteres hexadecimaux.")
    for comb in itertools.product(ALPHA, repeat=4):
        candidat = "".join(comb)
        if sha256_texte(candidat) == cible:
            return candidat
    raise ValueError("Mot de passe de 4 lettres introuvable pour cette empreinte.")


# ---------- Tests de l'enonce ----------
def tests():
    assert cesar_chiffrer("BONJOUR", 3) == "ERQMRXU"
    assert cesar_dechiffrer("ERQMRXU", 3) == "BONJOUR"
    cle = "QWERTYUIOPASDFGHJKLZXCVBNM"
    assert subst_chiffrer("ATTAQUE", cle) == "QZZQJXT"
    assert subst_dechiffrer("QZZQJXT", cle) == "ATTAQUE"
    assert transp_chiffrer("RENDEZVOUSAMIDI", "PORTE") == "ESIEVMRZANOIDUD"
    assert transp_dechiffrer("ESIEVMRZANOIDUD", "PORTE") == "RENDEZVOUSAMIDI"

    # Tests TP2 (Vigenere et casseur)
    assert normaliser_texte("Clé à l'école") == "CLE A L'ECOLE"
    assert vigenere_chiffrer("ATTAQUE A L'AUBE", "CLE") == "CEXCBYG L P'CFFG"
    assert vigenere_dechiffrer("CEXCBYG L P'CFFG", "CLE") == "ATTAQUE A L'AUBE"
    assert vigenere_chiffrer("LA CLE, 14H", "TP") == "EP VAX, 14W"
    assert vigenere_dechiffrer("EP VAX, 14W", "TP") == "LA CLE, 14H"
    assert vigenere_chiffrer("Clé à l'école, 14h", "Clé") == "EWI C W'IEZPG, 14S"
    assert vigenere_dechiffrer("EWI C W'IEZPG, 14S", "Clé") == "CLE A L'ECOLE, 14H"
    assert vigenere_casser(CHAL2_TEXTE, 7) == "IBYJOLP"
    assert vigenere_casser_auto(BONUS_TEXTE, 2, 10) == ("VIWCT", 5)

    # Tests TP3 (RSA jouet et empreintes SHA-256)
    assert rsa_fabriquer_cles(5, 11, 3) == (55, 40, 27)
    assert rsa_chiffrer_nombre(9, 3, 55) == 14
    assert rsa_dechiffrer_nombre(14, 27, 55) == 9
    assert rsa_chiffrer_mot("BSD", 3, 55) == [1, 2, 27]
    assert rsa_dechiffrer_mot([1, 2, 27], 27, 55) == "BSD"
    assert rsa_fabriquer_cles(61, 53, 17) == (3233, 3120, 2753)
    assert rsa_chiffrer_nombre(65, 17, 3233) == 2790
    assert rsa_dechiffrer_nombre(2790, 2753, 3233) == 65

    assert sha256_texte("abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    assert sha256_texte("") == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    assert sha256_texte("BSD") == "49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93"

    with tempfile.TemporaryDirectory() as tmpdir:
        f1 = os.path.join(tmpdir, "a.txt")
        f2 = os.path.join(tmpdir, "b.txt")
        f3 = os.path.join(tmpdir, "c.txt")
        for chemin, contenu in [(f1, b"CryptoBox"), (f2, b"CryptoBox"), (f3, b"CryptoBox!")]:
            with open(chemin, "wb") as f:
                f.write(contenu)
        ident1, _, _ = sha256_comparer_fichiers(f1, f2)
        ident2, _, _ = sha256_comparer_fichiers(f1, f3)
        assert ident1 is True
        assert ident2 is False

    # Verification des cas d'erreur attendus
    for fn in (
        lambda: rsa_fabriquer_cles(5, 11, 4),   # e non premier avec phi=40
        lambda: rsa_fabriquer_cles(4, 11, 3),   # p non premier
        lambda: sha256_fichier("fichier_inexistant_12345.txt"),
        lambda: sha256_bruteforce_4lettres("hash_invalide"),
    ):
        try:
            fn()
            raise AssertionError("Une erreur etait attendue.")
        except (ValueError, FileNotFoundError):
            pass
    print("Tous les tests passent.")


# ---------- Challenge binome 14 (TP1) ----------
def challenge():
    msg = "YXMAYBSXAG"
    couche2 = "QIYJCEFOWUDGNSPMABVKLZTRHX"
    couche3 = "TIGRE"
    etape1 = transp_dechiffrer(msg, couche3)      # retirer couche 3
    print("Apres retrait transposition :", etape1)
    etape2 = subst_dechiffrer(etape1, couche2)    # retirer couche 2
    print("Apres retrait substitution  :", etape2)
    for k, t in cesar_brute_force(etape2):        # retirer couche 1 (force brute)
        print(f"k={k:2d} -> {t}")


# ---------- Challenge groupe 14 (TP2) ----------
CHAL2_TEXTE = """XFLMOYI LFQ BWPRTFQ, USD PZNCNG ZCB DMWTTT TFSAG ZGLSCB O OTA
NCBGLVMSQ. US CXARSN SEPQU RXIUDCSQ US XTUF : QR ZP BMTQJUPG
MUYRH NPXUSAS, W'TVOCVW WXABGC HZJB. MCB UPCMSYDL ZCB EMWQ
LEXSGB O NPKICA ZP HMOQ MS WTCSQ VSDHIHCB. OF SMCSC, CY HM
DMWHPCBBGC RP SMDYUSC AMT JNHEGMT BN Z'LAXIYKSE, RWNKN ZP
UIJQJWE YCMCB QPHIS. ANHET UFRQCOT AVDOWDPQU AXBEGM VL
JRGTZTYRFP FCJ LN GLKIJR YOD AQSC, VOTH MMJN RPKMOYRH QGIHGUS
OTA RSN Z'PCVFKR QZBXUYRH WTA MCCHCTA. MCB GLKIORB OCPJFQ MI
YTCWGNAP HQFAUS LKIJCWH OTRB PNALGYVC ZIP RPBODS WPVHSN IEXTJQN
QPGBBGWSD AMURASD QQFL YZFH APSESYI YVC USD PCUPNG. LKMD ANHET
AJKYZP DJTCAJLIQPL, RZD EWVTJWPCB DYBGPG TB NUIAPZU BNG
NWQGDASXTVUQ MS WTCS CYCBJM. JJ J TLATV YCHPCLSC UO CTVBGBGLCKF
NXIC FCF BNG NWQGDASXTVUQ YZFH APJRRPH IQNJFLXATCWH PC MVPXDP.
AMT AUSD SM DFRTQGMNCWH CTATCVPWTVU YDL NAMT B'DBP BIJQXB. FCM
QMAHP QTJLMSP CM QPXHPVM SGNB DX TB AUS CTAUC BCFH TF
NJWWAITQXB. PC QODXFXPBJODS, W'TZSCDF WP XMSB TCTYVCWHP RWOQRGET
I FAAWCT COC LZP SQSCLHPBMOR MOYH TF AXRP SC QPXUCPUNC. US NDLF
CBH PCAVGCS APZUYPS LKMD BNG NDTMCPIPH, KPNRS DJZ VL BSCKMVP XI
AJJMGN DLG MSPNIC HCS GWHPGVFR. MSD GWCMCG APZDMDFPCB FL
YSCBIOCWQP AMT BNDZIA QSKZTRA B JJ FPRPFPLVP SM DCB QWTA
PSKZTTMT CC ZPH CUGUWDTVU CW EFTTRSNG XXVVRNG. WTA CMWBPH
XSYCWBJMT QXBE EWVPCOYI KPLWIPH : OBPMSC AMT AUSD SIOQ MSD
UQDFRSCH AFNJFPH WV BJBD JV DMOTCT-NPPC BFBMSGZIP, AQNGCSC AMT
NNFDDVOCB EFX G PLC ONRMT CC QSPVHCA WXBMEGJHPBMOR DBP RTF BNG
BJM M'MW GZJXDMWBP FC'FJUS L EC FRAS PMXPQNS. ATVEYWH WP AFAXBOT
OVCAFP BWOBROWT, TFQ JFXTMT SCWWXABGNBE SMT KJQSXVFQ NZPRBSGZIPH
XPSA QSXNGPNF WTCSQ LCXBCOGLOEXWOQ. LVLFCF JNHEGM UYYSP HCS JN
QWPDJCA HCPDFPBOTI COC BSCXM EC ACEDZT ODW WP BSYWGQDZNYRSYI
XMSBWPJZT DXWD. PXSCB QSPYVC USEIZF, JNG CDBPPB HZJZOYRSYI, AJ
ZRSY FCF JN QSXNGPNAPCB DFJBRTIJR NB ATZNYWSYRM. MCB CATZBRNICH
XFLBOTTVU ODS NTA NYLVTCMT CCOTTVU GVDZHAJZUSD P KBQBSC.
EWVPCOYI, LFQ VOEWMNYCWNXMOQ YCWDVBGB, DFXA CPRHLCVJODSD, DVU
PNIDHQ B JRFP JVF EAOYSM QYAHTT LFQ VSDHIHCB. WWH WOR YFZUQUC
MSD TZSCDFD WCNYRBPH : LFQ VSDHIHCB EFX KPKVSYRIJCWH EDCKMDFD
EIS JNG XTUFQ VCEH, LFQ ASRAIHCB DLGMTQNII, SMT AUSD
GMVRRZTHMFQ. USFG BSYEOTA I NMWHCT COC OCTH LF NUID FCF JJ
TLXJMCBGP KQFLC GZJDFLC RPH CUGUWDPBFSAG AACUMC EFT LF JJ
ALRPJLN SWAM-NCVS. WT BSYRB OT VVGC EFXBUC UO RPZF SW DPJ IWYWH
GXVHR-MSFM PFSASD. AMT TXMLVMVPB G'TCAUYUZPCB EYWG WTA
DMVDLGBJKNBEH, ZBLPSYI TFSAG GPTJQNG PI APPCSYI CO JRJCT WV BN
EFDQ NYWUPG. XFLMOYI TFQ YFPBQFPNG STCSCB, CY SQTADHP PDFA BSD
KWJQRBD, DV SCPOCSM MCB ZFBQFPNG OTA WGUZPH YVG MSQXTFLC
RPGZJCAS WP NFLNHCT. XVGB ZP RIMKN G'TCAUYUZP. DV O'CWHPCL QJDG
BJM MC KFFXB SCPIWXMS BNG CDCFQ BIC AMT PJWWH. IV NNHTI UBRRB,
WT XBWBORT I DFJBRT : TFQ YZLXVFQ XBE AIJQBS WP XMYLS LJF
DMUZTCMT, CC Z'LXZ TCVPWT XMSB TCPQT. JNG APATYPSCH AF
PNJPXTMCWH WTVUCVSYI, MDFJBRTVU SW GZJZJPN TLIQHSN SE HM
QPNDLGMOR YCFG T'BPAWGTM. CCJINDCQ NASQTZFLC QP KWZYPS WTVU Y
U'OGXWO, NJFNT YV'GU RZCVF TAOTBMOR US DTVUGVSYI LF NJFEXZ MMRB."""

BONUS_TEXTE = """VXLTXILNG T KZKIKVUIGK MMOUXHJHG UZIQEHPX W N'TKXNGGOQOUTBM
Z'WGZ TWPZPM AVKVVCGKZ. IQ FXWCP, EAVYQG ICZWUX YMICGYM QP
XANKTM ZB HGL ZZNGNMA OQGO VKOUMMQUXN. TA RKJONCFHM NGYPAA FX
AWJEMDWJPXM XKWK PVA XBMOQNX JCXNBZM KW NIM LCKZVPJXNM ICE
KTWEXZ. XQKL, KMPKM V XAVBO, TAU KZOHGL YMRKXIVAPM IIPWKZTHGL.
JV YQFHMJEX V TETX GM YQWZ LAU TPBNGL, V ZAEHIVWKMMM ZGL
NBNWVOCNGL AIIKEDMNGL ZB W KFVOEPXM AAU IMWLTXN AKNNOQKPL. GMO
OXDTHGNMA LTHBZWOFZCNU GZ AKPM KIO EXPF MWB IM BQGO RWOTDA
Z'GKMMQTL, HIEU VZCT SND AWXXIB HGL OZKWOZZ NCIDLAOXIB. ENL
OMOVXIB HGNM BNCOVQH UHPDAPM, GQOGGO IPVXIBEXXHMJV EZA IGLNICGL
Y'MNTXPZ AV G'CMOKMZVP RTN I ZGFVVZGK YM H'CBYM HQKNYQ'KEN
ZAUMZVP DEJYQGL OZKR EJVCVXHXO UNM TA OXHM LTHWTAOX. PV
WVMVYQCGO V'W RTN BKWCJCNU UZAKKG YM YCLNMN WG VTCQKDBDOX KWQT
EDZA FXN UAULVOAU LZKNGMN. BNGL NWQXXIB, EN EPQ OWYAQP FX
OZKOIZZ QPX KMNUHIVA. WG AIQZ VJCNTBZT MWB NMIDEZ DAPBM LA NT
WIJSNZ, CJ CIKMH F'NI XNGMZVZW MZKDPBXQAP HP CJ OXNAWIX PZCGGO
L'QP VJTHGZPM LGNQMJV LPNBKKZ I KDMZVET NI UKV WZ XWULZ. KAVMZ
BAEAIQMWX N'ILRXGTA N'BIOAPBZZEG LJKECEZ. MHNX AWJEMDWJPX KINEX
LC'ANEZ RKWX NCN NT XWJHBVVYG, EV XAWK JC HC IMMYKIDBWVBJV. LQNM
A'AP IMWPGZZZ, EN YVCP RKZVZTX GM PGFKA ZG OZZEHBZZ. QPX WIJSNZ
VA FXHIJFX EIICBN CJ OHO LA RTNAA RTM KKWKMQAN. XI KWU WZ LKWMZ,
WJ TTXKNQVCM AV HI ZWRIZTHG LJQ-IGFZ TA PNHMNQ HANEEBZT. HC
FZQHNXPZA UXXCNKMZ BAEAIQMWX IM OGKO I NKXI AE SNZTMW'NI LKPGZ
TW EEZ LA NND-UAOX. GM FCKYQJ FX HI CTTIL-IGKZ MPCBO CJ OHILA C
IVZP. CN HQHKXP LA NT QQHNX, ZVPQNMM ZG FPZO DEVVYU, BG KWEAVQP
WG AQCWBZZ EOFZVOG, WZA YKMMWJPBZZO GM YMO TTIOAGL YM IGGOPA SND
XWTYPUWKXIB PQNO T'WKK. ZTHG R KIOUTDB OGL HIPKGZMO, CKMWOCBO
KDCJPM LNTIBA COZK LCMDMJEX ZB LCKGIEV TPF KKLZIQZ JPQ RGGVQAPM
WWETX YIJU EV DEGBGTA HHIBWKGZ. TAU XINWPMN LA NT AIIKEGM
WXTDMJV EZ LNQBO LA ENZQHNBM TAU YDOQGL V TW HBI LA N'XOM, W
EHILEVBJV ZG GZ XWU VVAOGK GMO DKVVYJXN. TA UHDZ, KP BIAPCEGIEV
NIM PCUGM OQNN T'WTUMM AV HI LEPTDB ZGAJZO GG ZKKWMVVP NXN
PEUMJQNGL Y'IQVKZNKKL. VCFQNML'DWB, GI ICBNWJ C XOM RGGYCA, OTDA
YJTXCJ FX IWQU ZVZZG EZ AKWOZVET IMMYKL YM YG CVZZKG ZB ZG LJV
KFXPZ ZG MZZNG FJCENEZM. HC UDJHKHOPASNZ LA N'NIQRGKNQPG HPDNG
LZA LQKOMO C APQP JXPZAU. WZA HGL KZAOBZZAU FDVQVXN, TAU
XOCZKTIBO UX KZAEBKQPGGO DATL GMO OXDTHGNMMO REVKAU, VZTHGL LCE
UHIB LTHXPAU WZA LTBNMO GEZKPTBLCAU XO TKKG YM H'GGOZAG. HI G
APMZVZ UNMBKWM GM XTNDB ZGL KICGL LCA N'HI BKWKIM AV VZTQK WZA
YNTQQATL. KMJFTIB HC IZZEQWZ LAU XSIIGGN, QH FXQQAPM YQBHBXQHG
WZ BNQNQMN WGZ KDCBNM HKUMM WRKZA ZKQ CMQTXN. KATMVQJU XOCZKTIBO
RKZNATXIB PTTQIENEZZ AP ZMWQRX YIJU EZA OCEGMO FN YMQZBZUA
GMVOA, QN G'WJ RXPB LCKGMN C OJQT DTNAA. F'TPBNGL MMOVXIB OGNGA,
WXXX TAWKN MYQNOMQTL, ZB JG EZDAPM KIO NT OMPG IZVZCGO LAU
AZCNGL. GM OQBM, TA RXMAKPGZT BCBO TA VHPZ ZGL OIXNXN XKWK
MILRXGMN SNZ TW HXMUAVNMM WRIMWYJX ZB MWX GMO NBQZAU WJQRGGO
MPTX MMJFNN."""


def challenge_tp2():
    print("\n--- TP2 Challenge groupe 14 ---")
    flag1 = vigenere_dechiffrer("RLCIVGBR", "QCMCRTQTQQ")
    print("Challenge 1 (cle=QCMCRTQTQQ, msg=RLCIVGBR) :", flag1, f"-> BSD{{{flag1}}}")

    lettres2 = _extraire_lettres(CHAL2_TEXTE)
    cols_max = [max(ALPHA, key=lettres2[j::7].count) for j in range(7)]
    cle2 = vigenere_casser(CHAL2_TEXTE, 7)
    clair2 = vigenere_dechiffrer(CHAL2_TEXTE, cle2)
    print(f"Challenge 2 (L=7) : max par colonne={''.join(cols_max)} (suppose 'E') -> cle={cle2} -> BSD{{{cle2}}}")
    print("Extrait Challenge 2 :", clair2.replace("\n", " ")[:110], "...")

    lettres_b = _extraire_lettres(BONUS_TEXTE)
    ics = {l: _indice_coincidence_moyen(lettres_b, l) for l in range(2, 11)}
    ic_resume = " | ".join(f"L={l}:{ics[l]:.4f}" for l in range(2, 11))
    cle_bonus, longueur_bonus = vigenere_casser_auto(BONUS_TEXTE, 2, 10)
    clair_bonus = vigenere_dechiffrer(BONUS_TEXTE, cle_bonus)
    print(f"Bonus IC (L=2..10)  : {ic_resume}")
    print(f"Bonus retenu (plus petit L={longueur_bonus}) : cle={cle_bonus} -> BSD{{{cle_bonus}}}")
    print("Extrait Bonus       :", clair_bonus.replace("\n", " ")[:110], "...")


def challenge_tp3():
    print("\n--- TP3 Challenge groupe 14 ---")
    c1 = [9540, 20027, 16810, 16810, 29762, 9629, 9629, 4838]
    blocs1 = [rsa_dechiffrer_nombre(x, 9587, 31861) for x in c1]
    flag1 = rsa_dechiffrer_mot(c1, 9587, 31861)
    detail1 = " ".join(f"{c}->{m}({ALPHA[m]})" for c, m in zip(c1, blocs1))
    print(f"Challenge 1 (n=31861, d=9587) : {detail1}")
    print(f"Flag RSA : {flag1} -> BSD{{{flag1}}}")

    c2 = [6650, 14484, 4129, 34406, 8903, 4129, 35818, 3072]
    p2, q2, phi2, d2, flag2 = rsa_casser(40723, 17, c2)
    blocs2 = [rsa_dechiffrer_nombre(x, d2, 40723) for x in c2]
    detail2 = " ".join(f"{c}->{m}({ALPHA[m]})" for c, m in zip(c2, blocs2))
    print(f"Challenge 2 (n=40723, e=17) : p={p2}, q={q2}, phi={phi2}, d={d2}")
    print(f"Dechiffrement : {detail2}")
    print(f"Flag casse RSA : {flag2} -> BSD{{{flag2}}}")

    empreinte_bonus = "96aa0238b82ce30296bb537b4f887a6263e16586bd724e5ff3dd5ab1c683d69c"
    mdp_bonus = sha256_bruteforce_4lettres(empreinte_bonus)
    essais = sum(ALPHA.index(ch) * (26 ** (3 - i)) for i, ch in enumerate(mdp_bonus)) + 1
    print(f"Bonus SHA-256 ({empreinte_bonus[:16]}...) : trouve apres {essais} essais -> {mdp_bonus} -> BSD{{{mdp_bonus}}}")


def _lire_entier(invite):
    """Lit un entier depuis l'entree standard avec un message d'erreur explicite."""
    brut = input(invite).strip()
    try:
        return int(brut)
    except ValueError as exc:
        raise ValueError(f"Entier invalide : {brut!r}") from exc


def _lire_liste_entiers(invite):
    """Lit une liste d'entiers separes par des espaces."""
    morceaux = input(invite).split()
    if not morceaux:
        raise ValueError("Veuillez saisir au moins un entier.")
    try:
        return [int(x) for x in morceaux]
    except ValueError as exc:
        raise ValueError("La liste ne doit contenir que des nombres entiers.") from exc


def _executer_option_cli(choix):
    """Execute une option du menu interactif."""
    if choix in ("1", "2"):
        texte = input("Texte : ")
        cle = input("Cle : ")
        fn = vigenere_chiffrer if choix == "1" else vigenere_dechiffrer
        print("Resultat :", fn(texte, cle))
    elif choix == "3":
        texte = input("Texte chiffre : ")
        longueur = _lire_entier("Longueur L : ")
        cle = vigenere_casser(texte, longueur)
        print("Cle trouvee :", cle)
        print("Texte       :", vigenere_dechiffrer(texte, cle))
    elif choix == "4":
        texte = input("Texte chiffre : ")
        cle, longueur = vigenere_casser_auto(texte)
        print(f"Longueur : {longueur}, Cle : {cle}")
        print("Texte    :", vigenere_dechiffrer(texte, cle))
    elif choix == "5":
        p = _lire_entier("p : ")
        q = _lire_entier("q : ")
        e = _lire_entier("e : ")
        n, phi, d = rsa_fabriquer_cles(p, q, e)
        print(f"n={n}, phi={phi}, d={d}")
    elif choix == "6":
        mot = input("Mot (A-Z) : ")
        e = _lire_entier("e : ")
        n = _lire_entier("n : ")
        print("Chiffre :", " ".join(str(x) for x in rsa_chiffrer_mot(mot, e, n)))
    elif choix == "7":
        nombres = _lire_liste_entiers("Nombres separes par des espaces : ")
        d = _lire_entier("d : ")
        n = _lire_entier("n : ")
        print("Dechiffre :", rsa_dechiffrer_mot(nombres, d, n))
    elif choix == "8":
        n = _lire_entier("n : ")
        e = _lire_entier("e : ")
        nombres = _lire_liste_entiers("Nombres separes par des espaces : ")
        p, q, phi, d, mot = rsa_casser(n, e, nombres)
        print(f"p={p}, q={q}, phi={phi}, d={d} -> {mot}")
    elif choix == "9":
        print("SHA-256 :", sha256_texte(input("Texte : ")))
    elif choix == "10":
        print("SHA-256 :", sha256_fichier(input("Chemin du fichier : ").strip()))
    elif choix == "11":
        c1 = input("Fichier 1 : ").strip()
        c2 = input("Fichier 2 : ").strip()
        identiques, h1, h2 = sha256_comparer_fichiers(c1, c2)
        print(f"Fichier 1 : {h1}")
        print(f"Fichier 2 : {h2}")
        print("Resultat  :", "Fichiers identiques" if identiques else "Fichiers modifies / differents")
    elif choix == "12":
        print("Mot de passe :", sha256_bruteforce_4lettres(input("Empreinte SHA-256 : ")))
    else:
        print("[Erreur] Choix invalide, veuillez entrer un numero entre 0 et 12.")


def menu_interactif():
    """Interface en ligne de commande robuste avec gestion d'erreurs (TP2 et TP3)."""
    print("=== CryptoBox CLI (TP2 & TP3) ===")
    print("1. Vigenere - Chiffrer")
    print("2. Vigenere - Dechiffrer")
    print("3. Vigenere - Casser (longueur L connue)")
    print("4. Vigenere - Casser automatiquement (L = 2..10)")
    print("5. RSA jouet - Fabriquer cles (p, q, e)")
    print("6. RSA jouet - Chiffrer un mot")
    print("7. RSA jouet - Dechiffrer des nombres")
    print("8. RSA jouet - Casser cle publique (n, e)")
    print("9. SHA-256 - Empreinte d'un texte")
    print("10. SHA-256 - Empreinte d'un fichier")
    print("11. SHA-256 - Comparer deux fichiers")
    print("12. SHA-256 - Brute-force mot de passe 4 lettres")
    print("0. Quitter")

    while True:
        try:
            choix = input("\nChoix (0-12) : ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nAu revoir.")
            break
        if choix == "0":
            print("Au revoir.")
            break
        try:
            _executer_option_cli(choix)
        except (EOFError, KeyboardInterrupt):
            print("\nAu revoir.")
            break
        except (ValueError, FileNotFoundError, IsADirectoryError, PermissionError, OSError) as err:
            print(f"[Erreur] {err}")


if __name__ == "__main__":
    if "--cli" in sys.argv:
        menu_interactif()
    else:
        tests()
        challenge()
        challenge_tp2()
        challenge_tp3()
        print("Fin du programme.")

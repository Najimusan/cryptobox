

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


# ---------- Tests de l'enonce ----------
def tests():
    assert cesar_chiffrer("BONJOUR", 3) == "ERQMRXU"
    assert cesar_dechiffrer("ERQMRXU", 3) == "BONJOUR"
    cle = "QWERTYUIOPASDFGHJKLZXCVBNM"
    assert subst_chiffrer("ATTAQUE", cle) == "QZZQJXT"
    assert subst_dechiffrer("QZZQJXT", cle) == "ATTAQUE"
    assert transp_chiffrer("RENDEZVOUSAMIDI", "PORTE") == "ESIEVMRZANOIDUD"
    assert transp_dechiffrer("ESIEVMRZANOIDUD", "PORTE") == "RENDEZVOUSAMIDI"
    print("Tous les tests passent.")


# ---------- Challenge binome 14 ----------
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


if __name__ == "__main__":
    tests()
    challenge()
    print("Fin du programme.")

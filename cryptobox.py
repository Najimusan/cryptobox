

import sys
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
    print("Challenge 1 (flag Vigenere) :", flag1, f"-> BSD{{{flag1}}}")

    cle2 = vigenere_casser(CHAL2_TEXTE, 7)
    clair2 = vigenere_dechiffrer(CHAL2_TEXTE, cle2)
    print("Challenge 2 (cle, L=7)      :", cle2, f"-> BSD{{{cle2}}}")
    print("Extrait Challenge 2         :", clair2.replace("\n", " ")[:120], "...")

    cle_bonus, longueur_bonus = vigenere_casser_auto(BONUS_TEXTE, 2, 10)
    clair_bonus = vigenere_dechiffrer(BONUS_TEXTE, cle_bonus)
    print(f"Bonus (longueur={longueur_bonus})          : {cle_bonus} -> BSD{{{cle_bonus}}}")
    print("Extrait Bonus               :", clair_bonus.replace("\n", " ")[:120], "...")


def menu_interactif():
    """Interface en ligne de commande pour tester Vigenere et le casseur sur tout texte."""
    print("=== CryptoBox CLI (TP2 Vigenere) ===")
    print("1. Chiffrer (Vigenere)")
    print("2. Dechiffrer (Vigenere)")
    print("3. Casser (longueur L connue)")
    print("4. Casser automatiquement (L = 2..10)")
    choix = input("Choix (1-4) : ").strip()
    texte = input("Texte : ")
    if choix == "1":
        cle = input("Cle : ")
        print("Resultat :", vigenere_chiffrer(texte, cle))
    elif choix == "2":
        cle = input("Cle : ")
        print("Resultat :", vigenere_dechiffrer(texte, cle))
    elif choix == "3":
        longueur = int(input("Longueur L : "))
        cle = vigenere_casser(texte, longueur)
        print("Cle trouvee :", cle)
        print("Texte       :", vigenere_dechiffrer(texte, cle))
    elif choix == "4":
        cle, longueur = vigenere_casser_auto(texte)
        print(f"Longueur : {longueur}, Cle : {cle}")
        print("Texte    :", vigenere_dechiffrer(texte, cle))


if __name__ == "__main__":
    if "--cli" in sys.argv:
        menu_interactif()
    else:
        tests()
        challenge()
        challenge_tp2()
        print("Fin du programme.")

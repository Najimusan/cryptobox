# CryptoBox · HelixKernel (Groupe 14)

Outil de cryptographie réalisé en Python (sans bibliothèque de cryptographie externe) par **ABDERAOUF AIDER** et **NAZIM AIT BOUDAOUD** dans le cadre des TP de *Bio et Sécurisation des Données*.

## Lancer l'outil

Prérequis : Python 3.8+ (aucune dépendance externe requise).

### Exécution automatique (tests + challenges TP1 et TP2)

```bash
python cryptobox.py
```

### Mode interactif (chiffrement, déchiffrement et casseur Vigenère sur tout texte)

```bash
python cryptobox.py --cli
```

## Fonctionnalités et fonctionnement des algorithmes

### TP1 · Brique 1 (`cesar_*`, `subst_*`, `transp_*`)

- **César** (`cesar_chiffrer`, `cesar_dechiffrer`, `cesar_brute_force`) : décalage modulo 26 sur `A-Z` et recherche exhaustive des 25 clés possibles.
- **Substitution** (`subst_chiffrer`, `subst_dechiffrer`) : correspondance lettre par lettre selon un alphabet de 26 lettres.
- **Transposition par colonnes** (`transp_chiffrer`, `transp_dechiffrer`) : remplissage en lignes sous le mot-clé (complété par `X`), tri alphabétique stable des colonnes (`_ordre_colonnes`), lecture colonne par colonne.

### TP2 · Partie A : Module Vigenère (`vigenere_chiffrer`, `vigenere_dechiffrer`)

1. **Normalisation** (`normaliser_texte`) : passage en majuscules et suppression des accents via décomposition Unicode NFD (`unicodedata`) tout en conservant espaces, chiffres et ponctuation.
2. **Progression de la clé** (`_vigenere_transformer`) : la clé (nettoyée pour ne garder que `A-Z`) n'avance que lorsque le caractère traité est une lettre `A-Z`. Les espaces, chiffres et signes de ponctuation sont recopiés tels quels sans consommer de lettre de clé.
3. **Calcul** :
   - Chiffrement : `C = (M + K) mod 26`
   - Déchiffrement : `M = (C - K) mod 26`

### TP2 · Partie B : Casseur automatique de Vigenère (`vigenere_casser`, `vigenere_casser_auto`)

1. **Extraction** (`_extraire_lettres`) : seules les lettres `A-Z` sont conservées.
2. **Découpage en `L` colonnes** : la colonne `j` regroupe les lettres aux indices `j, j + L, j + 2L, ...`.
3. **Analyse fréquentielle par colonne** (`vigenere_casser`) : la lettre la plus fréquente en français étant `E`, la lettre majoritaire de chaque colonne est considérée comme un `E` chiffré. Le décalage vaut `(rang(max) - rang('E')) mod 26`, donnant la `j`-ème lettre de la clé.
4. **Détection automatique de la longueur `L`** (`vigenere_trouver_longueur`) : pour `L` allant de `2` à `10`, on calcule l'indice de coïncidence (IC) moyen des colonnes (`_indice_coincidence_moyen`) et on retient la **plus petite** longueur `L` atteignant un IC caractéristique du français (≥ 85 % du maximum et ≥ 0.06), évitant ainsi de retenir un multiple de la vraie longueur (ex. `10` au lieu de `5`).

## Résultats obtenus (Sujet du groupe 14 · TP2)

- **Challenge 1 (Flag Vigenère, clé `QCMCRTQTQQ`)** : `BJQGENLY` (`BSD{BJQGENLY}`)
- **Challenge 2 (Flag casseur, `L = 7`)** : `IBYJOLP` (`BSD{IBYJOLP}`)
- **Bonus (longueur inconnue, `L = 2..10`)** : clé `VIWCT`, longueur `5` (`BSD{VIWCT}`)

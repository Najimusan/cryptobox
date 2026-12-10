# CryptoBox · HelixKernel (Groupe 14)

Outil de cryptographie réalisé en Python (sans bibliothèque de cryptographie externe) par **ABDERAOUF AIDER** et **NAZIM AIT BOUDAOUD** dans le cadre des TP de *Bio et Sécurisation des Données*.

## Lancer l'outil

Prérequis : Python 3.8+ (aucune dépendance externe requise).

### Exécution automatique (tests + challenges TP1, TP2 et TP3)

```bash
python cryptobox.py
```

### Mode interactif (Vigenère, casseur, RSA jouet et empreintes SHA-256)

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

### TP3 · Partie A : RSA jouet (`puissance_mod`, `rsa_*`)

Implémenté **100 % à la main** sans bibliothèque RSA ni `pow(m, e, n)` :

1. **Exponentiation modulaire** (`puissance_mod(m, e, n)`) : initialise `r = 1` puis répète `e` fois `r = (r * m) % n`.
2. **Génération des clés** (`rsa_fabriquer_cles(p, q, e)`) : calcule `n = p × q`, `φ = (p − 1) × (q − 1)`, vérifie qu'aucun entier de `2` à `e` ne divise à la fois `e` et `φ` (`rsa_verifier_e`), puis cherche `d = 1, 2, 3…` tel que `(e × d) mod φ = 1` (`rsa_trouver_d`).
3. **Chiffrement / Déchiffrement de mots** (`rsa_chiffrer_mot`, `rsa_dechiffrer_mot`) : applique la convention `A = 0 … Z = 25` (`n > 25`) en chiffrant/déchiffrant chaque lettre séparément.
4. **Casse RSA** (`rsa_factoriser`, `rsa_casser`) : teste les diviseurs `2, 3, 4…` de `n` pour retrouver `p` et `q`, recalcule `φ` et `d`, puis déchiffre les blocs.

### TP3 · Partie B : Empreintes SHA-256 (`sha256_*`)

Implémenté avec la bibliothèque standard Python `hashlib` :

1. **Empreinte d'un texte** (`sha256_texte`) : encode la chaîne en UTF-8 et retourne le condensat hexadécimal SHA-256.
2. **Empreinte d'un fichier** (`sha256_fichier`) : lit le fichier en binaire par blocs de 64 Kio pour calculer son SHA-256.
3. **Comparaison de fichiers** (`sha256_comparer_fichiers`) : compare les empreintes SHA-256 de deux fichiers pour déterminer s'ils sont identiques ou modifiés.
4. **Recherche par force brute (Bonus)** (`sha256_bruteforce_4lettres`) : énumère toutes les combinaisons de `AAAA` à `ZZZZ` jusqu'à retrouver l'empreinte cible.

## Résultats obtenus (Sujet du groupe 14)

### TP2 · Vigenère

- **Challenge 1 (Flag Vigenère, clé `QCMCRTQTQQ`)** : `BJQGENLY` (`BSD{BJQGENLY}`)
- **Challenge 2 (Flag casseur, `L = 7`)** : `IBYJOLP` (`BSD{IBYJOLP}`)
- **Bonus (longueur inconnue, `L = 2..10`)** : clé `VIWCT`, longueur `5` (`BSD{VIWCT}`)

### TP3 · RSA jouet et SHA-256

- **Challenge 1 (Flag RSA, `n = 31861`, `d = 9587`)** : `YZRRNVVO` (`BSD{YZRRNVVO}`)
- **Challenge 2 (Flag casse RSA, `n = 40723 = 193 × 211`, `e = 17`, `d = 30833`)** : `NJUFCUWH` (`BSD{NJUFCUWH}`)
- **Bonus (mot de passe SHA-256)** : `CMUB` (`BSD{CMUB}`)

## Captures d'écran (démonstration pas à pas)

### TP3 · Partie A : RSA jouet et casse RSA (Groupe 14)

Déchiffrement lettre par lettre (`m = c^d mod n` via `puissance_mod`, sans `pow`), puis factorisation de `n = 40723` en `193 × 211`, calcul de `φ = 40320`, inversion modulaire `d = 30833`, et test interactif `--cli` :

![Capture TP3 Partie A - RSA jouet et casse RSA](screenshots/tp3_rsa.png)

### TP3 · Partie B : Empreintes SHA-256 et brute-force Bonus (Groupe 14)

Calcul d'empreintes SHA-256 de textes, comparaison de deux fichiers (identiques vs modifiés), recherche par force brute de `AAAA` à `ZZZZ` (`43786` essais → `CMUB`) et exécution complète des tests unitaires :

![Capture TP3 Partie B - SHA-256 et brute-force Bonus](screenshots/tp3_sha256.png)

### TP2 · Vigenère et casseur automatique (Groupe 14)

Normalisation sans accents, déchiffrement du Challenge 1, analyse des fréquences par colonne (`L = 7` → `IBYJOLP`), calcul de l'indice de coïncidence pour `L = 2..10` (`L = 5` retenu → `VIWCT`) et mode interactif `--cli` :

![Capture TP2 - Vigenere et casseur](screenshots/tp2_vigenere.png)

### TP1 · Brique 1 : message à trois couches (Binôme 14)

Retrait successif de la transposition (`TIGRE`), de la substitution, puis force brute César (`k = 1..25`) mettant en évidence `k = 24 → SERPENTSBB` :

![Capture TP1 - Message a trois couches](screenshots/tp1_couches.png)

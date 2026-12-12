# CryptoBox · HelixKernel (Groupe 14)

Outil de cryptographie réalisé en Python (sans bibliothèque de cryptographie externe pour les algorithmes étudiés) par **ABDERAOUF AIDER** et **NAZIM AIT BOUDAOUD** dans le cadre des TP de *Bio et Sécurisation des Données*.

## Lancer l'outil

Prérequis : Python 3.8+ (aucune dépendance externe requise pour les TP1, TP2 et TP3).

### Exécution des tests et vérifications

```bash
python cryptobox.py
```

### Menu interactif en ligne de commande (CLI)

```bash
python cryptobox.py --cli
```

Le menu (`menu_interactif`) boucle jusqu'à l'option `0. Quitter` et capture proprement les erreurs courantes sans interrompre la session :
- entiers invalides ou listes vides ;
- exposant `e` invalide (`1 < e < φ` non respecté ou `PGCD(e, φ) ≠ 1`), ou nombres `p`, `q` non premiers / non distincts ;
- module `n ≤ 25` ou blocs chiffrés hors alphabet `A–Z` ;
- fichier absent, illisible ou répertoire passé à la place d'un fichier (`FileNotFoundError`, `OSError`) ;
- empreinte SHA-256 mal formée (longueur différente de 64 caractères hexadécimaux).

#### Exemple d'utilisation du menu

```text
PS C:\Users\nazim\Desktop\BSD\cryptobox> python cryptobox.py --cli
=== CryptoBox CLI (TP2 & TP3) ===
...
0. Quitter

Choix (0-12) : 5
p : 5
q : 11
e : 4
[Erreur] e=4 et phi=40 partagent le diviseur 2.

Choix (0-12) : 5
p : 5
q : 11
e : 3
n=55, phi=40, d=27

Choix (0-12) : 10
Chemin du fichier : inexistant.txt
[Erreur] [Errno 2] No such file or directory: 'inexistant.txt'

Choix (0-12) : 0
Au revoir.
```

![Capture menu CLI interactif](screenshots/menu_cli.png)

---

## Théorie et fonctionnement des algorithmes

### TP1 · Brique 1 (`cesar_*`, `subst_*`, `transp_*`)

- **César** (`cesar_chiffrer`, `cesar_dechiffrer`, `cesar_brute_force`) : décalage affine `C = (M + k) mod 26` sur `A–Z` et recherche exhaustive sur les 25 clés non triviales.
- **Substitution monoalphabétique** (`subst_chiffrer`, `subst_dechiffrer`) : bijection lettre à lettre définie par un alphabet de 26 lettres.
- **Transposition par colonnes** (`transp_chiffrer`, `transp_dechiffrer`) : écriture en matrice sous le mot-clé (complétée par `X`), tri alphabétique stable des colonnes (`_ordre_colonnes`), puis lecture colonne par colonne.

### TP2 · Vigenère et casseur automatique

#### Partie A · Chiffrement et déchiffrement (`vigenere_chiffrer`, `vigenere_dechiffrer`)

1. **Normalisation** (`normaliser_texte`) : passage en majuscules et suppression des accents par décomposition Unicode NFD (`unicodedata`) tout en conservant espaces, chiffres et ponctuation.
2. **Avancement de la clé** (`_vigenere_transformer`) : la clé (filtrée sur `A–Z`) n'avance que sur les lettres ; les espaces et symboles sont recopiés tels quels sans consommer de lettre de clé.
3. **Transformation** : `C = (M + K) mod 26` au chiffrement et `M = (C − K) mod 26` au déchiffrement.

#### Partie B · Casseur automatique (`vigenere_casser`, `vigenere_casser_auto`)

1. **Filtrage** (`_extraire_lettres`) : seules les lettres `A–Z` sont conservées.
2. **Découpage en `L` colonnes** : chaque colonne `j` regroupe les lettres aux positions `j, j + L, j + 2L, ...`.
3. **Analyse fréquentielle** : la lettre `E` étant la plus fréquente en français (~17 %), la lettre majoritaire d'une colonne correspond à `E` chiffré ; le décalage vaut `(rang(max) − rang('E')) mod 26`.
4. **Détection de longueur `L = 2..10`** (`vigenere_trouver_longueur`) : calcul de l'indice de coïncidence (IC) moyen par colonne (`_indice_coincidence_moyen`) et sélection de la **plus petite** longueur atteignant un IC caractéristique d'un texte français (≥ 85 % du maximum et ≥ 0.06), ce qui évite de retenir un multiple de la vraie longueur.

### TP3 · Partie A : RSA jouet (`puissance_mod`, `rsa_*`)

#### Rappels théoriques sur RSA

RSA est un chiffrement asymétrique reposant sur l'arithmétique modulaire et la difficulté pratique de factoriser un grand entier :

1. **Génération des clés** :
   - On choisit deux nombres premiers distincts `p` et `q`, et on calcule le module `n = p × q`.
   - L'indicatrice d'Euler vaut `φ(n) = (p − 1)(q − 1)` (nombre d'entiers premiers avec `n` dans `[1, n]`).
   - On choisit un exposant public `e` tel que `1 < e < φ(n)` et `PGCD(e, φ(n)) = 1`.
   - L'exposant privé `d` est l'inverse modulaire de `e` modulo `φ(n)` : `e × d ≡ 1 (mod φ(n))`.
   - **Clé publique** : `(n, e)` · **Clé privée** : `(n, d)`.
2. **Chiffrement et déchiffrement** :
   - Chiffrement : `C ≡ M^e (mod n)` (avec `0 ≤ M < n`).
   - Déchiffrement : `M ≡ C^d (mod n)`.
   - D'après le théorème d'Euler-Fermat, comme `e × d = 1 + k · φ(n)`, on a `C^d ≡ M^(1 + k·φ(n)) ≡ M (mod n)`.
3. **Limites du RSA jouet** :
   - Pour de petits modules `n`, une recherche exhaustive des diviseurs à partir de `2` factorise immédiatement `n = p × q`, permet de recalculer `φ(n)` puis `d`, et casse totalement le chiffrement.
   - Chiffrer lettre par lettre (`A = 0 … Z = 25`) sans remplissage probabiliste (*padding* OAEP) est déterministe : une même lettre produit toujours le même bloc chiffré, exposant le texte à l'analyse de fréquences.

#### Implémentation dans CryptoBox

Codée **entièrement à la main** sans bibliothèque RSA ni `pow(m, e, n)` :
- `puissance_mod(m, e, n)` : boucle de `e` multiplications modulaires `r = (r * m) % n`.
- `rsa_fabriquer_cles(p, q, e)` : vérifie la primalité et la distinction de `p` et `q`, contrôle `rsa_verifier_e(e, φ)` (aucun diviseur commun entre `2` et `e`), puis trouve `d` par recherche de `(e * d) % φ == 1` (`rsa_trouver_d`).
- `rsa_chiffrer_mot` / `rsa_dechiffrer_mot` : appliquent la convention `A = 0 … Z = 25` avec vérification `n > 25`.
- `rsa_casser(n, e, nombres)` : factorise `n` (`rsa_factoriser`), recalcule `φ` et `d`, puis déchiffre les blocs.

### TP3 · Partie B : Empreintes SHA-256 (`sha256_*`)

#### Rappels théoriques sur SHA-256

SHA-256 (*Secure Hash Algorithm 256 bits*, famille SHA-2) est une fonction de hachage cryptographique qui transforme une donnée de taille arbitraire en une empreinte de longueur fixe (**256 bits**, soit 64 caractères hexadécimaux) :

1. **Déterminisme** : une même entrée produit toujours exactement la même empreinte.
2. **Résistance à la pré-image (sens unique)** : il est calculatoirement impossible d'inverser la fonction pour retrouver l'entrée à partir du condensat.
3. **Résistance aux collisions** : il est infaisable en pratique de trouver deux entrées distinctes produisant la même empreinte.
4. **Effet avalanche** : la modification d'un seul bit de l'entrée bouleverse en moyenne la moitié des bits de sortie — propriété exploitée pour vérifier l'intégrité des fichiers.
5. **Vulnérabilité aux dictionnaires / force brute sur petits secrets** : lorsque l'espace des entrées possibles est très réduit (ex. `26^4 = 456 976` mots de 4 lettres majuscules) et sans sel ni fonction lente (`scrypt`, `Argon2`), tester toutes les combinaisons prend quelques millisecondes.

#### Implémentation dans CryptoBox

Utilise la bibliothèque standard `hashlib` :
- `sha256_texte(texte)` : encode en UTF-8 et renvoie l'empreinte hexadécimale.
- `sha256_fichier(chemin)` : lit le fichier en binaire par blocs de 64 Kio pour calculer l'empreinte sans saturer la mémoire.
- `sha256_comparer_fichiers(chemin1, chemin2)` : compare deux empreintes pour déterminer si les fichiers sont identiques ou modifiés.
- `sha256_bruteforce_4lettres(empreinte)` : valide le format hexadécimal (64 caractères) puis énumère `AAAA` à `ZZZZ` jusqu'à correspondance.

---

## Captures d'écran (démonstrations sur exemples)

*(Les captures ci-dessous montrent l'exécution sur des exemples publics et jeux de démonstration, sans divulguer les flags du groupe.)*

### TP3 · Partie A : RSA jouet et casse RSA

![Capture TP3 Partie A - RSA jouet et casse RSA](screenshots/tp3_rsa.png)

### TP3 · Partie B : Empreintes SHA-256, fichiers et brute-force

![Capture TP3 Partie B - SHA-256 et brute-force](screenshots/tp3_sha256.png)

### TP2 · Module Vigenère et casseur automatique

![Capture TP2 - Vigenere et casseur](screenshots/tp2_vigenere.png)

### TP1 · Brique 1 : César, substitution et transposition

![Capture TP1 - Brique 1](screenshots/tp1_couches.png)

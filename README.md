# CryptoBox · HelixKernel (Groupe 14)

Outil de cryptographie réalisé en Python (sans bibliothèque de cryptographie externe pour les algorithmes étudiés) par **ABDERAOUF AIDER** et **NAZIM AIT BOUDAOUD** dans le cadre des TP de *Bio et Sécurisation des Données*.

## Lancer l'outil

Prérequis : Python 3.8+ (aucune dépendance externe requise pour les TP1, TP2 et TP3 ; `opencv-python` et `numpy` pour le TP4).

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

---

## TP4 · L'interro a fuité (`tp4_enquete.py`)

### Lancer l'enquête

Prérequis : `pip install opencv-python numpy`. Placez la trace dans `tp4_images/trace.png` et les empreintes des suspects dans `tp4_images/suspects/` (avec un éventuel `cles.json` associant nom de fichier, team et clé), puis lancez :

```bash
python tp4_enquete.py
# Ou pour masquer le code extrait dans la sortie terminal (capture publique) :
python tp4_enquete.py --masquer-flag
```

### Fonctionnement, théorie et méthode de score

1. **Principe de `TM_CCOEFF_NORMED`** : cette corrélation croisée normalisée compare la structure locale des crêtes entre le patch central de la trace et chaque empreinte candidate sur une échelle de `-1` (opposition) à `+1` (correspondance parfaite), en restant robuste aux variations globales de luminosité et de contraste du fond gris.
2. **Pourquoi découper le centre et tester des rotations** : le fond gris de la clé USB et les bordures artificielles créées par `warpAffine` fausseraient la corrélation si on comparait la trace entière. Extraire uniquement le carré central (`[h/4 : 3h/4, w/4 : 3w/4]`) et balayer `-60°` à `+60°` par pas de `3°` compense la rotation du doigt lors du dépôt de la trace.
3. **Chargement Unicode & déduplication** (`_lire_image`, `charger_suspects`) : lit les images en niveaux de gris via `cv2.imdecode`, ignore les `3` traces `300×300` d'autres équipes, et déduplique les empreintes identiques par **SHA-256** puis par couple `(Team, clé)` (privilégiant la résolution native `560×440`).
4. **Décision par seuil (`0.60`)** : si le meilleur score dépasse `0.60`, la clé du suspect déchiffre le message volé avec `vigenere_dechiffrer` (importé depuis `cryptobox.py`). Sinon, le cas est classé comme *faux doigt* (`INCONNU`).
5. **Gestion d'erreurs & annotation automatique** (`main`, `annoter_coupable`) : les erreurs d'arguments, de fichiers absents ou de JSON invalide sont interceptées proprement ; si un coupable est détecté, une planche côte à côte annotée est enregistrée.

### Tableau de tous les scores (seuil utilisé : `0.60`)

Sur les **48 empreintes uniques complètes** collectées via Discord et le dossier Google Drive partagé de la promo (les `3` traces `300×300` d'autres équipes et les doublons comme `MELEZ.png` ont été exclus) :

| # | Team | Clé Vigenère | Score (`TM_CCOEFF_NORMED`) | Angle | Statut |
|---:|---|---|---:|---:|---|
| 1 | **Team 15** | **MUSCADE** | **0.6752** | **-30°** | **COUPABLE (> 0.60)** |
| 2 | Team 3 | TAMARIN | 0.3529 | -24° | - |
| 3 | Team 45 | MELEZE | 0.3090 | -21° | - |
| 4 | Team 23 | CERISIER | 0.3076 | -24° | - |
| 5 | Team ? | ACACIA | 0.3022 | -30° | - |
| 6 | Team 49 | PIMENT | 0.2982 | -27° | - |
| 7 | Team 42 | SEQUOIA | 0.2949 | -9° | - |
| 8 | Team ? | TILLEUL | 0.2873 | -33° | - |
| 9 | Team 13 | GINGEMBRE | 0.2845 | -39° | - |
| 10 | Team ? | BOULEAU | 0.2844 | -24° | - |
| 11 | Team 14 (vous) | VANILLE | 0.2827 | -18° | - |
| 12 | Team ? | PIVOINE | 0.2819 | -15° | - |
| 13 | Team 18 | BASILIC | 0.2793 | -39° | - |
| 14 | Team 24 | NOYER | 0.2737 | +15° | - |
| 15 | Team ? | BAMBOU | 0.2693 | -33° | - |
| 16 | Team ? | MIMOSA | 0.2687 | -45° | - |
| 17 | Team 40 | PEUPLIER | 0.2659 | -24° | - |
| 18 | Team ? | POIVRIER | 0.2649 | +3° | - |
| 19 | Team 9 | CANNELLE | 0.2633 | -54° | - |
| 20 | Team ? | OLIVIER | 0.2620 | -57° | - |
| 21 | Team 2 | SAFRAN | 0.2619 | -60° | - |
| 22 | Team 52 | ANIS | 0.2602 | -39° | - |
| 23 | Team 29 | LILAS | 0.2595 | -24° | - |
| 24 | Team 7 | NOISETTE | 0.2568 | -57° | - |
| 25 | Team ? | PECHER | 0.2535 | -42° | - |
| 26 | Team ? | EBENE | 0.2534 | +36° | - |
| 27 | Team 19 | ORANGER | 0.2517 | +33° | - |
| 28 | Team ? | PLATANE | 0.2508 | -33° | - |
| 29 | Team ? | CUMIN | 0.2484 | -36° | - |
| 30 | Team 21 | AMANDE | 0.2480 | -42° | - |
| 31 | Team 35 | ORCHIDEE | 0.2462 | -24° | - |
| 32 | Team 17 | ROMARIN | 0.2462 | -15° | - |
| 33 | Team 11 | FIGUIER | 0.2445 | -48° | - |
| 34 | Team 27 | COTON | 0.2417 | -60° | - |
| 35 | Team ? | FRAMBOISE | 0.2387 | -33° | - |
| 36 | Team ? | CHENE | 0.2379 | -60° | - |
| 37 | Team 26 | MYRTILLE | 0.2369 | +30° | - |
| 38 | Team 10 | LAVANDE | 0.2328 | 0° | - |
| 39 | Team 5 | MENTHE | 0.2303 | -60° | - |
| 40 | Team ? | SAPIN | 0.2291 | -30° | - |
| 41 | Team ? | JASMIN | 0.2277 | -48° | - |
| 42 | Team ? | FUSAIN | 0.2261 | -54° | - |
| 43 | Team ? | CYPRES | 0.2255 | +21° | - |
| 44 | Team 38 | ERABLE | 0.2163 | -57° | - |
| 45 | Team 50 | CORIANDRE | 0.2147 | -30° | - |
| 46 | Team ? | TULIPE | 0.2115 | -45° | - |
| 47 | Team 34 | GLYCINE | 0.2038 | +30° | - |
| 48 | Team ? | CITRON* | 0.1719 | +30° | - |

*\* `CITRON.png` sur le Drive mesure `336×264` px (60 % de la taille native `560×440`) ; même redimensionnée à `560×440`, elle obtient `0.2720`.*

*Remarque sur le score (`0.6752`)* : avec la fonction officielle (`fx=0.5`, pas de `3°`), le meilleur angle testé est `-30°` (`0.6752`). L'angle réel de la trace se situe autour de `-31°` / `-32°` : à pas fin (`0.5°`, `fx=0.5`), le score monte à **`0.7479`**, et en pleine résolution (`fx=1.0`, `-32°`), à **`0.8149`**. Résultat confirmé de manière indépendante via l'API backend d'un camarade (`47` empreintes : `MUSCADE` à `0.6756`, 2e `TAMARIN` à `0.3528`).

### Analyse des pièges (faux jumeau / faux doigt)

- **Piège du *faux doigt* : écarté** — l'empreinte de **Team 15 (`MUSCADE`)** dépasse nettement le seuil `0.60` (`0.6752` avec la fonction officielle, `0.7479` à pas fin `0.5°`, `0.8149` en pleine résolution à `-32°`) et sa clé déchiffre le message volé en une phrase française cohérente se terminant par `LE CODE EST ...` *(flag soumis sur BSD.lab, masqué ici)*.
- **Piège du *faux jumeau* / ressemblance visuelle : analysé** — toutes les empreintes de la promo partagent la même morphologie globale (boucle centrale ovale, delta inférieur gauche, micro-bruit blanc), ce qui rend une identification à l'œil nu trompeuse. Parmi les **48 empreintes uniques** testées, le 2e meilleur score est **`Team 3 · TAMARIN`** à **`0.3529`** (écart très net de **`0.3223`** sous `Team 15`) : visuellement très ressemblante, elle s'en distingue pourtant par une cicatrice diagonale sous le cœur absente chez `Team 15` et `trace.png`, ainsi que par un score très inférieur à `0.60`. Aucune autre empreinte n'approche le seuil *(le script peut être relancé sur d'éventuels fichiers complémentaires si un fichier de police est publié)*.
- **Pourquoi le score reste inférieur à `1.0`** : la trace est floue, partielle et tournée d'un angle réel compris entre `-30°` et `-33°` (`~-31°/-32°`), ce qui réduit légèrement le score sur la grille au pas de `3°` tout en laissant une marge large au-dessus de `0.60`.

### Bonus · Empreinte du coupable annotée

La zone verte (`x=166, y=178, 150×150 px`) indique l'emplacement exact où le patch central de la trace (tournée de `-30°`) a été prélevé sur l'empreinte de **Team 15 (`MUSCADE`)** :

![Empreinte annotée du coupable - Team 15](screenshots/tp4_coupable_annote.png)

### Capture d'exécution du script TP4 (flag masqué)

![Capture exécution TP4](screenshots/tp4_enquete.png)

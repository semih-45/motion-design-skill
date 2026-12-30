# BUR-TOS — film du 31 décembre (3D)

Sources du film publicitaire vertical (9:16, 30 i/s, 34,2 s) : ville au bord de la Loire en 3D (Blender / Cycles), étincelles et feux d'artifice calculés, titres 3D, montage calé sur la musique.

Ce dossier ne contient **que le code**. Il n'y a volontairement ni photos, ni vidéo des véhicules, ni musique, ni numéro de téléphone (remplacé par `00 00 00 00 00`).

## Le film, temps par temps

La grille est en battements (1 battement = 0,569925 s), définie dans `b3d/timeline.py`.

| Battements | Scène | Fichiers |
|---|---|---|
| 0 – 16 | A · la fusée part du quai, frôle l'eau, passe sous le pont, explose → « LE 31 DÉCEMBRE » | `shot.py`, `setA.py`, `titles.py`, `fw.py`, `choreo.py` |
| 16 – 24 | B · 2026 dessiné à l'étincelle → 2027 → « ouvert de 19h au lever du soleil » | `sceneB.py`, `fxB.py`, `digits.py` |
| 24 – 34 | D · les 8 produits des affiches, un par temps : les étages des burgers sautent sur la grosse caisse, les tacos tombent sur leur plateau, second choc au demi-temps ; puis la rafale des 8 produits (32 – 34) | `sceneD.py` (décor), `scene_produits.py`, `produit.py`, `prod2.py`, `fxD.py` |
| 34 – 38 | E · « Livraison dès 19h », les sacs s'empilent, « Précommandez » | `sceneE.py`, `fxE.py` |
| 38 – 49 | F · écran géant avec la vraie vidéo, les 2 véhicules en sortent, panne, « En cas de besoin, il couvre nos arrières », demi-tour, puis la lumière revient sur la voiture cachée sous sa bâche. Pendant toute la panne : aucun choc ni bruit de moteur, la musique seule | `sceneF.py`, `fxF.py`, `led.py` |
| 49 – 54 | H · le téléphone géant et une vraie visite du site : burgers et leur composition, carte de livraison, commande ; puis un burger en jaillit | `sceneH.py`, `fxH.py`, `site_.py`, `visite.json`, `site/`, `scene_produits.py` |
| 54 – 60 | I · le logo se lève comme le soleil, infos finales, 3 burgers | `sceneI.py`, `fxI.py`, `scene_produits.py` |

## Les produits : les images des affiches, sans retouche

Les burgers et les tacos sont les photos des affiches officielles, simplement détourées. Aucun produit ne vient de la photo du menu.

- `sam_tout.py`, `mac_sam.py` : détourage couche par couche (SAM 2) ; `partage.py` : chaque pixel attribué à une couche.
- `textures.py` : la photo agrandie x4, bords propres → `tex/<produit>_<couche>.png`.
- `relief.py`, `tsr/rec3d.py` : relief doux de chaque couche (TripoSR), pour que la caméra puisse tourner autour sans déformer l'image.
- `b3d/produit.py`, `b3d/scene_produits.py` : affichage direct en 4K par-dessus le décor 3D. Vu de face, c'est exactement l'image de l'affiche.
- `b3d/animatique.py` : brouillon rapide de cette scène sur un décor schématique, pour régler le rythme sans attendre le rendu 3D.
- `b3d/prod2.py` : liste, ordre, taille et moment d'arrivée. Pour ajouter un produit : son affiche dans `src/`, puis une ligne ici.

## La visite du site

Ce n'est pas une maquette : le site en ligne est ouvert dans un vrai navigateur, puis photographié image par image pendant qu'on fait tourner les burgers, qu'on touche un burger et que la carte s'anime.

- `b3d/visite.json` : le plan de la visite (arrêts, gestes, moments en battements). C'est le seul fichier à changer pour montrer autre chose.
- `site/tournage.js`, `site/horloge.js` : `node tournage.js bande`, puis `carrousel`, `carte`, `commande`. L'heure de la page est tenue à la main, chaque photo tombe donc exactement sur une image du film.
- `b3d/site_.py` : fait défiler la page, pose la barre du haut, rend au jaune sa vraie couleur après l'étalonnage du film. `python site_.py bande` puis `python site_.py`.
- Si le site change, il suffit de relancer ces commandes, puis la scène H.

## Refaire le film

1. Copier ce dossier dans `/work/burtos` (les chemins des scripts partent de là).
2. Y remettre les éléments fournis par le client : photos des produits, vidéo des véhicules (`car/frames/`), musique (`audio/music_full.wav`), logo (`b3d/tx/`), police Luckiest Guy (`fonts/`), textures et objets Poly Haven CC0 (`ph/`).
3. Préparer les images : `prep.py`, `sam_tout.py`, `mac_sam.py`, `textures.py`, `relief.py`, `carseg.py`, `carmask.py` (détourage, agrandissement, plaque remplacée).
4. Construire la ville : `world.py`, puis `bake.py`, `finish.py`, `finish2.py` → `b3d/city_all.blend`.
5. Trajectoires de caméra : `python choreo.py`, `python choreo2.py`.
6. Rendu d'une scène (reprend où il s'est arrêté) :
   `blender -b --python sceneD.py -- D 720 1280 10 out/PD3 410:581 2`
7. Son : `python mix.py` → `audio/film.wav`. Pour ne changer qu'un passage et garder le reste à l'identique : `python mix.py garder ancien.wav 23.6 35`.
8. Assemblage : `SRMIX=0.7 python film.py seg 2160` (images en 4K, une scène = un fichier) puis `python film.py mux 2160 film_4K.mp4 ../audio/film.wav 21 medium`. Ajouter `1080` à la fin pour la version légère. Il faut l'outil `fdkaac` : l'encodeur AAC d'ffmpeg ajoute un claquement sur les sons très secs.
   Pour ne refaire que quelques images d'une scène déjà assemblée : `python partiel.py 2160 F 731:755,795:855`. Si la scène a changé de longueur, `raccord.py` reprend les images qui ont seulement été décalées.
9. Contrôle : `python qa.py film_4K.mp4` (durée, images figées ou noires, raccords, niveau sonore, planche témoin).
   `python eclairs.py film_1080p.mp4` compte les éclairs de lumière : pas plus de 3 par seconde, pour les personnes sensibles. L'intensité de la scène des produits vient du mouvement et du son, pas de flashs.

Le rendu 3D sort en 720 × 1280. `sr.py` l'agrandit en 4K avec le réseau `realesr-general-x4v3` (à mettre dans `models/`) ; les produits, les étincelles, l'écran géant et l'écran du téléphone sont dessinés directement en 4K.

## À compléter

- `b3d/sceneE.py`, `b3d/sceneI.py` : remettre le vrai numéro.

# Site BESI

Pour voir le site : double-cliquez sur `index.html`.

## Changer le téléphone, l'e-mail, l'adresse

Ouvrez `js/config.js` avec le Bloc-notes, remplacez le texte entre guillemets, enregistrez.

- `telephone` est le numéro principal : en-tête, boutons « Appeler », devis, bas de page, mentions légales.
- `telephone2` est le second : devis, bas de page, mentions légales. Laissez `""` pour n'en afficher qu'un.
- `email` s'affiche en bas de page et reçoit les demandes de devis.
- `adresse` s'écrit « rue, code postal ville » : la ville passe à la ligne.

## Ajouter des photos de chantiers

1. Déposez vos photos dans `img/chantiers/` (JPG, environ 2 000 pixels de large).
2. Dans `js/config.js`, ajoutez une ligne par photo dans `photos` :

```js
{ image: "img/chantiers/photo1.jpg", metier: "couverture", titre: "Bac acier nervuré", lieu: "Lyon, 2026" },
```

`metier` est `bardage`, `couverture` ou `etancheite`. La photo rejoint celles de son métier dans « Réalisations ». La partie « Couverture » apparaît dès sa première photo.

## Recevoir les demandes de devis

Les demandes arrivent directement dans votre boîte e-mail, à l'adresse `email` de `js/config.js`. Vous n'avez rien à consulter sur le site : le message contient tout (coordonnées, travaux, bâtiment, surface, ville, délai, précisions), et « Répondre » écrit au client.

Le client peut joindre jusqu'à 6 photos. Elles sont réduites sur son appareil, sans le lieu de la prise de vue, et arrivent en pièces jointes du même message (moins de 7 Mo en tout).

- L'envoi direct demande un hébergement avec PHP (7.4 ou plus récent). C'est le cas des hébergements classiques (OVH, Ionos, Hostinger, o2switch…).
- Après la mise en ligne, faites un essai depuis votre téléphone. Si rien n'arrive, regardez dans les indésirables (« Spam » dans Gmail) et choisissez « Non-spam » : les demandes suivantes arriveront dans la boîte de réception.
- Si les photos ne passent pas (réseau trop faible, limite de l'hébergeur), la demande arrive quand même, et le message vous dit combien de photos demander.
- Sans PHP, ou en cas de panne, le client voit un bouton « E-mail » : son message est déjà écrit dans sa messagerie, il n'a plus qu'à l'envoyer.

Quand on ouvre `index.html` par double-clic, rien ne peut partir : le site montre à la place le mail que vous recevrez.

## Montrer le site avant sa mise en ligne

GitHub peut l'afficher gratuitement à une adresse provisoire, qui marche sur tous les téléphones : page `Settings` du projet, puis `Pages`, choisir la branche sous `Branch`, puis `Save`. L'adresse est `https://<compte>.github.io/<projet>/`.

Le devis y reste en démonstration : rien ne part. L'adresse est tenue hors des moteurs de recherche, mais toute personne qui a le lien peut l'ouvrir. Pour l'enlever : même page, `Unpublish site`.

## Mettre en ligne

Envoyez tout le contenu de ce dossier chez votre hébergeur (dossier `www` ou `public_html`). Avant l'ouverture, ajoutez l'hébergeur (nom, adresse, téléphone) dans `hebergeur`, tout en bas de `js/config.js` : c'est la dernière mention légale qui manque. Tant qu'elle est vide, le site affiche « À compléter ».

Pour que l'image d'aperçu apparaisse quand on partage le lien, remplacez dans `index.html` `content="img/partage.jpg"` par l'adresse complète, par exemple `https://www.votre-site.fr/img/partage.jpg`.

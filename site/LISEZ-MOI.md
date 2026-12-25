# Site BESI

Pour voir le site : double-cliquez sur `index.html`.

## Changer le téléphone, l'e-mail, l'adresse

Ouvrez `js/config.js` avec le Bloc-notes, remplacez le texte entre guillemets, enregistrez. Le numéro change partout d'un coup : en-tête, boutons, devis, pied de page.

## Mettre vos photos de chantiers

1. Créez le dossier `img/chantiers/` et déposez-y vos photos (JPG, environ 2 000 pixels de large).
2. Dans `js/config.js`, ajoutez une ligne par photo dans `photos` :

```js
{ image: "img/chantiers/photo1.jpg", titre: "Bardage double peau", lieu: "Lyon, 2026" },
```

Dès la première photo, elles remplacent les images de synthèse de la partie « Réalisations ».

## Recevoir les demandes de devis

- **Sans rien installer** : le client remplit le formulaire, puis envoie sa demande déjà rédigée par WhatsApp, SMS ou e-mail. Il suffit d'avoir mis votre numéro ou votre e-mail dans `js/config.js`.
- **Directement dans votre boîte e-mail** : si votre hébergement accepte PHP, mettez `envoi: "devis.php"` dans `js/config.js`, puis faites un essai.

## Mettre en ligne

Envoyez tout le contenu de ce dossier chez votre hébergeur (dossier `www` ou `public_html`). Avant l'ouverture, complétez `societe` dans `js/config.js` : ce sont les mentions légales obligatoires. Tant qu'une ligne manque, le site affiche « À compléter ».

Pour que l'image d'aperçu apparaisse quand on partage le lien, remplacez dans `index.html` `content="img/partage.jpg"` par l'adresse complète, par exemple `https://www.votre-site.fr/img/partage.jpg`.

// ─────────────────────────────────────────────────────────────
//  RÉGLAGES DU SITE BESI — le seul fichier à modifier
//  Une ligne laissée vide ("") n'apparaît pas sur le site.
// ─────────────────────────────────────────────────────────────
window.BESI = {

  // Coordonnées
  telephone: "00 00 00 00 00",   // ← votre numéro, tel qu'il doit s'afficher
  email: "",                     // ← votre adresse e-mail : elle reçoit les demandes de devis
  adresse: "",                   // ex. "12 rue de l'Industrie, 69000 Lyon"
  zone: "",                      // ex. "Lyon et 100 km autour"
  horaires: "",                  // ex. "Du lundi au vendredi, 8 h – 18 h"

  // Le numéro reçoit-il les SMS et WhatsApp ? (mettre false pour un fixe)
  sms: true,
  whatsapp: true,

  // Demandes de devis
  // "devis.php" : elles arrivent directement dans votre boîte e-mail (hébergement avec PHP, voir LISEZ-MOI).
  // "" : le client envoie lui-même sa demande, déjà rédigée, par e-mail, WhatsApp ou SMS.
  // "apercu" : démonstration, rien ne part ; le site montre le mail que vous recevrez.
  envoi: "devis.php",

  // Ce qui rassure vos clients : à remplir seulement si c'est exact
  assurance: "",                 // ex. "Garantie décennale, assureur, contrat n° …"
  qualifications: "",            // ex. "Qualibat 3811"

  // Photos de chantiers : déposez les fichiers dans img/chantiers/ puis ajoutez une ligne par photo.
  // metier : "bardage", "couverture" ou "etancheite". Elles s'ajoutent à celles qui sont déjà sur le site.
  photos: [
    // { image: "img/chantiers/photo1.jpg", metier: "couverture", titre: "Bac acier nervuré", lieu: "Lyon, 2026" },
  ],

  // Mentions légales (obligatoires avant la mise en ligne)
  societe: { forme: "", capital: "", siret: "", tva: "", responsable: "", hebergeur: "" }
};

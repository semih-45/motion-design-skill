// ─────────────────────────────────────────────────────────────
//  RÉGLAGES DU SITE BESI — le seul fichier à modifier
//  Une ligne laissée vide ("") n'apparaît pas sur le site.
// ─────────────────────────────────────────────────────────────
window.BESI = {

  // Coordonnées
  telephone: "00 00 00 00 00",   // ← votre numéro, tel qu'il doit s'afficher
  email: "",                     // ← votre adresse e-mail
  adresse: "",                   // ex. "12 rue de l'Industrie, 69000 Lyon"
  zone: "",                      // ex. "Lyon et 100 km autour"
  horaires: "",                  // ex. "Du lundi au vendredi, 8 h – 18 h"

  // Le numéro reçoit-il les SMS et WhatsApp ? (mettre false pour un fixe)
  sms: true,
  whatsapp: true,

  // Envoi automatique des demandes de devis.
  // Vide : le client envoie sa demande lui-même par WhatsApp, SMS ou e-mail, déjà rédigée.
  // "devis.php" : la demande part directement par e-mail (hébergement avec PHP, voir LISEZ-MOI).
  envoi: "",

  // Ce qui rassure vos clients : à remplir seulement si c'est exact
  assurance: "",                 // ex. "Garantie décennale, assureur, contrat n° …"
  qualifications: "",            // ex. "Qualibat 3811"

  // Photos de chantiers : déposez les fichiers dans img/chantiers/ puis ajoutez une ligne par photo.
  // Dès qu'une photo est ajoutée ici, elle remplace les images de synthèse.
  photos: [
    // { image: "img/chantiers/photo1.jpg", titre: "Bardage double peau", lieu: "Lyon, 2026" },
  ],

  // Mentions légales (obligatoires avant la mise en ligne)
  societe: { forme: "", capital: "", siret: "", tva: "", responsable: "", hebergeur: "" }
};

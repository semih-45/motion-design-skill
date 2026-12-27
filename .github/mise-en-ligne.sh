#!/usr/bin/env bash
# Envoie le contenu du dossier site/ dans le dossier www/ de l'hébergement.
# Les accès viennent des « secrets » du projet sur GitHub : ils ne sont écrits dans aucun fichier.
set -euo pipefail
cd "$(dirname "$0")/.."

sans_espace() { printf '%s' "$1" | tr -d '[:space:]'; }
serveur=$(sans_espace "${OVH_SERVEUR-}")
serveur=${serveur#*://}; serveur=${serveur%%/*}; serveur=${serveur%%:*}   # « ftp://ftp.exemple.net:21/ » convient aussi
utilisateur=$(sans_espace "${OVH_UTILISATEUR-}")
mot_de_passe=$(printf '%s' "${OVH_MOT_DE_PASSE-}" | tr -d '\r\n')

if [ -z "$serveur" ] || [ -z "$utilisateur" ] || [ -z "$mot_de_passe" ]; then
  echo "::notice::Les accès de l'hébergement ne sont pas encore enregistrés : rien n'est envoyé."
  exit 0
fi

entre_guillemets() { local t=${1//\\/\\\\}; printf '"%s"' "${t//\"/\\\"}"; }

# Tous les fichiers, l'accueil en dernier : le visiteur ne voit jamais une page incomplète.
# curl lit cette liste sur son entrée : le mot de passe n'apparaît ni dans la commande ni dans le journal.
liste() {
  printf 'user = %s\n' "$(entre_guillemets "$utilisateur:$mot_de_passe")"
  { find site -type f ! -name LISEZ-MOI.md ! -path site/index.html | LC_ALL=C sort; echo site/index.html; } |
    while IFS= read -r f; do printf 'upload-file = "%s"\nurl = "%s/%s"\n' "$f" "$1" "${f#site/}"; done
}
envoyer() { liste "$1" | curl --config - --silent --show-error --fail-early --ftp-create-dirs --ssl --connect-timeout 20 --max-time 300; }

# La connexion chiffrée d'abord (SFTP) ; sinon FTP, seul proposé par certaines offres
mkdir -p ~/.ssh
ssh-keyscan -T 10 "$serveur" >> ~/.ssh/known_hosts 2>/dev/null || true
if envoyer "sftp://$serveur/~/www"; then echo "Site envoyé en SFTP."
elif envoyer "ftp://$serveur/www"; then echo "Site envoyé en FTP."
else echo "::error::L'envoi a échoué : vérifiez les trois accès dans les secrets du projet."; exit 1
fi

<?php
// Reçoit la demande de devis et l'envoie par e-mail à l'adresse indiquée dans js/config.js.
// Pour l'activer : hébergement avec PHP, puis envoi: "devis.php" dans js/config.js.
declare(strict_types=1);
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');

function reponse(int $code, array $corps): void {
    http_response_code($code);
    echo json_encode($corps, JSON_UNESCAPED_UNICODE);
    exit;
}
// Une ligne : sans retour à la ligne (évite l'injection d'en-têtes) et de longueur limitée
function ligne(string $nom, int $max = 200): string {
    $v = $_POST[$nom] ?? '';
    return is_string($v) ? mb_substr(trim(preg_replace('/[\x00-\x1F\x7F]+/u', ' ', $v) ?? ''), 0, $max) : '';
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') reponse(405, ['ok' => false, 'erreur' => 'Méthode non autorisée']);
if (ligne('site') !== '') reponse(200, ['ok' => true]);                 // champ piège rempli : un robot

$config = @file_get_contents(__DIR__ . '/js/config.js') ?: '';
$dest = preg_match('/^\s*email:\s*["\']([^"\']+)["\']/m', $config, $m) ? $m[1] : '';
if (!filter_var($dest, FILTER_VALIDATE_EMAIL)) reponse(500, ['ok' => false, 'erreur' => 'Adresse e-mail absente de js/config.js']);

// Cinq demandes au plus par visiteur et par quart d'heure
$garde = sys_get_temp_dir() . '/besi-' . hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . __DIR__);
$recents = array_filter(explode("\n", (string) @file_get_contents($garde)), fn($t) => (int) $t > time() - 900);
if (count($recents) >= 5) reponse(429, ['ok' => false, 'erreur' => 'Trop de demandes, réessayez plus tard']);

$nom = ligne('nom'); $tel = ligne('tel', 40); $ville = ligne('ville'); $mel = ligne('mel');
$travaux = ligne('travaux'); $message = mb_substr(trim(str_replace("\0", '', is_string($_POST['message'] ?? null) ? $_POST['message'] : '')), 0, 4000);
if ($nom === '' || $ville === '' || $travaux === '' || !preg_match('/^\+?\d{10,15}$/', preg_replace('/[\s.\-()\/]/', '', $tel))) reponse(422, ['ok' => false, 'erreur' => 'Demande incomplète']);
if ($mel !== '' && !filter_var($mel, FILTER_VALIDATE_EMAIL)) reponse(422, ['ok' => false, 'erreur' => 'Adresse e-mail incorrecte']);

$corps = implode("\r\n", array_filter([
    'Nouvelle demande de devis reçue depuis le site.', ' ',
    "Nom : $nom", "Téléphone : $tel", $mel !== '' ? "E-mail : $mel" : null, ' ',
    "Travaux : $travaux", ligne('batiment') !== '' ? 'Bâtiment : ' . ligne('batiment') : null, 'Surface : environ ' . ligne('surface', 60),
    "Ville : $ville", 'Délai : ' . ligne('delai', 60), $message !== '' ? "\r\nPrécisions :\r\n" . preg_replace('/\r\n|\r|\n/', "\r\n", $message) : null,
], fn($l) => $l !== null));

$domaine = preg_replace('/[^a-z0-9.\-]/i', '', preg_replace('/^www\./i', '', $_SERVER['SERVER_NAME'] ?? 'localhost'));
$entetes = ['From' => "Site BESI <site@$domaine>", 'MIME-Version' => '1.0', 'Content-Type' => 'text/plain; charset=UTF-8', 'Content-Transfer-Encoding' => 'base64'];
if ($mel !== '') $entetes['Reply-To'] = $mel;
$objet = '=?UTF-8?B?' . base64_encode("Devis : $travaux, $ville") . '?=';

if (!@mail($dest, $objet, chunk_split(base64_encode($corps)), $entetes)) reponse(502, ['ok' => false, 'erreur' => 'Envoi impossible']);
$recents[] = (string) time();
@file_put_contents($garde, implode("\n", $recents), LOCK_EX);
reponse(200, ['ok' => true]);

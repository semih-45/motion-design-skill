<?php
// Reçoit la demande de devis et l'envoie par e-mail à l'adresse indiquée dans js/config.js.
// Il faut un hébergement avec PHP, et envoi: "devis.php" dans js/config.js (c'est le réglage de départ).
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
// Texte accentué dans un en-tête : morceaux de 75 caractères au plus, comme le veut la norme des e-mails
function entete(string $s): string {
    return implode("\r\n ", array_map(fn($m) => '=?UTF-8?B?' . base64_encode($m) . '?=', mb_str_split($s, 11)));
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') reponse(405, ['ok' => false, 'erreur' => 'Méthode non autorisée']);
if (ligne('ne_pas_remplir') !== '') reponse(200, ['ok' => true]);                 // champ piège rempli : un robot

$config = @file_get_contents(__DIR__ . '/js/config.js') ?: '';
$dest = preg_match('/^\s*email:\s*["\']([^"\']+)["\']/m', $config, $m) ? $m[1] : '';
if (!filter_var($dest, FILTER_VALIDATE_EMAIL)) reponse(500, ['ok' => false, 'erreur' => 'Adresse e-mail absente de js/config.js']);

// Cinq demandes au plus par visiteur et par quart d'heure
$garde = sys_get_temp_dir() . '/besi-' . hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . __DIR__);
$recents = array_filter(explode("\n", (string) @file_get_contents($garde)), fn($t) => (int) $t > time() - 900);
if (count($recents) >= 5) reponse(429, ['ok' => false, 'erreur' => 'Trop de demandes, réessayez plus tard']);

$nom = ligne('nom', 80); $mel = ligne('mel'); $objet = ligne('objet', 160);
$texte = is_string($_POST['texte'] ?? null) ? $_POST['texte'] : '';     // le message complet, préparé par la page
$texte = mb_substr(trim(preg_replace('/[\x00-\x08\x0B-\x1F\x7F]/u', '', str_replace(["\r\n", "\r"], "\n", $texte)) ?? ''), 0, 6000);
if ($nom === '' || $objet === '' || $texte === '' || !preg_match('/^\+?\d{10,15}$/', preg_replace('/[^\d+]/', '', ligne('tel', 60)))) reponse(422, ['ok' => false, 'erreur' => 'Demande incomplète']);
if (!filter_var($mel, FILTER_VALIDATE_EMAIL)) reponse(422, ['ok' => false, 'erreur' => 'Adresse e-mail incorrecte']);

// Photos : la page les réduit et les convertit en JPEG ; ici, six au plus, de 2 Mo chacune, sous un nom simple
$photos = [];
foreach ((array) ($_FILES['photos']['tmp_name'] ?? []) as $i => $f) {
    if (count($photos) === 6 || !is_string($f) || !is_uploaded_file($f) || filesize($f) > 2097152 || (@getimagesize($f)[2] ?? 0) !== IMAGETYPE_JPEG) continue;
    $base = trim(preg_replace('/[^a-z0-9]+/', '-', strtolower(pathinfo((string) ($_FILES['photos']['name'][$i] ?? ''), PATHINFO_FILENAME))), '-');
    $photos[($base ?: 'photo-' . ($i + 1)) . '.jpg'] = file_get_contents($f);
}
if (count($photos) !== (int) ligne('nb_photos')) reponse(422, ['ok' => false, 'erreur' => 'Photos incomplètes']);   // la page renvoie alors la demande sans elles

// Dans la boîte e-mail : le nom du client comme expéditeur, et « Répondre » lui écrit
$domaine = preg_replace('/[^a-z0-9.\-]/i', '', preg_replace('/^www\./i', '', $_SERVER['SERVER_NAME'] ?? 'localhost'));
$entetes = ['From' => entete("$nom (site BESI)") . " <site@$domaine>", 'Reply-To' => $mel, 'Date' => date(DATE_RFC2822), 'Message-ID' => '<' . bin2hex(random_bytes(16)) . "@$domaine>", 'MIME-Version' => '1.0', 'Content-Type' => 'text/plain; charset=UTF-8', 'Content-Transfer-Encoding' => 'base64'];
$corps = chunk_split(base64_encode(str_replace("\n", "\r\n", $texte)));
if ($photos) {   // le texte, puis une pièce jointe par photo
    $bord = 'besi-' . bin2hex(random_bytes(12));
    $corps = "--$bord\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n$corps";
    foreach ($photos as $n => $jpeg) $corps .= "--$bord\r\nContent-Type: image/jpeg; name=\"$n\"\r\nContent-Transfer-Encoding: base64\r\nContent-Disposition: attachment; filename=\"$n\"\r\n\r\n" . chunk_split(base64_encode($jpeg));
    $corps .= "--$bord--\r\n";
    $entetes = array_merge(array_diff_key($entetes, ['Content-Transfer-Encoding' => 1]), ['Content-Type' => "multipart/mixed; boundary=\"$bord\""]);
}
if (!@mail($dest, entete($objet), $corps, $entetes)) reponse(502, ['ok' => false, 'erreur' => 'Envoi impossible']);

$recents[] = (string) time();
@file_put_contents($garde, implode("\n", $recents), LOCK_EX);
reponse(200, ['ok' => true]);

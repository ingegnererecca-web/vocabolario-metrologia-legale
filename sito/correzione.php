<?php
// Ricevitore delle correzioni "Giusta" / "Sbagliata" del vocabolario di metrologia legale.
//
// POST (dalla pagina): un oggetto JSON {esito, scheda, fonte_id, riferimento, termine, testo, fonte}
//   -> aggiunge una riga al registro e risponde {"ok":true}. Nessun dato personale viene salvato.
// GET ?dopo=N (dal lavoro automatico di GitHub, ogni 10 minuti): restituisce le correzioni dalla riga N in poi.
//
// Il registro sta in una cartella accanto a vocabolario/ (non dentro), protetta da .htaccess,
// così una nuova pubblicazione della cartella vocabolario/ non lo cancella.

header('Content-Type: application/json; charset=utf-8');
header('X-Robots-Tag: noindex, nofollow, noarchive');
header('Cache-Control: no-store');

$origini = ['https://www.recca.info', 'https://recca.info', 'https://ingegnererecca-web.github.io'];
$origine = $_SERVER['HTTP_ORIGIN'] ?? '';
if (in_array($origine, $origini, true)) {
    header('Access-Control-Allow-Origin: ' . $origine);
    header('Vary: Origin');
}

function rispondi(int $codice, array $dati): void {
    http_response_code($codice);
    echo json_encode($dati, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}

$cartella = dirname(__DIR__) . '/registro-correzioni-vocabolario';
if (!is_dir($cartella)) {
    @mkdir($cartella, 0750, true);
}
if (!is_file($cartella . '/.htaccess')) {
    @file_put_contents($cartella . '/.htaccess',
        "<IfModule mod_authz_core.c>\n  Require all denied\n</IfModule>\n<IfModule !mod_authz_core.c>\n  Order allow,deny\n  Deny from all\n</IfModule>\n");
}
$registro = $cartella . '/correzioni.jsonl';

$metodo = $_SERVER['REQUEST_METHOD'] ?? 'GET';

if ($metodo === 'OPTIONS') {
    header('Access-Control-Allow-Methods: GET, POST');
    header('Access-Control-Allow-Headers: Content-Type');
    rispondi(204, []);
}

if ($metodo === 'GET') {
    $dopo = max(0, (int)($_GET['dopo'] ?? 0));
    $righe = is_file($registro) ? file($registro, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES) : [];
    $nuove = [];
    foreach (array_slice($righe, $dopo) as $r) {
        $j = json_decode($r, true);
        if (is_array($j)) $nuove[] = $j;
    }
    rispondi(200, ['ok' => true, 'totale' => count($righe), 'correzioni' => $nuove]);
}

if ($metodo !== 'POST') {
    rispondi(405, ['ok' => false, 'errore' => 'metodo non ammesso']);
}

// Limite di invii: al massimo 200 correzioni all'ora dallo stesso indirizzo (l'indirizzo non viene salvato, solo la sua impronta per un'ora)
$ip = $_SERVER['REMOTE_ADDR'] ?? '';
$ora = gmdate('YmdH');
$contatore = $cartella . '/limite-' . $ora . '-' . substr(hash('sha256', $ip . '|' . $ora . '|' . __FILE__), 0, 16);
$n = is_file($contatore) ? (int)file_get_contents($contatore) : 0;
if ($n >= 200) {
    rispondi(429, ['ok' => false, 'errore' => 'troppi invii in un\'ora, riprovi più tardi']);
}
@file_put_contents($contatore, (string)($n + 1), LOCK_EX);
if (mt_rand(1, 50) === 1) {   // pulizia dei contatori vecchi
    foreach (glob($cartella . '/limite-*') ?: [] as $f) {
        if (strpos(basename($f), 'limite-' . $ora . '-') !== 0) @unlink($f);
    }
}

$grezzo = file_get_contents('php://input', false, null, 0, 20000);
$d = json_decode((string)$grezzo, true);
if (!is_array($d)) {
    rispondi(400, ['ok' => false, 'errore' => 'dati non leggibili']);
}

function testo_pulito($v, int $max): string {
    $s = is_string($v) ? $v : '';
    $s = preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/u', '', $s) ?? '';
    return mb_substr(trim($s), 0, $max, 'UTF-8');
}

$esito = testo_pulito($d['esito'] ?? '', 20);
$fonte = testo_pulito($d['fonte_id'] ?? '', 120);
$scheda = testo_pulito($d['scheda'] ?? '', 200);
$riferimento = testo_pulito($d['riferimento'] ?? '', 200);
$termine = testo_pulito($d['termine'] ?? '', 400);
$testo = testo_pulito($d['testo'] ?? '', 8000);

if (!in_array($esito, ['giusta', 'sbagliata'], true)) rispondi(400, ['ok' => false, 'errore' => 'esito non valido']);
if (!preg_match('/^[A-Za-z0-9._-]{1,120}$/', $fonte)) rispondi(400, ['ok' => false, 'errore' => 'fonte non valida']);
if ($scheda !== '' && !preg_match('/^[A-Za-z0-9._-]{1,200}$/', $scheda)) rispondi(400, ['ok' => false, 'errore' => 'scheda non valida']);
if ($testo === '') rispondi(400, ['ok' => false, 'errore' => 'manca il testo']);
if (is_file($registro) && filesize($registro) > 20 * 1024 * 1024) rispondi(507, ['ok' => false, 'errore' => 'registro pieno']);

$host = parse_url($origine, PHP_URL_HOST) ?: 'pagina';
$riga = [
    'id' => bin2hex(random_bytes(8)),
    'quando' => gmdate('Y-m-d\TH:i:s\Z'),
    'autore' => 'pagina ' . $host,
    'esito' => $esito,
    'scheda' => $scheda === '' ? null : $scheda,
    'fonte_id' => $fonte,
    'riferimento' => $riferimento,
    'termine' => $termine,
    'testo' => $testo,
    'nota' => null,
];
$ok = @file_put_contents($registro, json_encode($riga, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) . "\n", FILE_APPEND | LOCK_EX);
if ($ok === false) rispondi(500, ['ok' => false, 'errore' => 'registro non scrivibile']);
rispondi(200, ['ok' => true, 'id' => $riga['id']]);

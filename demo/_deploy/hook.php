<?php
/*
 * Pubblica demo/ in /ccnl/ quando si fa push su main (.github/workflows/deploy.yml). Via HTTPS perché l'hosting blocca l'FTP.
 *
 * Riceve uno zip firmato con HMAC-SHA256 su "timestamp.commit.sha256(zip)". Rifiuta firme sbagliate, scadute o già usate,
 * scrive solo i file cambiati e cancella solo quelli che aveva caricato lui e che non sono più nel repo.
 * I file che esistono solo sul server (testi dei contratti veri, chiave, contatore) non li tocca mai: vedi PROTETTI.
 *
 * Una volta sola, a mano: _deploy/config.php con  <?php return ['secret' => 'lo stesso di DEPLOY_SECRET su GitHub'];
 */

declare(strict_types=1);

const MAX_ZIP = 30 * 1024 * 1024;
const DURATA = 300; // secondi di validità della firma
const PROTETTI = ['dati-reali.js', 'llm/contratti/', 'llm/configurazione.php', 'llm/contatore.php', '_deploy/config.php', '_deploy/state/'];
const NECESSARI = ['index.html', 'llm/chiedi.php', '_deploy/hook.php']; // senza questi non è la demo

function fine(int $stato, array $corpo): never
{
    http_response_code($stato);
    header('Content-Type: application/json; charset=utf-8');
    header('Cache-Control: no-store');
    echo json_encode($corpo, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT), "\n";
    exit;
}

/** Vero se il percorso resta dentro la cartella della demo e non è di un file che vive solo sul server. */
function consentito(string $nome): bool
{
    // Niente "..", "." o parti vuote: ogni file ha un solo nome possibile, così PROTETTI non si aggira
    if (preg_match('/[\x00-\x1f\\\\:]/', $nome) || array_intersect(explode('/', $nome), ['', '.', '..'])) {
        return false;
    }
    foreach (PROTETTI as $p) {
        // Senza distinguere le maiuscole: su alcuni server sono lo stesso file
        if (stripos("$nome/", rtrim($p, '/') . '/') === 0) {
            return false;
        }
    }
    return true;
}

function leggi_json(string $file): array
{
    return is_file($file) ? (json_decode((string) file_get_contents($file), true) ?: []) : [];
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Allow: POST');
    fine(405, ['ok' => false, 'errore' => 'Solo POST']);
}
$config = is_file(__DIR__ . '/config.php') ? require __DIR__ . '/config.php' : [];
$segreto = is_array($config) ? (string) ($config['secret'] ?? '') : '';
if (strlen($segreto) < 32) {
    fine(503, ['ok' => false, 'errore' => 'Manca _deploy/config.php con un segreto di almeno 32 caratteri']);
}

$ora = $_SERVER['HTTP_X_DEPLOY_TIMESTAMP'] ?? '';
$commit = $_SERVER['HTTP_X_DEPLOY_COMMIT'] ?? '';
$firma = $_SERVER['HTTP_X_DEPLOY_SIGNATURE'] ?? '';
if (!ctype_digit($ora) || !preg_match('/^[0-9a-f]{40}$/D', $commit) || !preg_match('/^[0-9a-f]{64}$/D', $firma)) {
    fine(400, ['ok' => false, 'errore' => 'Intestazioni mancanti o non valide']);
}
if (abs(time() - (int) $ora) > DURATA) {
    fine(401, ['ok' => false, 'errore' => 'Richiesta scaduta']);
}
$zip = (string) file_get_contents('php://input', false, null, 0, MAX_ZIP + 1);
if ($zip === '' || strlen($zip) > MAX_ZIP) {
    fine(413, ['ok' => false, 'errore' => 'Archivio vuoto o troppo grande']);
}
if (!hash_equals(hash_hmac('sha256', "$ora.$commit." . hash('sha256', $zip), $segreto), $firma)) {
    fine(401, ['ok' => false, 'errore' => 'Firma non valida: DEPLOY_SECRET e _deploy/config.php non coincidono']);
}

$radice = dirname(__DIR__);
$stato = __DIR__ . '/state';
if (!is_dir($stato) && !@mkdir($stato, 0700)) {
    fine(500, ['ok' => false, 'errore' => 'Non riesco a creare _deploy/state']);
}
$blocco = fopen("$stato/lock", 'c');
if (!$blocco || !flock($blocco, LOCK_EX | LOCK_NB)) {
    fine(409, ['ok' => false, 'errore' => 'Un altro deploy è in corso']);
}
$usate = array_filter(leggi_json("$stato/firme.json"), fn($t) => time() - $t <= 2 * DURATA);
if (isset($usate[$firma])) {
    fine(401, ['ok' => false, 'errore' => 'Richiesta già eseguita']);
}
file_put_contents("$stato/firme.json", json_encode($usate + [$firma => time()]));

try {
    file_put_contents("$stato/upload.zip", $zip);
    $archivio = new ZipArchive();
    if ($archivio->open("$stato/upload.zip") !== true) {
        throw new RuntimeException('Archivio non valido');
    }
    // Si legge e si controlla tutto prima di scrivere: un archivio sbagliato non lascia la demo a metà
    $nuovi = $scartati = [];
    for ($i = 0; $i < $archivio->numFiles; $i++) {
        $nome = (string) $archivio->getNameIndex($i);
        if (substr($nome, -1) === '/') {
            continue;
        }
        if (!consentito($nome)) {
            $scartati[] = $nome;
            continue;
        }
        $contenuto = $archivio->getFromIndex($i);
        if ($contenuto === false) {
            throw new RuntimeException("Non riesco a leggere $nome");
        }
        $nuovi[$nome] = $contenuto;
    }
    $archivio->close();
    if (array_diff(NECESSARI, array_keys($nuovi))) {
        throw new RuntimeException('Non sembra la demo: manca uno tra ' . implode(', ', NECESSARI));
    }

    // Questo script si aggiorna per ultimo: se non ci riesce, la demo è già a posto
    $nuovi = array_diff_key($nuovi, ['_deploy/hook.php' => 0]) + $nuovi;
    $scritti = $cancellati = [];
    foreach ($nuovi as $nome => $contenuto) {
        $file = "$radice/$nome";
        if (is_file($file) && file_get_contents($file) === $contenuto) {
            continue;
        }
        if (!is_dir(dirname($file)) && !mkdir(dirname($file), 0755, true)) {
            throw new RuntimeException("Non riesco a creare la cartella di $nome");
        }
        // Prima accanto e poi al suo posto: chi visita non trova mai un file a metà
        if (@file_put_contents("$file.nuovo", $contenuto) !== strlen($contenuto) || !@rename("$file.nuovo", $file)) {
            @unlink("$file.nuovo");
            throw new RuntimeException("Non riesco a scrivere $nome");
        }
        @chmod($file, 0644);
        if (function_exists('opcache_invalidate')) {
            @opcache_invalidate($file, true);
        }
        $scritti[] = $nome;
    }
    foreach (array_diff(leggi_json("$stato/caricati.json"), array_keys($nuovi)) as $nome) {
        if (consentito($nome) && is_file("$radice/$nome") && @unlink("$radice/$nome")) {
            $cancellati[] = $nome;
        }
    }
    file_put_contents("$stato/caricati.json", json_encode(array_keys($nuovi)));
    [$esito, $corpo] = [200, ['ok' => true, 'commit' => $commit, 'file' => count($nuovi)] + compact('scritti', 'cancellati', 'scartati')];
} catch (Throwable $e) {
    [$esito, $corpo] = [500, ['ok' => false, 'errore' => $e->getMessage()]];
}
@unlink("$stato/upload.zip");
fine($esito, $corpo);

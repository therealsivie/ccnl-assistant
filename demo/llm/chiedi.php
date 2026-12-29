<?php
// La demo con l'LLM acceso. GET dice se è disponibile, POST risponde a una domanda.
// La chiave la mette chi visita, per la sua domanda: passa di qui e non viene mai salvata né scritta nei log.
// In alternativa ce n'è una sul server, in configurazione.php, con i limiti di spesa: il browser non la vede mai.

require __DIR__ . '/controlli.php';

const TENTATIVI = 2; // una frase copiata male si corregge quasi sempre richiedendola
const CONTATORE = __DIR__ . '/contatore.php';
const PROTEZIONE = "<?php exit; ?>\n"; // aperto dal browser, il contatore non mostra niente

class Rifiuto extends Exception
{
}

function invia(int $stato, array $dati): void
{
    http_response_code($stato);
    header('Content-Type: application/json; charset=utf-8');
    header('Cache-Control: no-store');
    echo json_encode($dati, JSON_UNESCAPED_UNICODE);
    exit;
}

function configurazione(): array
{
    $file = __DIR__ . '/configurazione.php';
    $c = is_file($file) ? require $file : [];
    return is_array($c) ? $c : [];
}

/** Vero se il server mette a disposizione la sua chiave. */
function accesa(array $c): bool
{
    return ($c['acceso'] ?? false) === true && ($c['chiave'] ?? '') !== '';
}

/** Un'impronta dell'indirizzo, diversa ogni giorno: serve a contare, non a riconoscere chi scrive. */
function persona(array $c): string
{
    $ip = $_SERVER['REMOTE_ADDR'] ?? '';
    $pubblico = filter_var($ip, FILTER_VALIDATE_IP, FILTER_FLAG_NO_PRIV_RANGE | FILTER_FLAG_NO_RES_RANGE);
    if (!$pubblico && !empty($_SERVER['HTTP_X_FORWARDED_FOR'])) { // dietro al proxy dell'hosting
        $inoltri = explode(',', $_SERVER['HTTP_X_FORWARDED_FOR']);
        $ip = trim(end($inoltri));
    }
    return substr(hash_hmac('sha256', date('Y-m-d') . $ip, $c['chiave']), 0, 16);
}

/**
 * Conta prima di spendere. $domande e $chiamate sono quante aggiungerne: con zero controlla soltanto.
 * Se il contatore non si può leggere o scrivere si rifiuta: meglio una demo spenta che una spesa senza limite.
 */
function conta(array $c, int $domande, int $chiamate): void
{
    $file = @fopen(CONTATORE, 'c+');
    if (!$file || !flock($file, LOCK_EX)) {
        throw new Rifiuto("L'LLM non è disponibile in questo momento.");
    }
    try {
        $testo = stream_get_contents($file);
        $stato = $testo === '' ? [] : json_decode(substr($testo, strlen(PROTEZIONE)), true);
        if (!is_array($stato)) {
            throw new Rifiuto("L'LLM non è disponibile in questo momento.");
        }
        [$oggi, $mese] = [date('Y-m-d'), date('Y-m')];
        if (($stato['giorno'] ?? '') !== $oggi) {
            $stato = ['giorno' => $oggi, 'oggi' => 0, 'persone' => []] + $stato;
        }
        if (($stato['mese'] ?? '') !== $mese) {
            $stato = ['mese' => $mese, 'nel_mese' => 0] + $stato;
        }
        $chi = persona($c);
        $sue = $stato['persone'][$chi] ?? 0;
        if ($stato['oggi'] >= $c['massimo_al_giorno'] || $stato['nel_mese'] >= $c['massimo_al_mese']) {
            throw new Rifiuto('Le domande disponibili sono finite. Le risposte registrate restano tutte.');
        }
        if ($sue + $domande > $c['massimo_per_persona']) {
            throw new Rifiuto('Hai finito le tue domande per oggi. Le risposte registrate restano tutte.');
        }
        if ($domande + $chiamate === 0) {
            return;
        }
        $stato['oggi'] += $chiamate;
        $stato['nel_mese'] += $chiamate;
        $stato['persone'][$chi] = $sue + $domande;
        $nuovo = PROTEZIONE . json_encode($stato);
        if (!ftruncate($file, 0) || !rewind($file) || fwrite($file, $nuovo) !== strlen($nuovo) || !fflush($file)) {
            throw new Rifiuto("L'LLM non è disponibile in questo momento.");
        }
    } finally {
        fclose($file);
    }
}

/** Una chiamata all'LLM. Null se la risposta è incompleta: si può riprovare. */
function interroga(array $c, object $istruzioni, string $messaggio): ?object
{
    $curl = curl_init($c['indirizzo'] ?? 'https://api.anthropic.com/v1/messages');
    curl_setopt_array($curl, [
        CURLOPT_POST => true,
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_CONNECTTIMEOUT => 5,
        CURLOPT_TIMEOUT => 25,
        CURLOPT_HTTPHEADER => ['content-type: application/json', 'anthropic-version: 2023-06-01', 'x-api-key: ' . $c['chiave']],
        CURLOPT_POSTFIELDS => json_encode([
            'model' => $istruzioni->modello,
            'max_tokens' => 4000,
            'system' => $istruzioni->sistema,
            'messages' => [['role' => 'user', 'content' => $messaggio]],
            'output_config' => ['effort' => $istruzioni->impegno, 'format' => ['type' => 'json_schema', 'schema' => $istruzioni->schema]],
        ], JSON_UNESCAPED_UNICODE),
    ]);
    $corpo = curl_exec($curl);
    $stato = curl_getinfo($curl, CURLINFO_HTTP_CODE);
    if ($stato === 401 && $c['personale']) {
        throw new Rifiuto('La chiave non è valida. Controllala e riprova.');
    }
    if ($stato !== 200) {
        error_log("demo ccnl: il provider LLM ha risposto $stato " . curl_error($curl)); // mai la chiave o la domanda
        throw new Rifiuto('Il servizio che genera le risposte non è disponibile. Riprova tra poco.');
    }
    $esito = json_decode($corpo);
    if (($esito->stop_reason ?? '') !== 'end_turn') {
        return null;
    }
    $testo = '';
    foreach ($esito->content as $blocco) {
        $testo .= $blocco->type === 'text' ? $blocco->text : '';
    }
    $risposta = json_decode($testo);
    return is_object($risposta) ? $risposta : null;
}

function rispondi(array $c, string $domanda, string $giorno): array
{
    $istruzioni = json_decode(file_get_contents(__DIR__ . '/istruzioni.json'));
    // Prima il filtro sulla data: gli articoli delle altre versioni non arrivano mai all'LLM
    $articoli = array_filter((array) $istruzioni->articoli, fn($a) => $a->dal <= $giorno && $giorno <= $a->al);
    if (!$articoli) {
        return ['risposta' => NON_LO_SO, 'calcolata' => false, 'fonti' => []];
    }
    // Il contratto della demo è corto: l'LLM lo riceve tutto, senza bisogno di una ricerca
    $testi = '';
    foreach ($articoli as $id => $a) {
        $testi .= "<articolo id=\"$id\">\n{$a->indice}\n</articolo>\n\n";
    }
    $messaggio = "{$testi}Giorno a cui si riferisce la domanda: $giorno\n<domanda>\n$domanda\n</domanda>";
    for ($i = 0; $i < TENTATIVI; $i++) {
        if (!$c['personale']) { // con la propria chiave spende chi la mette: niente limiti nostri
            conta($c, $i === 0 ? 1 : 0, 1);
        }
        $esito = interroga($c, $istruzioni, $messaggio);
        $conclusione = $esito ? concludi($esito, $articoli, $giorno) : null;
        if ($conclusione) {
            return $conclusione;
        }
    }
    return ['risposta' => NON_LO_SO, 'calcolata' => false, 'fonti' => []];
}

ini_set('display_errors', '0');
date_default_timezone_set('Europe/Rome');
$c = configurazione();
$metodo = $_SERVER['REQUEST_METHOD'] ?? 'GET';
try {
    if ($metodo === 'GET') {
        $possibile = function_exists('curl_init') && function_exists('mb_strtolower');
        $accesa = $possibile && accesa($c);
        try {
            if ($accesa) {
                conta($c, 0, 0);
            }
        } catch (Rifiuto $e) {
            $accesa = false;
        }
        invia(200, ['acceso' => $accesa, 'chiave_personale' => $possibile]);
    }
    if ($metodo !== 'POST' || stripos($_SERVER['CONTENT_TYPE'] ?? '', 'application/json') !== 0) {
        invia(405, ['errore' => 'Richiesta non valida.']);
    }
    if (!in_array($_SERVER['HTTP_SEC_FETCH_SITE'] ?? 'same-origin', ['same-origin', 'none'], true)) {
        invia(403, ['errore' => 'Richiesta non valida.']);
    }
    $richiesta = json_decode(file_get_contents('php://input', false, null, 0, 5000));
    $chiave = is_string($richiesta->chiave ?? null) ? trim($richiesta->chiave) : '';
    $c['personale'] = $chiave !== '';
    if ($c['personale']) {
        if (!preg_match('/^sk-ant-[A-Za-z0-9_-]{10,250}$/D', $chiave)) {
            invia(422, ['errore' => 'Questa non sembra una chiave Anthropic: inizia con sk-ant-.']);
        }
        $c['chiave'] = $chiave;
    } elseif (!accesa($c)) {
        throw new Rifiuto("Per usare l'LLM serve una chiave.");
    }
    $domanda = is_string($richiesta->domanda ?? null) ? trim($richiesta->domanda) : '';
    $giorno = is_string($richiesta->data ?? null) ? $richiesta->data : '';
    if (mb_strlen($domanda) < 3 || mb_strlen($domanda) > 200) {
        invia(422, ['errore' => 'La domanda deve avere tra 3 e 200 caratteri.']);
    }
    if (!preg_match('/^(\d{4})-(\d\d)-(\d\d)$/D', $giorno, $m) || !checkdate((int) $m[2], (int) $m[3], (int) $m[1])) {
        invia(422, ['errore' => 'La data non è valida.']);
    }
    invia(200, rispondi($c, $domanda, $giorno) + ['data' => $giorno]);
} catch (Rifiuto $e) {
    invia(503, ['errore' => $e->getMessage()]);
} catch (Throwable $e) {
    error_log('demo ccnl: ' . get_class($e) . ' riga ' . $e->getLine());
    invia(500, ['errore' => "Qualcosa non ha funzionato. Le risposte registrate restano tutte."]);
}

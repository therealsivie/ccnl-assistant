<?php
// La demo con l'LLM acceso. GET dice se è disponibile, POST risponde a una domanda.
// La chiave la mette chi visita, per la sua domanda: passa di qui e non viene mai salvata né scritta nei log.
// In alternativa ce n'è una sul server, in configurazione.php, con i limiti di spesa: il browser non la vede mai.

require __DIR__ . '/controlli.php';
require __DIR__ . '/ricerca.php';

const TENTATIVI = 2; // una frase copiata male si corregge quasi sempre richiedendola
const CONTATORE = __DIR__ . '/contatore.php';
const PROTEZIONE = "<?php exit; ?>\n"; // aperti dal browser, il contatore e i contratti non mostrano niente
const INVENTATO = 'servizi-digitali'; // il contratto che sta in istruzioni.json
const DA_CAPIRE = 'da-capire'; // la chat in cui il contratto si ricava dalla domanda
const SENZA_RICERCA = 40000; // sotto questa lunghezza l'LLM riceve il contratto intero
const QUANTI = 12; // gli articoli passati all'LLM: più degli 8 dell'app, perché qui mancano i vettori
const DALLA_DOMANDA = 3; // in più, se la sola domanda ne trova altri
const MAX_SCAMBI = 4; // quanta conversazione ricordare, come nell'app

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
function interroga(array $c, object $istruzioni, string $sistema, object $schema, string $messaggio): ?object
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
            'system' => $sistema,
            'messages' => [['role' => 'user', 'content' => $messaggio]],
            'output_config' => ['effort' => $istruzioni->impegno, 'format' => ['type' => 'json_schema', 'schema' => $schema]],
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

/** Tutte le versioni di un contratto. */
function carica(object $istruzioni, string $contratto): array
{
    if ($contratto === INVENTATO) {
        return (array) $istruzioni->articoli;
    }
    $testo = file_get_contents(__DIR__ . "/contratti/$contratto.php");
    $articoli = [];
    foreach (json_decode(substr($testo, strlen(PROTEZIONE)), false, 512, JSON_THROW_ON_ERROR) as $a) {
        $a->indice = "{$a->titolo}\n{$a->nome} — {$a->rubrica}\n{$a->testo}";
        $articoli[$a->id] = $a;
    }
    return $articoli;
}

/** L'indice di ogni versione. Una tabella delle paghe dura meno del contratto: accanto ha il suo periodo. */
function indici(array $articoli): string
{
    $periodi = [];
    foreach ($articoli as $a) {
        $periodi["$a->dal $a->al"] = [$a->dal, $a->al];
    }
    $compreso = fn($p, $in) => $in[0] <= $p[0] && $p[1] <= $in[1];
    $versioni = array_filter($periodi, fn($p) => !array_filter($periodi, fn($altro) => $altro !== $p && $compreso($p, $altro)));
    sort($versioni);
    $testo = '';
    foreach ($versioni as $v) {
        $voci = [];
        foreach ($articoli as $a) {
            if ($compreso([$a->dal, $a->al], $v)) {
                $suo = [$a->dal, $a->al] === $v ? '' : " (dal {$a->dal} al {$a->al})";
                $voci[$a->articolo] = "{$a->articolo} — {$a->rubrica}$suo";
            }
        }
        $testo .= "<indice dal=\"$v[0]\" al=\"$v[1]\">\n" . implode("\n", $voci) . "\n</indice>\n\n";
    }
    return $testo;
}

function data_valida(string $data): bool
{
    return preg_match('/^(\d{4})-(\d\d)-(\d\d)$/D', $data, $m) && checkdate((int) $m[2], (int) $m[3], (int) $m[1]);
}

/** La conversazione che manda la pagina: domande, risposte e giorno a cui si riferivano. Il server non la salva. */
function conversazione($precedenti): string
{
    $testo = '';
    foreach (is_array($precedenti) ? array_slice($precedenti, -MAX_SCAMBI) : [] as $s) {
        if (!is_string($s->domanda ?? null) || !is_string($s->risposta ?? null)) {
            continue;
        }
        $giorno = is_string($s->giorno ?? null) && data_valida($s->giorno) ? ' (contratto in vigore il ' . data_estesa($s->giorno) . ')' : '';
        $testo .= 'Domanda' . $giorno . ': ' . mb_substr($s->domanda, 0, 200) . "\nRisposta: " . mb_substr($s->risposta, 0, 400) . "\n";
    }
    return $testo;
}

/**
 * Vero se una domanda rifatta dall'LLM non aggiunge parole o numeri a ciò che è stato scritto. Togliendo il periodo a volte
 * interpreta: "ticket" è diventato il contributo sanitario, e la risposta citava una frase vera su un'altra cosa.
 * Le parole si confrontano dall'inizio, perché i verbi passano al presente; quelle corte e gli ausiliari non contano.
 */
function stesse_parole(string $nuova, string $scritta): bool
{
    $parole = function (string $testo): array {
        preg_match_all('/\p{L}+|\d+/u', mb_strtolower($testo, 'UTF-8'), $trovate);
        return $trovate[0];
    };
    $inizio = fn($p) => mb_substr($p, 0, 4, 'UTF-8');
    $scritte = $parole($scritta);
    $inizi = array_map($inizio, $scritte);
    foreach ($parole($nuova) as $p) {
        if (ctype_digit($p) ? !in_array($p, $scritte, true) : mb_strlen($p, 'UTF-8') > 4
            && !preg_match('/^(qua[ln]|foss|siam|sare|abb|avess|avre|hann|poss|pote|potr|dev|dov|dobb|vogl|vole|voll|vorr|contratt|attual)/u', $p) && !in_array($inizio($p), $inizi, true)) {
            return false;
        }
    }
    return true;
}

/** Vero se la domanda nomina quel giorno senza dire l'anno: "il 4 ottobre", non "il 4 ottobre 2023". */
function senza_anno(string $domanda, string $giorno): bool
{
    [, $mese, $numero] = array_map('intval', explode('-', $giorno));
    $numero = $numero === 1 ? '(?:1|primo)' : $numero;
    return preg_match("/\\b{$numero}[°º]? " . MESI[$mese - 1] . '\b(?! (?:del )?[0-9]{4})/u', mb_strtolower($domanda, 'UTF-8')) === 1;
}

/**
 * Un giorno senza anno può essere proprio ciò che si chiede ("Il 4 ottobre è festivo?"). Se quel giorno non c'è un
 * contratto, vale lo stesso dell'anno più vicino in cui c'era. Come nel_periodo() in assistant.py.
 */
function giorno_piu_vicino(string $giorno, string $oggi, array $articoli): string
{
    $in_vigore = fn($g) => (bool) array_filter($articoli, fn($a) => $a->dal <= $g && $g <= $a->al);
    $anno = (int) substr($oggi, 0, 4);
    $altri = array_map(fn($a) => $a . substr($giorno, 4), [$anno, $anno - 1, $anno + 1]);
    $altri = array_filter($altri, fn($g) => data_valida($g) && $in_vigore($g));
    if ($in_vigore($giorno) || substr($giorno, 5) === '02-29' || !$altri) {
        return $giorno;
    }
    $distanza = fn($g) => abs(strtotime("$g UTC") - strtotime("$oggi UTC"));
    usort($altri, fn($a, $b) => $distanza($a) <=> $distanza($b));
    return $altri[0];
}

/**
 * Il giorno a cui si riferisce la domanda, la domanda da fare su quel giorno e gli articoli da leggere.
 * Chi chiede dice "minimo tabellare", il contratto può dire "paga base conglobata": le sole parole non bastano.
 * L'LLM traduce la domanda e sceglie gli articoli anche dall'indice, per significato.
 * Una volta trovato il giorno, la domanda prosegue senza il periodo: chi risponde vede solo gli articoli di allora e
 * leggendo "il contratto precedente" ne cercherebbe uno ancora più vecchio.
 * Restituisce anche la domanda completata con la conversazione: la pagina la mostra, così un errore si vede.
 */
function trova(array $c, object $istruzioni, string $domanda, string $chat, string $oggi, array $articoli): array
{
    $prima = $chat === '' ? '' : "<conversazione>\n$chat</conversazione>\n\n";
    $messaggio = "Oggi: $oggi\n\n" . indici($articoli) . "$prima<domanda>\n$domanda\n</domanda>";
    [$sistema, $schema] = $chat === '' ? [$istruzioni->sistema_ricerca, $istruzioni->schema_ricerca]
        : [$istruzioni->sistema_chat, $istruzioni->schema_chat];
    $esito = interroga($c, $istruzioni, $sistema, $schema, $messaggio);
    $completa = $chat !== '' && is_string($esito->domanda_completa ?? null) ? trim($esito->domanda_completa) : '';
    if ($completa !== '' && mb_strlen($completa) <= 400 && stesse_parole($completa, "$chat $domanda")) {
        $domanda = $completa;
    }
    $riscritta = is_string($esito->riscritta ?? null) ? $esito->riscritta : ''; // se manca si cerca con la sola domanda
    $scelti = is_array($esito->articoli ?? null) ? array_filter($esito->articoli, 'is_string') : [];
    $giorno = is_string($esito->giorno ?? null) && data_valida($esito->giorno) ? $esito->giorno : $oggi;
    $senza_periodo = is_string($esito->senza_periodo ?? null) ? trim($esito->senza_periodo) : '';
    // Se cambia la domanda meglio quella scritta: al massimo diventa un "non lo so", non una risposta ad altro
    $del_giorno = $giorno !== $oggi && senza_anno($domanda, $giorno);
    $giorno = $del_giorno ? giorno_piu_vicino($giorno, $oggi, $articoli) : $giorno;
    $buona = $giorno !== $oggi && !$del_giorno && $senza_periodo !== '' && stesse_parole($senza_periodo, $domanda);
    $chiesta = $buona ? $senza_periodo : $domanda;
    // Il filtro sulla data viene prima della ricerca: gli articoli delle altre versioni non sono candidati
    $in_vigore = array_filter($articoli, fn($a) => $a->dal <= $giorno && $giorno <= $a->al);
    $lunghezza = array_sum(array_map(fn($a) => strlen($a->testo), $in_vigore));
    if ($lunghezza > SENZA_RICERCA) {
        $trovati = cerca("$domanda $riscritta", $in_vigore, QUANTI, array_slice($scelti, 0, 6));
        // La riscrittura può fraintendere ("ticket" sanitario): si aggiungono i primi trovati con le parole di chi chiede
        $trovati += cerca($domanda, $in_vigore, DALLA_DOMANDA);
        // Chi è escluso da un'indennità può stare scritto una volta sola, all'inizio del titolo: la ricerca non lo trova
        $titoli = array_filter(array_map(fn($a) => $a->titolo, $trovati));
        // L'articolo 1 no: riguarda il contratto intero, e su un singolo articolo non dice niente di più
        $gia = array_merge(['1'], array_map(fn($a) => $a->articolo, $trovati));
        $campi = fn($a) => in_array($a->titolo, $titoli, true) && !in_array($a->articolo, $gia, true)
            && preg_match('/(campo|sfera) di applicazione/iu', $a->rubrica);
        $in_vigore = $trovati + array_filter($in_vigore, $campi);
    }
    return [$giorno, $chiesta, $in_vigore, $domanda];
}

/**
 * Il contratto di cui parla la domanda, oppure "incerto" o "assente", e le parole da cui si capisce.
 * Quelle parole devono averle scritte la persona: altrimenti il contratto è tirato a indovinare, e si chiede.
 */
function quale_contratto(array $c, object $istruzioni, string $domanda, $precedenti, string $attuale): array
{
    $elenco = '';
    foreach ($istruzioni->contratti as $id => $descrizione) {
        $elenco .= "- $id: $descrizione\n";
    }
    $chat = conversazione($precedenti);
    $messaggio = "<contratti>\n$elenco</contratti>\n\n" . ($chat === '' ? '' : "<conversazione>\n$chat</conversazione>\n\n")
        . ($attuale === '' ? '' : "Contratto attuale: $attuale\n\n") . "<domanda>\n$domanda\n</domanda>";
    $esito = interroga($c, $istruzioni, $istruzioni->sistema_contratto, $istruzioni->schema_contratto, $messaggio);
    $scelto = is_string($esito->contratto ?? null) ? $esito->contratto : 'incerto';
    if ($scelto === $attuale || $scelto === 'incerto') {
        return [$attuale === '' ? 'incerto' : $attuale, null]; // senza un altro lavoro si resta dove si era
    }
    $piatto = fn($testo) => trim(preg_replace('/[^\p{L}\p{N}]+/u', ' ', mb_strtolower($testo, 'UTF-8')));
    $scritto = $domanda;
    foreach (is_array($precedenti) ? array_slice($precedenti, -MAX_SCAMBI) : [] as $s) {
        $scritto .= is_string($s->domanda ?? null) ? "\n{$s->domanda}" : '';
    }
    $indizio = is_string($esito->indizio ?? null) ? trim($esito->indizio) : '';
    $vero = fn($i) => $piatto($i) !== '' && strpos(" {$piatto($scritto)} ", " {$piatto($i)} ") !== false;
    if (!$vero($indizio)) { // "la signora" per "alla signora": si toglie l'articolo iniziale, il resto deve esserci
        $indizio = preg_replace("/^(?:(?:un|(?:a|da|de|ne|su)?l{1,2})['’]\\s*|(?:il|lo|la|i|gli|le|uno?|una)\\s+)/iu", '', $indizio);
    }
    if (!$vero($indizio)) {
        return ['incerto', null];
    }
    return [disponibile($scelto) ? $scelto : 'assente', $indizio];
}

function disponibile(string $contratto): bool
{
    return preg_match('/^[a-z-]{2,40}$/D', $contratto) && is_file(__DIR__ . "/contratti/$contratto.php");
}

/** La chat "Non so quale contratto": prima lo capisce, poi risponde come nelle altre. Se non è chiaro lo chiede. */
function capisci_e_rispondi(array $c, string $domanda, $precedenti, string $attuale, string $oggi): array
{
    if (!$c['personale']) {
        conta($c, 1, 1);
    }
    $istruzioni = json_decode(file_get_contents(__DIR__ . '/istruzioni.json'));
    [$contratto, $indizio] = quale_contratto($c, $istruzioni, $domanda, $precedenti, $attuale);
    $domande = [
        'incerto' => "Dipende dal contratto. Che lavoro fai, e per chi? Scrivimelo, oppure scegli il contratto: il nome è in busta paga.",
        'assente' => 'Il contratto di cui parli non è tra quelli che conosco. Per ora ho questi:',
    ];
    if (isset($domande[$contratto])) {
        return ['risposta' => $domande[$contratto], 'calcolata' => false, 'fonti' => [], 'contratto' => $contratto];
    }
    return rispondi($c, $contratto, $domanda, conversazione($precedenti), $oggi, 0)
        + ['contratto' => $contratto] + ($indizio === null ? [] : ['indizio' => $indizio]);
}

/** $nuove: quante domande contare, zero se questa è già stata contata. */
function rispondi(array $c, string $contratto, string $domanda, string $chat, string $oggi, int $nuove = 1): array
{
    // Con la propria chiave spende chi la mette: niente limiti nostri
    $paga = fn(int $domande) => $c['personale'] ? null : conta($c, $domande, 1);
    $istruzioni = json_decode(file_get_contents(__DIR__ . '/istruzioni.json'));
    $paga($nuove);
    [$giorno, $chiesta, $articoli, $completa] = trova($c, $istruzioni, $domanda, $chat, $oggi, carica($istruzioni, $contratto));
    $sempre = ['data' => $giorno] + ($completa === $domanda ? [] : ['capita' => $completa]);
    $rifiuto = ['risposta' => NON_LO_SO, 'calcolata' => false, 'fonti' => []] + $sempre;
    if (!$articoli) {
        return $rifiuto;
    }
    $testi = '';
    foreach ($articoli as $id => $a) {
        $testi .= "<articolo id=\"$id\">\n{$a->indice}\n</articolo>\n\n";
    }
    $messaggio = "{$testi}Giorno a cui si riferisce la domanda: $giorno\n<domanda>\n$chiesta\n</domanda>";
    $correzione = $futuro = '';
    for ($i = 0; $i < TENTATIVI; $i++) {
        $paga(0);
        $esito = interroga($c, $istruzioni, $istruzioni->sistema, $istruzioni->schema, $messaggio . $futuro . $correzione);
        $conclusione = $esito ? concludi($esito, $articoli, $giorno) : null;
        // Ogni frase citata è vera, ma nessuna dice la regola: unirle è un'interpretazione, non una risposta del contratto
        if ($conclusione && ($esito->dedotta ?? false) === true) {
            return $rifiuto;
        }
        if ($conclusione && $conclusione['fonti'] && $futuro === '' && $i + 1 < TENTATIVI && nomina_il_futuro($esito, $giorno)) {
            $futuro = componi_futuro($giorno);
            continue;
        }
        if ($conclusione) {
            // Dei contratti veri la pagina non ha i testi: le servono gli articoli citati
            foreach ($contratto === INVENTATO ? [] : $conclusione['fonti'] as $n => $f) {
                $a = $articoli[$f['id']];
                $conclusione['fonti'][$n]['articolo'] = ['nome' => $a->nome, 'rubrica' => $a->rubrica, 'testo' => $a->testo];
            }
            return $conclusione + $sempre;
        }
        // Il controllo non si allenta: si dice all'LLM quali frasi ha copiato male
        foreach ($esito->citazioni ?? [] as $citazione) {
            $testo = $articoli[$citazione->articolo]->indice ?? '';
            if (ritrova($citazione->passaggio, $testo) === null) {
                $correzione .= "\n<non_coincide>{$citazione->passaggio}</non_coincide>";
            }
        }
        if ($correzione !== '') {
            $correzione = "\nIn un tentativo precedente questi passaggi non coincidevano con l'articolo citato. "
                . "Ricopiali parola per parola, errori compresi, oppure cita un'altra frase:$correzione";
        }
    }
    return $rifiuto;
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
    $richiesta = json_decode(file_get_contents('php://input', false, null, 0, 20000));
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
    // Il giorno in cui si fa la domanda. La pagina non lo manda: serve a scripts/prova_demo.py per ripetere le stesse prove
    $oggi = is_string($richiesta->data ?? null) ? $richiesta->data : date('Y-m-d');
    if (mb_strlen($domanda) < 3 || mb_strlen($domanda) > 200) {
        invia(422, ['errore' => 'La domanda deve avere tra 3 e 200 caratteri.']);
    }
    if (!data_valida($oggi)) {
        invia(422, ['errore' => 'La data non è valida.']);
    }
    $contratto = is_string($richiesta->contratto ?? null) ? $richiesta->contratto : INVENTATO;
    if ($contratto === DA_CAPIRE) {
        $attuale = is_string($richiesta->attuale ?? null) && disponibile($richiesta->attuale) ? $richiesta->attuale : '';
        invia(200, capisci_e_rispondi($c, $domanda, $richiesta->precedenti ?? null, $attuale, $oggi));
    }
    if ($contratto !== INVENTATO && !disponibile($contratto)) {
        invia(422, ['errore' => 'Questo contratto non è disponibile.']);
    }
    invia(200, rispondi($c, $contratto, $domanda, conversazione($richiesta->precedenti ?? null), $oggi));
} catch (Rifiuto $e) {
    invia(503, ['errore' => $e->getMessage()]);
} catch (Throwable $e) {
    error_log('demo ccnl: ' . get_class($e) . ' riga ' . $e->getLine());
    invia(500, ['errore' => "Qualcosa non ha funzionato. Le risposte registrate restano tutte."]);
}

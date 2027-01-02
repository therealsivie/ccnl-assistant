<?php
// Gli stessi controlli di assistant.py e calcoli.py: l'LLM legge, il codice verifica e calcola.
// tests/test_demo_php.py controlla che PHP e Python diano lo stesso risultato. Funziona da PHP 7.4.

const NON_LO_SO = 'Non lo so: non trovo la risposta negli articoli in vigore alla data indicata.';
const MESI = ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre'];
const RECESSO_DI = "recesso (?:da parte )?(?:del |dell['’]\\s?|della )";

/** Solo parole e numeri, minuscoli e separati da uno spazio: punteggiatura e a capo non contano. */
function parole(string $testo): string
{
    preg_match_all('/[\p{L}\p{N}_]+/u', mb_strtolower($testo, 'UTF-8'), $trovate);
    return ' ' . implode(' ', $trovate[0]) . ' ';
}

function contiene(string $testo, string $pezzo): bool
{
    return strpos($testo, $pezzo) !== false;
}

/** Vero se il passaggio è davvero nel testo. Sono ammessi i tagli ("..."), ma ogni pezzo deve esserci. */
function passaggio_presente(string $passaggio, string $testo): bool
{
    $pezzi = array_filter(preg_split('/\[?(?:\.{3}|…)\]?/u', $passaggio), fn($p) => trim($p, ' .,;') !== '');
    foreach ($pezzi as $pezzo) {
        if (!contiene(parole($testo), parole($pezzo))) {
            return false;
        }
    }
    return count($pezzi) > 0;
}

/** Vero se cambia solo la vocale finale ("prestate" per "prestato"). Mai per numeri o parole corte. */
function parola_corretta(string $copiata, string $vera): bool
{
    $radice = fn($p) => preg_replace('/[aeiouàèéìòù]+$/Du', '', $p);
    return preg_match('/^\p{L}+$/Du', $copiata) && preg_match('/^\p{L}+$/Du', $vera)
        && mb_strlen($radice($copiata), 'UTF-8') > 4 && $radice($copiata) === $radice($vera);
}

/**
 * Il passaggio come sta nel contratto, o null se non c'è.
 * Copiando, l'LLM a volte corregge un errore di grammatica del contratto. Si accetta una sola parola diversa nella
 * vocale finale, in una frase di almeno 12 parole, e si mostra il testo vero, non quello copiato.
 */
function ritrova(string $passaggio, string $testo): ?string
{
    if (passaggio_presente($passaggio, $testo)) {
        return $passaggio;
    }
    $copiate = explode(' ', trim(parole($passaggio)));
    $quante = count($copiate);
    if ($quante < 12) {
        return null;
    }
    preg_match_all('/[\p{L}\p{N}_]+/u', $testo, $trovate, PREG_OFFSET_CAPTURE);
    $vere = array_map(fn($t) => mb_strtolower($t[0], 'UTF-8'), $trovate[0]);
    for ($i = 0; $i + $quante <= count($vere); $i++) {
        $diversa = null;
        for ($n = 0; $n < $quante; $n++) {
            if ($copiate[$n] === $vere[$i + $n]) {
                continue;
            }
            if ($diversa !== null || !parola_corretta($copiate[$n], $vere[$i + $n])) {
                continue 2;
            }
            $diversa = $n;
        }
        [$ultima, $dove] = $trovate[0][$i + $quante - 1];
        return substr($testo, $trovate[0][$i][1], $dove + strlen($ultima) - $trovate[0][$i][1]);
    }
    return null;
}

/** Da 0 a 999, come nei contratti: 26 -> "ventisei". */
function in_lettere(int $n): string
{
    $unita = ['zero', 'uno', 'due', 'tre', 'quattro', 'cinque', 'sei', 'sette', 'otto', 'nove', 'dieci', 'undici', 'dodici', 'tredici', 'quattordici', 'quindici', 'sedici', 'diciassette', 'diciotto', 'diciannove'];
    $decine = ['venti', 'trenta', 'quaranta', 'cinquanta', 'sessanta', 'settanta', 'ottanta', 'novanta'];
    if ($n < 20) {
        return $unita[$n];
    }
    if ($n < 100) {
        $base = $decine[intdiv($n, 10) - 2];
        $resto = $n % 10;
        return $resto === 0 ? $base : (in_array($resto, [1, 8], true) ? substr($base, 0, -1) : $base) . $unita[$resto];
    }
    $centinaia = intdiv($n, 100);
    $resto = $n % 100;
    return ($centinaia === 1 ? '' : $unita[$centinaia]) . 'cento' . ($resto ? in_lettere($resto) : '');
}

/** Vero se il valore è nel testo, in cifre o in lettere. Valuta e punto delle migliaia non contano. */
function compare_nel_testo(string $valore, string $testo): bool
{
    $valore = trim(preg_replace('/€|\beuro\b/iu', '', $valore));
    if ($valore === '') {
        return false;
    }
    if (preg_match('/^\d[\d.,]*$/D', $valore)) {
        $migliaia = '/(?<=\d)\.(?=\d{3}(?!\d))/';
        $valore = preg_replace($migliaia, '', $valore);
        $testo = preg_replace($migliaia, '', $testo);
        // Il numero intero: "649,30" non è in "11.649,30"
        if (preg_match('/(?<!\d)(?<!\d[.,])' . preg_quote($valore, '/') . '(?![.,]?\d)/', $testo)) {
            return true;
        }
        return ctype_digit($valore) && (int) $valore < 1000 && contiene(parole($testo), parole(in_lettere((int) $valore)));
    }
    return contiene(parole($testo), parole($valore));
}

/** Per quali casi vale la riduzione del preavviso, letto dalla frase del contratto. */
function casi_previsti(string $regola): array
{
    $forme = [
        'dimissioni' => 'dimission|dimett|' . RECESSO_DI . '(?:lavorat|dipendent|prestator)',
        'licenziamento' => 'licenzia|' . RECESSO_DI . '(?:datore|aziend|impres)',
    ];
    return array_keys(array_filter($forme, fn($forma) => preg_match("/$forma/iu", $regola) === 1));
}

function dimezza(string $regola): bool
{
    return preg_match('/\bmetà\b|dimezza|\b50 ?%|\b(?:50|cinquanta) per cento/iu', $regola) === 1;
}

/** I valori che devono comparire nell'articolo citato: se mancano, l'LLM li ha inventati. */
function numeri_dal_contratto(object $c): array
{
    switch ($c->tipo) {
        case 'frazione_mese':
            return [(string) $c->soglia->giorni];
        case 'ferie_maturate':
            return [(string) $c->soglia->giorni, (string) $c->giorni_annui];
        case 'importo_nel_tempo':
            return array_map(fn($d) => $d->importo, $c->decorrenze);
        default:
            return [(string) $c->giorni_interi];
    }
}

/** I passaggi verificati, divisi per articolo. Null se anche uno solo non regge: allora si richiede la risposta. */
function verifica(object $esito, array $articoli): ?array
{
    $passaggi = [];
    foreach ($esito->citazioni as $citazione) {
        $articolo = $articoli[$citazione->articolo] ?? null;
        $passaggio = $articolo === null ? null : ritrova($citazione->passaggio, $articolo->indice);
        if ($passaggio === null) {
            return null;
        }
        $passaggi[$citazione->articolo][] = $passaggio;
    }
    if ($esito->calcolo) {
        $testo = implode("\n", array_map(fn($id) => $articoli[$id]->testo, array_keys($passaggi)));
        foreach (numeri_dal_contratto($esito->calcolo) as $numero) {
            if (!compare_nel_testo($numero, $testo)) {
                return null;
            }
        }
        if ($esito->calcolo->tipo === 'preavviso_ridotto') {
            $regola = $esito->calcolo->regola;
            if (!dimezza($regola) || !casi_previsti($regola) || !passaggio_presente($regola, $testo)) {
                return null;
            }
            foreach (array_keys($passaggi) as $id) {
                if (passaggio_presente($regola, $articoli[$id]->testo)) {
                    $passaggi[$id][] = $regola;
                }
            }
        }
    }
    return array_map(fn($frasi) => array_values(array_unique($frasi)), $passaggi);
}

/** Falso se l'LLM stesso dice che la risposta non c'è, o se cita una regola non ancora in vigore quel giorno. */
function risponde(object $esito, string $giorno): bool
{
    if (!$esito->nel_testo) {
        return false;
    }
    $importo = $esito->calcolo && $esito->calcolo->tipo === 'importo_nel_tempo';
    return $importo || $esito->decorre_dal === null || $esito->decorre_dal <= $giorno; // date AAAA-MM-GG
}

function giorni_del_mese(int $anno, int $mese): int
{
    return (int) date('t', gmmktime(12, 0, 0, $mese, 1, $anno));
}

/** 7.333 -> "7,33", 13.0 -> "13". */
function numero(float $x): string
{
    return str_replace('.', ',', rtrim(rtrim(sprintf('%.2F', $x), '0'), '.'));
}

function data_estesa(string $iso): string
{
    [$anno, $mese, $giorno] = array_map('intval', explode('-', $iso));
    return $giorno . ' ' . MESI[$mese - 1] . ' ' . $anno;
}

function richiesti(object $soglia): string
{
    return ($soglia->compresa ? 'almeno ' : 'più di ') . $soglia->giorni;
}

function mese_conta(int $giorni, int $anno, int $mese, object $soglia): bool
{
    if ($giorni === giorni_del_mese($anno, $mese)) {
        return true;
    }
    return $soglia->compresa ? $giorni >= $soglia->giorni : $giorni > $soglia->giorni;
}

function frazione_mese(object $c): string
{
    [$anno, $mese, $giorno] = array_map('intval', explode('-', $c->data));
    [$dal, $al] = $c->evento === 'assunzione' ? [$giorno, giorni_del_mese($anno, $mese)] : [1, $giorno];
    $giorni = $al - $dal + 1;
    $nome = MESI[$mese - 1];
    $inizio = mese_conta($giorni, $anno, $mese, $c->soglia) ? "Sì, $nome conta" : "No, $nome non conta";
    return "$inizio come mese intero: dal $dal al $al sono $giorni giorni e il contratto richiede " . richiesti($c->soglia) . ' giorni.';
}

function ferie_maturate(object $c): ?string
{
    if ($c->al < $c->dal) {
        return null;
    }
    [$anno1, $mese1, $giorno1] = array_map('intval', explode('-', $c->dal));
    [$anno2, $mese2, $giorno2] = array_map('intval', explode('-', $c->al));
    $primo = $anno1 * 12 + $mese1 - 1;
    $ultimo = $anno2 * 12 + $mese2 - 1;
    $mesi = 0;
    for ($m = $primo; $m <= $ultimo; $m++) {
        $anno = intdiv($m, 12);
        $mese = $m % 12 + 1;
        $da = $m === $primo ? $giorno1 : 1;
        $a = $m === $ultimo ? $giorno2 : giorni_del_mese($anno, $mese);
        $mesi += mese_conta($a - $da + 1, $anno, $mese, $c->soglia) ? 1 : 0;
    }
    return 'Dal ' . data_estesa($c->dal) . ' al ' . data_estesa($c->al) . ' maturi ' . numero($c->giorni_annui * $mesi / 12)
        . " giorni di ferie: $mesi mesi su 12, con {$c->giorni_annui} giorni all'anno. "
        . 'Una frazione di mese conta come mese intero se ha ' . richiesti($c->soglia) . ' giorni.';
}

function importo_nel_tempo(object $c, string $giorno): ?string
{
    $attuale = null;
    foreach ($c->decorrenze as $d) {
        if ($d->dal <= $giorno && ($attuale === null || $d->dal > $attuale->dal)) {
            $attuale = $d;
        }
    }
    return $attuale ? "{$c->voce}: {$attuale->importo}, importo in vigore dal " . data_estesa($attuale->dal) . '.' : null;
}

/** Il risultato in parole. Null se il calcolo non dà una risposta. */
function esegui(object $c, string $giorno): ?string
{
    switch ($c->tipo) {
        case 'frazione_mese':
            return frazione_mese($c);
        case 'ferie_maturate':
            return ferie_maturate($c);
        case 'importo_nel_tempo':
            return importo_nel_tempo($c, $giorno);
        default:
            $n = $c->giorni_interi;
            return in_array($c->caso, casi_previsti($c->regola), true)
                ? 'Il preavviso è di ' . numero($n / 2) . " giorni: $n ridotti della metà."
                : "Il preavviso è di $n giorni: la riduzione della metà non vale in caso di {$c->caso}.";
    }
}

/** Dalla risposta dell'LLM a quella da mostrare. Null se una citazione non regge e conviene richiederla. */
/** Vero se la risposta dice che cosa vale "dal" un giorno successivo, senza far scegliere l'importo al codice. */
function nomina_il_futuro(object $esito, string $giorno): bool
{
    if ($esito->calcolo || ($esito->dedotta ?? false) === true) {
        return false;
    }
    $data = "/\\bdal(?:l['’])?\\s*([0-9]{1,2})[°º]?(?:[.\/]([0-9]{1,2})[.\/]|\\s+(" . implode('|', MESI) . ')\s+)([0-9]{4})/u';
    preg_match_all($data, mb_strtolower($esito->risposta, 'UTF-8'), $trovate, PREG_SET_ORDER);
    foreach ($trovate as [, $g, $numero, $nome, $anno]) {
        $mese = $numero !== '' ? (int) $numero : array_search($nome, MESI, true) + 1;
        if (sprintf('%04d-%02d-%02d', $anno, $mese, $g) > $giorno) {
            return true;
        }
    }
    return false;
}

/** Da aggiungere al messaggio quando la risposta nomina il futuro. Si chiede una volta sola: può essere giusto. */
function componi_futuro(string $giorno): string
{
    return "\nIn un tentativo precedente la risposta nominava una data successiva al $giorno. "
        . 'Riporta ciò che vale quel giorno. Se è un importo che cambia nel tempo, '
        . 'compila "calcolo" con tutte le decorrenze.';
}

/** Con una data sola non c'è niente da scegliere: resta il testo dell'LLM, che può aggiungere altre voci. */
function basta_il_testo(object $esito): bool
{
    $c = $esito->calcolo;
    if ($c->tipo !== 'importo_nel_tempo' || count($c->decorrenze) !== 1) {
        return false;
    }
    foreach (numeri_dal_contratto($c) as $numero) {
        if (!compare_nel_testo($numero, $esito->risposta)) {
            return false;
        }
    }
    return true;
}

function concludi(object $esito, array $articoli, string $giorno): ?array
{
    $rifiuto = ['risposta' => NON_LO_SO, 'calcolata' => false, 'fonti' => []];
    if (!risponde($esito, $giorno)) {
        return $rifiuto;
    }
    $passaggi = verifica($esito, $articoli);
    if ($passaggi === null) {
        return null;
    }
    $testo = $esito->calcolo ? esegui($esito->calcolo, $giorno) : $esito->risposta;
    if (!$passaggi || $testo === null) {
        return $rifiuto;
    }
    $calcolata = $esito->calcolo && !basta_il_testo($esito);
    $testo = $calcolata ? $testo : $esito->risposta;
    $fonti = [];
    foreach ($passaggi as $id => $frasi) {
        $fonti[] = ['id' => $id, 'passaggi' => $frasi];
    }
    return ['risposta' => $testo, 'calcolata' => $calcolata, 'fonti' => $fonti];
}

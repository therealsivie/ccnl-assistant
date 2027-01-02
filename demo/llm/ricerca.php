<?php
// La ricerca per parole di retrieval.py (BM25), per i contratti troppo lunghi da mandare interi all'LLM.
// Mancano i vettori: il modello che li calcola non gira su un hosting PHP. tests/test_demo_php.py la confronta con Python.

const STOPWORD = 'il lo la i gli le un una uno di a da in con su per tra fra e o che del dello della dei degli delle al allo alla ai agli alle dal dalla nel nella nei nelle sul sulla è sono ho ha hai mi ti si se non quanti quante quanto quanta come cosa qual quale quali quando chi';
const MAX_ARTICOLO = 20000; // oltre questa lunghezza un articolo resta diviso in parti, come nell'app
const CANDIDATI = 60; // le parti migliori, prima di rimettere insieme gli articoli

/** Quante volte compare ogni parola: minuscole, senza parole comuni e senza vocali finali. */
function termini(string $testo): array
{
    static $stop = null;
    $stop = $stop ?? array_flip(explode(' ', STOPWORD));
    preg_match_all('/\d+(?:\.\d+)*|[\p{L}\p{N}_]+/u', mb_strtolower($testo, 'UTF-8'), $trovate);
    $conta = [];
    foreach ($trovate[0] as $parola) {
        if (isset($stop[$parola])) {
            continue;
        }
        $radice = preg_replace('/[aeiouàèéìòù]+$/Du', '', $parola);
        $termine = $radice === '' ? $parola : $radice;
        $conta[$termine] = ($conta[$termine] ?? 0) + 1;
    }
    return $conta;
}

/** Gli id dal più pertinente. Conta di più una parola rara, di meno una ripetuta o in un testo lungo. */
function classifica(string $ricerca, array $articoli): array
{
    $frequenze = array_map(fn($a) => termini($a->indice), $articoli);
    $lunghezze = array_map('array_sum', $frequenze);
    $media = array_sum($lunghezze) / count($lunghezze);
    $cercati = array_map('strval', array_keys(termini($ricerca)));
    sort($cercati, SORT_STRING);
    $punti = [];
    foreach ($cercati as $termine) {
        $con = array_filter($frequenze, fn($f) => isset($f[$termine]));
        $idf = log((count($articoli) - count($con) + 0.5) / (count($con) + 0.5) + 1);
        foreach ($con as $id => $f) {
            $norma = 1.5 * (0.25 + 0.75 * $lunghezze[$id] / $media);
            $punti[$id] = ($punti[$id] ?? 0.0) + $idf * $f[$termine] * 2.5 / ($f[$termine] + $norma);
        }
    }
    $id = array_map('strval', array_keys($punti));
    usort($id, fn($a, $b) => [$punti[$b], $a] <=> [$punti[$a], $b]);
    return $id;
}

/**
 * Si cerca sulle parti, ma l'LLM riceve l'articolo intero: l'eccezione a una regola sta spesso più sotto.
 * $scelti sono i numeri degli articoli già individuati dall'indice: vengono prima di quelli trovati per parole.
 */
function cerca(string $ricerca, array $articoli, int $quanti, array $scelti = []): array
{
    $parti = [];
    foreach ($articoli as $a) {
        $parti[$a->articolo][$a->parte] = $a;
    }
    $trovati = [];
    $classifica = classifica($ricerca, $articoli);
    $primi = [];
    foreach ($scelti as $numero) {
        $sue = array_map(fn($a) => $a->id, $parti[$numero] ?? []); // un numero inventato non trova niente
        // Se l'articolo è lunghissimo bastano le sue due parti più vicine alla domanda
        array_push($primi, ...array_slice(array_unique(array_merge(array_intersect($classifica, $sue), $sue)), 0, 2));
    }
    foreach (array_merge($primi, array_slice($classifica, 0, CANDIDATI)) as $id) {
        $a = $articoli[$id];
        $sorelle = $parti[$a->articolo];
        ksort($sorelle);
        $testi = array_map(fn($s) => $s->testo, $sorelle);
        if ($a->parte && array_sum(array_map(fn($t) => mb_strlen($t, 'UTF-8'), $testi)) <= MAX_ARTICOLO) {
            $a = clone $a;
            $a->id = explode('#', $id)[0];
            $a->testo = implode("\n\n", $testi);
            $a->indice = "{$a->titolo}\n{$a->nome} — {$a->rubrica}\n{$a->testo}";
        }
        $trovati[$a->id] = $trovati[$a->id] ?? $a;
        if (count($trovati) === $quanti) {
            break;
        }
    }
    return $trovati;
}

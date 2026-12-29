<?php
// Usato da test_demo_php.py: cerca le domande lette da stdin nel contratto indicato e scrive id e testi trovati
require __DIR__ . '/../demo/llm/ricerca.php';
$articoli = [];
foreach (json_decode(explode("\n", file_get_contents($argv[1]), 2)[1]) as $a) {
    $a->indice = "{$a->titolo}\n{$a->nome} — {$a->rubrica}\n{$a->testo}";
    $articoli[$a->id] = $a;
}
$trovati = fn($domanda) => array_map(fn($a) => [$a->id, $a->indice], array_values(cerca($domanda, $articoli, 12)));
echo json_encode(array_map($trovati, json_decode(stream_get_contents(STDIN))), JSON_UNESCAPED_UNICODE);

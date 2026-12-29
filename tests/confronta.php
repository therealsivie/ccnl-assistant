<?php
// Usato da test_demo_php.py: legge i casi da stdin e scrive le conclusioni dei controlli PHP
require __DIR__ . '/../demo/llm/controlli.php';
$dati = json_decode(stream_get_contents(STDIN));
$articoli = (array) $dati->articoli;
echo json_encode(array_map(fn($caso) => concludi($caso->esito, $articoli, $caso->giorno), $dati->casi), JSON_UNESCAPED_UNICODE);

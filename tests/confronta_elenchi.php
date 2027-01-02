<?php
// Usato da test_demo_php.py: legge coppie [passaggio, testo] da stdin e scrive che cosa ritrova la demo
require __DIR__ . '/../demo/llm/controlli.php';
echo json_encode(array_map(fn($c) => ritrova($c[0], $c[1]), json_decode(stream_get_contents(STDIN))), JSON_UNESCAPED_UNICODE);

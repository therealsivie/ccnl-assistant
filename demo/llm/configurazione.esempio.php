<?php
// Facoltativo: serve solo se vuoi pagare tu le domande dei visitatori. Senza, ognuno mette la propria chiave nella pagina.
// Copia questo file in configurazione.php e inserisci la chiave. configurazione.php non va mai nel repo.
return [
    'acceso' => false, // false: la chiave del server non si usa
    'chiave' => '',    // usa una chiave creata solo per la demo, con un suo limite di spesa
    'massimo_al_giorno' => 100, // chiamate all'LLM, di tutti i visitatori insieme
    'massimo_al_mese' => 1000,
    'massimo_per_persona' => 10, // domande al giorno
];

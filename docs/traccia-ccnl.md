# Traccia dei CCNL

Tutti i 1.166 contratti nazionali vigenti secondo l'archivio del CNEL (elenco aggiornato al 2026-11-30,
documenti letti il 2026-12-29). In ogni fase si parte dai contratti con più dipendenti.

## Come si usa

Per ogni contratto, dall'alto verso il basso:

1. **PDF**: `uv run python scripts/traccia.py scarica H011`. I file vanno in `data/reali/fonti/H011/`, fuori dal
   repo.
2. **Convertito**: `uv run python -m ccnl_assistant.ingestion file.pdf --nome commercio`, poi si guarda il file
   `.controlli.txt`. Nella colonna si scrive il nome del file `.md`. I dettagli sono in
   [ccnl-reali.md](ccnl-reali.md).
3. **Verificato**: `sì` solo quando ci sono domande di valutazione per quel contratto e i risultati vanno bene.
4. Si rigenera il file: `uv run --with openpyxl python scripts/traccia.py aggiorna`. Le ultime tre colonne si
   scrivono a mano e restano; le altre vengono ricalcolate, quindi modificarle non serve.

## Come si legge

- **Dipendenti**: dati INPS 2025; per il settore pubblico conto annuale 2024. Servono a decidere l'ordine e in alcuni
  casi sono molto più bassi del vero: gli operai agricoli (A011) risultano poche migliaia.
  `0` vuol dire che il dato manca o che nessuna azienda lo dichiara.
- **Scadenza**: la più lontana tra gli accordi depositati. ⚠ vuol dire che è passata: il contratto può valere ancora,
  oppure il rinnovo non è stato depositato e va cercato sui siti di chi firma.
- **Testo completo**: data di firma dell'ultimo testo completo depositato. `no` vuol dire che il contratto va
  ricostruito dai singoli accordi: è il caso più difficile.
- **PDF**: scaricati/necessari. Servono l'ultimo testo completo e tutto ciò che è stato firmato dopo.
  Le scansioni non hanno testo: vanno passate da un OCR, oppure si cerca il PDF originale sui siti di chi firma.

## Riepilogo

| Fase | Contratti | Dipendenti | Quota del privato | Documenti | PDF completi | Convertiti | Verificati |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Fase 1 — CCNL di settore del privato | 159 | 14.891.131 | 95,6% | 633 | 30 | 5 | 4 |
| Fase 2 — Settore pubblico | 26 | 3.272.251 | — | 30 | 0 | 0 | 0 |
| Fase 3 — Dirigenti del privato | 10 | 118.005 | 0,8% | 45 | 0 | 0 | 0 |
| Fase 4 — Contratti aziendali nazionali | 39 | 176.105 | 1,1% | 186 | 0 | 0 | 0 |
| Fase 5 — Altri CCNL | 834 | 391.174 | 2,5% | 1294 | 0 | 0 | 0 |
| Fase 6 — CCNL depositati da poco | 52 | 0 | 0,0% | 54 | 0 | 0 | 0 |
| Fase 7 — Collaboratori | 12 | 0 | 0,0% | 26 | 0 | 0 | 0 |
| Fase 8 — Accordi per lavoratori autonomi (AEC) | 34 | 0 | 0,0% | 42 | 0 | 0 | 0 |

## Fase 1 — CCNL di settore del privato

| Codice | Contratto | Datori | Dipendenti | Scadenza | Testo completo | PDF | Convertito | Verificato | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H011 | CCNL per i dipendenti da aziende del Terziario della Distribuzione e dei Servizi | CONFCOMMERCIO IMPRESE PER L'ITALIA | 2.555.539 | 2027-03-31 | 2026-02-03 | 2/2 (1 scansioni) | `commercio` | sì | 2019 e testo 2026, 23 domande. Mancano le tabelle della paga base, che sono allegate; due tabelle del 2019 senza colonne |
| C011 | CCNL per i dipendenti dalle aziende metalmeccaniche e della installazione di impianti | FEDERMECCANICA; ASSISTAL; CONFINDUSTRIA | 1.743.897 | 2024-06-30 ⚠ | 2021-02-05 | 8/8 (7 scansioni) |  |  |  |
| H05Y | CCNL per i dipendenti da aziende dei settori Pubblici Esercizi, Ristorazione Collettiva e Commerciale e Turis… | FIPE; LEGACOOP PRODUZIONE E SERVIZI; CONFCOOPERATIVE LAVORO… | 804.596 | 2027-12-31 | 2018-02-08 | 8/8 (7 scansioni) |  |  |  |
| I100 | CCNL logistica, trasporto merci e spedizione (personale non dirigente) | AITI; ASSOESPRESSI; ASSOLOGISTICA; FEDESPEDI; FEDIT; FISI;… | 577.472 | 2027-12-31 | 2025-09-25 | 1/1 | `prova/logistica` |  | 92 articoli su 92. Mancano le sezioni Cooperazione e Artigiana, che cambiano alcuni articoli; i minimi risultano sotto l'art. 58 |
| H052 | CCNL per i dipendenti da aziende del settore Turismo | FEDERALBERGHI; FAITA FEDERCAMPING; CONFCOMMERCIO IMPRESE PE… | 565.582 | 2027-12-31 | 1999-01-22 | 19/19 (10 scansioni) |  |  |  |
| H501 | CCNL sulla disciplina del rapporto di lavoro domestico | FIDALDO (NUOVA COLLABORAZIONE - ASSINDATCOLF - ADLD - ADLC)… | 523.618 | 2028-10-31 | 2025-10-28 | 2/2 | `domestico` | sì | 56 articoli su 56, 18 domande. Mancano i minimi 2026, che sono nell'accordo dell'11/2/2026 |
| C030 | CCNL Area Meccanica | CONFARTIGIANATO Autoriparazione; CONFARTIGIANATO Metalmecca… | 503.322 | 2026-12-31 | 2024-11-19 | 2/2 (2 scansioni) |  |  |  |
| F012 | CCNL per i lavoratori dipendenti delle imprese edili ed affini e delle Cooperative | ANCE; LEGACOOP Produzione e Servizi; CONFCOOPERATIVE Lavoro… | 445.037 | 2028-06-30 | no | 4/4 (4 scansioni) |  |  |  |
| T151 | CCNL Cooperative Sociali | AGCI IMPRESE SOCIALI; CONFCOOPERATIVE FEDERSOLIDARIETA'; LE… | 436.913 | 2025-12-31 ⚠ | 2011-12-16 | 6/6 (5 scansioni) |  |  |  |
| K511 | CCNL per il personale dipendente da imprese esercenti servizi di pulizia e servizi integrati/multiservizi | AGCI SERVIZI; CONFCOOPERATIVE LAVORO E SERVIZI; LEGACOOP PR… | 403.136 | 2028-12-31 | 2011-05-31 | 4/4 (2 scansioni) |  |  |  |
| C018 | CCNL per i lavoratori addetti alla piccola e media industria metalmeccanica ed alla installazione di impianti… | UNIONMECCANICA CONFAPI; CONFAPI | 395.443 | 2024-12-31 ⚠ | 2021-05-26 | 3/3 (3 scansioni) |  |  |  |
| V212 | CCNL per la categoria delle Agenzie di somministrazione di lavoro | ASSOLAVORO | 393.211 | 2028-07-20 | 2025-07-21 | 1/1 | `somministrazione` | sì | 88 articoli su 88, 17 domande. Allegati esclusi |
| H442 | CCNL per i dipendenti degli studi e delle attività professionali | CONFPROFESSIONI | 341.015 | 2027-02-15 | 2024-02-16 | 1/1 (1 scansioni) |  |  |  |
| J241 | CCNL per i quadri direttivi e per il personale delle aree professionali dipendenti dalle imprese creditizie,… | ABI | 258.443 | 2028-12-31 | 2025-07-14 | 1/1 (1 scansioni) |  |  |  |
| B011 | CCNL per gli addetti dell'industria chimica, chimica-farmaceutica, fibre chimiche e settori abrasivi, lubrifi… | FEDERCHIMICA; FARMINDUSTRIA | 229.797 | 2028-06-30 | 2006-05-10 | 23/23 (15 scansioni) |  |  |  |
| E012 | CCNL per l'industria alimentare | ANCIT; ANICAV; ASSICA; ASSITOL; ASSOBIBE; ASSOBIRRA; ASSOLA… | 223.627 | 2027-11-30 | 2020-07-31 | 4/4 (3 scansioni) |  |  |  |
| H008 | CCNL della Distribuzione Moderna Organizzata (DMO) | FEDERDISTRIBUZIONE | 189.411 | 2027-03-31 | 2025-09-29 | 1/1 (1 scansioni) |  |  |  |
| F015 | CCNL per i lavoratori dipendenti delle imprese artigiane e delle piccole e medie imprese industriali dell'edi… | ANAEPA CONFARTIGIANATO EDILIZIA; CNA COSTRUZIONI; FIAE CASA… | 179.470 | 2028-09-30 | 2025-10-15 | 1/1 (1 scansioni) |  |  |  |
| B371 | CCNL per gli addetti all'industria della gomma, cavi elettrici ed affini e all'industria delle materie plasti… | FEDERAZIONE GOMMA E PLASTICA; ASSOCIAZIONE ITALIANA RICOSTR… | 165.681 | 2028-12-31 | 2021-04-12 | 9/9 (9 scansioni) |  |  |  |
| D014 | CCNL per le imprese ed i lavoratori del settore Tessile-Abbigliamento-Moda | SMI; CONFINDUSTRIA MODA | 161.564 | 2024-03-31 ⚠ | 2022-01-31 | 1/1 |  |  |  |
| T011 | CCNL per il personale non medico dipendente degli IRCCS e delle strutture sanitarie ospedaliere iscritte ad A… | ARIS; AIOP | 146.585 | 2018-12-31 ⚠ | 2020-10-08 | 1/1 (1 scansioni) |  |  |  |
| H515 | CCNL Area Acconciatura ed Estetica | CONFARTIGIANATO Benessere Acconciatori; CONFARTIGIANATO Ben… | 145.039 | 2026-12-31 | 2011-10-03 | 9/9 (9 scansioni) |  |  |  |
| E015 | CCNL Area Alimentazione-Panificazione | CNA Agroalimentare; CONFARTIGIANATO Alimentazione; CASARTIG… | 131.655 | 2026-12-24 ⚠ | 2010-04-27 | 11/11 (9 scansioni) |  |  |  |
| V751 | CCNL Area Tessile-Moda e Chimica-Ceramica | CNA Federmoda; CNA Produzione; CNA Artistico e Tradizionale… | 127.708 | 2026-12-31 | 2017-12-14 | 5/5 (5 scansioni) |  |  |  |
| K540 | CCNL dei Servizi Ambientali | UTILITALIA; CONFINDUSTRIA CISAMBIENTE; LEGACOOP PRODUZIONE… | 125.920 | 2024-12-31 ⚠ | 2024-07-09 | 1/1 (1 scansioni) |  |  |  |
| T141 | CCNL per il personale dipendente dai settori socio assistenziale, socio sanitario ed educativo UNEBA | UNEBA | 124.514 | 2025-12-31 ⚠ | 2020-02-14 | 2/2 (1 scansioni) |  |  |  |
| K411 | CCNL per il personale dipendente da imprese esercenti servizi di telecomunicazione | ASSTEL | 117.991 | 2028-12-31 | 2013-02-01 | 9/9 (8 scansioni) |  |  |  |
| I022 | CCNL Autoferrotranvieri e Internavigatori (Mobilità - TPL) | AGENS; ANAV; ASSTRA | 113.950 | 2026-12-31 | 1976-07-23 | 29/29 (5 scansioni) |  |  |  |
| F051 | CCNL Legno, Sughero, Mobile, Arredamento e Boschivi e Forestali | FEDERLEGNOARREDO | 113.513 | 2025-12-31 ⚠ | 2004-07-21 | 21/21 (13 scansioni) |  |  |  |
| HV17 | CCNL vigilanza privata e servizi di sicurezza | ANIVP; ASSIV; UNIV; LEGACOOP PRODUZIONE E SERVIZI; AGCI SER… | 97.097 | 2026-12-31 | 2014-02-28 | 6/6 (6 scansioni) |  |  |  |
| I320 | CCNL della mobilità - area contrattuale attività ferroviarie | AGENS; ANCP; CONFCOOPERATIVE LAVORO E SERVIZI; LEGACOOP PRO… | 87.954 | 2026-12-31 | 2012-07-20 | 0/5 |  |  |  |
| H012 | CCNL per i dipendenti da aziende del terziario della distribuzione e dei servizi | CONFESERCENTI | 80.752 | 2027-03-31 | 2026-02-27 | 0/1 |  |  |  |
| H121 | CCNL dipendenti delle farmacie private | FEDERFARMA | 79.349 | 2024-08-31 ⚠ | 2009-05-26 | 0/4 |  |  |  |
| K521 | CCNL per i dipendenti delle imprese artigiane esercenti servizi di pulizia, disinfezione, disinfestazione, de… | CNA Costruzioni; CNA Imprese di Pulizia; CONFARTIGIANATO Im… | 76.305 | 2028-12-31 | 1999-07-12 | 0/8 |  |  |  |
| F060 | CCNL Area Legno-Lapidei | CNA Produzione; CNA Costruzioni; CNA; CONFARTIGIANATO Legno… | 74.000 | 2026-12-31 | 2014-03-25 | 0/4 |  |  |  |
| F018 | CCNL per gli addetti delle piccole e medie industrie edili ed affini | CONFAPI ANIEM | 70.659 | 2028-06-30 | 2025-04-15 | 0/1 |  |  |  |
| H058 | CCNL per i dipendenti da Aziende del Settore Turismo | FIEPET; FIBA; ASSOHOTEL; ASSOCAMPING; ASSOVIAGGI; ASSOTURIS… | 70.278 | 2027-12-31 | 2024-07-22 | 0/1 |  |  |  |
| T231 | CCNL ANINSEI per il personale della scuola non statale | ANINSEI CONFINDUSTRIA | 69.524 | 2027-12-31 | 2024-07-15 | 0/2 |  |  |  |
| G011 | CCNL Grafici Editori | ASSOGRAFICI; AIE; ANES | 64.240 | 2026-12-31 | 2008-03-28 | 0/8 |  |  |  |
| H016 | CCNL per i dipendenti da imprese della distribuzione cooperativa | ANCC COOP; CONFCOOPERATIVE; AGCI | 63.201 | 2027-03-31 | 2011-12-22 | 0/7 |  |  |  |
| K051 | CCNL per i lavoratori addetti al settore elettrico | ELETTRICITA' FUTURA; UTILITALIA; ENEL SPA; GSE SPA; SOGIN S… | 63.163 | 2027-12-31 | 2025-02-11 | 0/2 |  |  |  |
| H024 | CCNL per i quadri direttivi, impiegati ed operai dipendenti dei settori del Commercio | ANPIT; UNICA | 59.853 | 2029-07-31 | 2026-10-19 | 0/1 |  |  |  |
| K321 | CCNL per il settore GAS-ACQUA | UTILITALIA; PROXIGAS; ANFIDA; ASSOGAS | 58.430 | 2027-12-31 | 2025-05-08 | 0/1 |  |  |  |
| G022 | CCNL per i dipendenti delle aziende esercenti l'industria della carta, della cellulosa, pasta legno, fibra vu… | ASSOCARTA; ASSOGRAFICI | 58.142 | 2028-12-31 | 2016-11-30 | 0/3 |  |  |  |
| I810 | CCNL del trasporto aereo | ASSAEROPORTI; AEROPORTI 2030; ASSAEREO; ASSOHANDLERS; ASSOC… | 56.308 | 2028-12-31 | no | 0/22 |  |  |  |
| B018 | CCNL Unionchimica Confapi per i lavoratori della piccola e media industria dei settori: chimica, concia e set… | UNIONCHIMICA CONFAPI | 50.918 | 2025-12-31 ⚠ | 2009-12-17 | 0/5 |  |  |  |
| D018 | CCNL per gli addetti alle piccole e medie industrie del settore tessile-abbigliamento-moda, calzature, pelli… | UNIONTESSILE CONFAPI | 48.501 | 2027-03-31 | 2013-10-07 | 0/4 |  |  |  |
| J121 | CCNL per il personale dipendente non dirigente delle imprese di assicurazione | ANIA | 44.635 | 2024-12-31 ⚠ | 2017-02-22 | 0/2 |  |  |  |
| E023 | CCNL della Panificazione per il personale dipendente da aziende di panificazione anche per attività collatera… | ASSIPAN; CONFCOMMERCIO Imprese per l'Italia; ASSOPANIFICATO… | 44.142 | 2026-12-31 | 2025-02-26 | 0/2 |  |  |  |
| D121 | CCNL per i lavoratori addetti all'industria delle calzature | ASSOCALZATURIFICI | 43.337 | 2026-12-31 | 2013-11-29 | 0/5 |  |  |  |
| H05K | CCNL per i dirigenti, quadri, impiegati ed operai dipendenti dei settori Turismo, Agenzie di viaggio e Pubbli… | ANPIT; ATECA; UNICA | 42.201 | 2029-03-31 | 2026-05-18 | 0/1 |  |  |  |
| IC35 | CCNL per i dipendenti da imprese esercenti autorimesse, noleggio auto con autista, locazione automezzi, noleg… | ANIASA | 41.438 | 2024-12-31 ⚠ | 2022-12-15 | 0/1 |  |  |  |
| T271 | CCNL per il personale occupato nei servizi dell'infanzia e della prima infanzia, delle scuole e degli enti ad… | FISM | 40.849 | 2027-12-31 | 2023-03-01 | 0/3 |  |  |  |
| H05B | CCNL per i dipendenti dell'Industria Turistica | FEDERTURISMO CONFINDUSTRIA; CONFINDUSTRIA AICA | 39.735 | 2018-01-31 ⚠ | 2016-11-14 | 0/1 |  |  |  |
| J271 | CCNL per i quadri direttivi e per il personale delle aree professionali delle Banche di Credito Cooperativo C… | FEDERCASSE | 37.717 | 2025-12-31 ⚠ | 2024-12-19 | 0/1 |  |  |  |
| B254 | CCNL Energia e Petrolio | CONFINDUSTRIA ENERGIA | 37.504 | 2027-12-31 | 2025-04-16 | 0/4 |  |  |  |
| V213 | CCNL per la categoria delle Agenzie di somministrazione di lavoro | ASSOSOMM | 37.288 | 2028-07-20 | 2025-07-21 | 0/1 |  |  |  |
| H401 | CCNL dipendenti da proprietari di fabbricati | CONFEDILIZIA | 36.089 | 2028-10-31 | 2019-11-26 | 0/8 |  |  |  |
| H077 | CCNL per i dipendenti degli impianti e delle attività sportive profit e no profit | CONFEDERAZIONE ITALIANA DELLO SPORT; CONFCOMMERCIO IMPRESE… | 35.533 | 2026-12-31 | 2024-01-12 | 0/1 |  |  |  |
| T241 | CCNL per il personale direttivo, docente, amministrativo, tecnico ed ausiliario occupato negli Istituti adere… | AGIDAE | 35.346 | 2027-12-31 | 2024-07-03 | 0/2 |  |  |  |
| E018 | CCNL per i lavoratori dipendenti della piccola e media industria alimentare | CONFAPI; UNIONALIMENTARI CONFAPI | 34.646 | 2028-10-31 | 2016-09-16 | 0/5 |  |  |  |
| D111 | CCNL per gli addetti alle industrie manifatturiere delle pelli e succedanei e ombrelli e ombrelloni | ASSOPELLETTIERI; CONFINDUSTRIA MODA | 32.062 | 2026-03-31 ⚠ | 2023-12-22 | 0/1 |  |  |  |
| I391 | CCNL unico dell'industria armatoriale | CONFITARMA; ASSARMATORI; ASSORIMORCHIATORI; FEDERIMORCHIATO… | 30.854 | 2026-12-31 | 2024-07-11 | 0/2 |  |  |  |
| G016 | CCNL Area Comunicazione | CNA COMUNICAZIONE E TERZIARIO AVANZATO; CONFARTIGIANATO COM… | 30.651 | 2026-12-31 | 2018-02-27 | 0/6 |  |  |  |
| B132 | CCNL per gli addetti delle aziende industriali che producono e trasformano articoli in vetro, comprese le azi… | ASSOVETRO | 28.459 | 2028-12-31 | 2024-05-21 | 0/4 |  |  |  |
| B122 | CCNL per gli addetti all'industria delle piastrelle di ceramica, dei materiali refrattari, ceramica sanitaria… | CONFINDUSTRIA CERAMICA | 25.312 | 2027-06-30 | 2014-08-28 | 0/6 |  |  |  |
| D271 | CCNL per gli addetti alle aziende che producono occhiali e articoli inerenti l'occhialeria | ANFAO; CONFINDUSTRIA MODA | 23.723 | 2028-12-31 | 2026-10-12 | 0/1 |  |  |  |
| F041 | CCNL per i lavoratori dipendenti da aziende esercenti l'attività di escavazione e lavorazione dei materiali l… | CONFINDUSTRIA MARMOMACCHINE; ANEPLA | 23.428 | 2025-03-31 ⚠ | 2013-05-03 | 0/6 |  |  |  |
| F058 | CCNL per i lavoratori della piccola e media industria del legno, del sughero, del mobile e dell'arredamento,… | CONFAPI; UNITAL CONFAPI | 22.617 | 2025-12-31 ⚠ | 2004-09-22 | 0/15 |  |  |  |
| A021 | CCNL per i Quadri e impiegati agricoli | CONFAGRICOLTURA; COLDIRETTI; CIA | 22.614 | 2027-12-31 | 2024-06-18 | 0/1 |  |  |  |
| H601 | CCNL per i dipendenti di Centri Elaborazione Dati (CED), imprese ICT, professioni digitali e STP | ASSOCED; LAIT; CONFTERZIARIO; UNILAVORO PMI | 21.843 | 2028-08-31 | 2018-12-13 | 0/4 | `ced` | sì | PDF da Assoced in `fonti/ced-*.pdf`, 22 domande. Allegati esclusi |
| G029 | Altre attività di distribuzione di contenutidei servizi innovativi e della microimpresa | UNIGEC CONFAPI; UNIMATICA CONFAPI; CONFAPI | 20.282 | 2027-12-31 | no | 0/10 |  |  |  |
| T261 | CCNL per la Formazione Professionale | FORMA; CENFOP | 19.779 | 2027-12-31 | 2024-03-01 | 0/1 |  |  |  |
| T090 | CCNL per il personale dipendente da residenze sanitarie assistenziali e centri di riabilitazione | ARIS | 19.517 | 2024-06-30 ⚠ | 2012-12-05 | 0/2 |  |  |  |
| T111 | CCNL Socio-Assistenziale AGIDAE | AGIDAE | 18.367 | 2025-12-31 ⚠ | 2025-03-12 | 0/2 |  |  |  |
| H04Z | CCNL per i dipendenti delle imprese di Viaggi e Turismo | FIAVET; CONFCOMMERCIO IMPRESE PER L'ITALIA | 18.018 | 2027-12-31 | no | 0/5 |  |  |  |
| F021 | CCNL per i dipendenti delle aziende produttrici di laterizi e manufatti cementizi | CONFINDUSTRIA CERAMICA; ASSOBETON | 17.879 | 2025-09-30 ⚠ | 2022-05-31 | 0/1 |  |  |  |
| T091 | CCNL per il personale delle RSA e delel altre strutture residenziali e socio-assistenziali | AIOP | 17.840 | 2015-03-31 ⚠ | 2012-03-22 | 0/4 |  |  |  |
| J154 | agenzie di assicurazione in gestione libera | SNA | 17.729 | 2030-12-31 | 2025-03-05 | 0/2 |  |  |  |
| D0L1 | CCNL lavanderie industriali e centrali di sterilizzazione ed imprese del sistema industriale integrato di ben… | ASSOSISTEMA CONFINDUSTRIA | 17.432 | 2028-12-31 | 2023-03-28 | 0/4 |  |  |  |
| HV19 | CCNL per i dipendenti da Istituti e Imprese di vigilanza privata e servizi fiduciari | ASSICUREZZA CONFESERCENTI | 17.051 | 2026-05-31 ⚠ | 2013-04-08 | 0/2 |  |  |  |
| C021 | CCNL per gli addetti del settore orafo, argentiero e della gioielleria | CONFINDUSTRIA FEDERORAFI; ASSOCIAZIONE ARGENTIERI | 16.784 | 2024-12-31 ⚠ | 2010-09-23 | 0/5 |  |  |  |
| J153 | CCNL per i dipendenti dalle agenzie di assicurazione in gestione libera | ANAPA CONFCOMMERCIO; CONFCOMMERCIO | 16.568 | 2026-06-30 ⚠ | 2025-01-13 | 0/1 |  |  |  |
| I5G1 | CCNL per i lavoratori dei porti | ASSITERMINAL; ASSOLOGISTICA; ASSOPORTI; FISE UNIPORT | 16.267 | 2026-12-31 | 2015-12-15 | 0/5 |  |  |  |
| G121 | CCNL per gli addetti alle troupes (tecnici e maestranze) per la produzione di filmati dipendenti da case di p… | ANICA; APT; APC; AP | 16.253 | 2004-03-31 ⚠ | 1999-12-07 | 0/4 |  |  |  |
| B101 | CCNL per gli addetti delle aziende conciarie | UNIC | 16.167 | 2026-06-30 ⚠ | 2024-05-29 | 0/1 |  |  |  |
| E016 | CCNL per i lavoratori dipendenti da aziende cooperative di trasformazione di prodotti agricoli e zootecnici e… | AGRITAL AGCI; FEDAGRI CONFCOOPERATIVE; LEGACOOP AGROALIMENT… | 15.152 | 2027-11-30 | 2022-12-21 | 0/2 |  |  |  |
| IB11 | CCNL per il personale dipendente da imprese esercenti attività di pompe e trasporti funebri | FENIOF; CONFCOMMERCIO IMPRESE PER L'ITALIA | 14.670 | 2028-12-31 | 2006-02-21 | 0/7 |  |  |  |
| G091 | CCNL per i dipendenti di imprese radio televisive, multimediali e multipiattaforma | CONFINDUSTRIA RADIOTELEVISIONI; ANICA | 13.296 | 2027-12-31 | 2022-05-26 | 0/2 |  |  |  |
| T131 | CCNL ANASTE per il personale dipendente delle strutture territoriali | ANASTE; UNILAVORO PMI | 13.091 | 2028-12-31 | 2026-10-09 | 0/1 |  |  |  |
| I192 | CCNL per il personale dipendente da società e consorzi concessionari di autostrade e trafori | FEDERRETI; FISE ACAP | 12.920 | 2025-06-30 ⚠ | 2024-07-05 | 0/1 |  |  |  |
| C016 | CCNL per i lavoratori addetti alle aziende cooperative metalmeccaniche | LEGACOOP PRODUZIONE E SERVIZI; CONFCOOPERATIVE LAVORO E SER… | 12.527 | 2028-06-30 | 2025-07-22 | 0/1 |  |  |  |
| F020 | CCNL dei materiali da costruzione | CONFAPI ANIEM; CONFAPI | 11.914 | 2025-06-30 ⚠ | 2025-09-09 | 0/1 |  |  |  |
| A016 | CCNL per i dipendenti di cooperative e consorzi agricoli | AGCI AGRITAL; CONFCOOPERATIVE FEDAGRIPESCA; LEGACOOP AGROAL… | 10.969 | 2027-12-31 | 2022-08-03 | 0/2 |  |  |  |
| F032 | CCNL per i dipendenti dalle aziende esercenti la produzione del cemento, della calce e suoi derivati, del ges… | FEDERBETON | 10.376 | 2027-12-31 | 2016-06-20 | 0/8 |  |  |  |
| G310 | CCNL per gli impiegati e i tecnici dipendenti dai Teatri | FEDERAZIONE SPETTACOLO DAL VIVO; FONDAZIONE PLATEA; AGIS | 9.918 | 2021-03-31 ⚠ | no | 0/1 |  |  |  |
| IC91 | CCNL del personale dipendente delle aziende esercenti l'attività di autoscuola, scuola nautica e di studio di… | UNASCA; CONFARCA | 9.816 | 2023-12-31 ⚠ | 2023-02-28 | 0/2 |  |  |  |
| G360 | CCNL artisti, tecnici, amministrativi e ausiliari dipendenti da società cooperative e imprese sociali operant… | AGCI CULTURALIA; FEDERCULTURA CONFCOOPERATIVE; LEGACOOP SET… | 9.649 | 2022-12-31 ⚠ | 2014-11-06 | 0/2 |  |  |  |
| E071 | CCNL per gli addetti imbarcati su natanti esercenti la pesca marittima | FEDERPESCA; COLDIRETTI IMPRESA PESCA | 9.292 | 2025-12-31 ⚠ | 2019-03-19 | 0/4 |  |  |  |
| G351 | CCNL per il personale artistico scritturato a tempo determinato dai pubblici esercizi con attività di tratten… | FIPE SILB | 9.232 | 2014-12-31 ⚠ | 2005-04-27 | 0/2 |  |  |  |
| H341 | CCNL per i dipendenti da Aziende Ortofrutticole ed Agrumarie | FRUITIMPRESE | 9.220 | 2027-12-31 | 2024-07-19 | 0/1 |  |  |  |
| J131 | CCNL per il personale dipendente non dirigente delle imprese di assicurazione/assistenza | ANIA | 8.600 | 2024-12-31 ⚠ | 2012-12-03 | 0/4 |  |  |  |
| G111 | CCNL per i dipendenti dell'industria cineaudiovisiva | ANICA | 8.057 | 2021-01-17 ⚠ | 2005-03-07 | 0/11 |  |  |  |
| G369 | CCNL per i dipendenti delle Fondazioni Lirico Sinfoniche | ANFOLS | 7.893 | 2021-12-31 ⚠ | 2000-06-01 | 0/7 |  |  |  |
| G211 | CCNL esercizi cinematografici | ANEC; AGIS | 7.078 | 2019-12-31 ⚠ | 2016-06-15 | 0/1 |  |  |  |
| T711 | CCNL per i dipendenti dei servizi della cultura, del turismo, dello sport e del tempo libero | FEDERCULTURE | 7.057 | 2024-12-31 ⚠ | 2023-02-20 | 0/3 |  |  |  |
| I911 | CCNL per gli addetti degli Impianti di trasporto a Fune | ANEF | 6.685 | 2025-04-30 ⚠ | 2019-06-06 | 0/2 |  |  |  |
| H0B1 | CCNL per i dipendenti da agenti immobiliari professionali e da mandatari a titolo oneroso | FIAIP | 6.525 | 2023-12-31 ⚠ | 2021-06-07 | 0/1 |  |  |  |
| H124 | CCNL per i dipendenti delle imprese gestite o partecipate dagli enti locali, esercenti farmacie, parafarmacie… | ASSOFARM | 6.389 | 2024-12-31 ⚠ | 2022-07-07 | 0/1 |  |  |  |
| G131 | CCNL per i Generici dipendenti operanti sui set di ripresa cineteleaudiovisiva | ANICA; APA; APE | 6.287 | 2024-12-31 ⚠ | 1996-09-26 | 0/7 |  |  |  |
| G321 | CCNL per il personale artistico, tecnico e amministrativo scritturato dai Teatri Nazionali, dai teatri di Ril… | PLATEA; AIDAP; ANCRIT; ANTAC; ASTRA; ISP; AGIS | 6.281 | 2021-03-31 ⚠ | 2008-11-20 | 0/2 |  |  |  |
| T021 | CCNL ANFFAS | Consorzio degli enti aderenti alla rete associativa di ANFF… | 5.852 | 2025-12-31 ⚠ | 2009-04-16 | 0/4 |  |  |  |
| IC36 | CCNL per i dipendenti da imprese esercenti il noleggio autobus con conducente e le relative attività correlate | ANAV | 5.422 | 2023-12-31 ⚠ | no | 0/4 |  |  |  |
| I481 | CCNL dipendenti delle agenzie marittime raccomandatarie e mediatori marittimi | FEDERAGENTI | 5.260 | 2026-12-31 | 2017-12-14 | 0/3 |  |  |  |
| A011 | CCNL per gli operai agricoli e florovivaisti | CONFAGRICOLTURA; Federazione Nazionale dei Proprietari Cond… | 5.196 | 2029-12-31 | 2022-05-23 | 0/5 |  |  |  |
| T09M | CCNL per il personale dipendente del settore assistenziale, socio-sanitario e delle cure post-intensive | CONFCOMMERCIO Salute Sanità e Cura; CONFCOMMERCIO Imprese p… | 4.839 | 2024-12-31 ⚠ | 2022-09-13 | 0/2 |  |  |  |
| K461 | CCNL per i lavoratori dipendenti delle aziende termali | FEDERTERME | 4.293 | 2027-12-31 | 2024-10-08 | 0/1 |  |  |  |
| K721 | CCNL per imprese esercenti servizi postali in appalto | FISE ASSOPOSTE | 4.133 | 2025-12-31 ⚠ | 2012-06-15 | 0/4 |  |  |  |
| A131 | CCNL per i dipendenti dai consorzi di bonifica e di miglioramento fondiario | SNEBI | 4.099 | 2026-12-31 | 2020-10-12 | 0/2 |  |  |  |
| A051 | CCNL per i lavoratori dipendenti delle imprese che esercitano attività agromeccaniche (contoterzismo in agric… | CAI AGROMEC | 3.891 | 2027-12-31 | 2021-07-12 | 0/2 |  |  |  |
| D231 | CCNL per i lavoratori dipendenti dalle aziende che producono addobbi e ornamenti natalizi, giocattoli, giochi… | ASSOGIOCATTOLI | 3.824 | 2026-12-31 | 2024-06-12 | 0/1 |  |  |  |
| V811 | Linee guida per la disciplina del rapporto di lavoro dei dipendenti delle Ambasciate, Consolati, Legazioni, I… | MINISTERO DEGLI AFFARI ESTERI E DELLA COOPERAZIONE INTERNAZ… | 3.761 | 2025-12-31 ⚠ | 2023-04-06 | 0/1 |  |  |  |
| E072 | CCNL per gli imbarcati su natanti di cooperative di pesca | AGCI AGRITAL; FEDERCOOPESCA CONFCOOPERATIVE; LEGACOOP AGROA… | 3.173 | 2025-12-31 ⚠ | 2017-02-20 | 0/3 |  |  |  |
| K512 | imprese di pulizia, di disinfestazione e servizi integrati / multiservizi | FNIP CONFCOMMERCIO | 3.129 | 2024-12-31 ⚠ | no | 0/5 |  |  |  |
| IC50 | dipendenti di cooperative esercenti attività nel settore taxi, radio taxi e settori strumentali e collaterali… | FEDERLAVORO E SERVIZI CONFCOOPERATIVE; ANCST LEGACOOP; AGCI… | 2.994 | 2019-02-28 ⚠ | 2016-11-29 | 0/1 |  |  |  |
| V750 | CCNL Tessile Abbigliamento calzaturiero - Chimica - Ceramica per le PMI | CNA PRODUZIONE; CNA ARTISTICO E TRADIZIONALE; CNA; CONFARTI… | 2.836 | 2026-12-31 | no | 0/4 |  |  |  |
| K711 | CCNL per le imprese private operanti nel settore della distribuzione, del recapito e dei servizi postali e pe… | FISE ARE | 2.749 | 2026-12-31 | 2011-02-08 | 0/4 |  |  |  |
| B012 | Coibentazioni Termiche Acustiche | ANICTA | 2.461 | 2025-06-30 ⚠ | 1976-04-17 | 0/17 |  |  |  |
| T411 | CCNL dei dipendenti degli enti previdenziali privati | ADEPP | 2.378 | 2024-12-31 ⚠ | 2020-01-15 | 0/2 |  |  |  |
| G099 | CCNL per i lavoratori amministrativi e tecnici delle imprese radiotelevisive locali | AERANTI CORALLO; AERANTI; ASSOCIAZIONE CORALLO | 2.227 | 2028-12-31 | 2026-02-16 | 0/2 |  |  |  |
| A141 | CCNL per i dipendenti dei Consorzi Agrari | ASSOCAP | 2.133 | 2027-12-31 | 2009-12-22 | 0/5 |  |  |  |
| D241 | CCNL per gli addetti alle aziende produttrici di penne, matite, parti staccate di matite, penne, articoli aff… | ASSOSCRITTURA; ASSOSPAZZOLE; CONFINDUSTRIA MODA | 1.981 | 2028-12-31 | 2026-07-29 | 0/1 |  |  |  |
| G041 | CCNL aziende editrici e stampatrici di giornali quotidiani ed agenzie di stampa | FIEG; ASIG | 1.921 | 2022-12-31 ⚠ | 2008-04-04 | 0/6 |  |  |  |
| A221 | CCNL per i dipendenti dalle organizzazioni degli allevatori, consorzi ed enti zootecnici | ASSOCIAZIONE ITALIANA ALLEVATORI | 1.822 | 2026-12-31 | 2021-11-22 | 0/3 |  |  |  |
| E076 | CCNL per il personale non imbarcato dipendente da cooperative esercenti attività di pesca marittima, attività… | CONFCOOPERATIVE FEDAGRIPESCA; AGCI PESCA E ACQUACOLTURA; LE… | 1.749 | 2029-12-31 | 2003-02-05 | 0/9 |  |  |  |
| B282 | CCNL Attività Minerarie | ASSORISORSE | 1.703 | 2025-03-31 ⚠ | 2006-12-20 | 0/13 |  |  |  |
| G511 | CCNL per i dipendenti dei Fotolaboratori conto terzi | ASSOFOTOLABO | 1.670 | 2025-12-31 ⚠ | 2023-05-31 | 0/1 |  |  |  |
| G161 | CCNL del settore doppiaggio | ANICA | 1.529 | 2026-12-31 | 2023-12-06 | 0/1 |  |  |  |
| G421 | CCNL per i dipendenti delle aziende videofonografiche | AFI; FIMI; PMI; UNIVIDEO | 1.258 | 2026-12-31 | 2014-10-27 | 0/2 |  |  |  |
| H201 | CCNL per i dipendenti da Aziende esercenti la lavorazione, il commercio, il trasporto, l'esportazione e l'imp… | ANCEF | 1.246 | 2026-12-31 | 2023-03-30 | 0/1 |  |  |  |
| I726 | CCNL per gli ormeggiatori e barcaioli dei porti italiani | ANGOPI; LEGACOOP PRODUZIONE E SERVIZI; CONFCOOPERATIVE LAVO… | 1.183 | 2028-06-30 | 2023-05-31 | 0/2 |  |  |  |
| IC37 | CCNL per i lavoratori dipendenti delle imprese artigiane di noleggio autobus con conducente e le relative att… | CNA Fita; CONFARTIGIANATO Autobus Operator; SNA CASARTIGIAN… | 1.116 | 2023-12-31 ⚠ | no | 0/2 |  |  |  |
| G162 | CCNL del Doppiaggio | CNA Cinema e Audiovisivo; CNA; CONFARTIGIANATO Cinema e Aud… | 1.014 | 2026-12-31 | 2023-12-15 | 0/1 |  |  |  |
| IA01 | CCNL Guardie ai fuochi per i dipendenti ed i soci delle società e/o cooperative di vigilanza antincendio | ANGAF | 932 | 2026-12-31 | 2024-10-18 | 0/1 |  |  |  |
| K712 | CCNL per le imprese private operanti nel settore della distribuzione, del recapito e dei servizi postali e pe… | CNA; CONFARTIGIANATO Imprese; CASARTIGIANI; CLAAI | 816 | 2026-12-31 | 2011-02-08 | 0/3 |  |  |  |
| IB17 | CCNL per i dipendenti delle imprese pubbliche del settore funerario | UTILITALIA | 744 | 2027-12-31 | 2023-02-07 | 0/2 |  |  |  |
| V511 | CCNL per i dipendenti degli istituti per il sostentamento del clero | ISTITUTO CENTRALE PER IL SOSTENTAMENTO DEL CLERO; CONFCOMME… | 666 | 2027-12-31 | 2025-01-14 | 0/2 |  |  |  |
| A181 | CCNL per gli addetti ai lavori di sistemazione idraulico-forestale e idraulico-agraria | AMMINISTRAZIONI PUBBLICHE; AGCI AGROALIMENTARE; CONFCOOPERA… | 429 | 2028-12-31 | 2010-12-07 | 0/6 |  |  |  |
| GI41 | CCNL dipendenti dalle scuderie di cavalli da corsa al trotto | ANAGT; UNAGT | 390 | 2010-12-31 ⚠ | 2008-05-15 | 0/1 |  |  |  |
| G501 | aziende aereofotogrammetriche | ANIAF | 297 | 2007-06-30 ⚠ | 2000-05-09 | 0/6 |  |  |  |
| GI91 | Dipendenti Società Corse dei Cavalli | FEDERIPPODROMI; UNI | 225 | 2010-06-30 ⚠ | 2006-11-07 | 0/3 |  |  |  |
| E042 | CCNL per i dipendenti delle aziende di lavorazione della foglia di tabacco secco allo stato sciolto | APTI | 173 | 2028-12-31 | 2017-05-08 | 0/3 |  |  |  |
| G113 | CCNL per i dipendenti dell'impresa cineaudiovisiva | CNA Cinema e Audiovisivo; CNA; CONFARTIGIANATO Cinema e Aud… | 129 | 2021-01-18 ⚠ | no | 0/3 |  |  |  |
| G140 | CCNL per Interpreti, Attrici ed Attori del comparto di produzione del cineaudiovisivo | ANICA; APA; APE | 76 | 2027-02-28 | 2023-12-20 | 0/1 |  |  |  |
| G141 | CCNL per gli Stuntman impiegati nella produzione di filmati e prodotti audiovisivi dipendenti da case di prod… | ANICA; APA; APE | 75 | 2027-10-31 | 2024-07-12 | 0/1 |  |  |  |
| GI95 | Addetti al totalizzatore, ingressi e servizi vari | FEDERIPPODROMI; TRENNO srl | 66 | 2010-12-31 ⚠ | 2004-07-15 | 0/2 |  |  |  |
| G132 | CCNL per i Generici dipendenti operanti sui set di ripresa Cineteleaudiovisiva | CNA Cinema e Audiovisivo; CNA; CONFARTIGIANATO Cinema e Aud… | 61 | 2024-12-31 ⚠ | 2022-11-28 | 0/1 |  |  |  |
| G139 | CCNL per Interpreti, Attrici ed Attori del comparto di produzione del cineaudiovisivo | CONFARTIGIANATO Cinema e Audiovisivo; CONFARTIGIANATO; CNA… | 27 | 2027-03-31 | 2024-10-28 | 0/1 |  |  |  |
| G142 | CCNL per gli Stuntman impiegati nella produzione di filmati e prodotti audiovisivi dipendenti da case di prod… | CONFARTIGIANATO Cinema e Audiovisivo; CONFARTIGIANATO; CNA… | 10 | 2027-10-31 | 2024-10-28 | 0/1 |  |  |  |

## Fase 2 — Settore pubblico

| Codice | Contratto | Datori | Dipendenti | Scadenza | Testo completo | PDF | Convertito | Verificato | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S305 | CCNL relativo al personale del Comparto Istruzione e Ricerca | ARAN | 1.332.355 | 2027-12-31 | 2025-12-23 | 0/2 |  |  |  |
| S205 | CCNL relativo al personale del Comparto Sanità | ARAN | 577.446 | 2024-12-31 ⚠ | 2025-10-27 | 0/1 |  |  |  |
| S105 | CCNL relativo al personale del Comparto Funzioni Locali | ARAN | 406.536 | 2027-12-31 | 2026-10-28 | 0/1 |  |  |  |
| S005 | CCNL relativo al personale del Comparto Funzioni Centrali | ARAN | 199.843 | 2027-12-31 | 2026-08-06 | 0/1 |  |  |  |
| S821 | accordi sindacali per il personale delle Forze di polizia ad ordinamento militare (Carabinieri, Guardia di Fi… | delegazione di parte pubblica | 163.120 | 2024-12-31 ⚠ | 2025-03-24 | 0/1 |  |  |  |
| S811 | Accordo sindacale per il personale non dirigente delle Forze armate | DELEGAZIONE DI PARTE PUBBLICA | 158.553 | 2024-12-31 ⚠ | 2025-03-24 | 0/1 |  |  |  |
| S225 | CCNL dell'Area Sanità (dirigenti) | ARAN | 135.684 | 2024-12-31 ⚠ | 2026-02-27 | 0/1 |  |  |  |
| S831 | accordi sindacali per il personale delle Forze di polizia ad ordinamento civile (Polizia di Stato, Polizia Pe… | delegazione di parte pubblica | 131.868 | 2024-12-31 ⚠ | 2025-03-24 | 0/1 |  |  |  |
| S241 | Accordo Collettivo Nazionale per la disciplina dei rapporti con i medici di medicina generale ai sensi dell'a… | SISAC | 59.515 | 2024-12-31 ⚠ | 2025-11-05 | 0/2 |  |  |  |
| S841 | accordo sindacale per il personale non direttivo e non dirigente del Corpo Nazionale dei VIGILI del FUOCO | delegazione di parte pubblica | 34.691 | 2024-12-31 ⚠ | 2025-06-23 | 0/1 |  |  |  |
| S261 | ACN per la disciplina dei rapporti con gli specialisti ambulatoriali interni, veterinari ed altre professiona… | SISAC | 17.418 | 2024-12-31 ⚠ | 2025-11-05 | 0/1 |  |  |  |
| S812 | Accordo sindacale per il personale dirigente delle Forze Armate | DELEGAZIONE DI PARTE PUBBLICA | 15.194 | 2023-12-31 ⚠ | 2025-08-06 | 0/2 |  |  |  |
| S125 | CCNL relativo al personale dell'area delle Funzioni Locali (dirigenti) | ARAN | 8.264 | 2024-12-31 ⚠ | 2026-02-23 | 0/1 |  |  |  |
| S325 | CCNL relativo al personale dell'Area Istruzione e Ricerca (dirigenti) | ARAN | 7.791 | 2024-12-31 ⚠ | 2026-08-06 | 0/1 |  |  |  |
| S025 | CCNL relativo al personale dell'Area Funzioni Centrali (dirigenti) | ARAN | 6.692 | 2024-12-31 ⚠ | 2025-10-28 | 0/1 |  |  |  |
| S251 | Accordo Collettivo Nazionale per la disciplina dei rapporti con i medici pediatri di libera scelta ai sensi d… | SISAC | 6.284 | 2024-12-31 ⚠ | 2025-12-18 | 0/1 |  |  |  |
| S832 | Accordo sindacale per il personale dirigente delle Forze di Polizia | DELEGAZIONE DI PARTE PUBBLICA | 4.835 | 2023-12-31 ⚠ | 2025-08-06 | 0/2 |  |  |  |
| S000 | CCNL del personale del comparto autonomo della Presidenza del Consiglio dei Ministri | ARAN | 2.089 | 2021-12-31 ⚠ | 2025-10-28 | 0/1 |  |  |  |
| S842 | accordo sindacale per il personale direttivo e dirigente del Corpo Nazionale dei Vigili del Fuoco | delegazione di parte pubblica | 1.608 | 2024-12-31 ⚠ | 2025-06-23 | 0/1 |  |  |  |
| S730 | Accordo sindacale per il personale della carriera diplomatica, relativamente al servizio prestato in Italia | DELEGAZIONE DI PARTE PUBBLICA | 1.088 | 2021-12-31 ⚠ | 2022-10-21 | 0/1 |  |  |  |
| S740 | accordo sindacale per il personale della carriera prefettizia | DELEGAZIONE DI PARTE PUBBLICA | 996 | 2021-12-31 ⚠ | 2022-05-17 | 0/1 |  |  |  |
| S003 | CCNL del personale dell'area dirigenziale della Presidenza del Consiglio dei Ministri | ARAN | 336 | 2021-12-31 ⚠ | 2026-02-27 | 0/1 |  |  |  |
| S651 | CCNL del personale non dirigente di Unioncamere | UNIONCAMERE | 45 | 2021-12-31 ⚠ | 2022-11-22 | 0/1 |  |  |  |
| S281 | Accordo collettivo nazionale per la disciplina dei rapporti con le farmacie pubbliche e privatedi cui all'art… | SISAC | 0 | 2028-03-05 | 2025-03-06 | 0/1 |  |  |  |
| S641 | CCNL del personale non dirigente del Coni | CONI | 0 | 2024-12-31 ⚠ | 2022-04-13 | 0/1 |  |  |  |
| S642 | CCNL del personale dirigente del Coni | CONI | 0 | 2024-12-31 ⚠ | 2022-04-13 | 0/1 |  |  |  |

## Fase 3 — Dirigenti del privato

| Codice | Contratto | Datori | Dipendenti | Scadenza | Testo completo | PDF | Convertito | Verificato | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V012 | CCNL per i dirigenti di aziende produttrici di beni e servizi | CONFINDUSTRIA | 72.269 | 2027-12-31 | 2004-11-24 | 0/5 |  |  |  |
| H021 | CCNL per i dirigenti di aziende del Terziario, della distribuzione e dei servizi | CONFCOMMERCIO Imprese per l'Italia | 29.796 | 2028-12-31 | 2024-06-11 | 0/3 |  |  |  |
| J251 | CCNL per i dirigenti dipendenti dalle imprese creditizie, finanziarie e strumentali | ABI | 8.705 | 2028-07-31 | 2015-07-13 | 0/15 |  |  |  |
| V022 | Dirigenti e per i quadri superiori delle piccole e medie aziende produttrici di beni e servizi | CONFAPI | 2.104 | 2027-12-31 | 2010-12-22 | 0/4 |  |  |  |
| J111 | CCNL per i dirigenti delle imprese assicuratrici | ANIA | 1.929 | 2022-06-30 ⚠ | 2018-07-02 | 0/1 |  |  |  |
| V032 | dirigenti di azienda dipendenti da imprese cooperative | LEGACOOP; AGCI | 960 | 2026-12-31 | 2000-07-10 | 0/9 |  |  |  |
| I112 | CCNL per i dirigenti delle aziende di autotrasporto e spedizione merci, di servizi logistici e di trasporto c… | CONFETRA | 843 | 2028-12-31 | 2024-05-28 | 0/2 |  |  |  |
| J281 | dirigenti delle banche di credito cooperativo casse rurali ed artigiane | FEDERCASSE | 591 | 2025-12-31 ⚠ | 2024-12-19 | 0/1 |  |  |  |
| A031 | CCNL per i Dirigenti dell'agricoltura | CONFAGRICOLTURA; FEDERAZIONE NAZIONALE PROPRIETARI CONDUTTO… | 413 | 2028-12-31 | 2026-05-21 | 0/1 |  |  |  |
| T09A | Dirigenti Medici di Ospedali Classificati e IRCCS | ARIS | 395 | 2018-12-31 ⚠ | 2001-02-05 | 0/4 |  |  |  |

## Fase 4 — Contratti aziendali nazionali

| Codice | Contratto | Datori | Dipendenti | Scadenza | Testo completo | PDF | Convertito | Verificato | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| K700 | personale non dirigente di Poste Italiane | POSTE ITALIANE SPA | 116.801 | 2027-12-31 | 2017-11-30 | 0/5 |  |  |  |
| T182 | CCNL di settore per il personale dipendente Anpas ODV - Confederazione Nazionale delle Misericordie d'Italia… | ANPAS ODV; CONFEDERAZIONE DELLE MISERICORDIE D'ITALIA ODV | 10.711 | 2022-12-31 ⚠ | 2024-02-02 | 0/2 |  |  |  |
| G093 | CCL per quadri, impiegati ed operai dipendenti da RAI-Radiotelevisione Italiana, Rai Cinema, Rai Com e Rai Way | RAI; UNINDUSTRIA ROMA | 9.519 | 2022-12-31 ⚠ | 1990-05-09 | 0/11 |  |  |  |
| T511 | CCNL per il personale dipendente del Gruppo ANAS | Gruppo ANAS | 7.752 | 2024-12-31 ⚠ | 2022-12-14 | 0/1 |  |  |  |
| J351 | CCNL per i quadri direttivi e per il personale delle aree professionali dipendenti da Agenzia delle Entrate-R… | Agenzia delle Entrate Riscossione; Equitalia Giustizia SpA | 7.504 | 2024-12-31 ⚠ | 2005-11-04 | 0/4 |  |  |  |
| J267 | personale della carriera operativa della Banca d'Italia | BANCA D'ITALIA | 3.266 | 2012-12-31 ⚠ | 1996-03-28 | 0/105 |  |  |  |
| T19E | CCNL per il personale dipendente dalla Croce Rossa Italiana e da altre realtà del terzo settore | CROCE ROSSA ITALIANA | 2.896 | 2022-12-31 ⚠ | 2020-05-27 | 0/4 |  |  |  |
| I480 | CCNL per i dipendenti RINA | ENTE REGISTRO ITALIANO NAVALE; RINA SPA; RINA SERVICES SPA;… | 2.520 | 2028-12-31 | 2014-11-04 | 0/3 |  |  |  |
| G032 | Estensione ai giornalisti RAI del CCNL di lavoro giornalistico | RAI; UNIONE INDUSTRIALI ROMA | 1.883 | 2013-03-31 ⚠ | 2018-03-13 | 0/1 |  |  |  |
| T051 | CCNL per il personale non dirigente della Fondazione Policlinico Universitario Agostino Gemelli" IRCCS" | Fondazione Policlinico Universitario Agostino Gemelli IRCCS | 1.549 | 2021-12-31 ⚠ | 2021-04-12 | 0/1 |  |  |  |
| ID11 | CCNL per il personale da imprese esercenti servizi in appalto per conto dell'Amministrazione della Difesa, In… | FISE ASSOMANOVALANZA | 1.468 | 2028-12-31 | 1989-10-20 | 0/6 |  |  |  |
| J175 | CCNL impiegati amministrativi Agenzie Generali di Generali Italia SpA | ANAGINA | 1.254 | 2025-03-31 ⚠ | 2024-07-10 | 0/1 |  |  |  |
| T031 | CCNL per il personale dipendente dall'AVIS | AVIS | 1.114 | 2022-12-31 ⚠ | 2020-11-23 | 0/1 |  |  |  |
| G411 | CCNL per il personale non dirigente della SIAE | SIAE | 1.042 | 2025-12-31 ⚠ | 2023-12-15 | 0/1 |  |  |  |
| T611 | CCNL per i dipendenti delle aziende, società ed enti pubblici economici aderenti a Federcasa | FEDERCASA | 1.038 | 2024-12-31 ⚠ | 2024-11-06 | 0/1 |  |  |  |
| T996 | Regolamento contrattuale lavoratori dipendenti CGIL | CGIL | 986 | 2026-06-30 ⚠ | 2023-12-07 | 0/1 |  |  |  |
| T101 | CCNL per il personale dipendente da Enti, Opere e Istituti Valdesi | Tavola Valdese; Commissione Sinodale per la Diaconia CSD | 973 | 2025-12-31 ⚠ | 2024-04-09 | 0/1 |  |  |  |
| J126 | CCNL per il personale amministrativo e produttivo delle agenzie di assicurazione in gestione libera aderenti… | ASSOCIAZIONE AGENZIE SOCIETARIE UNIPOLSAI | 699 | 2028-12-31 | 2025-11-27 | 0/2 |  |  |  |
| T920 | CCPL per il personale delle Fondazioni di cui alla legge provinciale 2 agosto 2005, n. 14 | Fondazione Edmund Mach; Fondazione Bruno Kessler | 698 | 2018-12-31 ⚠ | 2018-07-30 | 0/1 |  |  |  |
| K601 | CCNL del personale non dirigente della Sport e Salute e delle Federazioni Sportive Nazionali | SPORT E SALUTE; FEDERAZIONI SPORTIVE NAZIONALI | 488 | 2025-12-31 ⚠ | 2026-01-23 | 0/1 |  |  |  |
| G073 | CCL per Quadri e Impiegati di RAI Pubblicità | RAI PUBBLICITA' | 399 | 2018-12-31 ⚠ | 2005-12-13 | 0/4 |  |  |  |
| T998 | Regolamento contrattuale lavoratori dipendenti CISL | CISL | 375 | 2008-03-31 ⚠ | 2004-06-22 | 0/1 |  |  |  |
| T811 | dipendenti dei consorzi ed enti di sviluppo industriale aderenti alla FICEI | FICEI | 294 | 2021-12-31 ⚠ | 2019-10-31 | 0/1 |  |  |  |
| T604 | CCNL dipendenti delle Fabbricerie | AFI | 281 | 2026-12-31 | 2026-04-01 | 0/1 |  |  |  |
| G0B3 | CCNL per i professori d'orchestra della RAI | RAI RADIOTELEVISIONE ITALIANA SPA | 128 | 2018-12-31 ⚠ | 1990-05-09 | 0/8 |  |  |  |
| T284 | CCNL Università Pontificie e Facoltà Ecclesiastiche | AGIDAE | 120 | 2027-12-31 | 2025-01-07 | 0/3 |  |  |  |
| T281 | CCNL per il personale tecnico e amministrativo della Pontificia Università Gregoriana | PONTIFICIA UNIVERSITA' GREGORIANA | 109 | 2024-12-31 ⚠ | 2022-03-14 | 0/1 |  |  |  |
| T600 | personale dipendente dell'Associazione nazionale Comuni italiani (ANCI) | ANCI | 96 | 2024-12-31 ⚠ | 2022-09-19 | 0/1 |  |  |  |
| T423 | CCNL Ente Nazionale Risi personale non dirigente | ENTE NAZIONALE RISI | 69 | 2025-12-31 ⚠ | 2024-12-05 | 0/1 |  |  |  |
| C010 | Contratto collettivo specifico di lavoro (Gruppi Stellantis, Iveco group, CNH Industrial e Ferrari) | STELLANTIS N.V.; IVECO GROUP N.V.; CNH INDUSTRIAL N.V.; FER… | 37 | 2026-12-31 | 2023-03-08 | 0/1 |  |  |  |
| V611 | BASI USA Dipendenti Civili non Statunitensi | JCPC ITALY; U.S. NAVAL FORCES; U.S. ARMY; U.S. AIR FORCES | 27 | 2016-10-31 ⚠ | 2013-09-06 | 0/1 |  |  |  |
| T421 | CCNL per il personale impiegatizio e quadro dell'AGENZIA DEL DEMANIO ENTE PUBBLICO ECONOMICO | AGENZIA DEL DEMANIO | 5 | 2024-12-31 ⚠ | 2025-07-29 | 0/1 |  |  |  |
| T315 | CCNL del Gruppo Invitalia | INVITALIA SPA | 4 | 2027-06-30 | 2024-06-18 | 0/2 |  |  |  |
| T193 | CCNL ISSIM | ISSIM | 0 | 2029-06-30 | 2026-07-01 | 0/1 |  |  |  |
| T19C | CCNL per i lavoratori della Associazione Dynamo Camp Onlus | Associazione Dynamo Camp Onlus | 0 | 2023-12-31 ⚠ | 2021-05-18 | 0/1 |  |  |  |
| T280 | UNIVERSITA' TELEMATICA 'GIUSTINO FORTUNATO' | UNIVERSITA' TELEMATICA NON STATALE "GIUSTINO FORTUNATO" | 0 | 2012-12-31 ⚠ | 2008-01-23 | 0/2 |  |  |  |
| T426 | CCNL per i lavoratori dipendenti di FORMEZ PA | FORMEZPA | 0 | 2022-12-31 ⚠ | 2022-09-27 | 0/1 |  |  |  |
| T431 | CCNL per il personale non dirigente dell'ISMEA | ISMEA | 0 | 2026-12-31 | 2024-12-20 | 0/1 |  |  |  |
| T514 | CCNL ASTRAL SPA Funzione pubblica | ASTRAL SPA; FEDERLAZIO | 0 | 2024-12-31 ⚠ | 2024-05-13 | 0/1 |  |  |  |

## Fase 5 — Altri CCNL

| Codice | Contratto | Datori | Dipendenti | Scadenza | Testo completo | PDF | Convertito | Verificato | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V719 | CCNL per i dirigenti, quadri, impiegati ed operai dipendenti dei Servizi Ausiliari Integrati alle persone, al… | ANPIT; UNICA; ATECA | 44.423 | 2029-01-31 | 2026-02-17 | 0/2 |  |  |  |
| C01A | PMI settore metalmeccanico ed istallazione impianti | CONFIMI IMPRESA MECCANICA | 38.182 | 2024-05-31 ⚠ | 2013-10-01 | 0/5 |  |  |  |
| H019 | aziende del commercio | CNAI; UCICT | 15.027 | 2017-02-28 ⚠ | 2014-03-04 | 0/1 |  |  |  |
| HV40 | CCNL Servizi di Vigilanza, Investigazioni, Security, Safety e Ausiliari alla Sicurezza | AISS; FEDERTERZIARIO; PIUSERVIZI | 13.126 | 2027-12-31 | 2024-11-26 | 0/2 |  |  |  |
| T012 | CCNL per i dirigenti medici dipendenti delle strutture sanitarie, socio sanitarie e socio assistenziali di di… | ARIS | 12.323 | 2023-06-30 ⚠ | 2020-10-07 | 0/1 |  |  |  |
| K574 | CCNL Multiservizi | CONFLAVORO PMI | 10.369 | 2029-05-31 | 2026-05-19 | 0/3 |  |  |  |
| H03A | CCNL intersettoriale: Commercio, Terziario, Distribuzione, Servizi, Pubblici Esercizi e Turismo | CIFA | 9.097 | 2028-05-31 | 2025-10-20 | 0/2 |  |  |  |
| G031 | CCNL di lavoro giornalistico | FIEG | 8.875 | 2016-03-31 ⚠ | 2014-06-24 | 0/2 |  |  |  |
| H682 | Contratto Collettivo Nazionale di Lavoro per i dirigenti, quadri, impiegati ed operai dipendenti dei settori… | ANPIT; FEDERMARKETING; UNICA; ATECA | 8.222 | 2027-12-31 | 2024-12-12 | 0/2 |  |  |  |
| C070 | CCNL per Dirigenti, Quadri, Impiegati e Operai dei settori Metalmeccanico, Installazione d'Impianti, Odontote… | ANPIT; AIFES; CEPI; CONFIMPRENDITORI; FEDERODONTOTECNICA; U… | 7.260 | 2025-11-30 ⚠ | 2022-11-30 | 0/3 |  |  |  |
| V925 | CCNL per i lavoratori dipendenti delle Organizzazioni Sindacali Nazionali e Territoriali, di rappresentanza e… | UNSIC; ASNALI | 6.968 | 2028-12-31 | 2026-03-26 | 0/1 |  |  |  |
| HV4A | CCNL per i dipendenti degli istituti investigativi privati e delle agenzie di sicurezza sussidiaria o complem… | FEDERPOL | 6.135 | 2027-12-31 | 2020-02-19 | 0/4 |  |  |  |
| H641 | CCNL per Dirigenti, Quadri, Impiegati e Operai dei Servizi di Business Process Outsourcing, Digital Experienc… | ANPIT; ASSOCONTACT; FEDERCONTACT; ATECA | 4.941 | 2027-11-30 | 2024-12-04 | 0/3 |  |  |  |
| T161 | CCNL per i dipendenti dalle associazioni aderenti all'AIAS (Associazione Italiana Assistenza Spastici) | AIAS | 4.423 | 2019-12-31 ⚠ | 2022-09-07 | 0/1 |  |  |  |
| T19H | CCNL per i dipendenti delle Associazioni ed altre Organizzazioni del TERZO SETTORE | ITALPMI; ASSOESERCENTI; AIFOS; UNCI; CONFIMPRESEITALIA; UCI… | 4.394 | 2029-09-30 | 2026-09-14 | 0/1 |  |  |  |
| J257 | personale della carriera direttiva della Banca d'Italia | BANCA D'ITALIA | 4.359 | 2012-12-31 ⚠ | 1996-03-28 | 0/102 |  |  |  |
| F013 | imprese del settore edile affini | CNAI; UNAPI | 4.318 | 2015-04-30 ⚠ | 2012-04-23 | 0/1 |  |  |  |
| H018 | CCNL per i dipendenti da aziende esercenti attività nel settore del terziario e dei servizi | CNAI; UCICT | 4.198 | 2015-06-30 ⚠ | 2012-06-27 | 0/1 |  |  |  |
| IA02 | CCNL per il settore sorveglianza antincendio | ANISA | 3.914 | 2025-02-09 ⚠ | 2022-02-10 | 0/1 |  |  |  |
| V716 | CCNL per i lavoratori dipendenti delle aziende e cooperative esercenti attività di Multiservizi, Pulizie, Log… | CONFIMITALIA; UNILAVORO PMI | 3.899 | 2026-05-31 ⚠ | 2022-06-07 | 0/2 |  |  |  |
| H02D | CCNL per i Dirigenti, Quadri, Impiegati e Operai del terziario avanzato | ANPIT; AIFES; CEPI; CIDEC; CONFIMPRENDITORI; UNICA | 3.812 | 2025-08-31 ⚠ | 2022-09-26 | 0/3 |  |  |  |
| H05D | CCNL per i dipendenti del settore Turismo e dei Pubblici Esercizi | SISTEMA IMPRESA | 3.700 | 2024-12-31 ⚠ | 2017-10-26 | 0/5 |  |  |  |
| H475 | CCNL per i dipendenti di Studi Professionali che amministrano condomini o immobili, Società di Servizi Integr… | SACI; ANACI | 3.683 | 2028-12-31 | 2022-07-16 | 0/4 |  |  |  |
| T09N | CCNL per i dipendenti delle Case di Cura | ANPIT; CONFIMPRENDITORI; UNICA | 3.461 | 2027-06-30 | 2024-07-26 | 0/1 |  |  |  |
| H505 | CCNL Colf e Badanti | FEDERPROPRIETA'; UPPI; CONFAPPI; FEDERCASA; CONFIMPRESEITAL… | 3.437 | 2025-12-31 ⚠ | 2023-05-04 | 0/1 |  |  |  |
| H05Z | CCNL Turismo, Pubblici Esercizi, Ristorazione Collettiva e Commerciale, Alberghi | CONFLAVORO PMI | 3.424 | 2027-05-31 | 2024-06-18 | 0/3 |  |  |  |
| HV46 | CCNL Vigilanza Privata, Investigazioni e Servizi Fiduciari | ANPIT; UNICA | 3.352 | 2029-06-30 | 2015-10-15 | 0/9 |  |  |  |
| T159 | CCNL per i dipendenti dei Laboratori di Analisi Cliniche e dei Centri Poliambulatoriali | CIFA; FEDERLAB aderente UNILAVORO PMI | 3.282 | 2022-02-28 ⚠ | 2019-03-26 | 0/1 |  |  |  |
| D02C | CCNL per i dipendenti delle Aziende Artigiane dei settori tessile, abbigliamento, calzaturiero e pulitintolav… | UNILAVORO PMI; UNIPEL | 3.256 | 2031-09-24 | 2026-09-25 | 0/1 |  |  |  |
| C049 | CCNL Metalmeccanico Artigianato | CONFLAVORO PMI | 3.252 | 2026-12-31 | 2024-01-10 | 0/5 |  |  |  |
| T244 | Disciplina contrattuale nazionale di lavoro per i dipendenti del settore educazione, istruzione, formazione p… | FEDERTERZIARIO SCUOLA; FEDERTERZIARIO | 3.148 | 2026-08-31 ⚠ | 2023-07-27 | 0/3 |  |  |  |
| G355 | soci lavoratori e i dipendenti delle imprese esercenti attività nel settore artistico, informativo, sport e s… | UNIONE NAZIONALE COMMERCIALISTI ED ESPERTI CONTABILI; CONFI… | 3.028 | 2018-03-31 ⚠ | 2015-04-27 | 0/2 |  |  |  |
| H01N | CCNL per i dipendenti del terziario: commercio, distribuzione e servizi | SISTEMA IMPRESA; AIFOS | 2.411 | 2027-03-31 | 2013-07-01 | 0/13 |  |  |  |
| K545 | CCNL IGIENE AMBIENTALE - Aziende Private e Municipalizzate | CONFLAVORO PMI | 2.398 | 2026-02-28 ⚠ | 2023-02-20 | 0/4 |  |  |  |
| V181 | CCNL per i Dipendenti da Aziende esercenti lavorazioni/servizi conto terzi a facon operanti in regime di subf… | LAIF; ANPIT | 2.243 | 2026-01-31 ⚠ | 2023-01-31 | 0/2 |  |  |  |
| C053 | CCNL addetti all'industria metalmeccanica privata e alla installazione impianti | CONFLAVORO PMI | 2.215 | 2029-06-30 | 2026-07-16 | 0/1 |  |  |  |
| H01H | CCNL per i dipendenti del terziario: attività collaterali al commercio, distribuzione e servizi anche in form… | CONFIMPRESEITALIA | 2.137 | 2029-09-30 | 2026-09-28 | 0/1 |  |  |  |
| H02H | CCNL Commercio, Terziario, Distribuzione e Servizi | CONFLAVORO PMI | 2.087 | 2029-05-31 | 2026-05-19 | 0/2 |  |  |  |
| H02S | CCNL per i dipendenti dalle aziende del terziario, commercio, pubblici esercizi e turismo | UNILAVORO PMI | 1.918 | 2031-09-24 | 2026-09-25 | 0/1 |  |  |  |
| H055 | CCNL per i dipendenti delle Aziende del settore tursimo e pubblici esercizi fino a 14 dipendenti | CNAI; UCICT | 1.818 | 2017-02-28 ⚠ | 2014-03-04 | 0/1 |  |  |  |
| D0M7 | CCNL lavanderie e tintorie (industria, artigianato) | CONFLAVORO PMI | 1.815 | 2028-06-30 | 2025-07-04 | 0/2 |  |  |  |
| H454 | dipendenti degli studi odontoiatrici e medico dentistici | CIFA; AIO | 1.639 | 2020-02-29 ⚠ | 2017-03-30 | 0/1 |  |  |  |
| V411 | CCNL per i sacristi addetti al culto dipendenti da enti ecclesiastici | FACI | 1.494 | 2029-12-31 | 2026-06-30 | 0/1 |  |  |  |
| V720 | CCNL per i quadri, impiegati ed operai dipendenti degli Studi Professionali e Agenzie di Assicurazione | ANPIT; CONFIMPRENDITORI; UNICA | 1.494 | 2025-12-31 ⚠ | 2023-01-17 | 0/3 |  |  |  |
| K573 | CCNL per i dipendenti da imprese esercenti servizi di pulizia e servizi integrati/multiservizi | UNSIC; FEDERDAT | 1.447 | 2027-02-28 | 2024-02-27 | 0/1 |  |  |  |
| H013 | aziende del terziario del commercio e dei servizi | CONFTERZIARIO; ALAR | 1.434 | 2008-08-31 ⚠ | 2004-07-24 | 0/2 |  |  |  |
| D11A | CCNL per i dipendenti delle Aziende Artigiane del Settore Pelletteria | UNILAVORO PMI; UNIPEL | 1.412 | 2031-02-02 | 2026-02-03 | 0/1 |  |  |  |
| G033 | CCNL per la regolamentazione del lavoro giornalistico nelle imprese di radiodiffusione sonora e televisiva di… | AERANTI CORALLO; AERANTI; ASSOCIAZIONE CORALLO | 1.385 | 2026-12-31 | 2022-11-16 | 0/1 |  |  |  |
| V910 | dipendenti ed i soci lavoratori delle Cooperative esercenti attività nei settori terziario e servizi, facilit… | UNCI; ANPIT | 1.357 | 2018-02-28 ⚠ | 2015-02-24 | 0/4 |  |  |  |
| H04F | CCNL aziende di animazione e intrattenimento | CONFLAVORO PMI | 1.335 | 2025-05-31 ⚠ | 2022-06-03 | 0/2 |  |  |  |
| HV51 | CCNL per i dipendenti di istituti ed imprese di vigilanza privata e servizi fiduciari | FEDERDAT | 1.272 | 2029-06-30 | 2026-07-09 | 0/1 |  |  |  |
| H02C | CCNL per i dipendenti del settore Commercio, Terziario, Distribuzione, Servizi, Pubblici Esercizi e Turismo | FISAPI; COMPAGNIA DEL LAVORO | 1.197 | 2026-12-31 | 2024-01-02 | 0/1 |  |  |  |
| HV43 | dipendenti da istituti e imprese di vigilanza privata e servizi fiduciari | CIU; ESAARCO; CEPA A; ESAARCO Vigilanza e Sicurezza; ESAARC… | 1.180 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| H01I | Micro e PMI del settore del commercio e terziario | Federazione Commercio CONFIMEA; CONFIMEA | 1.111 | 2023-12-31 ⚠ | 2021-02-22 | 0/1 |  |  |  |
| H04G | CCNL per i dipendenti delle aziende di animazione, spettacolo, contatto, miniclub, babysitting, ludoteche e s… | FEDERTERZIARIO TURISMO; FEDERTERZIARIO | 1.104 | 2026-06-07 ⚠ | 2023-06-08 | 0/1 |  |  |  |
| T157 | Cooperative sociali | UNFI | 1.076 | 2017-07-31 ⚠ | 2014-07-28 | 0/1 |  |  |  |
| H02I | CCNL per i dipendenti delle Sale Bingo e Gaming Hall | ASCOB; ANIB; ANPIT | 1.068 | 2026-11-30 ⚠ | 2023-11-23 | 0/1 |  |  |  |
| T980 | Contratto Collettivo Specifico di Lavoro per i dipendenti FENAPI | FENAPI | 1.021 | 2026-04-01 ⚠ | 2023-03-02 | 0/2 |  |  |  |
| C01D | CCNL aziende del settore METALMECCANICO ARTIGIANO | FEDERNETWORK | 1.009 | 2028-06-30 | 2025-09-19 | 0/1 |  |  |  |
| K558 | imprese artigiane e PMI industriali del settore pulizia e servizi integrati - multiservizi | CNAI; UNAPI | 960 | 2015-07-31 ⚠ | 2012-07-05 | 0/1 |  |  |  |
| H02P | CCNL per i dipendenti delle micro, piccole e medie imprese aziende del settore terziario, commercio e servizi | FEDERTERZIARIO | 935 | 2028-12-28 | 2025-12-29 | 0/1 |  |  |  |
| E01G | CCNL aziende artigiane e non artigiane con meno di 15 dipendenti - Settori: Alimentari, Pasticcerie, Panifica… | CONFLAVORO PMI | 925 | 2027-07-31 | 2024-07-26 | 0/3 |  |  |  |
| I14H | CCNL Logistica, trasporto merci e spedizione | UNILAVORO PMI; PMIA | 912 | 2031-03-26 | 2026-03-26 | 0/1 |  |  |  |
| F081 | imprese artigiane edili e affini | CIU; ESAARCO; CEPA A; ESAARCO Artigianato; ESAARCO Costrutt… | 893 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| K570 | CCNL per le lavoratrici e i lavoratori delle cooperative, consorzi e società consortili operanti nel settore… | SISTEMACOOP; SISTEMA IMPRESA | 890 | 2024-12-31 ⚠ | 2016-03-15 | 0/2 |  |  |  |
| C061 | CCNL per i lavoratori addetti alle MPMI del settore dell'industria metalmeccanica - informatori scientifici e… | UNIMPRESA; UNIMPRESA INDUSTRIA; UNIMPRESA Impianti e Nuove… | 889 | 2028-10-31 | 2025-10-30 | 0/1 |  |  |  |
| K51C | CCNL per il personale dipendente da imprese di pulizia e servizi integrati/multiservizi | UNILAVORO PMI | 887 | 2026-05-31 ⚠ | 2025-01-28 | 0/1 |  |  |  |
| V950 | CCNL per i dipendenti delle imprese di restauro beni culturali | ARI; F.IN.CO.; FEDERTERZIARIO | 862 | 2027-03-05 | 2024-03-06 | 0/1 |  |  |  |
| H535 | CCNL Acconciatura, Estetica, Tricologia non curativa, Tatuaggio, Piercing e Centri Benessere | CONFLAVORO PMI | 848 | 2027-05-31 | 2024-06-20 | 0/3 |  |  |  |
| K55A | CCNL Aziende Artigiane Settore Pulizie e Servizi | CONFLAVORO PMI | 827 | 2027-07-31 | 2024-07-26 | 0/3 |  |  |  |
| H523 | Aziende Artigiane di Parrucchieri, Barbieri ed Estetica | CONFIMPRESEITALIA; CONFIMPRESE ARTIGIANATO; ACS | 802 | 2015-12-31 ⚠ | 2011-12-22 | 0/1 |  |  |  |
| D028 | CCNL MODA - Pelletteria, Calzaturiero, Tessile e Abbigliamento | CONFLAVORO PMI | 784 | 2026-01-31 ⚠ | 2022-01-24 | 0/4 |  |  |  |
| C051 | CCNL settore Metalmeccanico e di installazione impianti | FEDERSICUREZZA ITALIA; ANEAS; ATECA | 776 | 2027-11-01 | 2024-10-30 | 0/1 |  |  |  |
| H03R | CCNL per gli addetti delle cooperative e micro, piccole e medie imprese operanti nel settore servizi e attivi… | FOR ITALY; SISTEMA INDUSTRIA DELL'AREA VASTA; SISTEMA INDUS… | 765 | 2018-06-30 ⚠ | 2016-02-22 | 0/2 |  |  |  |
| I138 | trasporto, spedizioni, logistica e attività affini | FOR ITALY | 754 | 2019-12-31 ⚠ | 2016-12-30 | 0/2 |  |  |  |
| IC52 | RADIOTAXI E AUTOSERVIZI PUBBLICI NON DI LINEA E AFFINI | URI | 747 | 2020-12-31 ⚠ | 2013-11-20 | 0/2 |  |  |  |
| E00Z | aziende artigiane alimentari | CONFIMPRESEITALIA; CONFIMPRESE ARTIGIANATO; ACS | 736 | 2015-12-31 ⚠ | 2011-12-22 | 0/1 |  |  |  |
| H01X | CCNL per i dipendenti del Terziario: Commercio, Turismo, Distribuzione e Servizi | FEDERIMPRESE | 731 | 2021-07-31 ⚠ | no | 0/1 |  |  |  |
| H05W | CCNL per i dipendenti delle aziende del settore Turismo, dei Pubblici Esercizi e della Ristorazione | FEDERTERZIARIO; FEDERTERZIARIO TURISMO | 723 | 2029-04-30 | 2026-05-26 | 0/1 |  |  |  |
| K572 | CCNL per dipendenti e soci lavoratori delle imprese Cooperative di multiservizi, pulizia e logistica | ADLI; COOPITALIANE | 706 | 2025-12-31 ⚠ | 2022-10-07 | 0/1 |  |  |  |
| F08I | CCNL unico per i dipendenti dell'Edilizia settore Industria e Artigianato | FIDAP IMPRESE | 700 | 2025-12-31 ⚠ | 2021-11-25 | 0/1 |  |  |  |
| I134 | CCNL per i dipendenti da aziende esercenti attività del settore e per i dipendenti e soci lavoratori da coope… | COOPITALIANE; ATECA; ANEAS; ASSO PRO | 699 | 2026-11-05 ⚠ | 2023-11-04 | 0/1 |  |  |  |
| D027 | CCNL MODA - Pelletteria, Calzaturiero, Tessile e Abbigliamento ed Affini, Chimica, Ceramica | CONFLAVORO PMI | 694 | 2027-12-31 | 2024-12-20 | 0/3 |  |  |  |
| H05H | CCNL per i dipendenti del settore Turismo e Pubblici esercizi | FEDERDAT; AEP; CONSIL; FLAITS | 686 | 2028-03-31 | 2025-03-21 | 0/1 |  |  |  |
| H445 | CCNL studi professionali | CONFLAVORO PMI | 679 | 2028-04-30 | 2025-05-09 | 0/2 |  |  |  |
| G325 | personale teatrale artistico e tecnico | ESAARCO; CEPA A; ESAARCO Servizi e Terziario; CEPA A Federc… | 661 | 2019-10-05 ⚠ | 2017-10-05 | 0/1 |  |  |  |
| IB19 | CCNL per i lavoratori delle Imprese e consorzi esercenti attività alla persona, attività cimiteriali, attivit… | ASNAF & AS | 645 | 2026-12-31 | 2024-02-21 | 0/1 |  |  |  |
| T27R | CCNL Enti di formazione e istruzione, corsi universitari, Scuola non statale | FILINS | 644 | 2026-08-31 ⚠ | 2023-08-31 | 0/2 |  |  |  |
| F019 | PMI artigiane e cooperative del settore edile affini | CNAI; UNAPI | 643 | 2015-04-30 ⚠ | 2012-04-23 | 0/1 |  |  |  |
| C01F | CCNL aziende Comparto Metalmeccanico - PMI | CONFIMPRESEITALIA; VALITALIA PMI; AIFOS; ASSOESERCENTI; FED… | 626 | 2027-12-31 | 2025-01-09 | 0/2 |  |  |  |
| H402 | CCNL per i dipendenti da proprietari di fabbricati | FEDERPROPRIETA'; UPPI; CONFAPPI | 622 | 2028-12-31 | 2026-01-22 | 0/1 |  |  |  |
| T27D | CCNL Enti di formazione e istruzione, corsi universitari e accademie - Scuola pubblica non statale | FILINS | 622 | 2024-01-31 ⚠ | 2021-01-28 | 0/1 |  |  |  |
| I170 | CCNL distribuzione merci, logistica e dei servizi privati | CONFLAVORO PMI | 617 | 2025-04-30 ⚠ | 2022-05-31 | 0/4 |  |  |  |
| H529 | CCNL per barbieri e parrucchieri | CONAPI; FMPI | 615 | 2029-12-31 | 2026-10-30 | 0/1 |  |  |  |
| I14B | CCNL logistica, trasporto merci e spedizioni | FEDERDAT | 609 | 2026-04-30 ⚠ | 2023-05-04 | 0/3 |  |  |  |
| K546 | CCNL settore Igiene Ambientale delle Aziende Private | CONFIMITALIA | 602 | 2028-06-30 | 2025-07-01 | 0/2 |  |  |  |
| C031 | CCNL per i lavoratori delle imprese artigiane metalmeccaniche, di installazione di impianti, orafi, argentier… | ASSOARTIGIANI | 597 | 2025-09-16 ⚠ | 2022-10-19 | 0/2 |  |  |  |
| B01F | CCNL per i dipendenti della piccola e media industria dei settori Chimica, Concia e settori accorpati, Plasti… | CNL; CNL Federazione Nazionale Chimica-Metalmeccanica | 586 | 2022-07-04 ⚠ | 2019-07-05 | 0/1 |  |  |  |
| I145 | CCNL per i soci e i dipendenti delle cooperative esercenti attività prevalente nel settore autotrasporto, spe… | UNICOOP | 580 | 2027-12-31 | 2017-07-11 | 0/5 |  |  |  |
| IC82 | CCNL per i dipendenti delle micro, piccole e medie imprese del settore del soccorso stradale e delle attività… | Federazione Soccorso Stradale CONFIMEA; ANCSA; CONFIMEA | 569 | 2026-12-31 | 2023-11-22 | 0/1 |  |  |  |
| E01H | CCNL Alimentari industria: produzione e trasformazione di alimenti per l'uomo e gli animali | CONFLAVORO PMI | 556 | 2028-06-30 | 2025-07-04 | 0/3 |  |  |  |
| H47A | CCNL per quadri, impiegati e operai consulenti tributari e tributaristi studi professionali centri elaborazio… | ANCOT; ALIM; ANAP; AEPI | 555 | 2029-08-31 | 2026-08-28 | 0/1 |  |  |  |
| T279 | CCNL FIDEF per il personale di corsi di istruzione e cultura degli Enti gestori aderenti alla FIDEF | FIDEF | 555 | 2028-08-31 | 2026-07-14 | 0/2 |  |  |  |
| T081 | personale dipendente non medico da strutture sanitarie, socio-sanitarie e cooperative socio sanitarie ed assi… | FEDERTERZIARIO; CONFIMEA; CFC | 546 | 2017-06-30 ⚠ | 2014-06-18 | 0/1 |  |  |  |
| I14N | CCNL per i dipendentidelle imprese di autotrasporto merci, logistica e spedizioni | FEDERTERZIARIO; FEDERTERZIARIO Logistica e Servizi | 539 | 2024-07-18 ⚠ | 2021-07-19 | 0/1 |  |  |  |
| D02E | CCNL per i dipendenti delle imprese Tessile Industria | UNILAVORO PMI | 535 | 2031-09-24 | 2026-09-25 | 0/1 |  |  |  |
| I657 | CCNL per i marittimi imbarcati su unità da diporto per i servizi resi in ambito marittimo privato e di naviga… | UNILAVORO PMI; ASSOYACHT | 521 | 2027-11-30 | 2023-10-31 | 0/2 |  |  |  |
| C01I | dipendenti dalle imprese artigiane metalmeccaniche e della installazione di impianti | CIU; ESAARCO; CEPA A; ESAARCO Artigianato; SAI; ESAARCO FER… | 517 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| B104 | CCNL Concia Pelli e Cuoio | FEDERCONCIA Italia; UNSIC; UNSIC CAMERA NAZIONALE GIOVANI F… | 515 | 2027-12-31 | 2021-08-31 | 0/7 |  |  |  |
| H04M | CCNL per il personale dipendente delle imprese e delle reti d'impresa che operano nei settori turistici alber… | UNIMPRESA; UNIAP | 514 | 2027-01-14 | 2024-01-14 | 0/1 |  |  |  |
| H07A | CCNL per i lavoratori dipendenti degli impianti delle attività sportive | ASI; MSA; CNS Libertas; CONFLAVORO PMI; FISE; FIS | 513 | 2025-08-31 ⚠ | 2022-09-10 | 0/2 |  |  |  |
| T124 | CCNL per le lavoratrici e i lavoratori delle cooperative del settore socio-sanitario, umanitario, assistenzia… | UNICOOP | 511 | 2025-12-31 ⚠ | 2016-12-22 | 0/5 |  |  |  |
| D01B | CCNL per l'industria tessile | FEDERDAT; FLAITS | 510 | 2029-10-31 | 2026-10-29 | 0/1 |  |  |  |
| E007 | CCNL per i lavoratori dell'industria alimentare | FEDERDAT | 508 | 2029-04-30 | 2026-05-06 | 0/1 |  |  |  |
| T013 | CCNL per i soci e i dipendenti delle cooperative esercenti attività non medica presso Case di Cura, Comunità… | UNCI | 492 | 2014-03-31 ⚠ | 2011-04-18 | 0/1 |  |  |  |
| T09P | CCNL per i dipendenti dei Servizi Assistenziali e Socio Sanitari | ANPIT; CONFIMPRENDITORI; UNICA | 489 | 2027-06-30 | 2024-07-26 | 0/1 |  |  |  |
| H02B | CCNL per i dipendenti del settore Terziario, Commercio, Turismo e Servizi delle imprese | FMPI | 485 | 2029-09-30 | 2026-10-26 | 0/1 |  |  |  |
| H700 | CCNL per i dipendenti delle piccole e medie imprese esercenti attività nel Settore dei Servizi | CONFIMPRESAITALIA | 478 | 2024-06-30 ⚠ | 2021-06-10 | 0/1 |  |  |  |
| H01F | terziario, commercio, distribuzione e servizi anche in forma cooperativa | ITALIA IMPRESA; UNFI | 471 | 2022-11-30 ⚠ | 2019-11-30 | 0/1 |  |  |  |
| H47B | CCNL per i dipendenti degli Studi dei Revisori Legali e dei Tributaristi e delle Società di Revisione | INRL; LAPET; UNRL | 465 | 2027-12-31 | 2025-01-07 | 0/1 |  |  |  |
| T19D | CCNL per Dirigenti, Quadri, Impiegati e Operai dipendenti di Enti, Imprese e Cooperative Sociali del Terzo Se… | FENALC; OPES; ANPIT; UNICA; CEPI; CONFIMPRENDITORI | 463 | 2026-03-30 ⚠ | 2023-03-30 | 0/3 |  |  |  |
| H536 | Acconciatura, Estetica, Tricologia non curativa, Tatuaggi, Piercing e Centri Benessere | FAPI; CESAC | 444 | 2020-04-30 ⚠ | 2017-05-18 | 0/1 |  |  |  |
| D113 | CCNL per gli addetti alle industrie manufatturiere delle pelli e succedanei | UNILAVORO PMI; UNIPEL | 438 | 2031-06-07 | 2026-06-08 | 0/1 |  |  |  |
| H05X | CCNL per i dipendenti del settore Turismo e Pubblici Esercizi | FIDAP IMPRESE | 433 | 2025-12-31 ⚠ | 2021-11-24 | 0/1 |  |  |  |
| I8C2 | Ccnl per i piloti di elicottero | AEI | 418 | 2004-12-31 ⚠ | 2001-07-19 | 0/2 |  |  |  |
| C064 | CCNL per i dipendenti delle piccole e medie imprese metalmeccaniche e di installazione di impianti | CIFA | 409 | 2023-06-30 ⚠ | 2020-07-20 | 0/1 |  |  |  |
| V042 | CCNL per i dirigenti delle Imprese dei Servizi di Pubblica utilità | CONFSERVIZI (ASSTRA; UTILITALIA) | 402 | 2027-12-31 | 2020-06-17 | 0/2 |  |  |  |
| T149 | CCNL per i dipendenti delle cooperative sociali e loro consorzi | UNCI; AIFOS; ASSOESERCENTI; CONFIMPRESEITALIA; ITALPMI; UCI… | 399 | 2028-11-30 | 2025-11-25 | 0/1 |  |  |  |
| F080 | CCNL per i dipendenti delle PMI del settore imprese edili e affini | FEDERIMPRESEITALIA | 392 | 2027-04-20 | 2015-01-14 | 0/4 |  |  |  |
| F05A | CCNL per i dipendenti del settore del legno, arredamento, mobili, aziende artigiane e delle piccole e medie i… | UNIMPRESA; UNIAP | 391 | 2029-09-30 | 2026-10-01 | 0/1 |  |  |  |
| C060 | CCNL per i lavoratori addetti alla piccola e media industria metalmeccanica ed alla installazione di impianti | FEDERDAT; AEP | 387 | 2028-05-31 | 2025-05-14 | 0/2 |  |  |  |
| HV55 | CCNL per i dipendenti da istituti e imprese di vigilanza privata e servizi fiduciari | CNL; Federazione Nazionale Istituti di Vigilanza e Security | 385 | 2021-07-04 ⚠ | 2019-07-05 | 0/1 |  |  |  |
| K515 | imprese esercenti servizi di pulizia e servizi integrati/multiservizi | CIU; ESAARCO; CEPA A; ESAARCO Industria; ESAARCO Federcoop;… | 375 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| T245 | CCNL ASILS - UGL | ASILS | 373 | 2028-04-30 | 2025-01-29 | 0/2 |  |  |  |
| V221 | lavoratori in somministrazione delle agenzie per il lavoro | SISTEMA LAVORO; SISTEMA IMPRESA | 372 | 2019-12-14 ⚠ | 2016-12-12 | 0/1 |  |  |  |
| G02E | CCNL per i dipendenti delle piccole e medie aziende dell'Informatica e dei Servizi Innovativi e della Comunic… | FEDERDAT; UNSIC; UNSICOOP; AEP | 369 | 2027-12-31 | 2024-12-04 | 0/1 |  |  |  |
| F08D | CCNL per i dipendenti da piccole e medie imprese e artigiane cooperative del comparto dell'edilizia | IMPRESA INDUSTRIA (ADERENTE CIU UNIONQUADRI); AIFECS; UNIMP… | 368 | 2029-05-31 | 2026-06-19 | 0/1 |  |  |  |
| H640 | CCNL per i dipendenti delle aziende operanti nel settore ICT (Information and Communication Technologies) | CIFA | 367 | 2024-06-20 ⚠ | 2021-07-21 | 0/2 |  |  |  |
| H05J | settore turismo e pubblici esercizi | UAI; CONFAE; UNIAP | 366 | 2019-12-31 ⚠ | 2016-04-07 | 0/1 |  |  |  |
| H01B | aziende del terziario e dei servizi | FEDARCOM; CIFA | 365 | 2012-04-30 ⚠ | 2009-04-16 | 0/1 |  |  |  |
| H03L | CCNL per i dipendenti da Aziende di Commercio, Grande distribuzione e Retail Marketing | FEDERDAT; UNSIC; UNSICOOP; AEP | 365 | 2027-07-31 | 2024-07-23 | 0/1 |  |  |  |
| E010 | CCNL per i dipendenti delle Aziende Artigiane Alimentari | FENAPI | 361 | 2021-06-30 ⚠ | 2019-07-16 | 0/1 |  |  |  |
| H01K | CCNL per i dipendenti delle micro, piccole e medie imprese del settore terziario, commercio e servizi | COSFIMP | 358 | 2027-12-31 | 2019-01-21 | 0/2 |  |  |  |
| K576 | CCNL per i dipendenti delle cooperative servizi di pulimento, di facchinaggio, disinfezione, sanificazione, d… | UNCI | 358 | 2023-10-31 ⚠ | 2021-06-30 | 0/1 |  |  |  |
| T154 | CCNL Social COOP | UCEI | 358 | 2028-12-31 | 2025-05-20 | 0/2 |  |  |  |
| C019 | PMI settore metalmeccanico ed istallazione impianti | ADE ITALIA; ADE ITALIA METALMECCANICA | 357 | 2013-08-31 ⚠ | 2009-09-02 | 0/1 |  |  |  |
| C032 | CCNL per i lavoratori dipendenti delle imprese artigiane dei settori metalmeccanica, installazione di impiant… | UNILAVORO PMI | 357 | 2031-09-24 | 2026-09-25 | 0/1 |  |  |  |
| I14G | CCNL per i dipendenti delle imprese esercenti attività prevalente nel settore autotrasporto, spedizione merci… | UNIMPRESA; UNIMPRESA Trasporti | 352 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| B016 | PMI, cooperative e aziende artigiane dei settori chimica, vetro, gomma e plastica | FEDARCOM; CIFA | 351 | 2009-11-30 ⚠ | 2005-11-30 | 0/1 |  |  |  |
| C058 | CCNL per le aziende metalmeccaniche private e di installazione impianti | UNILAVORO PMI | 345 | 2031-09-25 | 2026-09-25 | 0/1 |  |  |  |
| H687 | CCNL Aziende di Call Center | CONFLAVORO PMI | 345 | 2024-09-30 ⚠ | 2021-09-20 | 0/2 |  |  |  |
| E020 | CCNL per i dipendenti delle piccole e medie imprese del settore alimentare | CIFA | 340 | 2027-01-07 | 2024-01-08 | 0/1 |  |  |  |
| E034 | CCNL per i dipendenti delle imprese artigiane del settore alimentare e della panificazione | UNILAVORO PMI | 335 | 2031-09-24 | 2026-09-25 | 0/1 |  |  |  |
| E009 | ALIMENTARISTI: Artigiane (CICAS CEI CONFIMPRESA) | CICAS; CEI; CONFIMPRESA | 325 | 2009-04-30 ⚠ | 2010-06-14 | 0/2 |  |  |  |
| K585 | CCNL per il personale dipendente delle imprese del settore di pulizia, global service, servizi di facility ma… | AIFECS; UNIMPRESA; ASSIDAL; UNIAP | 318 | 2029-04-30 | 2026-05-04 | 0/1 |  |  |  |
| C067 | CCNL per gli addetti alla Piccola e Media Industria Metalmeccanica, Orafa e alla Installazione Impianti | CONFLAVORO PMI | 316 | 2026-01-31 ⚠ | 2023-01-25 | 0/6 |  |  |  |
| H448 | dipendenti degli studi professionali | FISAPI; CEPI; ASSIMEA; FENAILP | 312 | 2023-11-30 ⚠ | 2020-11-26 | 0/1 |  |  |  |
| H05I | imprese, anche cooperative, operanti nel settore turismo e pubblici esercizi | UNSIC; UNSICOOP; ANAP; CONFIMPRESEITALIA | 303 | 2018-01-31 ⚠ | 2016-01-27 | 0/1 |  |  |  |
| H061 | CCNL per i dirigenti delle aziende alberghiere | FEDERALBERGHI | 297 | 2028-12-31 | 2024-10-21 | 0/2 |  |  |  |
| T089 | OSPEDALI CLASSIFICATI, IRCCS E PRESIDI | ARIS | 297 | 2022-12-31 ⚠ | 2019-09-17 | 0/1 |  |  |  |
| HV50 | VIGILANZA PRIVATA E SERVIZI DI PORTIERATO | CIDAT | 296 | 2019-12-31 ⚠ | 2016-12-19 | 0/1 |  |  |  |
| H04B | CCNL per gli addetti delle micro, piccole e medie imprese, esercenti l'attività nel settore turismo e affini | FOR ITALY | 291 | 2018-06-30 ⚠ | 2016-02-22 | 0/2 |  |  |  |
| T037 | CCNL per il personale dipendente delle aziende e delle organizzazioni operanti nella Sanità Privata | UNIMPRESA; UNIMPRESA Federazione Nazionale Sanità e Welfare… | 290 | 2029-02-28 | 2026-03-31 | 0/1 |  |  |  |
| V91C | CCNL per il personale dipendente da confederazioni, federazioni, associazioni, partiti politici e loro enti c… | CNL | 290 | 2029-05-31 | 2026-06-01 | 0/1 |  |  |  |
| H05R | aziende del settore turismo e dei pubblici esercizi | FAPI; CESAC | 289 | 2020-03-30 ⚠ | 2017-04-05 | 0/1 |  |  |  |
| H537 | CCNL per i dipendenti delle imprese di Acconciatura, Estetica, Tatuaggio, Piercing e Centri Benessere | AIFECS; UNIMPRESA; ASSIDAL; UNIAP | 285 | 2029-06-30 | 2026-07-01 | 0/1 |  |  |  |
| T198 | CCNL per i dipendenti delle Imprese Sociali e degli Enti del terzo Settore | ADLI | 285 | 2027-03-07 | 2024-03-08 | 0/2 |  |  |  |
| C01U | PMI settore metalmeccanico ed istallazione impianti | SISTEMA IMPRESA | 278 | 2020-06-30 ⚠ | 2016-06-14 | 0/1 |  |  |  |
| F08R | CCNL per i dipendenti delle imprese artigiane edili ed affini | UNILAVORO PMI | 272 | 2031-09-24 | 2026-09-25 | 0/1 |  |  |  |
| HV42 | AGENZIE SICUREZZA SUSSIDIARIA NON ARMATA | CEPA; SI CEL; CEPA SERVIZI | 271 | 2015-08-07 ⚠ | 2013-12-03 | 0/1 |  |  |  |
| F210 | CCNL Progettazione, Lavorazione e Rifinitura di Interni, Esterni, Arredi e Restauro | CONFLAVORO PMI | 265 | 2027-03-31 | 2024-04-17 | 0/3 |  |  |  |
| G02F | Protocollo di intesa per la regolamentazione dei rapporti di lavoro di natura redazionale nei settori della c… | USPI | 264 | 2025-12-31 ⚠ | 2023-02-15 | 0/1 |  |  |  |
| H04Q | CCNL per le imprese della filiera turistico ricettiva in outsourcing | AISAT | 260 | 2024-12-31 ⚠ | 2021-08-06 | 0/1 |  |  |  |
| H03F | CCNL per i dipendenti da Aziende esercenti attività del Commercio, Turismo e Servizi | FEDIMPRESE; FEDERAZIENDE | 258 | 2028-12-16 | 2025-12-17 | 0/1 |  |  |  |
| H02L | CCNL per i dipendenti dei settori del Commercio, Terziario, Servizi e Pubblici Esercizi | CEPA A; ESAARCO; ANCORS; ONAPS | 257 | 2029-02-05 | 2026-02-06 | 0/1 |  |  |  |
| T054 | CCNL per la dirigenza medica della Fondazione Policlinico Universitario Agostino Gemelli" IRCCS" | Fondazione Policlinico Universitario Agostino Gemelli IRCCS | 254 | 2026-12-31 | 2025-12-10 | 0/1 |  |  |  |
| F01A | CCNL per i Dirigenti, Quadri, Impiegati, Operai ed altri lavoratori dipendenti della piccola, media industria… | CIU; ESAARCO; CEPA A; ESAARCO Artigianato; ESAARCO Costrutt… | 250 | 2021-04-08 ⚠ | 2018-04-09 | 0/1 |  |  |  |
| I396 | CCNL per il personale navigante sulle navi minori fino a 500 t.s.l. e per i naviganti imbarcati su navi veloc… | AIATP | 250 | 2026-12-31 | 2020-12-18 | 0/2 |  |  |  |
| H03Q | CCNL per i lavoratori dipendenti delle imprese, anche cooperative, operanti nel settore commercio, terziario… | UNSIC; UNSICOOP; CEPI | 248 | 2027-12-31 | 2024-12-01 | 0/1 |  |  |  |
| G330 | CCNL per il personale artistico, tecnico e amministrativo scritturato dai teatri nazionali, dai teatri di ril… | CONFIMITALIA | 247 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| H04S | CCNL settore Turismo - Pubblici esercizi, ristorazione collettiva e commerciale, alberghi, stabilimenti balne… | CONFIMITALIA | 244 | 2026-05-31 ⚠ | 2023-05-30 | 0/1 |  |  |  |
| GI31 | dipendenti delle scuderie cavalli da corsa al galoppo | UNAG; ASSOGALOPPO | 240 | 2010-02-28 ⚠ | 2007-05-21 | 0/1 |  |  |  |
| H685 | CCNL per il personale dipendente dei centri servizi | UNIMPRESA PROFESSIONI; AIFECS; UNIMPRESA; ASSIDAL; UNIAP | 240 | 2029-07-13 | 2026-07-14 | 0/1 |  |  |  |
| F08T | CCNL per i lavoratori impegnati nel settore di edilizia e affini | AIESIL | 238 | 2024-03-28 ⚠ | 2021-03-29 | 0/1 |  |  |  |
| H079 | CCNL per attività sport e salute, impianti sportivi, fitness, palestre e piscine | FMPI | 238 | 2023-12-31 ⚠ | 2021-05-19 | 0/1 |  |  |  |
| F152 | CCNL per i lavoratori dipendenti delle aziende dei settori del legno, arredamento, mobili, escavazione e lavo… | UNILAVORO PMI; SIFA; ANIFA | 237 | 2028-10-15 | 2025-10-15 | 0/1 |  |  |  |
| H01Y | CCNL per i lavoratori del settore Commercio, Terziario e Servizi | ALIM; CONFIAP; FENAILP; CESAC | 237 | 2025-12-31 ⚠ | 2024-05-29 | 0/1 |  |  |  |
| T255 | CCNL Scuola non Statale per il personale direttivo, docente, non docente delle istituzioni scolastiche parita… | FIINSEI; CONFIMPRESEITALIA | 237 | 2028-08-31 | 2025-10-28 | 0/1 |  |  |  |
| H44G | CCNL per i dipendenti degli studi professionali | UNILAVORO PMI | 236 | 2029-01-02 | 2024-06-04 | 0/1 |  |  |  |
| H04V | CCNL per i dipendenti del turismo e pubblici esercizi | AICAST IMPRESE ITALIA; ASSIMPRESEITALIA | 234 | 2026-10-31 ⚠ | 2023-10-31 | 0/1 |  |  |  |
| H44C | CCNL per i dipendenti degli Studi Professionali | FEDERDAT | 234 | 2029-04-30 | 2026-05-06 | 0/1 |  |  |  |
| I241 | CCNL per i dirigenti delle imprese di logistica, magazzini generali, terminal operators portuali, interportua… | ASSOLOGISTICA | 234 | 2028-12-31 | 2024-07-24 | 0/2 |  |  |  |
| C01J | dipendenti delle piccole e medie industrie metalmeccaniche e di installazione di impianti | CIU; ESAARCO; CEPA A; SAI; ESAARCO FER; ESAARCO ASSO PONTEG… | 232 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| V906 | CCNL per i lavoratori dipendenti dalle Industrie | FAPI; CESAC | 230 | 2020-05-31 ⚠ | 2017-06-01 | 0/1 |  |  |  |
| H800 | CCNL del settore Ristorazione | FIR Federazione Italiana Ristorazione; Confederazione Impre… | 226 | 2025-12-31 ⚠ | 2020-12-22 | 0/1 |  |  |  |
| K559 | imprese artigiane esercenti servizi di pulizia, disinfezione, disinfestazione, derattizzazione e sanificazione | CIU; ESAARCO; CEPA A; ESAARCO Artigianato; ESAARCO Federcoo… | 226 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| K552 | cooperative esercenti servizi di pulizia, facchinaggio, logistica, guardiania, igiene ambientale ed ausiliari… | CONFIMPRESEITALIA; CONFIMPRESE ARTIGIANATO; ACS | 225 | 2014-12-31 ⚠ | 2011-12-22 | 0/1 |  |  |  |
| H04W | CCNL settore turismo e pubblici esercizi | CONFSIN | 224 | 2027-05-31 | 2024-05-31 | 0/1 |  |  |  |
| C063 | CCNL per i dipendenti addetti alle piccole e medie imprese metalmeccaniche e di installazione di impianti | UNILAVORO PMI | 222 | 2031-09-24 | 2026-09-25 | 0/1 |  |  |  |
| C080 | CCNL per addetti all'industria Metalmeccanica privata e alla Installazione di Impianti ed alle Telecomunicazi… | ANAP; AEPI (AISP; ANCOT; ANDMI; ASSIDAL; ASS PRO COM; FEDER… | 222 | 2024-09-12 ⚠ | 2021-09-13 | 0/1 |  |  |  |
| T148 | CCNL per i dipendenti e soci delle cooperative sociali esercenti attività nel settore socio sanitario, assist… | ITALIA IMPRESA; UNFI | 222 | 2022-02-28 ⚠ | 2019-02-27 | 0/1 |  |  |  |
| T19F | CCNL per i dipendenti ed i soci lavoratori delle Associazioni Onlus, di volontariato, sportive, ricreative, c… | UNIMPRESA; UNIAP; UNIMPRESA Opere Sociali; ASSIDAL | 222 | 2027-10-31 | 2024-10-30 | 0/1 |  |  |  |
| H528 | Estetica, Acconciatori e Parrucchieri, in genere | CONFAR; CONFIPE | 219 | 2016-12-31 ⚠ | 2013-07-30 | 0/1 |  |  |  |
| T035 | personale dipendente delle strutture sanitarie private | CEPA A SANITA'; CEPA A; ESAARCO; FENAPI | 219 | 2024-01-26 ⚠ | 2021-01-27 | 0/1 |  |  |  |
| H447 | dipendenti degli studi professionali | ITALIA IMPRESA; ASSOCIAZIONE IMPRESE ITALIANE; ASSOCIAZIONE… | 218 | 2018-03-31 ⚠ | 2015-03-30 | 0/1 |  |  |  |
| V25A | CCNL per dirigenti, quadri, impiegati e operai dipendenti di Società ed Enti di Formazione | ANPIT; AIFES; UNICA; CONFIMPRENDITORI | 218 | 2026-12-31 | 2023-11-20 | 0/1 |  |  |  |
| H023 | aziende del commercio | CICAS; CEI; CONFIMPRESA | 215 | 2013-07-31 ⚠ | 2010-07-19 | 0/1 |  |  |  |
| E029 | imprese artigiane nel settore alimentari, panificazione ed affi | CESAC | 210 | 2013-07-14 ⚠ | 2010-07-15 | 0/1 |  |  |  |
| F089 | CCNL per i dipendenti da imprese edili ed affini | FEDERDAT | 210 | 2029-05-31 | 2026-05-11 | 0/1 |  |  |  |
| I135 | autotrasporto e spedizione merci | FEDIMPRESE | 209 | 2017-12-31 ⚠ | 2014-12-10 | 0/1 |  |  |  |
| E00L | CCNL per i dipendenti da aziende industriali alimentari | PMI ITALIA | 206 | 2026-06-01 ⚠ | 2022-06-14 | 0/1 |  |  |  |
| F084 | piccole e medie industrie edili e affini | CIU; ESAARCO; CEPA A; ESAARCO Artigianato; ESAARCO Costrutt… | 206 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| H122 | CCNL dipendenti delle farmacie private | CIU; ESAARCO; CEPA A; ESAARCO Sanità; ESAARCO Federcoop; SA… | 202 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| K554 | dipendenti delle PMI e i soci e dipendenti delle cooperative esercenti servizi di pulizia facchinaggio, igien… | COOPITALIANE; IMPRESA ITALIA; CONFSAAP; AECP; UPLA; CEPA A;… | 200 | 2017-05-31 ⚠ | 2014-05-28 | 0/1 |  |  |  |
| C01Z | aziende artigiane del settore metalmeccanico | FAPI | 197 | 2020-04-30 ⚠ | 2017-05-18 | 0/1 |  |  |  |
| I148 | AUTOTRASPORTO MERCI E LOGISTICA | MIDA | 195 | 2019-12-31 ⚠ | 2015-12-23 | 0/1 |  |  |  |
| K560 | aziende esercenti attività del settore "PULIZIE" nonché affini ed ausiliarie al settore del pulimento, della… | FEDIMPRESE | 193 | 2021-12-31 ⚠ | 2019-01-30 | 0/1 |  |  |  |
| T09H | CCNL per i lavoratori dipendenti delle aziende e delle cooperative esercenti attività non medica presso case… | FIDAP IMPRESE | 191 | 2027-12-31 | 2023-12-22 | 0/1 |  |  |  |
| I137 | CCNL per i dipendenti da aziende esercenti attività del settore dell'Autotrasporto e Spedizione Merci dell'ar… | ADLI; COOPITALIANE | 189 | 2023-12-31 ⚠ | 2019-05-29 | 0/1 |  |  |  |
| F067 | aziende artigiane del legno ed affini | CONFIMPRESEITALIA; CONFIMPRESE ARTIGIANATO; ACS | 188 | 2015-12-31 ⚠ | 2011-12-22 | 0/1 |  |  |  |
| H02G | CCNL per i dipendenti da aziende esercenti attività del settore "Commercio e Servizi" | FEDERAZIENDE | 180 | 2022-06-30 ⚠ | 2018-07-01 | 0/2 |  |  |  |
| H02X | CCNL Commercio, Terziario e Servizi | UCEI | 176 | 2028-12-31 | 2025-05-20 | 0/3 |  |  |  |
| I141 | trasporti, spedizione merci, logistica ed attività affini e/o ausiliarie | CONFIMPRESEITALIA; CONFIMPRESE ARTIGIANATO; ACS | 173 | 2021-04-06 ⚠ | 2018-03-06 | 0/1 |  |  |  |
| H02M | CCNL per il personale dipendente delle imprese, cooperative e consorzi che operano nei settori dei servizi, p… | AIIE; UNIFORMA; EDAFOS; CONFSAEI | 171 | 2025-12-31 ⚠ | 2022-09-05 | 0/1 |  |  |  |
| T24D | CCNL per il personale dipendente che opera presso le scuole private di lingua inglese e lingue moderne aderen… | AISLI; AIBSE | 171 | 2028-08-31 | 2025-10-15 | 0/1 |  |  |  |
| F01M | CCNL per i dipendenti delle piccole e medie imprese edili artigiane industriali e affini | CONFIMPRENDITORI | 170 | 2027-10-31 | 2024-09-27 | 0/1 |  |  |  |
| IC33 | CCNL per i dipendenti da aziende del Consorzio CO.PA.M. - CONSORZIO PARCHEGGI E MOBILITA' | CONSORZIO COPAM; CONFARTIGIANATO IMPRESE ROMA | 170 | 2022-12-31 ⚠ | 2018-12-20 | 0/1 |  |  |  |
| A101 | dirigenti dei consorzi di bonifica e di miglioramento fondiario | SNEBI | 169 | 2022-12-31 ⚠ | 2006-03-29 | 0/5 |  |  |  |
| V162 | dipendenti delle aziende, i soci lavoratori e i dipendenti delle cooperative e loro consorzi che svolgono att… | UNSIC; UNSICOOP; ASNALI | 168 | 2019-05-31 ⚠ | 2016-05-19 | 0/1 |  |  |  |
| A025 | CCNL per gli impiegati agricoli | CNL; Federazione Nazionale Agricoltura | 165 | 2021-07-04 ⚠ | 2019-07-05 | 0/1 |  |  |  |
| H02A | Micro e PMI del settore del commercio e affini | FOR ITALY; IMPRENDITORI&IMPRESE; SISTEMA INDUSTRIA DELL'ARE… | 165 | 2018-06-30 ⚠ | 2016-02-22 | 0/2 |  |  |  |
| K412 | CCNL per i lavoratori del settore Telecomunicazioni | VALITALIA PMI | 162 | 2027-02-26 | 2024-02-23 | 0/2 |  |  |  |
| I491 | dirigenti delle agenzie marittime raccomandatarie, agenzie aeree e mediatori marittimi | FEDERAGENTI | 161 | 2028-12-31 | 2014-10-31 | 0/6 |  |  |  |
| I14M | CCNL Logistica e Trasporti | UCEI | 160 | 2028-12-31 | 2025-05-20 | 0/2 |  |  |  |
| E030 | settore panificazione e alimentari per i dipendenti delle PMI commerciali, artigiane, industriali, cooperative | FEDARCOM; CIFA | 159 | 2014-05-31 ⚠ | 2011-06-01 | 0/1 |  |  |  |
| T19L | CCNL per i dipendenti delle associazioni e di altre organizzazioni del terzo settore | FIDAP IMPRESE | 156 | 2027-12-31 | 2023-12-22 | 0/1 |  |  |  |
| A009 | CCNL per gli operai agricoli e florovivaisti | CEPA A; ESAARCO; ONAPS; ANCORS | 155 | 2029-06-30 | 2026-06-01 | 0/1 |  |  |  |
| H01E | Micro e PMI del settore del commercio e terziario | CONFIMPRESEITALIA; ASSEOPE; CONFAE | 155 | 2021-04-06 ⚠ | 2018-03-06 | 0/1 |  |  |  |
| H05Q | turistico e alberghiero | FEDERIMPRESEITALIA | 155 | 2019-12-31 ⚠ | 2016-09-30 | 0/1 |  |  |  |
| C054 | CCNL per Metalmeccanica | FEDERPARTITEIVA | 154 | 2023-09-30 ⚠ | 2021-01-08 | 0/2 |  |  |  |
| C01H | CCNL per i dipendenti delle PMI del settore metalmeccanico | FEDERIMPRESEITALIA | 152 | 2027-04-20 | 2015-01-14 | 0/3 |  |  |  |
| K562 | CCNL per i dipendenti da aziende esercenti attività del settore e per i dipendenti e soci lavoratori da coope… | ADLI; COOPITALIANE | 152 | 2023-12-31 ⚠ | 2019-05-29 | 0/1 |  |  |  |
| H47D | CCNL per i dipendenti del settore studi professionali e agenzie di assicurazioni | FIDAP IMPRESE | 151 | 2027-12-31 | 2023-12-22 | 0/1 |  |  |  |
| H03Z | CCNL per i dipendenti del Terziario, Commercio, Distribuzione e Servizi | UNIMPRESA; UNIMPRESA Commercio Turismo e Servizi | 150 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| V715 | lavoratori dipendenti delle aziende e cooperative esercenti attività del settore commercio, teraziario, servi… | NORD INDUSTRIALE; CONFIMI; FASPI | 150 | 2019-07-31 ⚠ | 2016-07-21 | 0/1 |  |  |  |
| IB22 | CCNL per i lavoratori delle imprese esercenti attività cimiteriali e servizi funebri aderenti all'associazion… | FMPI | 148 | 2026-12-31 | 2023-11-23 | 0/2 |  |  |  |
| K595 | CCNL per i soci e i dipendenti delle cooperative esercenti servizi di rifacimento camere, pulizie, facchinagg… | UNICOOP | 148 | 2029-03-01 | 2018-05-28 | 0/3 |  |  |  |
| T150 | CCNL per i dipendenti delle micro, piccole e medie imprese e per i dipendenti e soci lavoratori delle coopera… | COOPERATIVE ITALIANE; ATECA; ANEAS; ASSOPRO | 147 | 2026-06-30 ⚠ | 2023-07-01 | 0/1 |  |  |  |
| H16B | CCNL per i dipendenti delle aziende del terziario, commercio, pubblici esercizi e turismo | UNILAVORO PMI; FUTURO IMPRESA | 146 | 2030-01-27 | 2025-01-27 | 0/1 |  |  |  |
| H453 | dipendenti studi odontoiatrici | CIU; ESAARCO; CEPA A; ESAARCO Federcoop; ESAARCO Servizi e… | 145 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| F150 | CCNL Settore Edile | UNIONE; FDP ITALIA | 144 | 2024-11-01 ⚠ | 2021-11-30 | 0/1 |  |  |  |
| V754 | CCNL Moda artigianato - Pelletteria, Calzaturiero, Tessile e Abbigliamento ed Affini, Chimica e Ceramica | CNL | 144 | 2023-12-31 ⚠ | 2021-07-08 | 0/2 |  |  |  |
| V970 | CCNL per i lavoratori dipendenti delle aziende in rete di impresa | CEPA A; ESAARCO; ESAARCO Reti di Impresa | 143 | 2022-05-07 ⚠ | 2019-05-08 | 0/1 |  |  |  |
| F083 | imprese edili e affini | CIU; ESAARCO; CEPA A; ESAARCO Artigianato; ESAARCO Costrutt… | 142 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| I155 | TRASPORTO E LOGISTICA | ITALIA IMPRESA; ASSOCIAZIONE IMPRESE ITALIANE; AIVA SGSL; F… | 142 | 2017-12-31 ⚠ | 2014-12-22 | 0/2 |  |  |  |
| T098 | CASE DI CURA PRIVATE E CENTRI DI RIABILITAZIONE: personale non medico | CONFIMPRENDITORI | 141 | 2018-07-05 ⚠ | 2015-07-02 | 0/2 |  |  |  |
| B014 | CCNL per i dipendenti delle aziende piccole e medie imprese (PMI), delle società cooperative e delle aziende… | CEPA A CHIMICA; CEPA A; ESAARCO; FENAPI | 140 | 2024-01-26 ⚠ | 2021-01-27 | 0/1 |  |  |  |
| F087 | imprese edili e affini | CONFIMPRENDITORI | 140 | 2018-07-05 ⚠ | 2015-07-02 | 0/2 |  |  |  |
| H161 | CCNL per i dipendenti delle aziende operanti nei settori del commercio, terziario e servizi | UNILAVORO PMI | 140 | 2027-06-30 | 2022-06-15 | 0/1 |  |  |  |
| T27A | CCNL per il personale direttivo - docente - non docente delle istituzioni di alta cultura, università ed acca… | FIINSEI; CONFIMPRESEITALIA | 139 | 2028-08-31 | 2025-10-28 | 0/1 |  |  |  |
| H048 | micro, piccole e medie imprese esercenti l’attività nel settore del turismo | CONFIMPRESEITALIA; ASSEOPE; CONFAE | 138 | 2021-04-06 ⚠ | 2018-03-06 | 0/1 |  |  |  |
| H472 | CCNL per i dipendenti di Professionisti non ordinistici di cui alla L. n. 4/2013 e di S.T.P. disciplinate dal… | LAIT Cert; LAIT; CONFTERZIARIO; AIESIL | 138 | 2021-12-31 ⚠ | 2019-02-25 | 0/1 |  |  |  |
| T19B | CCNL disciplinante i rapporti di lavoro subordinato posti in essere nel settore No Profit da imprese sociali,… | UNSIC; UNSICOOP | 138 | 2020-07-31 ⚠ | 2017-07-27 | 0/1 |  |  |  |
| C201 | CCNL per dirigenti, quadri, impiegati e operai dipendenti da aziende che producono, installano o gestiscono m… | ASSOFRIGORISTI; ANPIT | 137 | 2023-06-30 ⚠ | 2020-06-30 | 0/2 |  |  |  |
| C01Q | aziende artigiane del settore metalmeccanico | MIDA | 136 | 2019-12-31 ⚠ | 2015-12-21 | 0/1 |  |  |  |
| C01M | imprese settore metalmeccanico ed istallazione impianti | ESAARCO; CEPA A; CEPA A Industria; SAI; FER; ASSO PONTEGGI | 135 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| H03Y | Commercio, Terziario, Distribuzione Servizi, Pubblici Esercizi e Turismo | ERSAF | 135 | 2024-02-01 ⚠ | 2021-01-21 | 0/1 |  |  |  |
| F065 | aziende artigiane del legno ed affini | CAPIMED; FENAPI | 134 | 2021-06-30 ⚠ | 2019-07-16 | 0/1 |  |  |  |
| H422 | CCNL per i professionisti non organizzati in ordini o collegi, per i dipendenti di studi di professionisti e… | ASSO PMI | 134 | 2026-10-23 ⚠ | 2023-10-23 | 0/1 |  |  |  |
| E01D | CCNL per i dipendenti delle piccole e medie industrie del settore alimentare | UNILAVORO PMI | 133 | 2031-09-24 | 2026-09-25 | 0/1 |  |  |  |
| F08W | CCNL per i dipendenti delle imprese edili artigiane e delle piccole e medie imprese industriali edili e affini | CONFIMI INDUSTRIA EDILIZIA; FEDERCEPICOSTRUZIONI; FEDERTERZ… | 132 | 2026-12-31 | 2022-07-20 | 0/3 |  |  |  |
| E077 | cooperative eserceni attività di pesca marittima, maricoltura, acquacoltura e vallicoltura | CIU; ESAARCO; CEPA A; ESAARCO Pesca; ESAARCO Federcoop; SAI… | 130 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| H05L | CCNL per i dipendenti da Aziende esercenti attività del Turismo, Agenzie di Viaggio e Servizi | FEDIMPRESE | 128 | 2022-07-31 ⚠ | 2019-07-25 | 0/1 |  |  |  |
| H44F | CCNL per i dipendenti da studi professionali | UNIMPRESA; UNIAP | 128 | 2027-03-31 | 2024-04-01 | 0/1 |  |  |  |
| H01O | CCNL per i dipendenti del terziario, del commercio e dei servizi | CONFIMPRESEITALIA; VALITALIA PMI; UNCI; ITALPMI; FEDERAZION… | 126 | 2028-04-30 | 2025-04-28 | 0/2 |  |  |  |
| D022 | TESSILI ABBIGLIAMENTO: Lavorazioni conto terzi a facon | AMPI; FEAPI; FEAGRI | 124 | 2015-09-14 ⚠ | 2012-09-15 | 0/1 |  |  |  |
| H04E | CCNL Micro, Piccole e Medie Imprese esercenti l'attività nel settore del Turismo - Stabilimenti Balneari | CONFIMPRESEITALIA; CONFIMPRESEITALIA FEDERAZIONE BALNEARI;… | 123 | 2021-12-31 ⚠ | 2018-11-29 | 0/1 |  |  |  |
| H059 | aziende con più di 14 dipendenti, associate all'UCICT, ed esercenti l'attività nel turismo e nei pubblici ese… | CNAI; UCICT | 123 | 2018-04-30 ⚠ | 2015-04-21 | 0/1 |  |  |  |
| B01E | CCNL per i lavoratori dipendenti delle imprese di Chimica, conciaria, materie plastiche, gomma, vetro, cerami… | ADLI; COOPITALIANE | 121 | 2023-12-31 ⚠ | 2019-05-29 | 0/1 |  |  |  |
| C01N | CCNL per i dipendenti da aziende esercenti attività del settore METALMECCANICI per i lavoratori dipendenti de… | FEDIMPRESE | 121 | 2022-07-31 ⚠ | 2019-08-01 | 0/1 |  |  |  |
| G02H | CCNL per i dipendenti dalle piccole e medie imprese, imprese artigiane di produzione multimediale, grafica e… | UNIMPRESA; UNIAP; ASSIDAL | 121 | 2028-03-31 | 2025-04-01 | 0/1 |  |  |  |
| E011 | Aziende Artigiane Alimentari (CEPA-CONFIMPRESEITALIA-USAE) | CEPA; CONFIMPRESEITALIA | 119 | 2014-03-01 ⚠ | 2011-01-28 | 0/1 |  |  |  |
| H01T | aziende del commercio e dei servizi | FEDIMPRESE | 119 | 2022-07-31 ⚠ | 2019-07-25 | 0/1 |  |  |  |
| F08F | Imprese artigiane del settore edile | FAPI | 118 | 2020-04-30 ⚠ | 2017-05-18 | 0/1 |  |  |  |
| T264 | CCNL per il personale direttivo, docente, educativo, amministrativo, tecnico ed ausiliario della Scuola non S… | UNILAVORO PMI; UNIPEL | 118 | 2031-09-24 | 2026-09-25 | 0/1 |  |  |  |
| V167 | CCNL per i dipendenti da Aziende esercenti attività dell'Artigianato e Piccole e Medie Industrie | FEDIMPRESE; FEDERAZIENDE | 118 | 2029-12-31 | 2022-05-30 | 0/2 |  |  |  |
| D029 | aziende industriali del settore del tessile abbigliamento moda | ESAARCO; CEPA A; ESAARCO Servizi e Terziario; CEPA A Federc… | 117 | 2019-10-05 ⚠ | 2017-10-05 | 0/1 |  |  |  |
| D0M8 | CCNL per i lavoratori della piccola e media industria della lavanderia, pulitura a secco, tintoria, stireria,… | ITALIA IMPRESA; UNFI | 117 | 2022-02-28 ⚠ | 2019-02-28 | 0/1 |  |  |  |
| H026 | aziende del commercio | FAPI; CESAC | 117 | 2020-03-30 ⚠ | 2017-04-05 | 0/1 |  |  |  |
| I160 | CCNL per i dipendenti dei settori logistica, trasporto merci, spedizioni, della distribuzione e dei servizi l… | CEPA A; ESAARCO; ANCORS; ONAPS | 117 | 2029-02-05 | 2026-02-06 | 0/1 |  |  |  |
| K580 | lavoratori dipendenti del settore pulizie | FEDERSICUREZZA ITALIA; CONFINNOVA | 117 | 2021-04-30 ⚠ | 2017-05-30 | 0/1 |  |  |  |
| H02Y | CCNL per commercio, distribuzione, servizi, turismo e pubblici esercizi | FEDERPARTITEIVA | 116 | 2023-09-30 ⚠ | 2021-06-21 | 0/2 |  |  |  |
| HV53 | CCNL per i dipendenti da Istituti e Imprese di vigilanza privata e servizi fiduciari | UNIMPRESA; UNIMPRESAPOL; UNIAP; ASSIDAL | 114 | 2027-12-31 | 2024-12-17 | 0/1 |  |  |  |
| K575 | CCNL settore Multiservizi | FDP ITALIA; UNIONE | 113 | 2023-02-01 ⚠ | 2020-02-20 | 0/1 |  |  |  |
| K596 | CCNL per i dipendenti da aziende esercenti attività del settore di Facility Management, Multiservizi, Pulizie… | FEDIMPRESE | 113 | 2028-06-24 | 2023-04-18 | 0/2 |  |  |  |
| C052 | CCNL per i lavoratori e impiegati delle imprese che svolgono attività nel settore Metalmeccanico industria | ATECA; ANEAS; ASSO PRO | 112 | 2022-10-03 ⚠ | 2019-10-03 | 0/1 |  |  |  |
| G014 | CCNL per i dipendenti delle aziende grafiche, editoriali incluse le multimediali | UNIMPRESA; UNIMPRESA INDUSTRIA; UNIAP; ASSIDAL | 112 | 2028-04-30 | 2025-04-30 | 0/1 |  |  |  |
| H44K | CCNL per i dipendenti degli Studi Professionali | CIFA; UNPI CIFA | 112 | 2025-04-30 ⚠ | 2022-05-04 | 0/1 |  |  |  |
| H165 | CCNL Commercio, Terziario, Distribuzione, Servizi, Pubblici Esercizi e Turismo | CEPA A; CEPA A Commercio; CEPA A Turismo; ESAARCO Terziario… | 111 | 2026-04-30 ⚠ | 2023-04-24 | 0/1 |  |  |  |
| K51E | CCNL per i lavoratori ed impiegati delle imprese operanti nel settore dei servizi di pulizia, multiservizi e… | FMPI; ARCO e PMI | 111 | 2025-09-19 ⚠ | 2022-09-20 | 0/1 |  |  |  |
| H47F | CCNL per gli Studi Professionali, Centri elaborazione dati, Consulenti Tributari e Tributaristi | CONFIMITALIA | 109 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| H02Q | CCNL per i dipendenti delle PMI operanti nel commercio, servizi e terziario | FEDERSICUREZZA ITALIA; ANEAS; ATECA | 107 | 2027-11-01 | 2024-10-30 | 0/1 |  |  |  |
| F08P | CCNL per i dipendenti delle imprese edili artigiane e delle piccole e medie imprese industriali edili ed affi… | CEPI; ASSIMPRESA; CONFASSIMPRESA; ASSIMEA | 106 | 2022-02-10 ⚠ | 2019-02-11 | 0/1 |  |  |  |
| H01R | aziende, piccole e medie imprese del commercio, dei servizi e del terziario | CEPI UCI; ANIAC | 105 | 2017-09-30 ⚠ | 2014-10-07 | 0/1 |  |  |  |
| G035 | CCNL per la regolamentazione dei rapporti di lavoro di natura giornalistica nelle testate periodiche di infor… | ANSO; FISC | 104 | 2027-12-31 | 2024-12-11 | 0/1 |  |  |  |
| T093 | AZIENDE SANITARIE PRIVATE, ALTRE STRUTTURE RESIDENZIALI, ASSISTENZIALI, SOCIO-ASSISTENZIALI, COOP. SOCIO-SANI… | CEPA A; CEPA SANITA'; ESAARCO | 104 | 2018-10-06 ⚠ | 2015-10-07 | 0/1 |  |  |  |
| H04H | CCNL per i dipendenti del settore turismo, pubblici esercizi e sale bingo | CONFIAP | 103 | 2022-07-26 ⚠ | 2019-07-26 | 0/1 |  |  |  |
| T275 | CCNL per i dipendenti dagli Enti di formazione professionale | PMI ITALIA ; PMI ITALIA PROFESSIONI ; OISEI | 102 | 2029-03-26 | 2025-03-26 | 0/1 |  |  |  |
| G051 | CCNL Dirigenti Giornali Quotidiani | FIEG | 101 | 2018-09-30 ⚠ | 2005-03-31 | 0/3 |  |  |  |
| H04P | CCNL per i dipendenti da aziende dei settori Turismo, Pubblici Esercizi, Ristorazione Collettiva e Commerciale | UCEI | 101 | 2028-12-31 | 2025-05-20 | 0/2 |  |  |  |
| I14L | CCNL per la distribuzione delle merci, servizi postali privati ed il delivery dell'ultimo miglio | CONFIMPRENDITORI; ASSOPOSTALE | 97 | 2028-09-16 | 2025-09-17 | 0/1 |  |  |  |
| T040 | comparto privato sanitario e sociosanitario | CONFIMPRESE ITALIA | 96 | 2025-01-31 ⚠ | 2022-03-16 | 0/2 |  |  |  |
| B372 | CCNL per i lavoratori dell'industria della Gomma e della Plastica | CONFLAVORO PMI | 95 | 2026-08-31 ⚠ | 2023-09-18 | 0/3 |  |  |  |
| V851 | dipendenti di aziende artigiane e del settore industria: lavanderie e stirerie, lavorazione del legno per la… | FEDERAZIENDE | 95 | 2016-09-30 ⚠ | 2012-10-01 | 0/1 |  |  |  |
| F200 | CCNL per le imprese di installazione e manutenzione piscine | CONFLAVORO PMI; ACQUANET CONFLAVORO | 94 | 2026-01-31 ⚠ | 2023-01-20 | 0/2 |  |  |  |
| HV57 | CCNL Vigilanza Privata e Servizi Fiduciari | CONFIMITALIA | 94 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| HV5B | CCNL Istituti ed aziende del settore vigilanza privata e servizi fiduciari | VALITALIA PMI; UNCI; ITALPMI; CONFIMPRESEITALIA; ASSOESERCE… | 94 | 2027-11-30 | 2024-11-21 | 0/4 |  |  |  |
| B01A | PMI, cooperative e aziende artigiane del settore chimica e affini | CEPA A CHIMICA; CEPA A; ESAARCO; FENAPI | 93 | 2024-01-26 ⚠ | 2021-01-27 | 0/1 |  |  |  |
| F046 | imprese artigiane del settore escavazione e lavorazione dei materiali lapidei | USAE FNEL; FNPSL; CONFIMPRESEITALIA; CONF EURO PA; CILA; PM… | 91 | 2014-03-29 ⚠ | 2010-03-27 | 0/1 |  |  |  |
| H160 | CCNL INTERSETTORIALE - Commercio, Terziario, Distribuzione, Servizi, Pubblici Esercizi e Turismo | CNL | 91 | 2025-06-30 ⚠ | 2021-07-08 | 0/3 |  |  |  |
| V926 | CCNL per i lavoratori dipendenti delle Organizzazioni Sindacali Nazionali e Territoriali, di rappresentanza e… | CONFEURO; ANDI ITALIA | 90 | 2028-06-30 | 2025-08-04 | 0/1 |  |  |  |
| C05B | CCNL per i dipendenti di aziende del settore Metalmeccanica Industria | FENIMPRESE | 89 | 2026-06-30 ⚠ | 2023-07-18 | 0/1 |  |  |  |
| T19P | CCNL per i dipendenti delle associazioni ed altre organizzazioni del terzo settore | ITALPMI | 89 | 2026-01-24 ⚠ | 2023-01-24 | 0/1 |  |  |  |
| T246 | scuole paritarie | ASPA | 88 | 2017-09-18 ⚠ | 2013-11-28 | 0/1 |  |  |  |
| T263 | CCNL per il personale direttivo, docente, educativo, amministrativo, tecnico ed ausiliario della Scuola non S… | AIFECS; UNIMPRESA; ASSIDAL; UNIAP | 88 | 2029-04-30 | 2026-05-04 | 0/1 |  |  |  |
| H04T | CCNL settore Turismo: pubblici esercizi, ristorazione collettiva e commerciale; alberghi; stabilimenti balnea… | UAI; SEI CONFIMPRESA | 86 | 2026-05-31 ⚠ | 2023-06-07 | 0/4 |  |  |  |
| H405 | CCNL per i dipendenti delle aziende e studi di amministrazione condominiale e/o di servizi integrati alla pro… | CNL; Federazione Nazionale Amministratori Condomini CNL | 86 | 2029-05-31 | 2026-06-01 | 0/1 |  |  |  |
| F03A | PMI del settore cemento, calce, gesso | USAE FNLE; FNPSL; CONFIMPRESEITALIA; CONF EURO PA; CILA; PM… | 85 | 2014-03-27 ⚠ | 2010-03-27 | 0/1 |  |  |  |
| T24C | CCNL per i dipendenti dagli istituti scolastici gestiti da enti privati | CNL; Federazione Nazionale Scuola Privata | 85 | 2021-07-04 ⚠ | 2019-07-05 | 0/1 |  |  |  |
| H07B | CCNL per attività Sport e Salute, Impianti Sportivi, Fitness, Palestre e Piscine | FMPI | 84 | 2024-12-13 ⚠ | 2021-12-13 | 0/1 |  |  |  |
| E00G | CCNL per i dipendenti da aziende artigiane del comparto alimentare ed agroalimentare | CEPA A; ESAARCO; CNE CIU | 83 | 2021-10-23 ⚠ | 2018-10-24 | 0/1 |  |  |  |
| F08L | imprese edili e affini | FOR ITALY | 83 | 2021-01-31 ⚠ | 2018-01-25 | 0/1 |  |  |  |
| H049 | turismo e servizi turistici | CAPIMED; FENAILP | 82 | 2013-12-31 ⚠ | 2011-11-09 | 0/1 |  |  |  |
| H060 | aziende del settore turismo | CONFTERZIARIO; ALAR | 82 | 2008-07-31 ⚠ | 2004-07-24 | 0/1 |  |  |  |
| E07C | CCNL per il personale dipendente imbarcato su natanti di cooperative di pesca marittima | CNL | 81 | 2021-07-04 ⚠ | 2019-07-05 | 0/1 |  |  |  |
| F02B | aziende artigiane, PMI, cooperative dei laterizi e manufatti in cemento | CONFIMPRESEITALIA; CONFIMPRESE EDILIZIA; ACS | 80 | 2014-03-31 ⚠ | 2011-12-22 | 0/1 |  |  |  |
| F01V | CCNL per i dipendenti delle PMI e Imprese ARTIGIANE del settore edilizia ed affini | CONFIMPRESA | 79 | 2024-04-30 ⚠ | 2021-04-02 | 0/1 |  |  |  |
| A211 | CCNL per i dirigenti e i direttori quadri delle organizzazioni degli allevatori, consorzi ed enti zootecnici | AIA | 76 | 2024-12-31 ⚠ | 2021-11-23 | 0/1 |  |  |  |
| H167 | CCNL per i dipendenti da aziende esercenti attività del Commercio, Turismo e Servizi | CONFIMITALIA; CONFSAAU | 75 | 2027-01-30 | 2024-01-31 | 0/1 |  |  |  |
| H03V | commercio e terziario | UAI; CONFAE | 74 | 2019-12-31 ⚠ | 2016-12-22 | 0/1 |  |  |  |
| H076 | CCNL per il personale dipendente da imprese, enti e associazioni del settore sportivo e del benessere | CNL | 74 | 2029-02-11 | 2026-03-05 | 0/1 |  |  |  |
| T19G | CCNL per i dipendenti delle Associazioni ed altre Organizzazioni del Terzo Settore | CNL; FEDERAZIONE NAZIONALE TERZO SETTORE CNL | 74 | 2029-05-31 | 2026-06-01 | 0/1 |  |  |  |
| D02B | CCNL del settore Calzaturiero e Tessile | PMI ITALIA; UNIFORMA; EDAFOS | 73 | 2027-12-31 | 2023-12-18 | 0/1 |  |  |  |
| T09F | CCNL per il personale non medico dipendente da case di cura private laiche e religiose e da centri di riabili… | CNL; Federazione Nazionale per il Sociale | 73 | 2021-07-04 ⚠ | 2019-07-05 | 0/1 |  |  |  |
| V902 | CCNL per i dipendenti delle aziende artigiane | FEDERDAT | 73 | 2029-04-30 | 2026-05-06 | 0/1 |  |  |  |
| H02V | CCNL per i dipendenti del settore terziario, commercio e servizi alle imprese | CONAPI | 72 | 2023-05-31 ⚠ | 2020-06-01 | 0/1 |  |  |  |
| F047 | imprese artigiane del settore escavazione e lavorazione dei materiali lapidei | CONFIMPRESEITALIA; CONFIMPRESE EDILIZIA; ACS | 71 | 2015-12-29 ⚠ | 2011-12-22 | 0/1 |  |  |  |
| D0M1 | aziende artigiane di lavanderie, tintorie e affini | CONFIMPRESEITALIA; CONFIMPRESE ARTIGIANATO; ACS | 70 | 2015-12-31 ⚠ | 2011-12-22 | 0/1 |  |  |  |
| F154 | CCNL per gli addetti del settore edile e attività affini | PMI ITALIA; PMI ITALIA Professioni APIP; NORD INDUSTRIALE | 70 | 2028-12-31 | 2024-11-13 | 0/1 |  |  |  |
| C055 | CCNL Meccanotronica | UCEI | 69 | 2028-12-31 | 2025-05-20 | 0/2 |  |  |  |
| H03I | CCNL per i dipendenti di aziende che operano nel settore Commerciale e dei Servizi, Terziario e Turismo | CONFIMPRENDITORI | 69 | 2027-10-31 | 2024-10-04 | 0/1 |  |  |  |
| V899 | CCNL per i dipendenti di aziende artigiane e del settore industria: lavanderie e stirerie, lavorazione del le… | FEDERIMPRESE | 69 | 2021-11-30 ⚠ | 2018-11-27 | 0/1 |  |  |  |
| A143 | dipendenti dei consorzi agrari | CIU; ESAARCO; ESAARCO Federcoop; ESAARCO Agricoltura; ESAAR… | 68 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| C065 | CCNL per i dipendenti delle Piccole e Medie Imprese metalmeccaniche e di installazione di impianti | CNL | 68 | 2025-06-30 ⚠ | 2021-07-12 | 0/3 |  |  |  |
| E00C | imprese del settore agroalimentare e attività affini | FOR ITALY; AIC; FAGRI; ASSOTEC FAGRI; IMPRENDITORI&IMPRESE | 68 | 2019-07-31 ⚠ | 2016-07-21 | 0/1 |  |  |  |
| F01W | PMI del settore edile e affini | ERSAF | 68 | 2022-04-29 ⚠ | 2020-04-22 | 0/1 |  |  |  |
| V905 | addetti delle imprese operanti nel settore Manifatturiero, produzione e fabbricazione di beni | FOR ITALY | 68 | 2019-12-31 ⚠ | 2017-02-09 | 0/1 |  |  |  |
| C056 | CCNL per i lavoratori addetti all'industria metalmeccanica privata e alla installazione di impianti | FDP ITALIA; UNIONE | 67 | 2025-02-01 ⚠ | 2022-01-26 | 0/1 |  |  |  |
| F086 | PMI edili ed affini | ANAP; ALIM | 67 | 2015-12-31 ⚠ | 2015-07-02 | 0/2 |  |  |  |
| T09B | CCNL per il personale non medico della sanità privata, delle cooperative sociali e delle strutture operanti n… | FMPI | 67 | 2028-10-31 | 2026-07-08 | 0/1 |  |  |  |
| H03X | terziario | FOR ITALY | 66 | 2020-06-30 ⚠ | 2017-04-20 | 0/2 |  |  |  |
| K51F | CCNL per i lavoratori ed impiegati delle imprese operanti nel settore dei servizi di pulizia, multiservizi e… | CONAPI | 66 | 2026-12-31 | 2023-06-19 | 0/2 |  |  |  |
| H050 | micro, piccole e medie imprese, esercenti l'attività nel settore turismo | ITALIA TURISMO CIDEC; CIDEC | 65 | 2013-09-30 ⚠ | 2010-09-22 | 0/1 |  |  |  |
| H05G | settore Pubblici Esercizi - Operatori Turistici - Strutture Ricettive - Operatori Artistici - Assistenti alla… | CONFIMPRENDITORI | 65 | 2018-03-08 ⚠ | 2015-03-05 | 0/2 |  |  |  |
| H05A | CCNL per i dipendenti delle aziende, i soci lavoratori e i dipendenti delle cooperative e loro consorzi che s… | COOPERATIVE ITALIANE; ANEAS; ATECA | 64 | 2027-07-01 | 2024-07-02 | 0/1 |  |  |  |
| H525 | Aziende Artigiane di Parrucchieri, Barbieri ed Estetica | CAPIMED; FENAPI | 64 | 2021-06-30 ⚠ | 2019-07-16 | 0/1 |  |  |  |
| T09G | CCNL per i medici dipendenti dalle case di cura private laiche e religiose e da centri di riabilitazione | CNL; Federazione Nazionale Sanità | 64 | 2021-07-04 ⚠ | 2019-07-05 | 0/1 |  |  |  |
| T144 | CCNL per il personale dipendente, quadri, dirigenti e ricercatori, delle aziende e delle organizzazioni opera… | UNIMPRESA; UNIMPRESA Sanità e Welfare; UNIMPRESA FEDERAMBUL… | 64 | 2029-01-31 | 2026-01-31 | 0/1 |  |  |  |
| D02D | CCNL Moda Artigianato per gli addetti della Pelletteria, Calzaturiero, Tessile, Abbigliamento e affini | ANAP; ALIM; VALITALIA PMI | 63 | 2026-09-30 ⚠ | 2023-09-20 | 0/1 |  |  |  |
| H01U | CCNL per i dipendenti da Aziende esercenti attività del settore e per i dipendenti e soci lavoratori da coope… | ADLI | 63 | 2025-12-31 ⚠ | 2022-04-29 | 0/1 |  |  |  |
| F049 | imprese artigiane del settore escavazione e lavorazione dei materiali lapidei | CEPA A; CEPA A COSTRUTTORI EDILI E AFFINI; CILA; LUCI | 62 | 2016-03-25 ⚠ | 2013-03-26 | 0/1 |  |  |  |
| H686 | CCNL Letturisti Acqua, Gas e Energia Elettrica | CONFLAVORO PMI | 62 | 2025-05-31 ⚠ | 2022-06-03 | 0/2 |  |  |  |
| J352 | CCNL per i dirigenti dipendenti da Equitalia spa, Riscossione Sicilia spa e Società partecipate | EQUITALIA SPA; RISCOSSIONE SICILIA SPA | 62 | 2010-12-31 ⚠ | 2008-12-19 | 0/1 |  |  |  |
| T272 | cooperative esercenti servizi all'infanzia negli asili nido o nelle ludoteche | UNCI | 62 | 2012-06-30 ⚠ | 2008-06-25 | 0/1 |  |  |  |
| B126 | PMI, cooperative e aziende artigiane del settore ceramica | CEPA A CHIMICA; CEPA A; ESAARCO; FENAPI | 61 | 2024-01-26 ⚠ | 2021-01-27 | 0/1 |  |  |  |
| E082 | CCNL per i dipendenti delle imprese e delle cooperative del settore pesca ed attività connesse | COOPITALIANE; IMPRESA ITALIA; ASOSA | 61 | 2024-05-31 ⚠ | 2021-06-01 | 0/1 |  |  |  |
| H50R | CCNL Colf e Badanti per i dipendenti da aziende e per i dipendenti e soci lavoratori da cooperative | COOPITALIANE; ADLI | 60 | 2024-12-31 ⚠ | 2020-02-10 | 0/1 |  |  |  |
| T27C | CCNL per il personale direttivo, docente, educativo, amministrativo, tecnico ed ausiliario occupato nelle scu… | ANAP; EUROIMPRESE ALBA | 60 | 2022-11-03 ⚠ | 2019-11-04 | 0/1 |  |  |  |
| E01F | CCNL Alimentaristi | UCEI | 59 | 2028-12-31 | 2025-05-20 | 0/2 |  |  |  |
| H02T | CCNL settore Commercio, Terziario e Servizi | UNIONE; FDP ITALIA | 59 | 2023-02-01 ⚠ | 2020-02-03 | 0/1 |  |  |  |
| H52A | CCNL Bellezza e benessere | UCEI | 59 | 2028-12-31 | 2025-05-20 | 0/1 |  |  |  |
| H52B | CCNL per i dipendenti di aziende artigiane di parrucchieri, barbieri ed estetisti | AICAST; ASSIMPRESE ITALIA; ATECA; ANEAS; ASSO PRO | 59 | 2025-03-30 ⚠ | 2021-03-29 | 0/1 |  |  |  |
| IC54 | CCNL per le imprese professionali di trasporto viaggiatori a capitale privato che esercitano la loro esclusiv… | SISTEMA TRASPORTI; SISTEMA IMPRESA | 59 | 2023-12-31 ⚠ | 2021-04-22 | 0/1 |  |  |  |
| C062 | CCNL per i lavoratori delle piccole e medie industrie metalmeccaniche | ALIM; CONFIAP; FENAPI; CONFIMPRENDITORI | 58 | 2025-12-31 ⚠ | 2022-06-16 | 0/2 |  |  |  |
| HV22 | CCNL addetti Guardiania e Portierato | SIDA | 58 | 2022-03-31 ⚠ | 2018-04-11 | 0/2 |  |  |  |
| HV31 | Produzione, Installazione, Manutenzione Mezzi ed Impianti Antincendio | FISA | 58 | 2018-08-31 ⚠ | 2015-09-14 | 0/1 |  |  |  |
| H03T | terziario, commercio, distribuzione, servizi | CONFINNOVA; FEDERSICUREZZA ITALIA | 57 | 2019-12-31 ⚠ | 2016-12-13 | 0/1 |  |  |  |
| H461 | dipendenti di studi professionali contabili | LAIT; CONFTERZIARIO | 57 | 2008-08-31 ⚠ | 2004-07-23 | 0/1 |  |  |  |
| B134 | CCNL per i dipendenti delle aziende piccole e medie imprese (PMI), delle società cooperative e delle aziende… | CEPA A CHIMICA; CEPA A; ESAARCO; FENAPI | 56 | 2024-01-26 ⚠ | 2021-01-27 | 0/1 |  |  |  |
| C01R | imprese del settore metalmeccanico ed istallazione impianti | ANAP; ALIM | 56 | 2018-12-30 ⚠ | 2016-01-11 | 0/2 |  |  |  |
| C100 | aziende e socità cooperative settore autodemolizione, smaltimento, recupero, trasporto, riciclaggio e trasfor… | ESAARCO; CEPA A; CEPA A Federcoop; SAI; ALIM; FER; CONFIMPR… | 56 | 2015-12-31 ⚠ | 2014-11-01 | 0/1 |  |  |  |
| H05M | CCNL per i dipendenti da Aziende esercenti attività del settore e per i dipendenti e soci lavoratori da coope… | ADLI | 56 | 2026-12-31 | 2023-04-18 | 0/1 |  |  |  |
| H05N | turismo | ACIS; UNIONLIBERI; FEDERLIBERI | 55 | 2020-12-31 ⚠ | 2016-04-13 | 0/1 |  |  |  |
| H150 | DISTRIBUZIONE DI CARBURANTE E COMBUSTIBILE PER USO DOMESTICO, AGRICOLO E INDUSTRIALE | UNSIC; UNSICOOP; ASNALI | 55 | 2019-05-31 ⚠ | 2016-05-26 | 0/1 |  |  |  |
| H164 | CCNL per le imprese e i lavoratori dipendenti delle cooperative esercenti attività disciplinata dalle norme v… | UNICOOP | 55 | 2026-12-31 | 2023-01-30 | 0/3 |  |  |  |
| I14A | AUTOTRASPORTI MERCI, LOGISTICA, SPEDIZIONI E AFFINI | LEGA IMPRESA | 55 | 2019-06-20 ⚠ | 2016-06-22 | 0/1 |  |  |  |
| K51D | CCNL per il personale dipendente da imprese di pulizia e servizi integrati multiservizi | CNL | 55 | 2029-05-31 | 2026-06-01 | 0/1 |  |  |  |
| C05C | CCNL per gli addetti all'industria Metalmeccanica privata e alla installazione impianti | ADLI | 54 | 2027-07-02 | 2024-07-03 | 0/3 |  |  |  |
| H05V | CCNL per i dipendenti dei settori: Turismo - Pubblici Esercizi - Agenzie di Viaggi - Sale Bingo | PMI ITALIA | 54 | 2020-12-31 ⚠ | 2017-12-01 | 0/1 |  |  |  |
| H063 | CCNL per i dirigenti delle aziende dell'industria alberghiera aderenti all'Associazione Italiana Confindustri… | AICA CONFINDUSTRIA | 54 | 2028-12-31 | 2026-07-02 | 0/1 |  |  |  |
| T039 | CCNL per il personale non medico dipendente dagli istituti sanitari privati | UNILAVORO PMI | 54 | 2031-09-24 | 2026-09-25 | 0/1 |  |  |  |
| H03K | CCNL per i dipendenti da imprese della distribuzione cooperativa (terziario, distribuzione e servizi) | FEDERDAT | 53 | 2028-11-30 | 2025-12-02 | 0/1 |  |  |  |
| H524 | Aziende Artigiane di Parrucchieri, Barbieri ed Estetica | CEPA; CONFIMPRESEITALIA | 53 | 2014-03-01 ⚠ | 2011-01-28 | 0/1 |  |  |  |
| V918 | dipendenti e i soci lavoratori delle associazioni | CEPI; UCI | 53 | 2014-12-31 ⚠ | 2012-04-11 | 0/1 |  |  |  |
| E083 | CCNL per i soci ed i dipendenti delle cooperative pesca ed acquacoltura e loro consorzi | UNCI; UNCI AGROALIMENTARE | 52 | 2025-01-31 ⚠ | 2022-02-11 | 0/2 |  |  |  |
| H52C | CCNL per i dipendenti di aziende artigiane di parrucchieri, barbieri ed estetica | ITALPMI | 52 | 2025-11-30 ⚠ | 2022-11-28 | 0/1 |  |  |  |
| T080 | CCNL per il personale non medico delle strutture e cooperative socio sanitarie e assistenziali | UNILAVORO PMI | 52 | 2029-01-15 | 2021-01-27 | 0/3 |  |  |  |
| T19M | CCNL per i dipendenti delle associazioni ed altre organizzazioni del terzo settore | UNCI | 52 | 2024-03-31 ⚠ | 2021-04-09 | 0/2 |  |  |  |
| V166 | dipendenti del Settore Artigiano ad esclusione del Settore Edile | FIDAP IMPRESE | 52 | 2025-12-31 ⚠ | 2021-11-22 | 0/1 |  |  |  |
| A023 | CCNL per gli impiegati agricoli | CEPA A; ESAARCO; ONAPS; ANCORS | 51 | 2029-06-30 | 2026-06-01 | 0/1 |  |  |  |
| A06C | CCNL per i lavoratori dipendenti delle imprese esercenti attività nei settori Agricoltura e Florovivaismo, Fi… | ATECA; ANEAS; ASSO PRO | 51 | 2025-01-31 ⚠ | 2020-02-01 | 0/1 |  |  |  |
| A151 | Dirigenti dei consorzi agrari | ASSOCIAZIONE NAZIONALE DEI CONSORZI AGRARI | 51 | 2012-12-31 ⚠ | 2009-12-04 | 0/1 |  |  |  |
| I832 | CCNL per i dirigenti di ENAV SpA | ENAV SpA | 51 | 2016-12-31 ⚠ | 2014-07-21 | 0/1 |  |  |  |
| V919 | lavoratori dipendenti e soci lavoratori delle Associazioni | FAPI; CESAC | 51 | 2020-03-30 ⚠ | 2017-04-05 | 0/1 |  |  |  |
| G013 | CCNL Grafica e Editoria - Industria | CONFLAVORO PMI | 50 | 2027-12-31 | 2024-12-20 | 0/3 |  |  |  |
| H03U | commercio e terziario | SIDA | 50 | 2022-12-31 ⚠ | 2016-11-29 | 0/2 |  |  |  |
| C05A | CCNL per i dipendenti del settore Metalmeccanica - Industria - Installazione impianti | CONAPI | 49 | 2026-12-31 | 2024-02-15 | 0/4 |  |  |  |
| F08U | CCNL per i dipendenti da imprese edili ed affini | CONFIMITALIA | 49 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| F01G | imprese, PMI, aziende artigiane e cooperative del settore edile affini | MCR IMP ASS MICRO PICCOLE MEDIE IMPRESE ED ARTIGIANE ASSOCI… | 48 | 2016-12-31 ⚠ | 2010-03-31 | 0/1 |  |  |  |
| F02C | Laterizi, manufatti in cotto, in cemento e affini | CEPA A; CEPA A COSTRUTTORI EDILI E AFFINI; CILA; LUCI | 48 | 2016-03-25 ⚠ | 2013-03-26 | 0/1 |  |  |  |
| IC38 | CCNL Noleggio autobus con conducente per i dipendenti di imprese esercenti il noleggio autobus con conducente… | SISTEMA TRASPORTI; SISTEMA IMPRESA | 48 | 2026-10-31 ⚠ | 2024-02-05 | 0/1 |  |  |  |
| E033 | CCNL per i dipendenti da imprese artigiane del settore alimentare e da imprese di panificazione | CONFEDERAZIONE COINAR | 46 | 2026-12-31 | 2022-09-29 | 0/1 |  |  |  |
| F01J | CCNL per i dipendenti delle PMI, delle Cooperative e delle imprese artigiane del settore Edile e affini | COOPITALIANE; ATECA; ANEAS; ASSO PRO | 46 | 2025-12-31 ⚠ | 2022-12-29 | 0/1 |  |  |  |
| F01Q | PM del settore edile e affini | ITALIA IMPRESA; ASSIMPRESA; ASSIMPRESA ITALIA | 46 | 2015-03-14 ⚠ | 2012-03-23 | 0/1 |  |  |  |
| H163 | CCNL per i dipendenti del settore terziario, commercio e servizi alle imprese | ITALPMI | 46 | 2025-11-10 ⚠ | 2022-11-10 | 0/1 |  |  |  |
| I136 | autotrasporto e spedizione merci | ACIS | 46 | 2020-12-31 ⚠ | 2016-03-23 | 0/2 |  |  |  |
| HV45 | VIGILANZA NON ARMATA E SICUREZZA | NORD INDUSTRIALE | 45 | 2018-12-31 ⚠ | 2015-02-26 | 0/1 |  |  |  |
| I14S | CCNL per i dipendenti delle aziende del settore trasporti, logistica e spedizione | CONAPI | 45 | 2028-12-31 | 2026-05-06 | 0/1 |  |  |  |
| D01A | CCNL per i dipendenti da MPMI e cooperative del settore Tessile Abbigliamento Moda | IMPRESA INDUSTRIA; AIFECS; UNIMPRESA; ASSIDAL; UNIAP | 44 | 2029-06-30 | 2026-07-01 | 0/1 |  |  |  |
| D0L6 | Az. Artigiane di Lavanderie, Tintorie, affini (CONFIMPRESA-CONSIL) | CONFIMPRESA | 44 | 2017-04-30 ⚠ | 2014-04-30 | 0/1 |  |  |  |
| H03D | commercio, distribuzione, servizi | CONFIMPRESA | 44 | 2017-04-30 ⚠ | 2014-04-30 | 0/1 |  |  |  |
| H344 | CCNL Ortofrutticoli ed Agrumari | CONFLAVORO PMI | 44 | 2027-08-31 | 2024-09-12 | 0/3 |  |  |  |
| I8A2 | CCNL per i piloti collaudatori sperimentatori e di produzione di aziende di costruzioni aerospaziali | AIA | 44 | 2011-12-31 ⚠ | 2000-07-20 | 0/4 |  |  |  |
| TA31 | CCNL per i dipendenti del Sistema U.C.I. | UCI; Patronato ENAC; CAF UCI | 44 | 2025-12-31 ⚠ | 2022-12-05 | 0/1 |  |  |  |
| I147 | AUTOTRASPORTO MERCI, LOGISTICA, SPEDIZIONI E AFFINI | CONFIMPRENDITORI | 43 | 2018-07-05 ⚠ | 2015-07-02 | 0/2 |  |  |  |
| K561 | imprese esercenti attività del settore "PULIZIE" per i lavoratori dipendenti delle imprese esercenti servizi… | NORD INDUSTRIALE | 43 | 2018-12-31 ⚠ | 2015-02-26 | 0/1 |  |  |  |
| G401 | CCNL Dirigenti e Professionisti Avvocati Dirigenti SIAE | SIAE | 42 | 2025-12-31 ⚠ | 2025-07-08 | 0/1 |  |  |  |
| H169 | CCNL Commercio | IMPRESE ITALIA; FICOMEST | 42 | 2027-08-30 | 2024-07-05 | 0/1 |  |  |  |
| H531 | dipendenti dalle imprese di acconciatura, estetica, tricologia non curativa, tatuaggio, piercing e centri ben… | CIU; ESAARCO; CEPA A; ESAARCO Artigianato; ESAARCO Federcoo… | 42 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| K571 | Cooperative esercenti servizi di pulizia, facchinaggio, igiene ambientale ed ausiliari nonché servizi integra… | CONFIMPRESA | 42 | 2018-11-30 ⚠ | 2015-11-30 | 0/1 |  |  |  |
| D023 | aziende e cooperative per lavorazioni in conto terzi a facon | LEGA IMPRESA | 41 | 2019-02-28 ⚠ | 2016-04-21 | 0/1 |  |  |  |
| G09A | CCNL Aziende Broadcasting Radio, Tv. Service di Produzione Radio, Tv, Audiovisivo | CONFLAVORO PIMI | 41 | 2022-12-31 ⚠ | 2019-12-16 | 0/3 |  |  |  |
| H01S | aziende del terziario e dei servizi | NORD INDUSTRIALE | 41 | 2018-12-31 ⚠ | 2015-02-26 | 0/1 |  |  |  |
| K555 | CCNL per i dipendenti delle Aziende Artigiane di pulimento e multiservizi | CAPIMED; FENAPI | 41 | 2021-06-30 ⚠ | 2019-07-16 | 0/1 |  |  |  |
| T096 | personale dipendente da residenze sanitarie assistenziali (RSA) e dalle altre strutture residenziali e socio-… | ESAARCO; CEPA A; CEPA A Sanità; CEPA A Federcoop; SAI; FER | 41 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| F08G | CCNL per gli addetti delle imprese del settore edile e attività affini | LEGA IMPRESA | 40 | 2020-06-30 ⚠ | 2017-05-29 | 0/1 |  |  |  |
| H04C | CCNL per i dipendenti del turismo e pubblici esercizi | CONFIMPRESEITALIA; CONFIMPRESE DEMANIALI; AIFOS; ASSOESERCE… | 40 | 2028-11-30 | 2025-12-15 | 0/2 |  |  |  |
| H44A | dipendenti degli studi professionali | CONFIMPRENDITORI | 40 | 2018-07-08 ⚠ | 2015-07-02 | 0/2 |  |  |  |
| H52D | CCNL Estetica, Parrucchieri, Acconciatura | UNILAVORO PMI | 40 | 2031-09-24 | 2026-09-25 | 0/1 |  |  |  |
| V717 | lavoratori dipendenti delle imprese esercenti attività nel settore dei servizi | FAPI; CESAC | 40 | 2020-03-30 ⚠ | 2017-04-05 | 0/1 |  |  |  |
| A00H | CCNL per gli operai agricoli e florovivaisti | CNL; Federazione Nazionale Agricoltura | 39 | 2021-07-04 ⚠ | 2019-07-05 | 0/1 |  |  |  |
| E07B | personale dipendente imbarcato su natanti di cooperative di pesca marittima | CIU; ESAARCO; CEPA A; ESAARCO Pesca; ESAARCO Federcoop; SAI… | 39 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| H05T | aziende, i soci lavoratori e i dipendenti delle cooperative e loro consorzi che svolgono attività stagionale… | CONFIMEA; FEDERTERZIARIO; CONFITER; IMPRESA ITALIA; CFC | 39 | 2020-04-30 ⚠ | 2017-04-27 | 0/1 |  |  |  |
| H456 | CCNL studi professionali degli odontoiatri medici dentisti e strutture sanitarie odontoiatriche | AIO; UNAPRI (confederata UNILAVORO PMI) | 39 | 2027-07-26 | 2024-07-25 | 0/1 |  |  |  |
| HV49 | CCNL per i dipendenti da Aziende esercenti attività del settore e per i dipendenti e soci lavoratori da coope… | COOPITALIANE; ADLI | 39 | 2022-12-31 ⚠ | 2019-02-14 | 0/1 |  |  |  |
| C01S | CCNL per i dipendenti delle imprese Metalmeccaniche, Orafe, Argentiere d'installazione impianti ed affini ai… | ADLI; COOPITALIANE | 38 | 2023-12-31 ⚠ | 2019-05-29 | 0/1 |  |  |  |
| F01N | micro, PMI, artigiane, cooperative del settore edile e affini | CONFIMPRESEITALIA; CONFIMPRESE ARTIGIANATO; ACS | 38 | 2015-12-31 ⚠ | 2011-12-22 | 0/1 |  |  |  |
| H532 | CCNL per i dipendenti delle aziende del comparto operanti nel settore della Bellezza e del Servizio alla Pers… | PMI ITALIA | 38 | 2026-12-31 | 2022-11-29 | 0/1 |  |  |  |
| T09C | CCNL per il personale dipendente non medico da strutture sanitarie, socio-sanitarie, e cooperative socio sani… | FMPI CONAPI; CONAPI | 38 | 2020-05-14 ⚠ | 2017-05-15 | 0/1 |  |  |  |
| T199 | CCNL per i dipendenti delle Imprese Sociali e delle Cooperative operanti nel settore della Cultura e dello Sp… | ADLI | 37 | 2027-04-07 | 2024-04-08 | 0/2 |  |  |  |
| C01P | CCNL per i dipendenti da aziende esercenti attività del settore e per i dipendenti e soci lavoratori da coope… | COOPITALIANE; IMPRESA ITALIA | 36 | 2021-12-31 ⚠ | 2019-01-22 | 0/1 |  |  |  |
| F01T | CCNL per i dipendenti dell'artigianato e delle società cooperative del settore edile, costruzioni, restauro e… | UNILAVORO PMI; ESAARCO CIU | 36 | 2027-09-30 | 2022-09-28 | 0/2 |  |  |  |
| E00D | CCNL per i lavoratori dipendenti dalle imprese del settore Agroalimentare, dell'Agricoltura e della Pesca | FAPI | 35 | 2028-03-31 | 2025-03-20 | 0/1 |  |  |  |
| F01X | CCNL per i dipendenti delle Piccole e Medie Imprese Edili artigiane Industriali e Affini | CONFIMPRENDITORI; OSSERVATORIO DEL MERCATO DEL LAVORO | 35 | 2027-09-30 | 2024-09-06 | 0/1 |  |  |  |
| E00H | CCNL per i dipendenti da aziende del comparto dell'industria alimentare ed agroalimentare | CEPA A; ESAARCO; CNE CIU | 34 | 2021-10-23 ⚠ | 2018-10-24 | 0/1 |  |  |  |
| E073 | CCNL per i lavoratori dipendenti delle imprese esercenti attività nel settore della Pesca marittima e della i… | CONFLAVORO PMI; ANAPI PESCA; AGRIPESCA CONFCOMMERCIO | 34 | 2026-03-31 ⚠ | 2023-03-23 | 0/2 |  |  |  |
| C090 | CCNL per il personale del settore metalmeccanica e della installazione di impianti e oreficeria | ITALPMI | 33 | 2025-09-09 ⚠ | 2022-09-09 | 0/1 |  |  |  |
| F08N | CCNL per i lavoratori nel settore edilizia e affini | CNL | 33 | 2029-02-11 | 2026-03-05 | 0/1 |  |  |  |
| F08O | CCNL per i dipendenti da piccole e medie imprese e artigiane cooperative del comparto dell'edilizia | CNL; CNL Federazione Nazionale Edilizia; ONASPI; ONASPI Sic… | 33 | 2022-06-30 ⚠ | 2019-07-05 | 0/1 |  |  |  |
| H47E | CCNL per i dipendenti dei centri di assistenza fiscale e degli esercenti l'attività di raccolta ed elaborazio… | FENAPI | 33 | 2021-06-30 ⚠ | 2019-07-16 | 0/1 |  |  |  |
| I146 | cooperative e dei dipendenti delle micro e piccole aziende esercenti attività nel settore autotrasporto spedi… | COOPITALIANE; IMPRESA ITALIA; CONFSAAP; AECP; UPLA; TRASPOR… | 33 | 2017-05-31 ⚠ | 2014-05-28 | 0/1 |  |  |  |
| T248 | dipendenti degli istituti scolastici gestiti da enti privati | CIU; ESAARCO; CEPA A; ESAARCO Federcoop; ESAARCO Scuole e F… | 33 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| V165 | CCNL UNICO per i dipendenti del Settore ARTIGIANATO | FEDERAZIENDE CONFSAL | 33 | 2022-12-31 ⚠ | no | 0/2 |  |  |  |
| H44D | CCNL per i dipendenti di studi professionali | CNL | 32 | 2029-02-11 | 2026-03-05 | 0/1 |  |  |  |
| H455 | CCNL per i dipendenti degli Studi Dentistici | SIOD | 32 | 2021-10-10 ⚠ | 2018-10-11 | 0/2 |  |  |  |
| I14Q | CCNL per le aziende dell'autotrasporto, spedizione merci, logistica e facchinaggio | FMPI | 32 | 2027-12-31 | 2025-09-12 | 0/2 |  |  |  |
| K547 | CCNL per i lavoratori dipendenti di imprese e società esercenti servizi di igiene ambientale | ATECA; ANEAS; ASSOPRO | 32 | 2025-11-02 ⚠ | 2022-11-03 | 0/2 |  |  |  |
| T278 | FORMAZIONE ISTRUZIONE E UNIVERSITA' | UNFI; ANFOP | 32 | 2017-07-31 ⚠ | 2014-07-28 | 0/1 |  |  |  |
| F08X | CCNL aziende edili, industriali e affini | ANCORS | 31 | 2029-12-31 | 2026-03-31 | 0/1 |  |  |  |
| IC93 | autoscuole e dagli studi di consulenza automobilistica (EASARCO, …) | CIU; ESAARCO; CEPA A; ESAARCO Autotrasporti; SAI; ESAARCO F… | 31 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| H05F | settore turismo e pubblici esercizi | NORD INDUSTRIALE | 30 | 2018-12-31 ⚠ | 2015-02-26 | 0/1 |  |  |  |
| T095 | personale non medico dipendente da case di cura private laiche e religiose e da centri di riabilitazione | CIU; ESAARCO; CEPA A; ESAARCO Sanità; ESAARCO Federcoop; SA… | 30 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| B040 | PMI, cooperative e aziende artigiane del settore abrasivi | CEPA A CHIMICA; CEPA A; ESAARCO; FENAPI | 29 | 2024-01-26 ⚠ | 2021-01-27 | 0/1 |  |  |  |
| I143 | micro e piccole imprese esercenti attività nel settore autotrasporto, spedizione merci, logistica ed affini | UNSIC | 29 | 2014-12-31 ⚠ | 2011-11-28 | 0/1 |  |  |  |
| I142 | micro e piccole imprese esercenti attività nel settore autotrasporto, spedizione merci, logistica ed affini | CONFIMPRESEITALIA | 28 | 2014-12-31 ⚠ | 2011-11-28 | 0/1 |  |  |  |
| T247 | dipendenti dalle scuole non statali | CIU; ESAARCO; CEPA A; ESAARCO Federcoop; ESAARCO Scuole e F… | 28 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| E074 | imbarcati su natanti di cooperative di pesca | UNICOOP | 27 | 2016-03-25 ⚠ | 2013-03-26 | 0/1 |  |  |  |
| H05C | settore turismo | AIP | 27 | 2016-12-01 ⚠ | 2013-12-09 | 0/1 |  |  |  |
| H534 | CCNL per i dipendenti delle imprese del comparto della bellezza e del servizio alla persona | CONFIMPRESEITALIA; VALITALIA PMI; AIFOS; ASSOESERCENTI; ITA… | 27 | 2028-09-30 | 2025-10-06 | 0/2 |  |  |  |
| I140 | cooperative esercenti attività nel settore autotrasporto spedizione merci e logistica | UNCI | 27 | 2017-03-31 ⚠ | 2014-04-01 | 0/1 |  |  |  |
| T27L | CCNL settori Formazione, Istruzione, Formazione Professionale, Asili nido | CNL | 27 | 2029-07-14 | 2026-07-15 | 0/1 |  |  |  |
| C01G | imprese settore metalmeccanico | CPMI ITALIA | 26 | 2017-06-30 ⚠ | 2014-07-01 | 0/1 |  |  |  |
| H130 | CCNL per i dipendenti delle parafarmacie e delle farmacie di servizi | ITALIA IMPRESA; UNFI | 26 | 2022-02-28 ⚠ | 2019-02-27 | 0/1 |  |  |  |
| K51A | CCNL per i lavoratori ed impiegati delle imprese operanti nel settore dei servizi di pulizia, multiservizi e… | CONAPI | 26 | 2023-05-31 ⚠ | 2020-06-01 | 0/1 |  |  |  |
| K563 | imprese esercenti attività del settore pulizie per i lavoratori dipendenti delle imprese esercenti servizi di… | ACIS; UNIONLIBERI; FEDERLIBERI | 26 | 2020-12-31 ⚠ | 2016-04-13 | 0/1 |  |  |  |
| T042 | CCNL per i lavoratori dipendenti comparto sanità privata e assistenza sociale | FAPI | 26 | 2029-03-31 | 2025-03-10 | 0/1 |  |  |  |
| T053 | CCNL per la dirigenza del ruolo sanitario della Fondazione Policlinico Universitario Agostino Gemelli" IRCCS" | Fondazione Policlinico Universitario Agostino Gemelli IRCCS | 26 | 2026-12-31 | 2026-04-08 | 0/1 |  |  |  |
| A01C | Cooperative e consorzi agricoli | CIU; ESAARCO; ESAARCO Federcoop; ESAARCO Agricoltura; ESAAR… | 25 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| A06D | CCNL per i lavoratori agricoli, florovivaisti, forestali e della pesca | UNILAVORO PMI | 25 | 2031-09-24 | 2026-09-25 | 0/1 |  |  |  |
| F08A | PMI del settore edile e affini | CONFSAAP; UPLA; FENAPI; FASPI; UAI | 25 | 2019-10-17 ⚠ | 2016-10-13 | 0/1 |  |  |  |
| T27H | CCNL degli Enti e delle PMI esercenti la Formazione Professionale e Servizi al Lavoro | Confederazione AEPI (AISP; ANAP; ANCOT; ASSIDAL; ASS PRO CO… | 25 | 2024-09-30 ⚠ | 2021-10-01 | 0/1 |  |  |  |
| H03M | commercio, turismo, terziario | CEPI UCI | 24 | 2018-06-30 ⚠ | 2015-05-27 | 0/1 |  |  |  |
| H477 | dipendenti e collaboratori degli studi legali | ANAI | 24 | 2016-04-30 ⚠ | 2014-04-17 | 0/2 |  |  |  |
| H492 | Aziende Artigiane Odontotecniche | CONFIMPRESEITALIA; CONFIMPRESE ARTIGIANATO; ACS | 24 | 2015-12-31 ⚠ | 2011-12-22 | 0/1 |  |  |  |
| T09L | CCNL per il personale dipendente non medico da strutture sanitarie, socio-sanitarie e cooperative socio sanit… | ITALPMI | 24 | 2027-01-31 | 2024-01-31 | 0/1 |  |  |  |
| V916 | dipendenti e i soci lavoratori delle associazioni | PMI ITALIA | 24 | 2027-12-31 | 2023-12-14 | 0/2 |  |  |  |
| B01D | CCNL per i dipendenti da aziende esercenti attività del settore e per i dipendenti e soci lavoratori da coope… | COOPITALIANE; IMPRESA ITALIA | 23 | 2021-12-31 ⚠ | 2019-01-30 | 0/1 |  |  |  |
| F01O | CCNL per i dipendenti delle imprese e delle cooperative artigiane e piccole e medie imprese edili | CONFAR | 23 | 2017-12-31 ⚠ | 2013-03-22 | 0/1 |  |  |  |
| H533 | CCNL per i lavoratori dipendenti delle imprese di acconciatura, estetica, tricologia non curativa, piercing e… | ALIM; ANAP; VALITALIA PMI | 23 | 2026-09-30 ⚠ | 2023-10-10 | 0/1 |  |  |  |
| T19N | CCNL Aziende del Terzo Settore | I CONSUMATORI; KONSUMER ITALIA; AECI; ASSOCONFAM; CASA DEI… | 23 | 2025-01-31 ⚠ | 2022-03-21 | 0/1 |  |  |  |
| V254 | CCNL per il personale addetto alla formazione e prevenzione dei rischi in materia di salute e sicurezza opera… | FEDERSICUREZZA ITALIA; ANEAS; ATECA | 23 | 2027-11-01 | 2024-10-30 | 0/1 |  |  |  |
| V903 | dipendenti delle imprese, anche cooperative, esercenti attività di trasformazione e posa di prodotti in vetro… | UNSIC; FEDERDAT | 23 | 2020-03-31 ⚠ | 2017-04-04 | 0/1 |  |  |  |
| C059 | CCNL Settore Metalmeccanico | UAI; SEI CONFIMPRESA | 22 | 2026-09-30 ⚠ | 2023-09-21 | 0/3 |  |  |  |
| H04N | CCNL settore Turismo | FDP ITALIA; UNIONE | 22 | 2023-02-01 ⚠ | 2020-02-12 | 0/1 |  |  |  |
| H16A | CCNL dei settori Commercio, Terziario, Distribuzione e Servizi | ADLI | 22 | 2027-06-30 | 2024-07-01 | 0/3 |  |  |  |
| H44H | CCNL per i dipendenti degli studi professionali | CONFIMITALIA | 22 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| H44L | CCNL per i lavoratori degli studi professionali | FMPI | 22 | 2029-03-31 | 2023-03-29 | 0/2 |  |  |  |
| T277 | CCNL Enti di formazione professionale | ANCORS | 22 | 2028-12-31 | 2024-10-31 | 0/1 |  |  |  |
| E01C | CCNL per il personale dipendente delle micro, piccole e medie imprese, reti di impresa e unità produttive che… | UNIMPRESA; UNIMPRESA Agricoltura; UNIAP | 21 | 2026-03-31 ⚠ | 2023-03-31 | 0/1 |  |  |  |
| H110 | lavoratori dipendenti delle aziende operanti nelle aree pubbliche (ex ambulanti) | CESAC; FAPI | 21 | 2013-05-31 ⚠ | 2010-05-23 | 0/1 |  |  |  |
| H538 | CCNL per i dipendenti delle aziende operanti nei settori delle Acconciatura, della Estetica, della Tricologia… | CONFIMITALIA | 21 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| HV56 | CCNL per i dipendenti della vigilanza privata e servizi fiduciari | UNILAVORO PMI | 21 | 2028-07-23 | 2023-07-19 | 0/2 |  |  |  |
| I156 | CCNL per i dipendenti delle imprese che svolgono attività nel settore Trasporti e Logistica | FEDERSICUREZZA ITALIA | 21 | 2023-07-31 ⚠ | 2019-07-31 | 0/1 |  |  |  |
| D0L9 | aziende artigiane di lavanderie, tintorie e affini | CAPIMED; FENAPI | 20 | 2010-12-31 ⚠ | 2008-04-08 | 0/1 |  |  |  |
| H01J | Micro e PMI del settore del commercio e terziario | CEPA A; ESAARCO; CIU CNE | 20 | 2022-02-21 ⚠ | 2019-02-22 | 0/1 |  |  |  |
| H01P | aziende, piccole e medie imprese e società cooperative del commercio, dei servizi e del terziario | CEPA A | 20 | 2017-03-31 ⚠ | 2014-03-31 | 0/1 |  |  |  |
| K55B | CCNL per il personale dipendente da imprese esercenti servizi di pulizia, e servizi integrati/multiservizi | ANAP; ALIM; VALITALIA PMI | 20 | 2026-08-31 ⚠ | 2023-08-25 | 0/1 |  |  |  |
| E00E | dipendenti da aziende operanti nel settore alimentare, agroalimentare ed affini | LEGA IMPRESA | 19 | 2019-12-31 ⚠ | 2017-05-29 | 0/1 |  |  |  |
| E01L | CCNL per il settore Alimentare | CNL | 19 | 2028-11-18 | 2025-11-19 | 0/1 |  |  |  |
| H490 | CCNL per i dipendenti delle aziende artigiane odontotecniche | FENAPI | 19 | 2021-06-30 ⚠ | 2019-07-16 | 0/1 |  |  |  |
| IB20 | CCNL per i lavoratori delle piccole e medie imprese, centri di servizi e consorzi, aziende municipalizzate, s… | FMPI | 19 | 2023-12-31 ⚠ | 2021-10-05 | 0/1 |  |  |  |
| K590 | CCNL per i dipendenti da aziende esercenti attività del settore e per i dipendenti da aziende esercenti attiv… | ADLI | 19 | 2026-12-31 | 2023-04-18 | 0/1 |  |  |  |
| T097 | personale dipendente dalle realtà del settore assistenziale, sociale, socio-sanitario, educativo | CIU; ESAARCO; CEPA A; ESAARCO Sanità; ESAARCO Federcoop; SA… | 19 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| B024 | addetti del settore chimico e ceramico | LEGA IMPRESA | 18 | 2016-12-31 ⚠ | no | 0/1 |  |  |  |
| H103 | CCNL per i dipendenti da aziende con incarico di operatori di vendita, viaggiatori e piazzisti | UNIMPRESA; UNIAP | 18 | 2027-03-14 | 2024-03-15 | 0/1 |  |  |  |
| K517 | CCNL per i lavoratori ed impiegati delle imprese operanti nel settore dei servizi di pulizia, multiservizi e… | FMPI | 18 | 2028-12-31 | 2026-04-29 | 0/1 |  |  |  |
| K553 | Cooperative esercenti servizi di pulizia, facchinaggio, igiene ambientale ed ausiliari nonché servizi integra… | CESID | 18 | 2019-12-31 ⚠ | 2014-01-16 | 0/1 |  |  |  |
| T123 | COOPERATIVE SOCIO-SANITARIE, AZIENDE SANITARIE PRIVATE, STRUTTURE RESIDENZIALI, ASSISTENZIALI E SOCIO-ASSISTE… | LEGA IMPRESA | 18 | 2019-02-28 ⚠ | 2016-03-21 | 0/1 |  |  |  |
| A060 | CCNL per gli operai delle imprese esercenti attività nel comparto dell'Agricoltura | AIC; ASNALI; UNSICOOP; PMI ITALIA; FEDAGRICOLTURA; FENAPI;… | 17 | 2026-12-31 | 2023-12-20 | 0/1 |  |  |  |
| E080 | imprese del settore della pesca e attività affini | FOR ITALY; AIC; FAGRI; ASSOTEC FAGRI; IMPRENDITORI&IMPRESE | 17 | 2019-07-31 ⚠ | 2016-07-21 | 0/1 |  |  |  |
| F01F | PMI artigiane e cooperative del settore edile affini | ADE ITALIA; ADE ITALIA EDILIZIA | 17 | 2013-08-31 ⚠ | 2009-09-02 | 0/1 |  |  |  |
| H16E | CCNL Commercio, Terziario e Servizi | AECP | 17 | 2028-12-31 | 2025-06-04 | 0/2 |  |  |  |
| H47G | CCNL per i dipendenti degli studi professionali e associazioni riconosciute e non riconosciute | CONFIMITALIA; CONFSAAU | 17 | 2026-11-14 ⚠ | 2023-11-15 | 0/1 |  |  |  |
| T092 | RSA, ALTRE STRUTTURE RESIDENZIALI E SOCIO-ASSISTENZIALI, COOP. SOCIO-SANITARIE | CEPA A; CEPA SANITA' | 17 | 2015-07-05 ⚠ | 2012-07-06 | 0/1 |  |  |  |
| T282 | Università telematiche e servizi collegati | UNIPEGASO UNIVERSITA' TELEMATICA; ANPIT | 17 | 2016-08-31 ⚠ | 2013-09-03 | 0/2 |  |  |  |
| A183 | CCNL per i dipendenti addetti alle attività di sistemazione idraulico forestale e idraulico agraria | CIU; ESAARCO; ESAARCO Federcoop; ESAARCO Agricoltura; ESAAR… | 16 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| D291 | aziende e cooperative per lavorazioni in conto terzi a facon | FEDIMPRESE | 16 | 2022-07-24 ⚠ | 2019-07-25 | 0/1 |  |  |  |
| H01Z | CCNL Intersettoriale per il Comparto Terziario | FENAPI | 16 | 2027-03-31 | 2024-04-18 | 0/2 |  |  |  |
| H075 | CCNL per il personale dipendente da imprese, enti e associazioni del settore sportivo e del benessere | UNIMPRESA; UNIAP | 16 | 2027-03-31 | 2024-04-01 | 0/1 |  |  |  |
| H684 | CCNL Promozione e Marketing | UCEI | 16 | 2028-12-31 | 2025-05-20 | 0/2 |  |  |  |
| HV44 | sicurezza, custodia e vigilanza privata | UNSIC; UNSICOOP | 16 | 2018-02-28 ⚠ | 2015-02-18 | 0/1 |  |  |  |
| I14R | CCNL per i lavoratori del settore Trasporto e spedizione merci (artigianato) | CONFIMITALIA | 16 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| T038 | CCNL per i Medici dipendenti dalle case di cura private laiche e religiose e da centri di riabilitazione | UNIMPRESA; UNIMPRESA Federazione Nazionale Sanità e Welfare… | 16 | 2026-03-31 ⚠ | 2023-04-01 | 0/1 |  |  |  |
| T052 | CCNL per la dirigenza amministrativa e delle professioni sanitarie della Fondazione Policlinico Universitario… | Fondazione Policlinico Universitario Agostino Gemelli IRCCS | 16 | 2022-12-31 ⚠ | 2021-06-11 | 0/1 |  |  |  |
| V248 | CCNL per i dipendenti da enti, aziende e associazioni del settore olistico | UNIMPRESA; UNIAP | 16 | 2027-03-31 | 2024-04-01 | 0/1 |  |  |  |
| V713 | CCNL commercio, distribuzione, servizi, terziario e trasporti | ANCORS | 16 | 2029-12-31 | 2026-03-31 | 0/1 |  |  |  |
| F08H | imprese edili e affini (ANPE, ...) | ANPE | 15 | 2020-09-30 ⚠ | 2017-09-26 | 0/1 |  |  |  |
| F08S | CCNL per i dipendenti delle imprese edili artigiane e delle piccole e medie imprese industriali edili e affini | ANEAS; ATECA; ASSO PRO | 15 | 2023-09-30 ⚠ | 2020-09-30 | 0/1 |  |  |  |
| H01W | CCNL per i dipendenti del Terziario: Commercio, Distribuzione e Servizi | FIDAP IMPRESE | 15 | 2025-12-31 ⚠ | 2021-11-23 | 0/1 |  |  |  |
| H03S | intersettoriale: Commercio, Terziario, Distribuzione, Servizi, Pubblici Esercizi e Turismo | UAI; UNAPRI; ASSIDAL; ANIF | 15 | 2019-07-26 ⚠ | 2016-07-27 | 0/1 |  |  |  |
| H04U | CCNL per i dipendenti delle imprese operanti nei settori Servizi e Turismo | COPIMI; FEDERAZIONE EUROPEA PIER GIORGIO FRASSATI | 15 | 2026-09-30 ⚠ | 2023-09-28 | 0/1 |  |  |  |
| IC53 | dipendenti delle aziende e società cooperative del settore trasporto viaggiatori, trasporto innovativo e dell… | CIU; ESAARCO; CEPA A; ESAARCO Autotrasporti; SAI | 15 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| T041 | CCNL per il personale medico dipendente di strutture sanitarie private | ANEAS; ATECA; ASSO PRO | 15 | 2023-09-30 ⚠ | 2020-09-30 | 0/1 |  |  |  |
| T09D | CCNL per il personale dipendente non medico da strutture sanitarie, socio-sanitarie, e cooperative socio sani… | ERSAF | 15 | 2024-02-01 ⚠ | 2021-01-21 | 0/1 |  |  |  |
| V16B | CCNL per i dipendenti delle imprese artigiane | ADLI | 15 | 2027-02-28 | 2024-03-01 | 0/3 |  |  |  |
| C05E | CCNL aziende Comparto Metalmeccanico - Industria | CONFIMPRESEITALIA; VALITALIA PMI; AIFOS; ASSOESERCENTI; FED… | 14 | 2027-12-31 | 2025-01-09 | 0/2 |  |  |  |
| C200 | CCNL per Frigoristi dipendenti da Piccole e Medie Imprese | CNL | 14 | 2022-10-31 ⚠ | 2019-10-29 | 0/1 |  |  |  |
| D02A | tessile e pelletteria | CONAPI | 14 | 2021-04-02 ⚠ | 2018-04-03 | 0/1 |  |  |  |
| D0M6 | aziende artigiane di lavanderie, tintorie e affini | CONFIMPRESA | 14 | 2018-11-30 ⚠ | 2016-06-30 | 0/1 |  |  |  |
| F151 | CCNL per i lavoratori del settore edile | CONFASSOCIAZIONI BUILDING PROF | 14 | 2025-12-31 ⚠ | 2022-05-24 | 0/1 |  |  |  |
| I139 | CCNL per i dipendenti delle imprese di autotrasporto e spedizione merci dell'artigianato, delle piccole e med… | PMI ITALIA; PMI ITALIA PROFESSIONI (APIP); Nord Industriale | 14 | 2027-12-31 | 2024-11-13 | 0/1 |  |  |  |
| I144 | settore autotrasporto, spedizione merci, logistica ed affini | TRANSFIGOROUTE ITALIA ASSOTIR | 14 | 2016-12-31 ⚠ | 2014-01-23 | 0/1 |  |  |  |
| T27E | CCNL per i dipendenti delle strutture ed enti di formazione | CONFIMPRESEITALIA | 14 | 2027-01-31 | 2024-01-25 | 0/2 |  |  |  |
| T812 | CCNL per i dirigenti dei consorzi ed enti di sviluppo industriale aderenti alla F.I.C.E.I. | FICEI | 14 | 2024-12-31 ⚠ | 2022-05-18 | 0/1 |  |  |  |
| A014 | Operai agricoli e Florovivaisti | FAGRI; ASNALI | 13 | 2014-09-30 ⚠ | 2010-09-29 | 0/1 |  |  |  |
| C01L | Cooperative del settore metalmeccanico | CIU; ESAARCO; CEPA A; ESAARCO Federcoop; SAI; ESAARCO FER;… | 13 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| H162 | CCNL per i dipendenti delle aziende esercenti attività nel settore terziario, distribuzione, servizi e commer… | CONFESERCIZI | 13 | 2024-12-31 ⚠ | 2022-05-30 | 0/1 |  |  |  |
| J2E5 | CCNL per gli agenti in attività finanziaria, mediatori dei crediti e loro collaboratori nonché dipendenti | FENAFI ITALIA; COSAP ITALIA | 13 | 2027-02-28 | 2024-07-11 | 0/1 |  |  |  |
| T412 | CCNL per il personale dirigente degli enti previdenziali privatizzati | ADEPP | 13 | 2024-12-31 ⚠ | 2020-02-12 | 0/2 |  |  |  |
| V241 | dipendenti delle aziende, associazioni, enti e studi professionali, che svolgono mansioni nell'ambito delle p… | CPMI ITALIA; UNIQUALITY | 13 | 2017-05-30 ⚠ | 2014-06-01 | 0/1 |  |  |  |
| B01H | CCNL per i lavoratori della piccola e media industria dei settori chimica, concia e settori accorpati, plasti… | CONFIMITALIA (adernte CIU) | 12 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| G034 | CCNL per la regolamentazione dei rapporti di lavoro di natura giornalistica nelle testate periodiche di infor… | USPI | 12 | 2020-05-31 ⚠ | 2018-05-24 | 0/1 |  |  |  |
| H03N | CCNL per i lavoratori dipendenti delle imprese di Commercio, Terziario, Distribuzione, Servizi, Pubblici Eser… | ANAP | 12 | 2027-10-14 | 2015-07-24 | 0/4 |  |  |  |
| T09Q | CCNL per il personale medico dirigente di strutture sanitarie, socio sanitarie e socio assistenziali di dirit… | CONAPI; FISAP CONAPI | 12 | 2026-12-31 | 2024-07-25 | 0/1 |  |  |  |
| T249 | dipendenti degli istituti scolastici-educativi gestiti da enti ecclesiastici | CIU; ESAARCO; CEPA A; ESAARCO Federcoop; ADI; ESAARCO Scuol… | 12 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| V25F | CCNL per gli addetti e responsabili del servizio di prevenzione e protezione ed a mansioni specifiche sulla s… | AIRFOR | 12 | 2028-11-19 | 2025-09-25 | 0/1 |  |  |  |
| A068 | Agricoltura, florovivaismo, floricoltura, forestale e manutenzione giardini | CONFINNOVA; FEDERSICUREZZA ITALIA | 11 | 2020-03-31 ⚠ | 2017-04-01 | 0/1 |  |  |  |
| E01E | CCNL per il personale di aziende cooperative di trasformazione di prodotti agricoli e zootecnici e lavorazion… | CONAPI | 11 | 2022-11-12 ⚠ | 2019-11-13 | 0/1 |  |  |  |
| F088 | PMI edili ed affini | LEGA IMPRESA | 11 | 2015-12-31 ⚠ | 2015-11-09 | 0/1 |  |  |  |
| H05E | CCNL per i dipendenti dei settori del turismo, ospitalità e pubblici esercizi | CEPA A; ESAARCO; ANCORS; ONAPS | 11 | 2029-02-05 | 2026-02-06 | 0/1 |  |  |  |
| I14C | CCNL per i lavoratori delle imprese, anche cooperative, esercenti attività nel settore Autotrasporto, Spedizi… | UNSIC; UNSICOOP | 11 | 2028-04-30 | 2025-04-22 | 0/1 |  |  |  |
| I14U | CCNL del settore logistica, trasporto merci e spedizione | ANAP | 11 | 2028-07-30 | 2025-07-25 | 0/1 |  |  |  |
| IC83 | CCNL per i dipendenti da imprese esercenti il soccorso e l'assistenza stradale in ogni forma, la rimozione de… | UNIMPRESA; UNIMPRESA Federazione Nazionale Commercio Turism… | 11 | 2027-12-31 | 2024-12-11 | 0/1 |  |  |  |
| J500 | dipendenti degli intermediari assicurativi | ULIAS | 11 | 2019-06-30 ⚠ | 2016-07-06 | 0/1 |  |  |  |
| K602 | CCNL del personale dirigente della SPORT E SALUTE e delle Federazioni sportive nazionali | SPORT E SALUTE SPA | 11 | 2025-12-31 ⚠ | 2008-12-04 | 0/4 |  |  |  |
| V256 | CCNL per i dipendenti di attività operanti nel campo della formazione e orientamento, della sicurezza sul lav… | ITALIA IMPRESA; UNFI | 11 | 2022-02-28 ⚠ | 2019-02-28 | 0/1 |  |  |  |
| V714 | lavoratori dipendenti delle aziende e cooperative esercenti attività del settore commercio, teraziario, servi… | NORD INDUSTRIALE | 11 | 2018-04-30 ⚠ | 2015-04-30 | 0/1 |  |  |  |
| A024 | Impiegati nelle imprese agricole | CONFIMPRENDITORI | 10 | 2019-02-14 ⚠ | 2016-02-11 | 0/1 |  |  |  |
| D293 | CCNL Faconisti per i lavoratori dipendenti delle aziende che operano nel settore tessile e calzaturiero che e… | AIS; CONFIMPRENDITORI; FEDERCASA; FORMA IMPRESA; OSSERVATOR… | 10 | 2029-07-31 | 2024-08-01 | 0/2 |  |  |  |
| F08B | CCNL per i dipendenti delle imprese edili artigiane e delle piccole e medie imprese industriali edili e affini | CONFINNOVA; FEDERSICUREZZA ITALIA | 10 | 2019-11-30 ⚠ | 2016-12-02 | 0/1 |  |  |  |
| H681 | CCNL per i dipendenti e per i soci lavoratori delle imprese esercenti Servizi al Marketing Operativo e delle… | CONFIMPRENDITORI | 10 | 2019-10-11 ⚠ | 2016-10-11 | 0/1 |  |  |  |
| I012 | dirigenti delle imprese esercenti ferrovie tramvie, filovie, autolinee, funivie, linee di navigazione interna | ASSTRA | 10 | 2013-12-31 ⚠ | 1989-12-13 | 0/8 |  |  |  |
| J400 | dipendenti di società di brokeraggio assicurativo, aziende e pmi che svolgono il ruolo di broker assicurativi… | COMPIE CONFEDERAZIONE PICCOLE E MEDIE IMPRESE EUROPEE; ASSO… | 10 | 2014-12-14 ⚠ | 2011-12-14 | 0/1 |  |  |  |
| K593 | facility management | ACIS; UNIONLIBERI; FEDERLIBERI | 10 | 2020-12-31 ⚠ | 2016-04-13 | 0/1 |  |  |  |
| T19R | CCNL per i dipendenti delle associazioni ed enti del terzo settore | UNILAVORO PMI | 10 | 2031-09-24 | 2026-09-25 | 0/1 |  |  |  |
| V101 | CCNL per i dirigenti, quadri di direzione, quadri e ricercatori | FENAPI; IMPRESE ITALIA FENAPI | 10 | 2023-12-30 ⚠ | 2021-02-03 | 0/2 |  |  |  |
| V718 | CCNL multisettoriale per i dipendenti delle micro, piccole e medie imprese del settore Commercio, Terziario,… | CONFIMPRESAITALIA; LEGA IMPRESA | 10 | 2020-10-31 ⚠ | 2017-10-24 | 0/1 |  |  |  |
| A00L | CCNL Agricoltura e Affini | UCEI | 9 | 2028-12-31 | 2025-05-20 | 0/2 |  |  |  |
| C05D | CCNL per i dipendenti da aziende esercenti attività del settore e dipendenti e soci lavoratori da cooperative… | PMI ITALIA; PMI ITALIA Professioni APIP; NORD INDUSTRIALE | 9 | 2028-12-31 | 2024-11-13 | 0/1 |  |  |  |
| H04R | CCNL per i dipendenti del settore turismo | ITALPMI | 9 | 2025-06-13 ⚠ | 2022-06-13 | 0/1 |  |  |  |
| H07D | CCNL attività e impianti sportivi - addetti delle imprese sportive | CONFEDERAZIONE PMI ITALIA; PMI ITALIA PROFESSIONI; NORD IND… | 9 | 2027-12-31 | 2024-11-26 | 0/1 |  |  |  |
| H449 | dipendenti degli studi professionali | CIU; ESAARCO; CEPA A; ESAARCO Federcoop; ESAARCO Servizi e… | 9 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| A00G | Dipendenti del settore agricolo e florovivaisti | FIDAP IMPRESE | 8 | 2025-12-31 ⚠ | 2021-11-24 | 0/1 |  |  |  |
| A042 | CCNL per i dipendenti delle imprese di attività del settore Agricoltura delle Piccole e Medie Imprese e della… | FEDIMPRESE | 8 | 2018-12-31 ⚠ | 2015-06-01 | 0/1 |  |  |  |
| C057 | CCNL per addetti all'industria metalmeccanica privata e alla installazione impianti | CONFIMITALIA | 8 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| D0M9 | CCNL per i dipendenti da imprese industriali artigiane di lavanderie, tintorie ed affini | PMI ITALIA | 8 | 2026-12-31 | 2022-06-14 | 0/1 |  |  |  |
| F066 | aziende artigiane del legno ed affini | CEPA; CONFIMPRESEITALIA | 8 | 2014-03-01 ⚠ | 2011-01-28 | 0/1 |  |  |  |
| G02B | PMI operanti nel settore Comunicatori d'impresa | CIU; ESAARCO; CEPA A; ESAARCO Servizi e Terziario; SAI; ESA… | 8 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| H491 | Aziende Artigiane Odontotecniche | CEPA; CONFIMPRESEITALIA | 8 | 2014-03-01 ⚠ | 2011-01-28 | 0/1 |  |  |  |
| I157 | CCNL per i dipendenti delle imprese del settore Trasporti e Logistica | ATECA; ANEAS; ASSO PRO; PMIA AUTOTRASPORTI; COOPERATIVE ITA… | 8 | 2025-10-03 ⚠ | 2022-10-03 | 0/2 |  |  |  |
| V513 | dipendenti dagli istituti per il sostentamento del clero | CIU; ESAARCO; CEPA A; ESAARCO Federcoop; ESAARCO Sanità; ES… | 8 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| V91A | CCNL per i dipendenti e i soci lavoratori delle Associazioni ed altre organizzazioni del terzo settore | CONAPI | 8 | 2025-09-30 ⚠ | 2022-09-21 | 0/4 |  |  |  |
| E035 | CCNL per il personale dipendente del settore della panificazione | ITALPMI | 7 | 2025-12-01 ⚠ | 2022-12-01 | 0/1 |  |  |  |
| F08M | imprese edili ed affini | ASP | 7 | 2021-03-11 ⚠ | 2018-02-26 | 0/1 |  |  |  |
| H03J | commercio, distribuzione, servizi | CONFIMPRESA | 7 | 2024-03-31 ⚠ | 2021-03-01 | 0/1 |  |  |  |
| H16C | CCNL Commercio, Terziario, Distribuzione, Servizi, Pubblici Esercizi e Turismo | CONFAZIENDE PMI | 7 | 2027-12-31 | 2025-01-15 | 0/3 |  |  |  |
| T094 | medici dipendenti dalle case di cura private laiche e religiose e da centri di riabilitazione | CIU; ESAARCO; CEPA A; ESAARCO Sanità; ESAARCO Federcoop; SA… | 7 | 2018-11-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| V168 | CCNL per gli addetti delle micro, piccole e medie imprese | FOR ITALY | 7 | 2022-08-02 ⚠ | 2019-08-02 | 0/2 |  |  |  |
| V25B | Formazione Sicurezza e Macchine Industriali | ASFORM | 7 | 2030-12-31 | 2026-02-25 | 0/1 |  |  |  |
| A00M | CCNL per gli Operatori Agricoli e Florovivaisti | CONFIMITALIA | 6 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| G165 | CCNL per il settore Doppiaggio | CONFIMITALIA | 6 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| H02R | CCNL per i dipendenti delle imprese commerciali e dei servizi | AICAST; ASSIMPRESE ITALIA; ATECA; ANEAS; ASSO PRO | 6 | 2025-03-30 ⚠ | 2021-03-29 | 0/2 |  |  |  |
| H47H | CCNL per i dipendenti degli studi professionali e associazioni riconosciute e non riconosciute | GILDA AZIENDE; CONFSAAU | 6 | 2027-01-07 | 2024-01-08 | 0/1 |  |  |  |
| I5G2 | Accordo per la regolazione del rapporto di lavoro dei dirigenti delle Autorità di Sistema Portuale | ASSOPORTI | 6 | 2023-12-31 ⚠ | no | 0/5 |  |  |  |
| K715 | CCNL per i dipendenti delle imprese private esercenti attività di distribuzione, recapito e servizi postali a… | CONAPI | 6 | 2026-12-31 | 2024-05-23 | 0/2 |  |  |  |
| V011 | Contratto Collettivo di Lavoro per i dirigenti delle aziende appartenenti ai Gruppi Stellantis, Iveco group,… | STELLANTIS N.V.; IVECO GROUP N.V.; CNH INDUSTRIAL N.V.; FER… | 6 | 2026-12-31 | 2023-04-28 | 0/1 |  |  |  |
| V231 | dipendenti delle Piccole e Medie Imprese | MIDA | 6 | 2016-05-16 ⚠ | 2013-04-16 | 0/1 |  |  |  |
| A00C | CCNL per i lavoratori agricoli e florovivaisti | FEDERDAT; AEP | 5 | 2028-10-31 | 2025-10-28 | 0/1 |  |  |  |
| A015 | Operai agricoli, florovivaisti e dell'acquacoltura | CONFIMPRESE AGRICOLTURA; CONFIMPRESEITALIA | 5 | 2017-10-31 ⚠ | 2014-10-24 | 0/1 |  |  |  |
| A055 | Lavoratori agricoli | CONFEURO; EUROTER | 5 | 2021-12-31 ⚠ | 2017-06-07 | 0/1 |  |  |  |
| F03C | PMI del settore cemento, calce, gesso | CEPA A; CEPA A COSTRUTTORI EDILI E AFFINI; CILA; LUCI | 5 | 2016-03-25 ⚠ | 2013-03-26 | 0/1 |  |  |  |
| F082 | cooperative di produzione e lavoro dell'edilizia e attività affini | CIU; ESAARCO; CEPA A; ESAARCO Artigianato; ESAARCO Costrutt… | 5 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| F153 | CCNL per i lavoratori impegnati nel settore edilizia e affini | ADLI | 5 | 2026-11-06 ⚠ | 2023-11-07 | 0/2 |  |  |  |
| H343 | CCNL per i lavoratori dipendenti delle imprese dei settori di Ortofrutta, Agrumarie e loro derivati | UNIAP; ASSIDAL | 5 | 2027-11-30 | 2024-11-28 | 0/1 |  |  |  |
| HV5A | CCNL per i dipendenti degli Istituti e Aziende di Servizi Fiduciari | FISAPI; FEDIMI | 5 | 2026-12-31 | 2023-12-19 | 0/1 |  |  |  |
| V940 | lavoratori negli organismi di mediazione ed enti di formazione per mediatori | CIFA; CONFOMEF | 5 | 2016-05-31 ⚠ | 2013-05-28 | 0/1 |  |  |  |
| A063 | Agricoltura e attività affini | FOR ITALY; AIC; FAGRI; ASSOTEC FAGRI; IMPRENDITORI&IMPRESE | 4 | 2019-07-31 ⚠ | 2016-07-21 | 0/1 |  |  |  |
| C081 | CCNL per i dipendenti da aziende esercenti attività del settore e per i dipendenti e soci lavoratori da coope… | FEDERIMPRENDITORI; MILIX | 4 | 2028-12-31 | 2024-10-30 | 0/1 |  |  |  |
| D0M2 | aziende artigiane di lavanderie, tintorie e affini | UNFI | 4 | 2017-07-31 ⚠ | 2014-07-28 | 0/1 |  |  |  |
| G352 | ccnl tra le cooperative e i soci lavoratori intermittenti dello spettacolo ad esse associati | COS | 4 | 2007-12-31 ⚠ | 2003-11-28 | 0/1 |  |  |  |
| H03E | commercio, distribuzione, servizi | UNFI | 4 | 2017-07-31 ⚠ | 2014-07-29 | 0/1 |  |  |  |
| H801 | CCNL per i lavoratori ed impiegati delle imprese operanti nel settore della ristorazione collettiva e attivit… | FMPI; ARCO e PMI | 4 | 2026-12-31 | 2023-03-02 | 0/1 |  |  |  |
| HV48 | CCNL per i lavoratori dipendenti di istituti e aziende del settore vigilanza privata, investigazioni e serviz… | ANAP; VALITALIA PMI | 4 | 2026-10-18 ⚠ | 2023-10-19 | 0/1 |  |  |  |
| HV59 | CCNL per il personale dipendente di istituti, delle imprese di vigilanza privata, di istituti di investigazio… | CONAPI | 4 | 2026-12-31 | 2023-11-10 | 0/2 |  |  |  |
| I030 | CCNL settore Mobilità | CONFIMITALIA | 4 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| I171 | CCNL per i dipendenti delle aziende operanti nel settore outsourcing-insourcing, attività intra processo, sup… | FEDERTERZIARIO; FEDERTERZIARIO LOGISTICA E TRASPORTI | 4 | 2025-12-31 ⚠ | 2022-04-29 | 0/2 |  |  |  |
| J2E6 | CCNL per i dipendenti dei settori del Credito e Finanza | UNIONE | 4 | 2025-06-20 ⚠ | 2022-06-16 | 0/1 |  |  |  |
| K51B | CCNL per i lavoratori ed impiegati delle imprese operanti nel settore dei servizi di pulizia, multiservizi e… | ANEAS; ATECA; ASSO PRO | 4 | 2027-07-30 | 2024-07-29 | 0/1 |  |  |  |
| T24F | CCNL per le scuole Globeducate in Italia | SEG SPA | 4 | 2029-08-31 | 2025-06-23 | 0/1 |  |  |  |
| T424 | CCNL dirigenza Ente Nazionale Risi | ENTE NAZIONALE RISI | 4 | 2027-12-31 | 2025-05-14 | 0/1 |  |  |  |
| T613 | CCNL per i dipendenti delle Aziende, Società ed Enti Pubblici Economici aderenti a CONFAEL | CONFIMITALIA | 4 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| V258 | dipendenti di attività operanti nel campo della sicurezza sul lavoro, qualità e ambiente | AIESIL | 4 | 2015-05-31 ⚠ | 2011-07-20 | 0/1 |  |  |  |
| A019 | Imprese agricole cooperative | CEPA A; ESAARCO; CIU CNE | 3 | 2022-02-21 ⚠ | 2019-02-22 | 0/1 |  |  |  |
| A040 | PMI e Cooperative nel settore agricolo | NORD INDUSTRIALE | 3 | 2018-12-31 ⚠ | 2015-02-26 | 0/1 |  |  |  |
| E00B | soci dipendenti ed i lavoratori dipendenti delle cooperative, aziende artigiane e piccole e medie imprese ese… | FEAGRI; FEAPI; CONFIMED AMPI | 3 | 2016-05-31 ⚠ | 2013-06-01 | 0/1 |  |  |  |
| F08V | CCNL per i dipendenti da aziende PMI e artigiane edili e affini | CAPIMED; FENAILP | 3 | 2024-06-30 ⚠ | 2021-12-28 | 0/1 |  |  |  |
| H342 | CCNL per i dipendenti delle aziende per la lavorazione e distribuzione di ortofrutta ed agrumarie e loro deri… | CONAPI; ITALPMI; ACAI PMI | 3 | 2024-01-31 ⚠ | 2021-02-18 | 0/1 |  |  |  |
| I727 | CCNL per gli ormeggiatori e barcaioli dei porti italiani | CONFIMITALIA | 3 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| I855 | CCNL aeroporti gestione e servizi in appalto per il personale delle aziende e per i dipendenti e/o soci lavor… | CNAI; UNAPI; MCM CNAI | 3 | 2014-06-30 ⚠ | 2011-07-15 | 0/1 |  |  |  |
| K55C | CCNL per i dipendenti dalle imprese artigiane dei servizi di pulizia, disinfezione, disinfestazione, derattiz… | VALITALIA PMI; CONFIMPRESEITALIA; AIFOS; ASSOESERCENTI; ITA… | 3 | 2028-06-30 | 2025-06-24 | 0/2 |  |  |  |
| T017 | CCNL per i dipendenti delle aziende e delle cooperative esercenti attività non medica, anche conto terzi e in… | FEDERDAT, UNSIC, UNSICOOP | 3 | 2028-03-31 | 2025-03-21 | 0/1 |  |  |  |
| T19A | CCNL per i dipendenti delle Imprese Sociali e delle Cooperative operanti nel settore della Scuola Libera | ADLI | 3 | 2026-10-01 ⚠ | 2023-10-02 | 0/2 |  |  |  |
| T27S | CCNL per il settore istruzione e formazione professionale | CONFIMPRESAITALIA | 3 | 2027-01-31 | 2024-01-31 | 0/1 |  |  |  |
| V215 | CCNL per la categoria delle Agenzie di Somministrazione di lavoro | FEDERDAT | 3 | 2025-09-30 ⚠ | 2022-09-27 | 0/1 |  |  |  |
| V249 | CCNL per i dipendenti da enti, aziende e associazioni del settore olistico | CNL; Federazione Nazionale Discipline Olistiche CNL | 3 | 2029-07-14 | 2026-07-15 | 0/1 |  |  |  |
| V740 | CCNL per i dipendenti di aziende e cooperative esercenti attività nel settore Multiservizi, Logistica, Traspo… | FINIMPRESE | 3 | 2027-04-01 | 2024-04-01 | 0/1 |  |  |  |
| D0M0 | aziende artigiane di lavanderie, tintorie e affini | CEPA; CONFIMPRESEITALIA | 2 | 2014-03-01 ⚠ | 2011-01-28 | 0/1 |  |  |  |
| H03G | CCNL per i dipendenti delle PMI del settore terziario, distribuzione e servizi | FEDERIMPRESEITALIA | 2 | 2027-04-20 | 2015-01-14 | 0/3 |  |  |  |
| H04A | micro, piccole e medie imprese, esercenti l'attività nel settore turismo | CEPA A; CEPA A TURISMO; ESAARCO | 2 | 2018-10-28 ⚠ | 2015-10-29 | 0/1 |  |  |  |
| H04L | CCNL per i lavoratori dipendenti di aziende che svolgono attività nel settore del Turismo | AICAST; ASSIMPRESE ITALIA; ATECA; ANEAS; ASSO PRO | 2 | 2025-03-30 ⚠ | 2021-03-29 | 0/1 |  |  |  |
| H168 | CCNL per i dipendenti da Aziende esercenti attività del Commercio, Turismo e Servizi | CONFSIN | 2 | 2027-05-31 | 2024-05-31 | 0/1 |  |  |  |
| H611 | dirigenti ed i quadri di direzione dipendenti da aziende aderenti a Confterziario | ASSOCED; CONFTERZIARIO | 2 | 2007-04-30 ⚠ | 2003-04-18 | 0/1 |  |  |  |
| I159 | CCNL per il personale dipendente del settore Trasporti e Logistica | ITALPMI | 2 | 2026-01-09 ⚠ | 2023-01-09 | 0/1 |  |  |  |
| I658 | CCNL per i marittimi impiegati per attività di charter, diporto commerciale e su navi destinate al noleggio p… | ASSOYACHT; UNILAVORO PMI | 2 | 2029-12-31 | 2025-05-15 | 0/1 |  |  |  |
| J2E0 | quadri direttivi e per il personale delle aree professionali dipendenti dalle imprese creditizie, bancarie, f… | FENAFI; ASSIMEC | 2 | 2019-06-28 ⚠ | 2017-04-10 | 0/1 |  |  |  |
| T147 | CCNL per i dipendenti delle aziende esercenti attività nel settore socio sanitario, assistenziale, educativo… | ITALIA IMPRESA; UNFI | 2 | 2022-01-31 ⚠ | 2019-02-27 | 0/1 |  |  |  |
| T19Q | CCNL per i dipendenti delle Imprese Sociali e degli Enti del Settore Civile | ASI; COPIMI; FEDERAZIONE EUROPEA PIER GIORGIO FRASSATI | 2 | 2027-12-31 | 2025-02-03 | 0/1 |  |  |  |
| T27U | CCNL per i dipendenti delle strutture ed enti di formazione | ASSOESERCENTI; FEDERFORMA | 2 | 2027-01-31 | 2024-01-26 | 0/1 |  |  |  |
| V25G | CCNL per i dipendenti responsabili o addetti alla sicurezza del servizio di prevenzione e protezione aziendal… | FEDERDAT; UNILAVORO PMI; ADLI; FENIMPRESE | 2 | 2029-05-06 | 2026-05-06 | 0/1 |  |  |  |
| V760 | CCNL Innovazione | UCEI | 2 | 2028-12-31 | 2025-05-20 | 0/2 |  |  |  |
| V900 | dipendenti di aziende artigiane, del settore industria e cooperative | CONFIMPRENDITORI | 2 | 2018-03-08 ⚠ | 2015-03-05 | 0/2 |  |  |  |
| V91E | CCNL per i dipendenti e soci lavoratori delle associazioni fino a 50 dipendenti | FMPI | 2 | 2027-12-31 | 2024-12-06 | 0/2 |  |  |  |
| A00A | Operai agricoli e florovivaisti | MIDA | 1 | 2019-12-31 ⚠ | 2015-11-06 | 0/1 |  |  |  |
| A00B | Operai agricoli e florovivaisti | CONFIMPRENDITORI | 1 | 2019-02-14 ⚠ | 2016-02-11 | 0/1 |  |  |  |
| A00D | CCNL per i dipendenti delle PMI del settore Agricoltura (Operai e Florovivaisti) | FEDERIMPRESEITALIA | 1 | 2027-04-20 | 2016-09-30 | 0/2 |  |  |  |
| A00E | Operai agricoli e florovivaisti | UAI; CONFAE | 1 | 2019-12-31 ⚠ | 2016-12-22 | 0/1 |  |  |  |
| A00F | Operai agricoli e florovivaisti | FEDERAZIENDE CONFSAL | 1 | 2022-12-31 ⚠ | 2018-12-01 | 0/1 |  |  |  |
| A013 | Operai agricoli e Florovivaisti | COMPIE AGRICOLTURA CONFEDERAZIONE PICCOLE E MEDIE IMPRESE E… | 1 | 2014-12-16 ⚠ | 2011-12-16 | 0/1 |  |  |  |
| A043 | CCNL per i dipendenti da aziende esercenti attività del settore e per i dipendenti e soci lavoratori da coope… | ADLI; COOPITALIANE | 1 | 2022-12-31 ⚠ | 2019-02-14 | 0/1 |  |  |  |
| A046 | CCNL per gli addetti delle imprese del settore AGRICOLTURA delle Piccole e Medie Imprese | ADLI; ASSIDAL | 1 | 2020-02-28 ⚠ | 2017-03-01 | 0/1 |  |  |  |
| A059 | CCNL per i lavoratori delle aziende del settore Agricoltura, micro, piccole e medie imprese e cooperative | FMPI | 1 | 2026-12-31 | 2023-03-02 | 0/1 |  |  |  |
| A05A | CCNL Agricoltura | ANCORS | 1 | 2026-12-31 | 2022-11-02 | 0/1 |  |  |  |
| A05B | CCNL sulla disciplina del rapporto di lavoro per i lavoratori dipendenti delle imprese esercenti attività nei… | ITALPMI | 1 | 2027-12-17 | 2023-12-18 | 0/1 |  |  |  |
| A069 | CCNL per addetti delle aziende e delle cooperative Agricole, Agrituristiche e Florovivaiste | LEGA IMPRESA | 1 | 2020-10-31 ⚠ | 2017-11-25 | 0/1 |  |  |  |
| A091 | CCNL Settore Agricolo | UNIONE; FDP ITALIA | 1 | 2024-11-01 ⚠ | 2021-11-22 | 0/1 |  |  |  |
| B01G | CCNL per i dipendenti da aziende esercenti attività del settore e per i dipendenti e soci lavoratori da coope… | UNILAVORO PMI; UNIPEL | 1 | 2031-09-24 | 2026-09-25 | 0/1 |  |  |  |
| B102 | CCNL per i dipendenti delle aziende piccole e medie imprese (PMI), delle società cooperative e delle aziende… | CEPA A CHIMICA; CEPA A; ESAARCO; FENAPI | 1 | 2024-01-26 ⚠ | 2021-01-27 | 0/1 |  |  |  |
| B283 | CCNL per le attività minerarie | UNILAVORO PMI | 1 | 2031-09-24 | 2026-09-25 | 0/1 |  |  |  |
| C01T | imprese e cooperative del settore metalmeccanico | ACIS; UNIONLIBERI; FEDERLIBERI | 1 | 2020-12-31 ⚠ | 2016-04-13 | 0/1 |  |  |  |
| E00A | aziende dei settori agroalimentari, agricolo, agrituristico e florovivaistico | CEPA A; CEPA A AGRICOLTURA | 1 | 2015-10-29 ⚠ | 2012-10-30 | 0/1 |  |  |  |
| E07D | CCNL per il personale dipendente delle micro, piccole e medie imprese dei settori di pesca, acquacoltura e ma… | UNIMPRESA; UNIMPRESA Pesca; UNIAP | 1 | 2026-05-31 ⚠ | 2023-06-01 | 0/1 |  |  |  |
| E07E | CCNL per il personale dipendente delle micro, piccole e medie imprese dei settori di pesca, acquacoltura e ma… | CNL; Federazione Nazionale Pesca CNL | 1 | 2028-11-18 | 2025-11-19 | 0/1 |  |  |  |
| F01Y | CCNL per i dipendenti delle Piccole e Medie Imprese Edili artigiane Industriali e Affini | CONFIMPRENDITORI | 1 | 2028-05-31 | 2025-05-27 | 0/2 |  |  |  |
| H03O | intersettoriale: Commercio, Terziario, Distribuzione, Servizi, Pubblici Esercizi e Turismo | LEGA IMPRESA | 1 | 2018-07-31 ⚠ | 2015-11-09 | 0/1 |  |  |  |
| H07C | CCNL Attività dello sport | VALITALIA PMI | 1 | 2028-01-01 | 2024-12-19 | 0/1 |  |  |  |
| H07E | CCNL Settore SPORT - Area dilettantistica | FISAPI; FEDIMI; USFAB; ASSOLAV SPORT | 1 | 2028-06-30 | 2025-07-02 | 0/1 |  |  |  |
| H166 | CCNL per i dipendenti provenienti da aziende del Terziario: Distribuzione commerciale e Servizi | ASIM | 1 | 2026-12-31 | 2023-12-28 | 0/1 |  |  |  |
| H180 | CCNL per i dipendenti di aziende e per i dipendenti e soci lavoratori di cooperative esercenti attività nel s… | Nord Industriale; SEI Confimprese | 1 | 2029-03-31 | 2025-03-26 | 0/1 |  |  |  |
| H345 | CCNL per i dipendenti delle aziende per la lavorazione e distribuzione di ortofrutta ed agrumarie e loro deri… | UNIMPRESA | 1 | 2024-02-29 ⚠ | 2021-03-30 | 0/1 |  |  |  |
| H346 | CCNL Ortofrutticoli e Agrumari | AICAST IMPRESE ITALIA; ASSIMPRESEITALIA NAZIONALE; AIFOS; A… | 1 | 2027-07-31 | 2024-07-24 | 0/4 |  |  |  |
| H540 | CCNL per gli addetti operanti nell'ambito del BEAUTY & WELLNESS | ITALIA IMPRESA; UNFI | 1 | 2022-02-28 ⚠ | 2019-02-28 | 0/1 |  |  |  |
| H688 | CCNL Dipendenti Promozione e Marketing | CONAPI; SEI Confimpresa | 1 | 2029-03-31 | 2025-03-26 | 0/1 |  |  |  |
| I158 | CCNL settore dei trasporti, spedizione merci, logistica ed attività affine e/o ausiliarie | FDP ITALIA; UNIONE | 1 | 2024-11-01 ⚠ | 2021-11-15 | 0/1 |  |  |  |
| I5H1 | lavoratori dei porti delle cooperative del settore trasporti | ADE ITALIA; ADE ITALIA TRASPORTI | 1 | 2013-08-31 ⚠ | 2009-09-02 | 0/1 |  |  |  |
| K325 | CCNL per i lavoratori delle aziende dei servizi di distribuzione e vendita del gas e del ciclo idrico integra… | CONFIMITALIA | 1 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| K577 | CCNL Multiservizi | LEGA IMPRESA; ONSIP | 1 | 2027-12-31 | 2024-06-14 | 0/2 |  |  |  |
| K578 | CCNL Multiservizi | AIFOS; ASSOESERCENTI; CONFIMPRESEITALIA; FEDERAZIONE IMPRES… | 1 | 2028-02-29 | 2025-03-01 | 0/3 |  |  |  |
| K579 | CCNL per i dipendenti da imprese esercenti servizi di pulizia, di servizi integrati e multiservizi | PMI ITALIA; PMI ITALIA PROFESSIONI; NORD INDUSTRIALE; SEI C… | 1 | 2029-03-31 | 2025-03-17 | 0/1 |  |  |  |
| K597 | CCNL Facility Management e Multiservizi ed affini delle piccole e medie imprese dell'artigianato e della coop… | FEDERIMPRENDITORI; MILIX | 1 | 2027-12-31 | 2024-01-24 | 0/1 |  |  |  |
| T032 | Dirigenti AVIS | AVIS | 1 | 2009-12-31 ⚠ | no | 0/2 |  |  |  |
| T14A | CCNL Cooperative Sociali | AECP | 1 | 2028-12-31 | 2025-06-04 | 0/2 |  |  |  |
| T27F | CCNL per i dipendenti delle strutture ed enti di formazione | UNCI | 1 | 2023-11-30 ⚠ | 2020-12-14 | 0/1 |  |  |  |
| T27M | CCNL per i dipendenti delle agenzie, istituti, società ed enti di formazione, istruzione e cultura | ATECA; ANEAS; ASSOPRO | 1 | 2025-05-02 ⚠ | 2022-05-03 | 0/1 |  |  |  |
| T27T | CCNL per i dipendenti delle strutture ed enti di formazione | ITALPMI | 1 | 2027-01-31 | 2024-01-26 | 0/1 |  |  |  |
| T27W | CCNL settori: Istruzione, Formazione professionale, Asili nido | ASIM Formazione; ASIM; CONFEURO; ANDI | 1 | 2028-08-31 | 2025-08-04 | 0/1 |  |  |  |
| T512 | CCNL del personale dirigente dell'ANAS SpA | ANAS SPA | 1 | 2022-12-31 ⚠ | 2003-04-16 | 0/5 |  |  |  |
| V225 | dipendenti dalle PMI e i soci e dipendenti delle cooperative in outsourcing | COOPITALIANE; IMPRESA ITALIA; CONFSAAP; AECP; UPLA; CEPA A;… | 1 | 2017-05-31 ⚠ | 2014-05-28 | 0/1 |  |  |  |
| V24B | CCNL per i dipendenti da enti, aziende e associazioni del settore olistico | PMI ITALIA; PMI ITALIA PROFESSIONI APIP; NORD INDUSTRIALE;… | 1 | 2029-03-31 | 2025-03-17 | 0/1 |  |  |  |
| V71A | CCNL per i lavoratori operanti nei servizi ausiliari della sosta, fiduciari e integrati resi alle imprese e a… | FMPI | 1 | 2027-04-16 | 2024-04-17 | 0/2 |  |  |  |
| V71B | CCNL per i lavoratori operanti nei servizi strumentali e integrati resi alle persone fisiche, alle aziende e… | FMPI | 1 | 2027-12-31 | 2024-12-06 | 0/2 |  |  |  |
| V730 | CCNL INTERSETTORIALE Logistica e trasporti e PMI artigiane | CEPA A; CEPA A Commercio; CEPA A Turismo; CEPA A Trasporti;… | 1 | 2026-04-30 ⚠ | 2023-04-24 | 0/1 |  |  |  |
| V907 | CCNL per i dipendenti dell'Industria ad esclusione del settore edile | FIDAP IMPRESE | 1 | 2025-12-31 ⚠ | 2021-11-22 | 0/1 |  |  |  |
| V930 | CCNL per i dipendenti degli Istituti di Patronato | CIU UNIONQUADRI; CONAPI; CONFIMPRESE ITALIA; FEDERAZIONE PR… | 1 | 2027-12-31 | 2025-01-02 | 0/1 |  |  |  |
| A00N | CCNL per gli operai agricoli e florovivaisti | CAPIMED; FENAILP | 0 | 2025-06-30 ⚠ | 2021-12-28 | 0/1 |  |  |  |
| A00P | CCNL per i lavoratori dipendenti delle imprese esercenti attività nel comparto dell'agricoltura e del florovi… | UNSIC | 0 | 2028-08-31 | 2024-09-19 | 0/2 |  |  |  |
| A00R | CCNL per gli operai e impiegati agricoli e florovivaisti | CILA; ITALIMPRESE; CAI AGROMEC | 0 | 2029-12-31 | 2025-12-12 | 0/1 |  |  |  |
| A044 | PMI e Cooperative nel settore agricolo | FEDIMPRESE; CIU | 0 | 2019-01-31 ⚠ | 2016-01-31 | 0/1 |  |  |  |
| A045 | CCNL per i lavoratori delle aziende del settore Agricoltura, Micro, Piccole e Medie Imprese e Cooperative | ANAP; ALIM | 0 | 2027-02-28 | 2024-02-09 | 0/2 |  |  |  |
| A054 | CCNL per i lavoratori agricoli | CONFUNISCO; FUTURO AGRICOLTURA | 0 | 2030-03-31 | 2021-03-01 | 0/2 |  |  |  |
| A05C | CCNL per i lavoratori dipendenti e soci lavoratori delle imprese cooperative di Attività Agricole | Nord Industriale; Sindacato ACAI; SEI Confimpresa | 0 | 2029-03-31 | 2025-03-17 | 0/1 |  |  |  |
| A067 | Aziende agricole, agrituristiche e florovivaiste | ESAARCO; CEPA; CEPA Agricoltura | 0 | 2019-05-30 ⚠ | 2017-05-31 | 0/1 |  |  |  |
| A06A | dipendenti delle aziende e delle cooeprative agricole, agrituristiche, fattorie didattiche | UCI; ERSAF; AIC; FENAIPA ITALIA | 0 | 2024-02-01 ⚠ | 2021-01-21 | 0/1 |  |  |  |
| A06B | CCNL per i dipendenti delle imprese, condotte in forma singola, societaria o, comunque associata che svolgono… | UNIMPRESA; UNIAP; UNIMPRESA Agricoltura; ASSIDAL | 0 | 2027-10-31 | 2024-10-30 | 0/1 |  |  |  |
| A06E | CCNL per addetti delle aziende e delle cooperative agricole, agrituristiche e florovivaiste | UIPA; UNIDAT | 0 | 2028-05-31 | 2025-09-24 | 0/1 |  |  |  |
| A06F | CCNL per i dipendenti delle aziende e delle cooperative Agricole, Agrituristiche e Florovivaistiche | CNL; Federazione Nazionale Agricoltura CNL | 0 | 2028-11-18 | 2025-11-19 | 0/1 |  |  |  |
| A090 | Primo settore: agricoltura, zootecnia, forestazione | NORD INDUSTRIALE; CONFIMI; FASPI | 0 | 2019-07-31 ⚠ | 2016-07-21 | 0/1 |  |  |  |
| A133 | dipendenti dei consorzi di bonifica e di miglioramento fondiario | CIU; ESAARCO; ESAARCO Federcoop; ESAARCO Agricoltura; ESAAR… | 0 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| B01L | CCNL per i dipendenti da aziende esercenti attività del settore e per i dipendenti e soci lavoratori da coope… | PMI ITALIA; PMI ITALIA PROFESSIONI; NORD INDUSTRIALE; SEI C… | 0 | 2029-03-31 | 2025-03-17 | 0/1 |  |  |  |
| D290 | CCNL per i dipendenti delle aziende conto terzisti, a facon | FEDARCOM; CIFA | 0 | 2009-11-30 ⚠ | 2005-11-30 | 0/1 |  |  |  |
| D292 | aziende e cooperative per lavorazioni in conto terzi a facon | ADLI | 0 | 2019-03-21 ⚠ | 2016-03-22 | 0/1 |  |  |  |
| E00F | CCNL per gli operatori delle imprese del settore agroalimentaree attività affini | FAGRI; FEDAPI | 0 | 2019-07-31 ⚠ | 2018-07-18 | 0/1 |  |  |  |
| E07A | CCL per gli imbarcati su natanti di cooperative di pesca | CEPA A; ESAARCO; CIU CNE | 0 | 2022-02-21 ⚠ | 2019-02-22 | 0/1 |  |  |  |
| F03B | PMI del settore cemento, calce, gesso | CONFIMPRESEITALIA; CONFIMPRESE EDILIZIA; ACS ASSOCIAZIONE C… | 0 | 2015-12-31 ⚠ | 2011-12-22 | 0/1 |  |  |  |
| G02G | CCNL per i dipendenti dei servizi innovativi, dell'informatica, aziende editoriali e delle comunicazioni graf… | CNL | 0 | 2029-02-11 | 2026-03-05 | 0/1 |  |  |  |
| H03H | aziende del terziario di mercato: distribuzione e servizi | CIU; ESAARCO; CEPA A; ESAARCO Servizi e Terziario; ESAARCO… | 0 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| H04X | CCNL per i dipendenti delle aziende esercenti attività del Turismo, Agenzie di Viaggio e Servizi | ADLI | 0 | 2028-01-01 | 2025-02-03 | 0/1 |  |  |  |
| H05P | cooperative esercenti attività ausiliarie e complementari ai principali settori merceologici | UNSIC; UNSICOOP; ASNALI | 0 | 2019-05-31 ⚠ | 2016-05-12 | 0/1 |  |  |  |
| H16D | CCNL per i dipendenti da aziende esercenti attività del settore e per i dipendenti e soci lavoratori da coope… | PMI ITALIA; PMI ITALIA PROFESSIONI; NORD INDUSTRIALE; SEI C… | 0 | 2029-03-31 | 2025-03-21 | 0/1 |  |  |  |
| H16F | CCNL Intersettoriale settore Terziario | UNSIC; FENAPI; ASSOLAV; UNIPA ITALIA; IMPRENDITORITALIA; AE… | 0 | 2028-06-30 | 2025-07-10 | 0/1 |  |  |  |
| H16G | CCNL per i lavoratori dipendenti del settore commercio e somministrazione su area pubblica | VALITALIA PMI; CONFIMPRESEITALIA; AIFOS; ASSOESERCENTI; ITA… | 0 | 2028-06-23 | 2025-06-24 | 0/2 |  |  |  |
| H44B | dipendenti degli studi professionali | FEDERIMPRESEITALIA | 0 | 2019-09-30 ⚠ | 2016-09-30 | 0/1 |  |  |  |
| H479 | Aziende e Studi Professionali: Emotional Manager - Coach - Conselor | COMPIE | 0 | 2014-12-12 ⚠ | 2011-12-13 | 0/1 |  |  |  |
| H47L | CCNL per i dipendenti degli studi e delle attività professionali nonché dei dipendenti dei CAF, delle Società… | FEDERAZIENDE; FEDIMPRESE | 0 | 2028-12-31 | 2025-12-23 | 0/2 |  |  |  |
| H503 | Lavoro Domestico Badanti e Colf del Terziario | COMPIE | 0 | 2014-12-18 ⚠ | 2011-12-15 | 0/1 |  |  |  |
| H504 | Domestici Colf e Badanti | CAPIMED; FENAILP | 0 | 2013-12-31 ⚠ | 2011-11-09 | 0/1 |  |  |  |
| H506 | Lavoro Domestico - Colf e Badanti | CONFIMPRESEITALIA; CONFPENSIONATI; USAE FNEL | 0 | 2013-07-15 ⚠ | 2008-07-15 | 0/1 |  |  |  |
| H508 | COLF e BADANTI | CONFIMEA | 0 | 2028-12-31 | 2025-05-12 | 0/1 |  |  |  |
| H509 | LAVORATORI FAMILIARI, COLF E BADANTI | EUROCOLF; CONFEURO | 0 | 2021-12-31 ⚠ | 2017-06-09 | 0/1 |  |  |  |
| H50A | Domestici - Colf e Badanti - conviventi e non conviventi | SIDA | 0 | 2022-02-28 ⚠ | 2014-03-06 | 0/4 |  |  |  |
| H50C | disciplina del rapporto di lavoro domestico | CIU; ESAARCO; CEPA A; ESAARCO Sanità; ESAARCO Federcoop; SA… | 0 | 2021-03-29 ⚠ | 2018-03-30 | 0/2 |  |  |  |
| H50D | Assistenza Domiciliare non Medica | UNSIC; UNSICOOP; FEDERDAT | 0 | 2020-06-30 ⚠ | 2017-07-13 | 0/1 |  |  |  |
| H50F | lavoratori domestici | FAPI; CESAC | 0 | 2020-10-04 ⚠ | 2017-10-05 | 0/1 |  |  |  |
| H50G | disciplina del rapporto di lavoro domestico | ANAP; PMI ITALIA | 0 | 2019-12-31 ⚠ | 2016-12-14 | 0/3 |  |  |  |
| H50H | Collaboratori Familiari | ASDATCOLF | 0 | 2030-12-31 | 2025-01-08 | 0/1 |  |  |  |
| H50I | dipendenti del settore Lavoro Domestico | FIDAP IMPRESE | 0 | 2025-12-31 ⚠ | 2021-11-23 | 0/1 |  |  |  |
| H50J | CCNL per il personale dipendente del Settore Domestico | CONAPI | 0 | 2023-06-14 ⚠ | 2020-06-15 | 0/1 |  |  |  |
| H50K | CCNL per il personale dipendente del Settore Domestico | CONAPI | 0 | 2021-03-12 ⚠ | 2018-03-13 | 0/2 |  |  |  |
| H50L | CCNL per il personale dipendente del Settore Domestico | FMPI | 0 | 2027-12-31 | 2025-01-14 | 0/2 |  |  |  |
| H50M | Colf e Badanti | LEGA IMPRESA; UIDD | 0 | 2021-02-28 ⚠ | 2017-11-25 | 0/1 |  |  |  |
| H50N | lavoro domestico | CONFIMPRESEITALIA; CONFAE | 0 | 2021-04-06 ⚠ | 2018-03-06 | 0/1 |  |  |  |
| H50P | colf e badanti | DDOMIA; SISTEMA IMPRESA | 0 | 2021-06-30 ⚠ | 2018-06-25 | 0/1 |  |  |  |
| H50Q | CCNL per i dipendenti del Lavoro Domestico | ANIAC; ADICOLF | 0 | 2021-12-31 ⚠ | 2018-10-18 | 0/1 |  |  |  |
| H50S | CCNL sulla disciplina del rapporto di lavoro domestico | UNILAVORO PMI; Associazione FAMILYCARE; FISDAT | 0 | 2031-02-17 | 2026-02-18 | 0/1 |  |  |  |
| H50T | CCNL sulla disciplina del rapporto di lavoro domestico | UIDD | 0 | 2028-05-31 | 2025-09-24 | 0/1 |  |  |  |
| H50U | CCNL disciplinante i rapporti di lavoro domestico | UNSIC; UNSICOLF; ASNALI; ASNALI COLF | 0 | 2024-06-30 ⚠ | 2021-05-25 | 0/1 |  |  |  |
| H50V | CCNL per il personale dipendente del Settore Domestico | FMPI; ARCO | 0 | 2027-10-04 | 2025-11-03 | 0/1 |  |  |  |
| H50W | CCNL Settore Lavoro Domestico | FDP ITALIA; UNIONE | 0 | 2024-11-01 ⚠ | 2021-11-10 | 0/1 |  |  |  |
| H50X | CCNL sulla disciplina del rapporto di lavoro domestico | CONFIMITALIA; CONFIMITALIA Colf e Badanti | 0 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| H50Y | CCNL assistenti familiari | UAI; SEI CONFIMPRESA | 0 | 2027-01-31 | 2023-01-17 | 0/3 |  |  |  |
| H50Z | CCNL per il personale dipendente del settore domestico | ITALPMI | 0 | 2025-10-10 ⚠ | 2022-10-10 | 0/1 |  |  |  |
| H560 | CCNL per i lavoratori impegnati nel lavoro domestico | FITESC; ADLI | 0 | 2027-06-02 | 2024-05-02 | 0/3 |  |  |  |
| H561 | CCNL per i dipendenti da famiglie e datori di lavoro domestico - Colf, Badanti e Baby Sitter | FNUA CASERTA; ASSIDALDEF | 0 | 2031-12-31 | 2025-12-11 | 0/1 |  |  |  |
| HV38 | SECURITY | UNSIC | 0 | 2012-02-28 ⚠ | 2012-03-07 | 0/1 |  |  |  |
| HV47 | SICUREZZA, STEWART, PORTIERATO E CONTROLLO | LEGA IMPRESA | 0 | 2018-12-31 ⚠ | 2015-11-09 | 0/1 |  |  |  |
| HV54 | lavoratori addetti al servizio di vigilanza armata a bordo di navi mercantili battenti bandiera italiana che… | G7 International srl | 0 | 2021-12-31 ⚠ | 2018-03-16 | 0/1 |  |  |  |
| HV58 | CCNL per il personale dipendente di istituti e delle imprese di vigilanza privata e dei servizi fiduciari | ITALPMI | 0 | 2025-12-13 ⚠ | 2022-12-13 | 0/1 |  |  |  |
| I14P | CCNL per i dipendenti della Logistica, Trasporto Merci e Spedizione | CNL; Federazione Nazionale Autotrasportatori CNL | 0 | 2029-05-31 | 2026-06-01 | 0/1 |  |  |  |
| I14T | CCNL per i lavoratori dipendenti del comparto logistica, trasporto merci e spedizioni | FAPI | 0 | 2029-03-31 | 2025-03-18 | 0/1 |  |  |  |
| I8A3 | CCNL per i piloti di velivoli ad ala fissa adibiti ad attività di protezione civile, servizio antincendio bos… | AEI CONFINDUSTRIA FEDERVARIE | 0 | 2024-12-31 ⚠ | 2023-03-01 | 0/2 |  |  |  |
| T09R | CCNL per il personale dipendente delle strutture sanitarie, rsa e delle altre strutture residenziali e socio-… | CONFIMITALIA | 0 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| T24E | CCNL per il personale della scuola non statale | ITALPMI | 0 | 2025-06-28 ⚠ | 2022-06-28 | 0/1 |  |  |  |
| T265 | CCNL per i lavoratori dipendenti degli istituti privati di istruzione e formazione | CESAC; FAPI | 0 | 2029-03-31 | 2025-04-02 | 0/1 |  |  |  |
| T27G | CCNL per i dipendenti delle strutture ed enti di formazione | ADI | 0 | 2023-11-30 ⚠ | 2020-12-14 | 0/1 |  |  |  |
| T27N | CCNL per i dipendenti da Società ed Enti di Formazione | FEDIMPRESE; AIFECS | 0 | 2029-04-01 | 2026-03-23 | 0/1 |  |  |  |
| T27P | CCNL per il personale operante nelle società, imprese ed enti di istruzione e formazione | AIRFOR | 0 | 2029-04-11 | 2026-04-02 | 0/1 |  |  |  |
| T27V | CCNL per i dipendenti delle strutture ed enti di formazione | AICAST IMPRESE ITALIA; ASSIMPRESEITALIA | 0 | 2027-01-31 | 2024-01-26 | 0/1 |  |  |  |
| T27X | CCNL per i dipendenti da Enti di Formazione, da Enti/Fondazioni gestori di corsi di istruzione e cultura in g… | UNIMPRESA; UNIMPRESA Scuola Privata e Enti di Formazione; U… | 0 | 2027-12-31 | 2025-01-07 | 0/2 |  |  |  |
| T815 | CCNL per il personale dipendente, con esclusione dei dirigenti, dei Consorzi ed Enti di Industrializzazione d… | CISE | 0 | 2021-12-31 ⚠ | 2019-08-01 | 0/1 |  |  |  |
| T999 | Regolamento contrattuale DIRIGENTI CISL | CISL | 0 | 2008-03-31 ⚠ | 2004-06-22 | 0/1 |  |  |  |
| V100 | CCNL per i dirigenti, quadri di direzione, quadri, ricercatori e professionisti dipendenti italiani nonchè ci… | UNIMPRESA | 0 | 2012-03-19 ⚠ | 2009-03-19 | 0/1 |  |  |  |
| V234 | dipendenti che svolgono l'attività di "Codista" per le piccole e medie imprese di tutti i settori produttivi | COMFIE; ASSEOPE | 0 | 2017-09-30 ⚠ | 2014-09-02 | 0/1 |  |  |  |
| V236 | CCNL STEM e Professioni Innovative | FEDERITALY | 0 | 2028-12-31 | 2025-11-19 | 0/1 |  |  |  |
| V245 | dipendenti di enti ed aziende del settore olistico | CONFIMPRESA FIPO | 0 | 2020-12-31 ⚠ | 2016-12-27 | 0/1 |  |  |  |
| V246 | dipendenti da Enti, Aziende e Associazioni del settore Olistico | ESAARCO; ESAARCO Olistici; CONFAB | 0 | 2020-02-28 ⚠ | 2017-03-01 | 0/1 |  |  |  |
| V247 | addetti di enti, aziende e cooperative del settore olistico (discipline bionaturali) | LEGA IMPRESA | 0 | 2021-11-30 ⚠ | 2017-11-30 | 0/1 |  |  |  |
| V24A | CCNL per i dipendenti di enti e aziende del settore del benessere olistico | CONFASSOLISTICHE | 0 | 2026-10-01 ⚠ | 2022-09-23 | 0/1 |  |  |  |
| V255 | CCNL per i formatori nel campo della sicurezza sui luoghi di lavoro, per i responsabili e gli addetti al serv… | CEPI | 0 | 2026-07-09 ⚠ | 2023-07-07 | 0/1 |  |  |  |
| V25H | CCNL per RSGSL trasversalmente impiegati in tutti i settori e comparti | ADLI | 0 | 2028-01-09 | 2025-01-10 | 0/2 |  |  |  |
| V25L | CCNL per HSE MANAGER trasversalmente impiegati in tutti i settori e comparti | ADLI; FITESC | 0 | 2028-03-03 | 2025-03-04 | 0/1 |  |  |  |
| V25M | CCNL per i dipendenti di attività operanti nel campo della formazione e orientamento, della sicurezza sul lav… | ADLI | 0 | 2028-05-12 | 2025-05-13 | 0/1 |  |  |  |
| V71C | CCNL per i distributori e noleggiatori di beni strumentali | FEDERDAT; UNSIC; UNSICOOP; AEP; ASP; ASSODIMI ASSONOLO | 0 | 2027-12-31 | 2024-12-04 | 0/1 |  |  |  |
| V731 | CCNL Intersettoriale per il comparto Manifatturiero | CONFIMI INDUSTRIA | 0 | 2027-08-31 | 2024-03-21 | 0/2 |  |  |  |
| V741 | CCNL PMI manifatturiere e facility management | ANCORS | 0 | 2029-12-31 | 2025-07-29 | 0/1 |  |  |  |
| V770 | CCNL per i dipendenti del settore industriale della valorizzazione dei materiali della produzione e del comme… | ANPIT; UNIRIMA; ATECA | 0 | 2028-12-31 | 2025-12-15 | 0/1 |  |  |  |

## Fase 6 — CCNL depositati da poco

| Codice | Contratto | Datori | Dipendenti | Scadenza | Testo completo | PDF | Convertito | Verificato | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A047 | CCNL per i dipendenti delle aziende esercenti attività del settore e per i dipendenti e soci lavoratori da co… | ADLI | 0 | 2028-12-01 | 2025-12-02 | 0/1 |  |  |  |
| A05D | CCNL per i dipendenti delle aziende esercenti attività del settore agricoltura ed assimilabili al suindicato… | ADLI | 0 | 2029-02-01 | 2026-02-01 | 0/2 |  |  |  |
| A06G | CCNL per i lavoratori agricoli, florovivaisti, forestali e della pesca | FUTURO IMPRESA; FENIMPRESE | 0 | 2031-02-17 | 2026-02-18 | 0/1 |  |  |  |
| A06H | CCNL settore agricoltura | FMPI; CONFEURO; CONFLAVORO PMI; UDA; UCI; AIC; CIFA ITALIA;… | 0 | 2030-02-28 | 2026-02-12 | 0/1 |  |  |  |
| C036 | CCNL per i lavoratori dipendenti delle imprese artigiane metalmeccaniche | FEDERAZIENDE; PMI ITALIA; PMI ITALIA PROFESSIONI APIP; SEI… | 0 | 2029-04-02 | 2026-04-03 | 0/1 |  |  |  |
| D294 | CCNL per i lavoratori dipendenti delle imprese di Facon dell'artigianato, delle Piccole e Medie Imprese e del… | FEDERAZIENDE; PMI ITALIA; PMI ITALIA PROFESSIONI APIP; SEI… | 0 | 2031-04-02 | 2026-04-03 | 0/1 |  |  |  |
| E01M | CCNL Industria Alimentare per gli addetti alla produzione e trasformazione di alimenti per l'uomo e gli anima… | ADLI | 0 | 2029-02-08 | 2026-01-12 | 0/1 |  |  |  |
| E01N | CCNL per gli addetti delle industrie del settore alimentare | UNILAVORO PMI | 0 | 2031-02-15 | 2026-02-16 | 0/1 |  |  |  |
| E01P | CCNL piccola e media industria alimentare e della trasformazione alimentare | CONFIMPRENDITORI | 0 | 2029-06-30 | 2026-06-17 | 0/1 |  |  |  |
| F01Z | CCNL per i dipendenti delle imprese artigiane edili e affini | FUTURO IMPRESA; FENIMPRESE | 0 | 2031-04-16 | 2026-04-16 | 0/1 |  |  |  |
| F08Y | CCNL per i dipendenti delle imprese edili artigiane e delle piccole e medie imprese industriali edili ed affi… | CONFAZIENDE PMI | 0 | 2028-12-31 | 2026-02-19 | 0/1 |  |  |  |
| F300 | CCNL settore edile aree tecniche, di ingegneria civile e di alta specializzazione | ITALPMI; ASSOESERCENTI; AIFOS; UNCI; CONFIMPRESEITALIA; UCI… | 0 | 2029-05-31 | 2026-05-22 | 0/1 |  |  |  |
| H02K | CCNL per i lavoratori e le imprese operanti nel settore del gioco pubblico legale e servizi collegati | SEI CONFIMPRESA | 0 | 2029-02-28 | 2026-02-27 | 0/1 |  |  |  |
| H0B2 | CCNL per il settore delle imprese esercenti servizi di intermediazione per attività immobiliari, mediazione i… | AIR ITALIA | 0 | 2028-12-31 | 2026-05-12 | 0/1 |  |  |  |
| H16H | CCNL per il settore del commercio, turismo e servizi terziari | FMPI; ARCO | 0 | 2027-12-31 | 2025-11-03 | 0/1 |  |  |  |
| H16L | CCNL per i dipendenti delle imprese dei servizi, della distribuzione e del terziario | CONFIMPRESEITALIA | 0 | 2030-01-19 | 2026-01-19 | 0/1 |  |  |  |
| H16M | CCNL per i dipendenti delle aziende del commercio, della distribuzione e dei servizi | ACAI PMI | 0 | 2028-12-31 | 2026-06-23 | 0/1 |  |  |  |
| H181 | CCNL per il settore pubblici esercizi | CIPI | 0 | 2029-01-31 | 2026-01-27 | 0/1 |  |  |  |
| H182 | CCNL per il personale dipendente da imprese dei settori turismo e pubblici esercizi | FENIMPRESE | 0 | 2029-02-28 | 2026-02-12 | 0/1 |  |  |  |
| H183 | CCNL turismo, pubblici esercizi, ristorazione e servizi | ACAI PMI | 0 | 2028-12-31 | 2026-06-11 | 0/1 |  |  |  |
| H347 | CCNL settore ortofrutticolo e agrumario | ACAI PMI | 0 | 2029-12-31 | 2026-05-20 | 0/1 |  |  |  |
| H47M | CCNL per i dipendenti e collaboratori degli Studi dei Tributaristi e dei Centri di Elaborazione Dati (CED) | ASSIDALDEF; SEI CONFIMPRESA; UNITI | 0 | 2030-12-31 | 2025-12-11 | 0/1 |  |  |  |
| H539 | CCNL per i lavoratori dipendenti delle imprese di acconciatura, estetica e benessere | FEDERAZIENDE; PMI ITALIA; PMI ITALIA PROFESSIONI APIP; SEI… | 0 | 2029-04-02 | 2026-04-03 | 0/1 |  |  |  |
| H562 | CCNL per i dipendenti dei datori di lavoro domestico | ANPIT; FEDERDOMUS | 0 | 2029-01-31 | 2026-02-09 | 0/1 |  |  |  |
| H563 | CCNL per i dipendenti addetti ai servizi familiari (colf - badanti) | ACAI PMI | 0 | 2028-12-31 | 2025-12-30 | 0/1 |  |  |  |
| H564 | CCNL settore Domestico | FENAPI | 0 | 2029-03-31 | 2026-03-23 | 0/1 |  |  |  |
| H565 | CCNL per i dipendenti da famiglie e datori di lavoro domestico | FEDERAZIENDE; PMI ITALIA; PMI ITALIA PROFESSIONI APIP; SEI… | 0 | 2031-04-02 | 2026-04-03 | 0/1 |  |  |  |
| H642 | CCNL per i dipendenti delle aziende operanti nel settore dell'Informatica | CONFIMPRENDITORI | 0 | 2029-01-31 | 2026-02-06 | 0/1 |  |  |  |
| HV4B | CCNL sicurezza e vigilanza privata | FEDERAZIENDE; PMI ITALIA; PMI ITALIA PROFESSIONI APIP; SEI… | 0 | 2031-04-03 | 2026-04-03 | 0/1 |  |  |  |
| I15A | CCNL per il personale dipendente da imprese dei settori logistica, magazzinaggio e trasporti | FENIMPRESE | 0 | 2029-04-30 | 2026-04-29 | 0/1 |  |  |  |
| I172 | CCNL distribuzione delle merci, della logistica e dei servizi privati | CONFAZIENDE | 0 | 2028-12-31 | 2026-02-03 | 0/1 |  |  |  |
| J132 | CCNL per i dipendenti delle agenzie di assicurazioni | ANIAC | 0 | 2028-12-31 | 2025-12-29 | 0/1 |  |  |  |
| J2E7 | CCNL per i dipendenti dei settori del credito - finanza - assicurazioni | UNSIC; FEDERDAT; ATECA | 0 | 2028-11-30 | 2025-12-02 | 0/1 |  |  |  |
| K51G | CCNL per il personale dipendente da imprese dei settori servizi di pulizia, servizi integrati e multiservizi | FENIMPRESE | 0 | 2029-03-31 | 2026-03-19 | 0/1 |  |  |  |
| K542 | CCNL per le aziende operanti nell'ambito dei servizi ambientali | FMPI | 0 | 2027-12-31 | 2025-12-23 | 0/1 |  |  |  |
| K543 | CCNL per i dipendenti dei settori dei servizi ambientali | CEPA A; ESAARCO; ONAPS; ANCORS | 0 | 2029-02-05 | 2026-02-06 | 0/1 |  |  |  |
| K564 | CCNL per i dipendenti da aziende esercenti attività del settore di servizi di pulizia e servizi integrati | FEDERAZIENDE; FEDIMPRESE | 0 | 2029-04-19 | 2026-04-20 | 0/1 |  |  |  |
| K598 | CCNL per i lavoratori dipendenti delle imprese di facility management | FEDERAZIENDE; PMI ITALIA; PMI ITALIA PROFESSIONI APIP; SEI… | 0 | 2029-04-02 | 2026-04-03 | 0/1 |  |  |  |
| T043 | CCNL Ricerca Clinica | CONFLAVORO PMI | 0 | 2028-10-31 | 2025-11-19 | 0/1 |  |  |  |
| T15A | CCNL per i dipendenti dei Laboratori di Analisi Cliniche e dei Centri Poliambulatoriali | UNILAVORO PMI; FEDERLAB aderente UNILAVORO PMI | 0 | 2030-10-31 | 2025-11-14 | 0/1 |  |  |  |
| T266 | CCNL istruzione privata, formazione e didattica digitale | PMI ITALIA; PMI ITALIA PROFESSIONI APIP; SEI CONFIMPRESA; C… | 0 | 2029-04-02 | 2026-04-03 | 0/1 |  |  |  |
| T27Y | CCNL per i lavoratori addetti alla Formazione, dell'Orientamento, dei Servizi al Lavoro e delle Agenzie per i… | UNSIC; ATECA | 0 | 2030-03-31 | 2026-03-31 | 0/1 |  |  |  |
| T27Z | CCNL FORPRO-26 | ASFORM | 0 | 2029-12-31 | 2026-01-15 | 0/1 |  |  |  |
| T290 | CCNL per la Formazione Continua, Obbligatoria, Professionale e Qualificante (FormaCOPQ) | PMI INTERNATIONAL | 0 | 2028-12-31 | 2026-04-20 | 0/1 |  |  |  |
| V15E | CCNL per i lavoratori delle piattaforme digitali di consegna e della logistica urbana dell'ultimo miglio | CONAPI | 0 | 2028-12-31 | 2026-05-06 | 0/2 |  |  |  |
| V15F | CCNL Rider e lavoratori delle piattaforme digitali | FEDERAZIENDE; PMI ITALIA; PMI ITALIA PROFESSIONI APIP; SEI… | 0 | 2029-04-02 | 2026-04-03 | 0/1 |  |  |  |
| V25N | CCNL per i dipendenti e gli operatori del settore della sicurezza e salute nei luoghi di lavoro | FMPI | 0 | 2027-12-31 | 2026-05-08 | 0/1 |  |  |  |
| V732 | CCNL Intersettoriale per i dipendenti delle filiere biofarmaceutica e biologica | FEDERAZIONE NAZIONALE BIOFARMACEUTICA CNL; CNL | 0 | 2028-11-18 | 2025-11-19 | 0/1 |  |  |  |
| V762 | CCNL FINTECH | CONFIMPRENDITORI; APSP; ASSOFINTECH | 0 | 2028-12-31 | 2025-12-02 | 0/1 |  |  |  |
| V860 | CCNL per i lavoratori dipendenti delle imprese di posa e installazione impianti | FEDERAZIENDE; PMI ITALIA; PMI ITALIA PROFESSIONI APIP; SEI… | 0 | 2029-04-02 | 2026-04-03 | 0/1 |  |  |  |
| V927 | CCNL per i dipendenti delle organizzazioni sindacali di rappresentanza nazionali e territoriali e dei rispett… | ANIAC; ATECA; ADICOLF; CONFIA | 0 | 2028-12-31 | 2025-12-29 | 0/1 |  |  |  |
| V931 | CCNL per i dipendenti e i soci lavoratori delle imprese e cooperative che operano nei Servizi di Patronato, n… | SEI CONFIMPRESA; FNUA CENTRO ITALIA; FNUA CASERTA | 0 | 2030-12-31 | 2025-11-15 | 0/1 |  |  |  |

## Fase 7 — Collaboratori

| Codice | Contratto | Datori | Dipendenti | Scadenza | Testo completo | PDF | Convertito | Verificato | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H670 | collaboratori telefonici dei call center | ASSOCALL CONFCOMMERCIO; ASSOCONTACT CONFCOMMERCIO | 0 | 2025-09-30 ⚠ | 2018-03-01 | 0/15 |  |  |  |
| H675 | Accordo collettivo nazionale per la regolamentazione dell'attività di collaborazione alle imprese che svolgon… | ASSOGROCERY | 0 | 2027-02-18 | 2024-02-19 | 0/1 |  |  |  |
| T099 | Collaboratori di Enti di Ricerca privati, IRCCS E Strutture Sanitarie private | ARIS | 0 | ? | 2015-12-30 | 0/1 |  |  |  |
| T283 | Collaboratori UNIVERSITA' NON STATALI | LUISS;UNIVERSITA' COMMERCIALE LUIGI BOCCONI;UNIVERSITA' CAT… | 0 | 2016-12-09 ⚠ | 2015-12-10 | 0/1 |  |  |  |
| V112 | Accordo collettivo nazionale per la regolamentazione delle collaborazioni coordinate e continuative | AOI; LINK 2007 Cooperazione in Rete | 0 | 2026-12-31 | 2023-12-04 | 0/1 |  |  |  |
| V113 | CCNL per i collaboratori coordinati e continuativi delle società e associazioni sportive dilettantistiche | ANIF | 0 | 2023-08-31 ⚠ | 2021-07-28 | 0/1 |  |  |  |
| V121 | COLLABORAZIONI Coordinate e Continuative | UNPEC | 0 | 2002-12-31 ⚠ | 1998-10-29 | 0/1 |  |  |  |
| V131 | COLLABORAZIONI Coordinate e Continuative | CISI | 0 | 2004-04-03 ⚠ | 2000-04-04 | 0/1 |  |  |  |
| V141 | COLLABORAZIONI Coordinate e Continuative | FEDERTERZIARIO; FEDERTERZIARIO SUD | 0 | 2002-09-30 ⚠ | 2000-10-03 | 0/1 |  |  |  |
| V152 | CCNL per il settore dei servizi di ausilio familiare | PROFESSIONE IN FAMIGLIA; CASABASE | 0 | 2026-12-31 | 2024-03-20 | 0/1 |  |  |  |
| V154 | COLLABORAZIONI Coordinate e Continuative | ANCIC; ASSEPRIM; ASSINTEL; FEDERTELSERVIZI; CONFCOMMERCIO;… | 0 | 2018-12-31 ⚠ | no | 0/1 |  |  |  |
| V172 | Accordo Collettivo Nazionale per la regolamentazione delle Collaborazioni esclusivamente personali nel settor… | ASSIRM CONFINDUSTRIA INTELLECT | 0 | 2019-12-31 ⚠ | 2017-07-24 | 0/1 |  |  |  |

## Fase 8 — Accordi per lavoratori autonomi (AEC)

| Codice | Contratto | Datori | Dipendenti | Scadenza | Testo completo | PDF | Convertito | Verificato | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| G061 | GIORNALI (Edicole Rivendite Giornali) | FIEG; SNAG CONFCOMMERCIO; FENAGI CONFESERCENTI | 0 | 2009-12-31 ⚠ | 1994-03-04 | 0/3 |  |  |  |
| H081 | Accordo Economico Collettivo per la disciplina dei rapporti di agenzia e rappresentanza commerciale nei setto… | CONFINDUSTRIA; CONFCOOPERATIVE | 0 | 2017-12-31 ⚠ | 2002-03-20 | 0/2 |  |  |  |
| H085 | Accordo economico collettivo per la disciplina dei rapporti di agenzia e rappresentanza commerciale del compa… | CNA; CONFARTIGIANATO IMPRESE; CASARTIGIANI; CLAAI | 0 | 2017-12-31 ⚠ | 2014-12-10 | 0/1 |  |  |  |
| H088 | Accordo economico collettivo per la disciplina dei rapporti di agenzia e rappresentanza commerciale nel setto… | CONFAPI | 0 | 2017-12-31 ⚠ | 2014-09-17 | 0/1 |  |  |  |
| H091 | Accordo Economico Collettivo per la disciplina del rapporto di Agenzia e rappresentanza commerciale del setto… | CONFCOMMERCIO; CONFCOOPERATIVE; CONFESERCENTI; FIARC CONFES… | 0 | 2029-06-30 | 2009-02-16 | 0/3 |  |  |  |
| H094 | Accordo economico collettivo per la disciplina del rapporto di agenzia e rappresentanza commerciale del setto… | CIDEC | 0 | 2016-05-31 ⚠ | 2013-06-21 | 0/1 |  |  |  |
| H095 | Accordo economico collettivo per la disciplina del rapporto di agenzia e rappresentanza commerciale del setto… | CIDEC | 0 | 2016-06-30 ⚠ | 2013-07-10 | 0/1 |  |  |  |
| H096 | Accordo economico collettivo per la disciplina del rapporto di agenzia e rappresentanza commerciale del setto… | CIDEC | 0 | 2016-08-30 ⚠ | 2013-09-18 | 0/1 |  |  |  |
| H09A | CCNL per la disciplina del rapporto di AGENZIA E RAPPRESENTANZA COMMERCIALE nei settori del Commercio, Serviz… | UNSIC; ANPIT | 0 | 2026-08-31 ⚠ | 2023-08-31 | 0/1 |  |  |  |
| H09B | CCNL per la disciplina del rapporto degli agenti operanti per conto di società cooperative esercenti attività… | UNCI | 0 | 2018-07-31 ⚠ | 2015-07-27 | 0/2 |  |  |  |
| H09C | Accordo Economico Collettivo nazionale Multicomparto - Disciplina del rapporto di agenzia ex art. 1742 del C.… | CONFIMITALIA | 0 | 2026-11-27 ⚠ | 2023-11-28 | 0/1 |  |  |  |
| H09D | Accordo Economico Collettivo nazionale Multicomparto - Disciplina del rapporto di agenzia ex art. 1742 del C.… | GILDA AZIENDE | 0 | 2026-12-27 ⚠ | 2023-12-28 | 0/1 |  |  |  |
| H0A1 | Accordo economico collettivo per la disciplina del rapporto di agenzia e di rappresentanza commerciale tra i… | ASSOCAP | 0 | 2013-12-31 ⚠ | 2009-04-03 | 0/1 |  |  |  |
| H0C1 | Accordo economico collettivo per la disciplina del rapporto di agenzia e rappresentanza commerciale del setto… | FAPI | 0 | 2016-09-30 ⚠ | 2013-10-25 | 0/1 |  |  |  |
| H0D1 | Accordo economico collettivo per la disciplina del rapporto di agenzia e rappresentanza commerciale del setto… | FAPI | 0 | 2016-09-30 ⚠ | 2013-10-18 | 0/1 |  |  |  |
| H0E1 | Accordo economico collettivo per la disciplina del rapporto di agenzia e rappresentanza commerciale del setto… | FAPI | 0 | 2016-09-30 ⚠ | 2013-10-30 | 0/1 |  |  |  |
| H0F1 | Accordo Economico Collettivo per la disciplina del rapporto di agenzia e rappresentanza commerciale del setto… | CESAC | 0 | 2012-09-30 ⚠ | 2009-09-09 | 0/1 |  |  |  |
| H0L1 | Accordo economico collettivo per la disciplina del rapporto di agenzia e rappresentanza commerciale del setto… | FENAILP | 0 | 2030-04-30 | 2026-04-03 | 0/1 |  |  |  |
| H0L2 | Accordo economico collettivo per la disciplina del rapporto di agenzia e rappresentanza commerciale del setto… | FENAILP | 0 | 2030-05-31 | 2026-04-10 | 0/1 |  |  |  |
| H0L3 | Accordo economico collettivo per la disciplina del rapporto di agenzia e rappresentanza commerciale del setto… | FENAILP | 0 | 2030-05-30 | 2026-04-12 | 0/1 |  |  |  |
| H671 | Accordo Collettivo Nazionale di lavoro degli Operatori telefonici - in modalità outbound - dei Call Center in… | CONFIMITALIA | 0 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| J1A1 | ASSICURAZIONI: Agenti iscritti all'Albo | ANIA | 0 | 2006-12-31 ⚠ | 2003-12-23 | 0/1 |  |  |  |
| J2E2 | Accordo collettivo nazionale di lavoro per i mediatori dei crediti | FENAFI; UFIC; CONFIMPRESEITALIA; CIDEC; CEPI UCI; FENAILP | 0 | 2015-02-28 ⚠ | no | 0/1 |  |  |  |
| J2E3 | Accordo collettivo nazionale di lavoro degli agenti in servizi finanziari | FENAFI; UFIC; CONFIMPRESEITALIA; CIDEC; CEPI UCI; FENAILP | 0 | 2015-02-28 ⚠ | no | 0/1 |  |  |  |
| J2E4 | Agenti in attività finanziarie | UFI | 0 | 2008-12-31 ⚠ | 2004-10-21 | 0/1 |  |  |  |
| V159 | Accordo Quadro Associazione Domus | ASSOCOAZIONE NAZIONALE DOMUS; ASSOCIAZIONE PROFESSIONALE TA… | 0 | 2021-12-31 ⚠ | 2018-07-17 | 0/1 |  |  |  |
| V15A | CCNL per la disciplina dell'attività di consegna di beni per conto altrui, svolta da lavoratori autonomi, c.d… | ASSODELIVERY | 0 | 2023-11-02 ⚠ | 2020-09-15 | 0/1 |  |  |  |
| V15B | CCNL per la disciplina dell'attività di consegna di beni per conto altrui, svolta da lavoratori autonomi, c.d… | CNL | 0 | 2024-09-30 ⚠ | 2021-10-01 | 0/1 |  |  |  |
| V15C | CCNL per la disciplina dell'attività di consegna di beni per conto terzi, svolta da lavoratori autonomi, c.d.… | CONFIMITALIA | 0 | 2028-06-30 | 2025-07-01 | 0/1 |  |  |  |
| V15D | CCNL per la disciplina dell'attività di consegna di beni per conto terzi, svolta da lavoratori autonomi, c.d.… | FITESC; ADLI | 0 | 2027-05-01 | 2024-05-02 | 0/2 |  |  |  |
| V160 | Rapporti di lavoro non subordinato (FOR.ITALY) | FAGRI; FAPI; AIC; SISTEMA INDUSTRIA DELL'AREA VASTA; IMPREN… | 0 | 2017-12-31 ⚠ | 2015-05-14 | 0/1 |  |  |  |
| V161 | Accordo relativo ai soci lavoratori di cooperative con rapporto di lavoro non dipendente | UNCI | 0 | 2011-06-01 ⚠ | no | 0/1 |  |  |  |
| V163 | Accordo Economico Collettivo buone prassi per la regolamentazione del lavoro autonomo | FOR ITALY; FAMAR | 0 | 2019-12-31 ⚠ | 2017-04-20 | 0/2 |  |  |  |
| V164 | CCNL per la tutela dei Lavoratori Autonomi | ESAARCO Confederazione Esercenti Agricoltori Artigiani Comm… | 0 | 2020-07-13 ⚠ | 2017-07-14 | 0/1 |  |  |  |

Fonte: [archivio dei contratti collettivi del CNEL](https://www.cnel.it/archivio-contratti).

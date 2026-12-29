// Mostra le risposte registrate in dati.js e, se ci sono, in dati-reali.js (scripts/demo.py). Solo con l'LLM acceso chiama il server: llm/chiedi.php.
const reali = Boolean(window.REALI); // i contratti veri stanno solo sul sito: senza, resta quello inventato
const contratti = window.REALI ?? [{ id: "servizi-digitali", nome: "Contratto inventato", ...window.DATI }];
let contratto, versioni, articoli, domande, confronti; // cambiano con il contratto scelto
const $ = (id) => document.getElementById(id);
const crea = (tag, testo = "", classe = "") => Object.assign(document.createElement(tag), { textContent: testo, className: classe });
const leggibile = (iso) => new Date(iso + "T12:00").toLocaleDateString("it-IT", { day: "numeric", month: "long", year: "numeric" });
const comprende = (v, giorno) => v.dal <= giorno && giorno <= v.al;
const oggi = new Date().toLocaleDateString("sv-SE"); // AAAA-MM-GG
const PRIME = 7; // quante domande si vedono prima di "mostra tutte"

let versione;
let aperta = null; // la domanda mostrata
let estesa = false;
let acceso = false; // l'LLM: lo accende chi visita, se il server lo permette
let serveChiave = true; // falso se il server mette a disposizione la sua
let turno = 0; // cambia a ogni scelta: una risposta in ritardo non copre quella che si sta leggendo

// Stesse regole di retrieval.py: minuscole, niente parole comuni, niente vocali finali
const STOPWORD = new Set(("il lo la i gli le un una uno di a da in con su per tra fra e o che del dello della dei degli delle al allo alla ai agli alle dal dalla nel nella nei nelle sul sulla è sono ho ha hai mi ti si se non quanti quante quanto quanta come cosa qual quale quali quando chi").split(" "));
const tokenizza = (testo) => (testo.toLowerCase().match(/\d+(?:\.\d+)*|[\p{L}\p{N}_]+/gu) ?? [])
  .filter((p) => !STOPWORD.has(p)).map((p) => p.replace(/[aeiouàèéìòù]+$/, "") || p);

// BM25: conta di più una parola rara, di meno una ripetuta o in un testo lungo
function classifica(ricerca, voci, testoDi, quante) {
  const documenti = voci.map((v) => tokenizza(testoDi(v)));
  const media = documenti.reduce((somma, d) => somma + d.length, 0) / documenti.length;
  const termini = [...new Set(tokenizza(ricerca))];
  return voci.map((voce, i) => {
    let punti = 0;
    for (const t of termini) {
      const f = documenti[i].filter((x) => x === t).length;
      if (!f) continue;
      const con = documenti.filter((d) => d.includes(t)).length;
      const idf = Math.log((documenti.length - con + 0.5) / (con + 0.5) + 1);
      punti += (idf * f * 2.5) / (f + 1.5 * (0.25 + (0.75 * documenti[i].length) / media));
    }
    return { voce, punti };
  }).filter((r) => r.punti > 0).sort((a, b) => b.punti - a.punti).slice(0, quante).map((r) => r.voce);
}

function segnaGiorno(giorno) {
  const [inizio, fine, qui] = [versioni[0].dal, versioni.at(-1).al, giorno].map((d) => Date.parse(d));
  const quota = (qui - inizio) / (fine - inizio);
  $("segno").hidden = false;
  $("segno").style.left = `${quota * 100}%`;
  $("giorno").textContent = leggibile(giorno);
}

function mostraPeriodi() {
  $("periodi").replaceChildren(...versioni.map((v) => {
    const b = crea("button");
    b.type = "button";
    b.setAttribute("aria-pressed", v === versione);
    b.append(crea("strong", `Contratto ${v.dal.slice(0, 4)}\u2011${v.al.slice(0, 4)}`), crea("span", versioni.length === 1 ? `Dal ${leggibile(v.dal)}` : v === versioni.at(-1) ? "Dopo il rinnovo" : "Prima del rinnovo"));
    b.onclick = () => { if (v !== versione) { estesa = false; $("data").value = comprende(v, oggi) ? oggi : v.al; apriVersione(v); } };
    return b;
  }));
}

// Prima le domande che si possono confrontare tra le due versioni
function diVersione(v) {
  const prime = confronti.flat().map((i) => domande[i]);
  return [...prime, ...domande.filter((d) => !prime.includes(d))].filter((d) => comprende(v, d.data));
}

function vocePer(d) {
  const ripetuta = domande.some((x) => x !== d && x.domanda === d.domanda); // stessa domanda, giorno diverso
  const b = crea("button", d.domanda + (ripetuta ? ` (${leggibile(d.data)})` : ""), "voce");
  b.type = "button";
  b.setAttribute("aria-current", d === aperta);
  b.onclick = () => apri(d, true);
  return b;
}

function mostraDomande() {
  const tutte = diVersione(versione);
  const visibili = estesa ? tutte : tutte.slice(0, PRIME);
  if (aperta && !visibili.includes(aperta)) visibili.push(aperta);
  $("domande").replaceChildren(...visibili.map((d) => { const li = crea("li"); li.append(vocePer(d)); return li; }));
  $("tutte").hidden = tutte.length <= PRIME;
  $("tutte").textContent = estesa ? "Mostra meno domande" : `Mostra tutte le ${tutte.length} domande`;
}

// Il testo degli articoli usa solo paragrafi, elenchi e tabelle. Sempre textContent, mai HTML.
function corpoArticolo(testo) {
  return testo.split("\n\n").map((blocco) => {
    const righe = blocco.split("\n");
    if (righe.every((r) => r.startsWith("- "))) {
      const ul = crea("ul");
      ul.append(...righe.map((r) => crea("li", r.slice(2))));
      return ul;
    }
    if (righe.every((r) => r.startsWith("|"))) {
      const tabella = crea("table");
      righe.filter((r) => !/^[|\s-]+$/.test(r)).forEach((r, i) => {
        const tr = crea("tr");
        tr.append(...r.split("|").slice(1, -1).map((cella) => crea(i ? "td" : "th", cella.trim())));
        tabella.append(tr);
      });
      return tabella;
    }
    return crea("p", blocco);
  });
}

function mostraArticolo(a, passaggi = []) {
  const pulita = (frase) => frase.replace(/^[\s|•-]+|[\s|;]+$/g, "").replace(/\s*\|\s*/g, ", ");
  const dettagli = crea("details", "", "articolo");
  const riga = crea("summary");
  riga.append(crea("mark", a.nome), ` ${a.rubrica}`, ...passaggi.map((p) => crea("q", pulita(p))), crea("small", "Leggi l'articolo intero"));
  const corpo = crea("div", "", "corpo");
  corpo.append(...corpoArticolo(a.testo));
  dettagli.append(riga, corpo);
  return dettagli;
}

function mostraFoglio(contenuto, scorri) {
  $("foglio").replaceChildren(...contenuto);
  if (scorri && matchMedia("(max-width: 760px)").matches) $("foglio").scrollIntoView({ block: "start" });
}

function apri(d, scorri = false) {
  turno++;
  aperta = d;
  versione = versioni.find((v) => comprende(v, d.data));
  mostraPeriodi();
  segnaGiorno(d.data);
  mostraDomande();
  const contenuto = [crea("p", d.domanda, "chiesta"), crea("p", d.risposta, "risposta")];
  if (d.calcolata) contenuto.push(crea("p", "Risultato calcolato dal programma con i numeri dell'articolo.", "nota"));
  const gruppo = confronti.find((g) => g.some((i) => domande[i] === d));
  if (gruppo) {
    const altre = crea("div", "", "altre");
    altre.append(...gruppo.map((i) => {
      const b = crea("button", leggibile(domande[i].data));
      b.type = "button";
      b.setAttribute("aria-current", domande[i] === d);
      b.onclick = () => { apri(domande[i]); $("foglio").querySelector('.altre [aria-current="true"]').focus(); };
      return b;
    }));
    contenuto.push(crea("h3", "La stessa cosa, chiesta in un altro giorno"), altre);
  }
  if (d.fonti.length) contenuto.push(crea("h3", "Da dove viene"), ...d.fonti.map((f) => mostraArticolo(articoli[f.id], f.passaggi)));
  mostraFoglio(contenuto, scorri);
}

function apriVersione(v) {
  const prima = diVersione(v)[0];
  if (prima) return apri(prima);
  turno++;
  aperta = null;
  versione = v;
  mostraPeriodi();
  mostraDomande();
  $("segno").hidden = true;
  mostraFoglio([crea("p", "Per questa versione non ci sono risposte registrate.", "risposta"), crea("p", "Accendi l'LLM per fare una domanda.", "nota")], false);
}

function scegli(id) {
  contratto = contratti.find((c) => c.id === id);
  ({ versioni, articoli, domande, confronti } = contratto);
  estesa = false;
  $("data").value = oggi;
  apriVersione(versioni.find((v) => comprende(v, oggi)) ?? versioni.at(-1));
}

function cerca(testo) {
  turno++;
  const candidate = diVersione(versione);
  const uguale = candidate.find((d) => tokenizza(d.domanda).join(" ") === tokenizza(testo).join(" "));
  if (uguale) return apri(uguale, true);
  aperta = null;
  mostraDomande();
  $("segno").hidden = true;
  const simili = classifica(testo, candidate, (d) => d.domanda, 3);
  const vicini = classifica(testo, Object.keys(articoli).filter((id) => versione.dal <= articoli[id].dal && articoli[id].al <= versione.al), (id) => articoli[id].indice, 3);
  const contenuto = [crea("p", testo, "chiesta")];
  if (!simili.length && !vicini.length) {
    contenuto.push(crea("p", "Nessuna domanda registrata contiene queste parole.", "risposta"), crea("p", "Prova con ferie, preavviso o straordinario, oppure accendi l'LLM.", "nota"));
  } else {
    contenuto.push(crea("p", "Questa domanda non è tra quelle registrate.", "risposta"), crea("p", "Qui l'LLM è spento: vedi ciò che contiene parole simili, non una risposta.", "nota"));
    if (simili.length) contenuto.push(crea("h3", "Domande simili con risposta"), ...simili.map(vocePer));
    if (vicini.length) contenuto.push(crea("h3", "Articoli con parole simili"), ...vicini.map((id) => mostraArticolo(articoli[id])));
  }
  mostraFoglio(contenuto, true);
}

async function chiedi(domanda, giorno) {
  const mio = ++turno;
  const suo = contratto; // chi legge può cambiarlo mentre aspetta
  aperta = null;
  versione = versioni.find((v) => comprende(v, giorno)) ?? versione;
  mostraPeriodi();
  mostraDomande();
  if (versioni.some((v) => comprende(v, giorno))) segnaGiorno(giorno);
  else $("segno").hidden = true;
  const chiesta = crea("p", domanda, "chiesta");
  mostraFoglio([chiesta, crea("p", "Leggo il contratto…", "risposta")], true);
  $("invia").disabled = true;
  let contenuto;
  try {
    const r = await fetch("llm/chiedi.php", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ contratto: contratto.id, domanda, data: giorno, ...(serveChiave && { chiave: $("chiave").value.trim() }) }),
    });
    const dati = await r.json();
    if (!r.ok) throw new Error(dati.errore);
    const nota = `Generata adesso, ${reali ? suo.nome : "sul contratto"} in vigore il ${leggibile(giorno)}.${dati.calcolata ? " Risultato calcolato dal programma con i numeri dell'articolo." : ""}`;
    contenuto = [crea("p", dati.risposta, "risposta"), crea("p", nota, "nota")];
    if (dati.fonti.length) contenuto.push(crea("h3", "Da dove viene"), ...dati.fonti.map((f) => mostraArticolo(f.articolo ?? suo.articoli[f.id], f.passaggi)));
  } catch (errore) {
    const testo = errore instanceof TypeError || errore instanceof SyntaxError ? "Il server non risponde. Riprova tra poco." : errore.message;
    contenuto = [crea("p", testo, "risposta")];
  }
  $("invia").disabled = false;
  if (mio === turno) mostraFoglio([chiesta, ...contenuto], false);
}

function accendi(si) {
  acceso = si;
  $("llm").setAttribute("aria-checked", si);
  $("stato").textContent = si ? "acceso" : "spento";
  $("etichetta").textContent = si ? "Scrivi la tua domanda" : "Cerca o scrivi la tua";
  $("invia").textContent = si ? "Chiedi" : "Cerca";
  $("opzioni").hidden = !si;
  $("data").disabled = !si;
  $("riga-chiave").hidden = !serveChiave;
  $("chiave").disabled = !si || !serveChiave;
  if (!si) $("chiave").value = ""; // la chiave vive solo in questo campo: niente cookie né localStorage
}

// L'interruttore compare solo se il server può chiamare l'LLM, e su una connessione protetta: di lì passa la chiave
async function controllaLLM() {
  try {
    const r = await fetch("llm/chiedi.php");
    const stato = await r.json();
    serveChiave = stato.acceso !== true;
    $("interruttore").hidden = !window.isSecureContext || (serveChiave && stato.chiave_personale !== true);
  } catch {} // senza PHP restano le risposte registrate
}

$("llm").onclick = () => accendi(!acceso);
$("tutte").onclick = () => { estesa = !estesa; mostraDomande(); };
$("modulo").onsubmit = (e) => {
  e.preventDefault();
  const testo = $("testo").value.trim();
  if (testo.length >= 3) acceso ? chiedi(testo, $("data").value) : cerca(testo);
};
$("contratto").append(...contratti.map((c) => new Option(c.nome, c.id)));
$("contratto").onchange = () => scegli($("contratto").value);
if (reali) {
  $("riga-contratto").hidden = false;
  $("etichetta-demo").textContent = "Demo sui contratti collettivi veri";
  $("origine").textContent = "I testi vengono dall'archivio nazionale dei contratti del CNEL, convertiti in automatico: possono contenere errori, fa fede il testo ufficiale.";
}
scegli(contratti[0].id);
accendi(false);
controllaLLM();

// Una chat per contratto, con le risposte registrate in dati.js e, se ci sono, in dati-reali.js (scripts/demo.py).
// Solo con l'LLM acceso chiama il server: llm/chiedi.php.
const reali = Boolean(window.REALI); // i contratti veri stanno solo sul sito: senza, resta quello inventato
const contratti = window.REALI ?? [{ id: "servizi-digitali", nome: "Contratto inventato", ...window.DATI }];
const $ = (id) => document.getElementById(id);
const crea = (tag, testo = "", classe = "") => Object.assign(document.createElement(tag), { textContent: testo, className: classe });
const bottone = (testo, classe, premuto) => Object.assign(crea("button", testo, classe), { type: "button", onclick: premuto });
const leggibile = (iso) => new Date(iso + "T12:00").toLocaleDateString("it-IT", { day: "numeric", month: "long", year: "numeric" });
const anni = (v) => `${v.dal.slice(0, 4)}\u2011${v.al.slice(0, 4)}`;
const comprende = (v, giorno) => v.dal <= giorno && giorno <= v.al;
const SUGGERITE = 4;
const SCAMBI = 4; // quanta conversazione mandare con una domanda: la ricorda la pagina, non il server

let aperto; // il contratto della chat sullo schermo
let acceso = false; // l'LLM: lo accende chi visita, se il server lo permette
let serveChiave = true; // falso se il server mette a disposizione la sua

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

// La frase citata sta nel messaggio come la citazione di una chat. Premendola si legge l'articolo.
function citazione(a, passaggi) {
  const pulita = (frase) => frase.replace(/^[\s|•-]+|[\s|;]+$/g, "").replace(/\s*(?:\|\s*)+/g, ", ");
  const dettagli = crea("details", "", "citazione");
  const riga = crea("summary");
  riga.append(crea("strong", `${a.nome} ${a.rubrica}`), ...passaggi.map((p) => crea("q", pulita(p))), crea("small", "Leggi l'articolo"));
  const corpo = crea("div", "", "corpo");
  corpo.append(...corpoArticolo(a.testo));
  dettagli.append(riga, corpo);
  return dettagli;
}

function messaggio(c, chi, ...contenuto) {
  const bolla = crea("div", "", `bolla ${chi}`);
  bolla.append(crea("span", chi === "mia" ? "Tu:" : "Assistente:", "solo-lettori"), ...contenuto);
  c.filo.append(bolla);
  return bolla;
}

// Il separatore delle chat, ma con il giorno a cui si riferisce la risposta: decide la versione del contratto
function segnaGiorno(c, giorno) {
  if (!giorno || c.giorno === giorno) return;
  c.giorno = giorno;
  c.filo.append(crea("p", `Contratto in vigore il ${leggibile(giorno)}`, "giorno"));
}

function domandaIn(c, testo, giorno) {
  segnaGiorno(c, giorno);
  return messaggio(c, "mia", crea("p", testo));
}

function mostraDa(c, bolla) {
  if (c === aperto) $("filo").scrollTop = bolla.offsetTop - 56; // si parte dalla domanda, anche se la risposta è lunga
}

function ricorda(c, domanda, risposta, giorno) {
  c.scambi = [...c.scambi, { domanda, risposta: risposta.slice(0, 400), giorno }].slice(-SCAMBI);
}

function registrata(c, d) {
  c.fatte.add(d);
  ricorda(c, d.domanda, d.risposta, d.data);
  const mia = domandaIn(c, d.domanda, d.data);
  const contenuto = [crea("p", d.risposta), ...d.fonti.map((f) => citazione(c.articoli[f.id], f.passaggi))];
  const altre = (c.confronti.find((g) => g.some((i) => c.domande[i] === d)) ?? []).map((i) => c.domande[i]).filter((x) => x !== d);
  if (altre.length) {
    const riga = crea("div", "", "risposte-rapide");
    riga.append(...altre.map((x) => bottone(`E il ${leggibile(x.data)}?`, "", () => registrata(c, x))));
    contenuto.push(riga);
  }
  contenuto.push(crea("small", d.calcolata ? "Registrata, calcolata dal programma" : "Registrata", "stato"));
  messaggio(c, "sua", ...contenuto);
  suggerisci();
  mostraDa(c, mia);
}

function cerca(c, testo) {
  const cercata = tokenizza(testo).join(" ");
  const uguali = c.domande.filter((d) => tokenizza(d.domanda).join(" ") === cercata);
  if (uguali.length) return registrata(c, uguali.sort((a, b) => b.data.localeCompare(a.data))[0]);
  const mia = domandaIn(c, testo);
  const simili = classifica(testo, c.domande, (d) => d.domanda, 3);
  const riga = crea("div", "", "risposte-rapide");
  riga.append(...simili.map((d) => bottone(etichetta(c, d), "", () => registrata(c, d))));
  const come = $("accesso").hidden ? "" : " Per farla davvero accendi l'LLM.";
  messaggio(c, "sua", crea("p", `Questa domanda non è tra quelle registrate.${come}${simili.length ? " Le più simili:" : ""}`), riga);
  mostraDa(c, mia);
}

async function chiedi(c, domanda) {
  const mia = domandaIn(c, domanda);
  const attesa = messaggio(c, "sua", crea("p", "Leggo il contratto…", "attesa"));
  mostraDa(c, mia);
  $("invia").disabled = true;
  let contenuto, giorno;
  try {
    const r = await fetch("llm/chiedi.php", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ contratto: c.id, domanda, precedenti: c.scambi, ...(serveChiave && { chiave: $("chiave").value.trim() }) }),
    });
    const dati = await r.json();
    if (!r.ok) throw new Error(dati.errore);
    giorno = dati.data; // lo ricava il server dalla domanda: si mostra sempre, così un errore si vede
    const stato = dati.calcolata ? "Generata adesso, calcolata dal programma" : "Generata adesso";
    ricorda(c, dati.capita ?? domanda, dati.risposta, giorno);
    // Se la domanda è stata completata con quelle di prima si mostra come: un fraintendimento si vede subito
    const capita = dati.capita ? [crea("small", `Ho capito: «${dati.capita}»`, "stato capita")] : [];
    contenuto = [...capita, crea("p", dati.risposta), ...dati.fonti.map((f) => citazione(f.articolo ?? c.articoli[f.id], f.passaggi)), crea("small", stato, "stato")];
  } catch (errore) {
    const guasto = errore instanceof TypeError || errore instanceof SyntaxError;
    contenuto = [crea("p", guasto ? "Il server non risponde. Riprova tra poco." : errore.message)];
  }
  $("invia").disabled = false;
  attesa.remove(); // un messaggio nuovo e non modificato, così lo annuncia anche chi legge lo schermo a voce
  segnaGiorno(c, giorno);
  messaggio(c, "sua", ...contenuto);
  mostraDa(c, mia);
}

// Prima quelle che si possono confrontare in giorni diversi, poi dalla versione più recente
function ordinate(c) {
  const prime = c.confronti.map((g) => c.domande[g.at(-1)]);
  const altre = c.domande.filter((d) => !prime.includes(d));
  const attuale = (d) => comprende(c.versioni.at(-1), d.data);
  return [...prime, ...altre.filter(attuale), ...altre.filter((d) => !attuale(d))];
}

function etichetta(c, d) {
  const ripetuta = c.domande.some((x) => x !== d && x.domanda === d.domanda); // stessa domanda, giorno diverso
  return d.domanda + (ripetuta ? ` (${leggibile(d.data)})` : "");
}

function suggerisci() {
  const c = aperto;
  const nuove = ordinate(c).filter((d) => !c.fatte.has(d)).slice(0, SUGGERITE);
  const tutte = bottone(`Tutte le ${c.domande.length} domande`, "tutte", () => { elenca(c); $("tutte").showModal(); });
  $("suggerite").replaceChildren(tutte, ...nuove.map((d) => bottone(etichetta(c, d), "", () => registrata(c, d))));
  $("suggerite").scrollLeft = 0;
  $("suggerite").hidden = c.domande.length === 0;
}

function elenca(c) {
  $("lista").replaceChildren(...[...c.versioni].reverse().flatMap((v) => {
    const ul = crea("ul");
    ul.append(...ordinate(c).filter((d) => comprende(v, d.data)).map((d) => {
      const li = crea("li");
      li.append(bottone(etichetta(c, d), "", () => { $("tutte").close(); registrata(c, d); }));
      return li;
    }));
    return ul.children.length ? [crea("h3", `Contratto ${anni(v)}`), ul] : [];
  }));
}

function apri(c) {
  aperto = c;
  $("nome").textContent = c.nome;
  $("periodo").textContent = `Contratto ${c.versioni.map(anni).join(" e ")}`;
  $("filo").replaceChildren(c.filo);
  $("filo").scrollTop = 0;
  for (const b of $("contratti").querySelectorAll("button")) b.setAttribute("aria-current", b.value === c.id);
  document.body.classList.add("in-chat"); // sul telefono si vede l'elenco oppure la chat
  suggerisci();
}

function prepara(c) {
  c.fatte = new Set();
  c.scambi = [];
  c.filo = crea("div", "", "messaggi");
  c.filo.append(crea("p", reali
    ? "I testi vengono da fonti pubbliche, come l'archivio dei contratti del CNEL, e sono convertiti in automatico: fa fede quello ufficiale."
    : "Questo contratto è inventato, scritto con la struttura di quelli veri.", "info"));
  messaggio(c, "sua", crea("p", "Chiedimi di paga, ferie, malattia o preavviso. Ti rispondo citando l'articolo in vigore quel giorno. Se nel contratto non c'è, te lo dico."));
  const b = bottone("", "", () => { apri(c); $("testo").focus({ preventScroll: true }); });
  b.value = c.id;
  b.append(crea("strong", c.nome), crea("span", `${c.domande.length} domande con risposta registrata`));
  const li = crea("li");
  li.append(b);
  $("contratti").append(li);
}

// Sta sopra l'elenco dei contratti: sul telefono bisogna prima tornarci
function mostraChiave() {
  document.body.classList.remove("in-chat");
  $("chiave").focus();
}

function accendi(si) {
  acceso = si;
  $("llm").setAttribute("aria-checked", si);
  $("testo").placeholder = si ? "Scrivi una domanda" : "Cerca tra le domande registrate";
  $("opzioni").hidden = !si;
  $("invito").hidden = si || $("accesso").hidden;
  $("suggerite").classList.toggle("nascoste", si);
  $("riga-chiave").hidden = !si || !serveChiave;
  $("chiave").disabled = !si || !serveChiave;
  if (!si) $("chiave").value = ""; // la chiave vive solo in questo campo: niente cookie né localStorage
}

// L'interruttore compare solo se il server può chiamare l'LLM, e su una connessione protetta: di lì passa la chiave
async function controllaLLM() {
  try {
    const r = await fetch("llm/chiedi.php");
    const stato = await r.json();
    serveChiave = stato.acceso !== true;
    $("accesso").hidden = !window.isSecureContext || (serveChiave && stato.chiave_personale !== true);
    $("invito").hidden = acceso || $("accesso").hidden;
    if (!serveChiave) $("invito").textContent = "Fai una domanda tua: accendi l'LLM";
  } catch {} // senza PHP restano le risposte registrate
}

$("llm").onclick = $("invito").onclick = () => {
  accendi(!acceso);
  if (acceso) serveChiave ? mostraChiave() : $("testo").focus();
};
// Dalla chiave si passa alla domanda
$("chiave").onkeydown = (e) => {
  if (e.key !== "Enter") return;
  document.body.classList.add("in-chat");
  $("testo").focus();
};
$("indietro").onclick = () => document.body.classList.remove("in-chat");
$("chiudi").onclick = () => $("tutte").close();
$("modulo").onsubmit = (e) => {
  e.preventDefault();
  const testo = $("testo").value.trim();
  if (testo.length < 3 || $("invia").disabled) return;
  if (acceso && serveChiave && !$("chiave").value.trim()) return mostraChiave();
  $("testo").value = "";
  acceso ? chiedi(aperto, testo) : cerca(aperto, testo);
};
contratti.forEach(prepara);
apri(contratti[0]);
if (aperto.domande.length) registrata(aperto, ordinate(aperto)[0]); // una prima risposta già in vista
$("filo").scrollTop = 0;
accendi(false);
controllaLLM();

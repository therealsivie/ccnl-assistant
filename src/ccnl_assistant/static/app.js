// Una chat per contratto. La conversazione vive solo in questa pagina: il server non conserva niente.
const $ = (id) => document.getElementById(id);
const crea = (tag, testo = "", classe = "") => Object.assign(document.createElement(tag), { textContent: testo, className: classe });
const bottone = (testo, classe, premuto) => Object.assign(crea("button", testo, classe), { type: "button", onclick: premuto });
const leggibile = (iso) => new Date(iso + "T12:00").toLocaleDateString("it-IT", { day: "numeric", month: "long", year: "numeric" });
const oggi = new Date().toLocaleDateString("sv-SE"); // AAAA-MM-GG, nel fuso di chi legge
const comprende = (v, giorno) => v.valido_dal <= giorno && giorno <= v.valido_al;
const ESEMPI = ["Quanto vale il buono pasto?", "Che preavviso serve se mi dimetto?", "Quanti giorni di ferie ho?"];
// Una chat in più, senza un contratto suo: lo capisce il server dalla domanda. In "scelto" c'è quello capito
const daCapire = { nome: "Non so quale contratto", versioni: [], giorno: oggi };
const ESEMPI_DA_CAPIRE = ["Lavoro in un negozio: quanti giorni di ferie ho?", "Faccio la colf: che preavviso serve se mi dimetto?"];
let contratti = []; // quelli caricati nel database

// I titoli ufficiali cominciano tutti allo stesso modo: si mostra da dove diventano diversi
function breve(nome) {
  const resto = nome.replace(/^contratto collettivo nazionale d(i|el) lavoro /i, "")
    .replace(/^(per i dipendenti da(lle)?|per la categoria delle|sulla disciplina del) /i, "");
  return resto[0].toUpperCase() + resto.slice(1);
}

let aperto; // il contratto della chat sullo schermo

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
function citazione(fonte) {
  const pulita = (frase) => frase.replace(/^[\s|•-]+|[\s|;]+$/g, "").replace(/\s*(?:\|\s*)+/g, ", ");
  const nome = fonte.articolo.startsWith("Tabella") ? fonte.articolo : `Art. ${fonte.articolo}`;
  const dettagli = crea("details", "", "citazione");
  const riga = crea("summary");
  riga.append(crea("strong", `${nome} ${fonte.rubrica}${fonte.parte ? `, parte ${fonte.parte}` : ""}`), ...fonte.passaggi.map((p) => crea("q", pulita(p))), crea("small", "Leggi l'articolo"));
  const corpo = crea("div", "", "corpo");
  corpo.append(crea("p", `Valido dal ${leggibile(fonte.valido_dal)} al ${leggibile(fonte.valido_al)}.`), ...corpoArticolo(fonte.testo));
  dettagli.append(riga, corpo);
  return dettagli;
}

function messaggio(filo, chi, ...contenuto) {
  const bolla = crea("div", "", `bolla ${chi}`);
  bolla.append(crea("span", chi === "mia" ? "Tu:" : "Assistente:", "solo-lettori"), ...contenuto);
  filo.append(bolla);
  return bolla;
}

function mostraDa(filo, bolla) {
  if (filo === aperto.filo) $("filo").scrollTop = bolla.offsetTop - 56; // si parte dalla domanda, anche se la risposta è lunga
}

// I contratti tra cui scegliere: la stessa domanda si rifà a quello premuto
function scelte(c, domanda) {
  const riga = crea("div", "", "risposte-rapide");
  riga.append(...contratti.filter((x) => x !== c.scelto).map((x) => bottone(x.nome, "", () => {
    if ($("invia").disabled || !$("data").reportValidity()) return;
    c.precedenti = c.precedenti.filter((s) => s.domanda !== domanda); // la risposta di prima riguardava un altro contratto
    scegli(c, x);
    chiedi(c, domanda, x);
  })));
  return riga;
}

function scegli(c, contratto) {
  c.scelto = contratto;
  c.versioni = contratto?.versioni ?? [];
  if (c === aperto) mostraVersioni();
}

// Il contratto è una deduzione: si mostra da che cosa nasce e si può cambiare
function contrattoCapito(c, domanda, indizio) {
  const cambia = bottone("Non è il mio contratto", "cambia", () => cambia.replaceWith(scelte(c, domanda)));
  return [crea("small", `Ho scelto questo contratto perché hai scritto «${indizio}». Controlla che sia quello in busta paga.`, "stato capita"), cambia];
}

async function chiedi(c, domanda, contratto = c) {
  const { filo, precedenti } = c; // con "Nuova chat" cambiano: una risposta in ritardo resta in quella vecchia
  const giorno = c.giorno;
  if (c.segnato !== giorno) {
    c.segnato = giorno;
    filo.append(crea("p", `Contratto in vigore il ${leggibile(giorno)}`, "giorno"));
  }
  const mia = messaggio(filo, "mia", crea("p", domanda));
  const attesa = messaggio(filo, "sua", crea("p", contratto === daCapire ? "Cerco il contratto giusto…" : "Leggo il contratto…", "attesa"));
  mostraDa(filo, mia);
  $("invia").disabled = true;
  mostraEsempi();
  let contenuto;
  try {
    const r = await fetch("/api/domanda", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ domanda, ccnl: contratto.ccnl, attuale: c.scelto?.ccnl, data: giorno, precedenti: precedenti.slice(-4) }),
    });
    const dati = await r.json();
    if (!r.ok) throw new Error(typeof dati.detail === "string" ? dati.detail : "La domanda deve avere tra 3 e 500 caratteri.");
    const intera = dati.capita ?? domanda;
    precedenti.push({ domanda: intera, risposta: dati.risposta, data: dati.data });
    // Se la domanda è stata completata con quelle di prima si mostra come: un fraintendimento si vede subito
    const capita = dati.capita ? [crea("small", `Ho capito: «${dati.capita}»`, "stato capita")] : [];
    // La domanda può parlare di un altro periodo ("nel 2023"): la data scelta in alto non cambia, ma si dice quale ho letto
    if (dati.data !== giorno) capita.push(crea("small", `Ho letto il contratto in vigore il ${leggibile(dati.data)}`, "stato capita"));
    contenuto = [...capita, crea("p", dati.risposta), ...dati.fonti.map(citazione)];
    if (dati.calcolata) contenuto.push(crea("small", "Calcolata dal programma con i numeri dell'articolo", "stato"));
    if (c === daCapire && filo === c.filo) {
      scegli(c, contratti.find((x) => x.ccnl === dati.ccnl));
      // Qui il contratto può cambiare: sotto ogni risposta resta scritto da quale viene
      if (c.scelto) contenuto.push(crea("small", c.scelto.nome, "stato"));
      else contenuto.push(scelte(c, intera));
      if (dati.indizio) contenuto.push(...contrattoCapito(c, intera, dati.indizio));
    }
  } catch (errore) {
    const guasto = errore instanceof TypeError || errore instanceof SyntaxError;
    contenuto = [crea("p", guasto ? "Il server non risponde. Controlla che sia avviato e riprova." : errore.message, "errore")];
  }
  $("invia").disabled = false;
  attesa.remove(); // un messaggio nuovo e non modificato, così lo annuncia anche chi legge lo schermo a voce
  messaggio(filo, "sua", ...contenuto);
  mostraDa(filo, mia);
  mostraEsempi();
}

function mostraVersioni() {
  const c = aperto;
  $("data").value = c.giorno;
  $("versioni").replaceChildren(...c.versioni.map((v) => {
    const b = bottone(`${v.valido_dal.slice(0, 4)}\u2011${v.valido_al.slice(0, 4)}`, "", () => {
      c.giorno = comprende(v, oggi) ? oggi : v.valido_al;
      mostraVersioni();
    });
    b.setAttribute("aria-pressed", comprende(v, c.giorno));
    return b;
  }));
  if (c === daCapire) $("versioni").prepend(crea("span", c.scelto ? `Ora leggo: ${c.scelto.nome}` : "Lo capisco dal lavoro che fai"));
}

function mostraEsempi() {
  const c = aperto;
  const iniziata = c.precedenti.length > 0 || c.filo.querySelector(".mia") !== null;
  $("suggerite").replaceChildren(...(iniziata
    ? [bottone("Nuova chat", "tutte", () => { ricomincia(c); apri(c); $("testo").focus(); })]
    : (c === daCapire ? ESEMPI_DA_CAPIRE : ESEMPI).map((testo) => bottone(testo, "", () => { if (!$("invia").disabled) chiedi(c, testo); }))));
}

function ricomincia(c) {
  c.precedenti = [];
  c.segnato = null;
  c.filo = crea("div", "", "messaggi");
  if (c === daCapire) Object.assign(c, { scelto: undefined, versioni: [] });
  messaggio(c.filo, "sua", crea("p", c === daCapire
    ? "Dimmi che lavoro fai e che cosa vuoi sapere. Scelgo il contratto e ti rispondo con la frase esatta da cui viene la risposta. Se non è chiaro, te lo chiedo."
    : "Chiedi quello che vuoi sapere sul contratto. Ogni risposta mostra la frase esatta da cui viene; se il contratto non lo dice, te lo dico."));
}

function apri(c) {
  aperto = c;
  $("nome").textContent = c.nome;
  $("filo").replaceChildren(c.filo);
  $("filo").scrollTop = $("filo").scrollHeight;
  for (const b of $("contratti").querySelectorAll("button")) b.setAttribute("aria-current", b.value === (c.ccnl ?? ""));
  document.body.classList.add("in-chat"); // sul telefono si vede l'elenco oppure la chat
  mostraVersioni();
  mostraEsempi();
}

async function carica() {
  let versioni = [];
  try {
    const r = await fetch("/api/versioni");
    if (r.ok) versioni = await r.json();
  } catch {}
  const perCodice = new Map();
  for (const v of versioni) {
    const c = perCodice.get(v.ccnl) ?? { ccnl: v.ccnl, versioni: [], giorno: oggi };
    c.versioni.push(v);
    c.nome = breve(v.nome); // vale il nome della versione più recente
    perCodice.set(v.ccnl, c);
  }
  contratti = [...perCodice.values()];
  if (!contratti.length) {
    $("nome").textContent = "Nessun contratto disponibile";
    $("filo").append(crea("p", "Controlla che il database sia avviato e che i contratti siano caricati, poi ricarica la pagina.", "info"));
    document.body.classList.add("in-chat");
    $("testo").disabled = $("invia").disabled = $("data").disabled = true;
    return;
  }
  // Con un contratto solo non c'è niente da capire
  for (const c of contratti.length > 1 ? [daCapire, ...contratti] : contratti) {
    ricomincia(c);
    const b = bottone("", "", () => { apri(c); $("testo").focus({ preventScroll: true }); });
    b.value = c.ccnl ?? "";
    b.append(crea("strong", c.nome), crea("span", c === daCapire ? "Scrivi che lavoro fai" : c.versioni.map((v) => `${v.valido_dal.slice(0, 4)}\u2011${v.valido_al.slice(0, 4)}`).join(" e ")));
    const li = crea("li");
    li.append(b);
    $("contratti").append(li);
  }
  apri(contratti[0]);
}

$("data").oninput = () => { if ($("data").value) { aperto.giorno = $("data").value; mostraVersioni(); } };
$("indietro").onclick = () => document.body.classList.remove("in-chat");
$("modulo").onsubmit = (e) => {
  e.preventDefault();
  const testo = $("testo").value.trim();
  if (testo.length < 3 || $("invia").disabled || !$("data").reportValidity()) return;
  $("testo").value = "";
  chiedi(aperto, testo);
};
carica();

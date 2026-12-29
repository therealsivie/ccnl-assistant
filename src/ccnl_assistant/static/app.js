// Una chat per contratto. La conversazione vive solo in questa pagina: il server non conserva niente.
const $ = (id) => document.getElementById(id);
const crea = (tag, testo = "", classe = "") => Object.assign(document.createElement(tag), { textContent: testo, className: classe });
const bottone = (testo, classe, premuto) => Object.assign(crea("button", testo, classe), { type: "button", onclick: premuto });
const leggibile = (iso) => new Date(iso + "T12:00").toLocaleDateString("it-IT", { day: "numeric", month: "long", year: "numeric" });
const oggi = new Date().toLocaleDateString("sv-SE"); // AAAA-MM-GG, nel fuso di chi legge
const comprende = (v, giorno) => v.valido_dal <= giorno && giorno <= v.valido_al;
const ESEMPI = ["Quanto vale il buono pasto?", "Che preavviso serve se mi dimetto?", "Quanti giorni di ferie ho?"];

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

async function chiedi(c, domanda) {
  const { filo, precedenti } = c; // con "Nuova chat" cambiano: una risposta in ritardo resta in quella vecchia
  const giorno = c.giorno;
  if (c.segnato !== giorno) {
    c.segnato = giorno;
    filo.append(crea("p", `Contratto in vigore il ${leggibile(giorno)}`, "giorno"));
  }
  const mia = messaggio(filo, "mia", crea("p", domanda));
  const attesa = messaggio(filo, "sua", crea("p", "Leggo il contratto…", "attesa"));
  mostraDa(filo, mia);
  $("invia").disabled = true;
  mostraEsempi();
  let contenuto;
  try {
    const r = await fetch("/api/domanda", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ domanda, ccnl: c.ccnl, data: giorno, precedenti: precedenti.slice(-4) }),
    });
    const dati = await r.json();
    if (!r.ok) throw new Error(typeof dati.detail === "string" ? dati.detail : "La domanda deve avere tra 3 e 500 caratteri.");
    precedenti.push({ domanda, risposta: dati.risposta });
    contenuto = [crea("p", dati.risposta), ...dati.fonti.map(citazione)];
    if (dati.calcolata) contenuto.push(crea("small", "Calcolata dal programma con i numeri dell'articolo", "stato"));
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
}

function mostraEsempi() {
  const c = aperto;
  const iniziata = c.precedenti.length > 0 || c.filo.querySelector(".mia") !== null;
  $("suggerite").replaceChildren(...(iniziata
    ? [bottone("Nuova chat", "tutte", () => { ricomincia(c); apri(c); $("testo").focus(); })]
    : ESEMPI.map((testo) => bottone(testo, "", () => { if (!$("invia").disabled) chiedi(c, testo); }))));
}

function ricomincia(c) {
  c.precedenti = [];
  c.segnato = null;
  c.filo = crea("div", "", "messaggi");
  messaggio(c.filo, "sua", crea("p", "Chiedi quello che vuoi sapere sul contratto. Ogni risposta mostra la frase esatta da cui viene; se il contratto non lo dice, te lo dico."));
}

function apri(c) {
  aperto = c;
  $("nome").textContent = c.nome;
  $("filo").replaceChildren(c.filo);
  $("filo").scrollTop = $("filo").scrollHeight;
  for (const b of $("contratti").querySelectorAll("button")) b.setAttribute("aria-current", b.value === c.ccnl);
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
  const contratti = new Map();
  for (const v of versioni) {
    const c = contratti.get(v.ccnl) ?? { ccnl: v.ccnl, versioni: [], giorno: oggi };
    c.versioni.push(v);
    c.nome = v.nome; // vale il nome della versione più recente
    contratti.set(v.ccnl, c);
  }
  if (!contratti.size) {
    $("nome").textContent = "Nessun contratto disponibile";
    $("filo").append(crea("p", "Controlla che il database sia avviato e che i contratti siano caricati, poi ricarica la pagina.", "info"));
    document.body.classList.add("in-chat");
    $("testo").disabled = $("invia").disabled = $("data").disabled = true;
    return;
  }
  for (const c of contratti.values()) {
    ricomincia(c);
    const b = bottone("", "", () => { apri(c); $("testo").focus({ preventScroll: true }); });
    b.value = c.ccnl;
    b.append(crea("strong", c.nome), crea("span", c.versioni.map((v) => `${v.valido_dal.slice(0, 4)}\u2011${v.valido_al.slice(0, 4)}`).join(" e ")));
    const li = crea("li");
    li.append(b);
    $("contratti").append(li);
  }
  apri(contratti.values().next().value);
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

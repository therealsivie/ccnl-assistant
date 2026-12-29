// Prima di disegnare la pagina: riprende il tema scelto sul resto del sito
try {
  const tema = localStorage.getItem("theme");
  if (tema === "light" || tema === "dark") document.documentElement.dataset.theme = tema;
} catch {}

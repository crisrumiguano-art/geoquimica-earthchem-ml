// Código común a todas las páginas: navegación, aparición al hacer scroll, pestañas,
// lectura de CSV (tablas que exporta R) y estilo de los gráficos Plotly.

const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
// Números en español, coma decimal. En las tablas: ni con punto de miles siempre (9.389, no 9389; los años no, 1935)
// y hi con todos sus decimales (16,4630).
const fmt = (n, dec = 2, col = "") => Number(n).toLocaleString("es", { maximumFractionDigits: dec,
  minimumFractionDigits: col === "hi" ? dec : 0, useGrouping: col === "ni" ? "always" : "auto" });
const esc = t => String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;");

// Menú y pie de página: se arman aquí, en un solo lugar, para todas las páginas. Para agregar, quitar o renombrar una
// página se edita solo MENU; cada HTML trae <nav id="nav"> vacío y <footer data-nota="…"> con su nota propia.
const RAIZ = new URL("../", document.currentScript.src);   // la carpeta docs/ (funciona en GitHub Pages y en local)
const MENU = [  // [data-pagina, ruta desde docs/, texto, unidad]
  ["inicio", "", "Introducción"], ["equipo", "equipo/", "Equipo"],
  ["descriptiva", "descriptiva/", "Descriptiva", "U1"], ["inferencial", "inferencial/", "Inferencial", "U2"],
  ["regresion", "regresion/", "Regresión", "U3"], ["ml", "ml/", "Machine learning", "U4"],
  ["conclusiones", "conclusiones/", "Conclusiones"],
];
document.getElementById("nav").innerHTML = `<a class="marca" href="${RAIZ}"><b>Pt</b>Geoquímica PetDB</a><ul>${MENU.map(([p, ruta, texto, u]) =>
  `<li><a data-p="${p}" href="${new URL(ruta, RAIZ)}">${u ? `<span class="u">${u}</span>` : ""}${texto}</a></li>`).join("")}</ul>`;
const pie = document.querySelector("footer");
if (pie) pie.innerHTML = `<span class="academico">Proyecto <b>estrictamente académico</b>, sin fines comerciales, desarrollado para la asignatura Estadística y Probabilidades (FIGEMPA – Universidad Central del Ecuador).</span>
  <span>Datos: Astromaterials Data Synthesis / EarthChem PetDB (<a href="https://search.astromat.org/">search.astromat.org</a>), 13/10/2026, CC BY 4.0.</span>
  ${pie.dataset.nota ? `<span>${pie.dataset.nota}</span>` : ""}
  <span><a class="repo" href="https://github.com/crisrumiguano-art/geoquimica-earthchem-ml"><img src="${RAIZ}img/logos/github.svg" alt="" width="14" height="14" style="vertical-align:-2px;filter:invert(1);margin-right:.35rem">Código y datos en GitHub</a></span>`;

// Navegación: página actual marcada y fondo sólido al bajar (en la portada empieza transparente)
const nav = document.getElementById("nav");
const pagina = document.body.dataset.pagina;
document.querySelectorAll(".nav ul a[data-p]").forEach(a => { if (a.dataset.p === pagina) a.setAttribute("aria-current", "page"); });
if (pagina !== "inicio") nav.classList.add("fija");
addEventListener("scroll", () => nav.classList.toggle("solid", scrollY > 40), { passive: true });

// Aviso de proyecto académico: al inicio de cada página, sin botón de cerrar (pedido del docente, 16/11/2026);
// compacto desde el 18/11/2026 porque el bloque grande tapaba media pantalla en el celular. La Introducción
// lleva el aviso en grande en su propio HTML (pedido del docente, 22/11/2026), así que ahí no se repite.
if (!document.querySelector(".aviso-grande"))
  document.querySelector(".hero-in")?.insertAdjacentHTML("afterbegin", `<div class="aviso" role="note">
  <b>Proyecto estrictamente académico</b><span>FIGEMPA – UCE · sin fines comerciales</span></div>`);

// Documentos de R (RPubs) dentro de la página: el docente pidió que se abran al tocar la variable, no en un enlace
// aparte (22/11/2026). Se muestra la copia local de docs/rpubs/ (la misma que está en rpubs.com/rosemeri) en un
// <dialog> modal. Cualquier enlace a rpubs.com/rosemeri/<slug> de cualquier página abre aquí su copia local.
const RPUBS = new URL("../rpubs/", document.currentScript.src);
const CONNECT = fetch(new URL("../data/connect_cloud.json", document.currentScript.src)).then(r => r.ok ? r.json() : {}).catch(() => ({}));
const visor = document.createElement("dialog");
visor.className = "visor-rpubs";
visor.setAttribute("closedby", "any");
visor.setAttribute("aria-labelledby", "visor-titulo");
visor.innerHTML = `<div class="visor-barra"><h2 id="visor-titulo"></h2>
  <a class="visor-ext" target="_blank" rel="noopener">RPubs ↗</a>
  <a class="visor-ext visor-cc" target="_blank" rel="noopener" hidden>Connect Cloud ↗</a>
  <form method="dialog"><button class="visor-cerrar" aria-label="Cerrar">✕</button></form></div>
  <iframe title="Documento de R"></iframe>`;
document.body.append(visor);
visor.addEventListener("close", () => { visor.querySelector("iframe").src = "about:blank"; });
if (!("closedBy" in HTMLDialogElement.prototype)) {  // Safari: cerrar al tocar fuera sin closedby
  const fuera = e => { const r = visor.getBoundingClientRect();
    return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom; };
  let abajoFuera = false;
  visor.addEventListener("pointerdown", e => { abajoFuera = fuera(e); });
  visor.addEventListener("pointerup", e => { if (abajoFuera && fuera(e)) visor.close(); });
}
// slug de rpubs.com/rosemeri (desc-01-ambiente-tectonico, inf-01-…, reg-01-…) -> archivo local (01_ambiente_tectonico.html)
const archivoRPubs = slug => slug.replace(/^desc-/, "").replaceAll("-", "_") + ".html";
function abrirRPubs(slug, titulo) {
  visor.querySelector("#visor-titulo").textContent = titulo;
  visor.querySelector(".visor-ext").href = "https://rpubs.com/rosemeri/" + slug;
  const cc = visor.querySelector(".visor-cc"), doc = archivoRPubs(slug).replace(".html", "");
  cc.hidden = true;   // copia en Posit Connect Cloud (R/connect_cloud/publicar.R), si existe
  CONNECT.then(m => { if (m[doc]) { cc.href = m[doc].connect; cc.hidden = false; } });
  visor.querySelector("iframe").src = new URL(archivoRPubs(slug), RPUBS);
  visor.showModal();
}
document.addEventListener("click", e => {
  const a = e.target.closest('a[href^="https://rpubs.com/rosemeri/"]');
  if (!a || a.closest(".visor-rpubs") || e.ctrlKey || e.metaKey || e.shiftKey) return;
  const slug = a.getAttribute("href").split("/").pop();
  if (!slug) return;  // el perfil del equipo sí se abre en RPubs
  e.preventDefault();
  const cerca = a.closest(".bloque, .rev, section")?.querySelector("h3, h4");   // «Documento R en RPubs» no sirve de título
  const tr = a.closest("tr");                                                  // en las tablas resumen el enlace dice «abrir»:
  const fila = tr && [...tr.cells].slice(0, 3).map(c => c.textContent.trim()).join(" · ");   // tipo · variable · modelo
  abrirRPubs(slug, a.dataset.titulo || fila || cerca?.textContent.trim() || a.textContent.trim());
});

// En el celular el menú se desliza de lado: llevar a la vista la página actual
document.querySelector('.nav ul a[aria-current="page"]')?.scrollIntoView({ block: "nearest", inline: "center" });

// Aparición al hacer scroll
const io = new IntersectionObserver(es => es.forEach(e => {
  if (e.isIntersecting) { e.target.classList.add("ver"); io.unobserve(e.target); }
}), { threshold: .1 });
document.querySelectorAll(".rev").forEach(el => io.observe(el));

// Pestañas genéricas: <div class="pestanas"><button data-panel="id">…  + paneles con esos id
function pestanas(grupo, alCambiar) {
  const tabs = [...grupo.querySelectorAll("button")];
  tabs.forEach(b => b.addEventListener("click", () => {
    tabs.forEach(t => { t.setAttribute("aria-selected", t === b); document.getElementById(t.dataset.panel).hidden = t !== b; });
    if (alCambiar) alCambiar(b.dataset.panel);
  }));
}

// CSV de R (write.csv): campos entre comillas, separador coma, NA / Inf / -Inf
async function leerCSV(url) {
  const texto = (await (await fetch(url)).text()).trim();
  const campos = linea => [...linea.matchAll(/("([^"]*)"|[^,]*)(,|$)/g)].map(m => m[2] ?? m[1]).slice(0, -1);
  const [cab, ...filas] = texto.split(/\r?\n/).map(campos);
  return filas.map(f => Object.fromEntries(cab.map((c, i) => [c, f[i]])));
}

// Tabla HTML a partir de filas de leerCSV. columnas: [[clave, título, decimales?], ...]
// Las TDF (columnas ni y hi) cierran en 100 %: hi con 4 decimales (indicación del docente, 13/12/2026);
// si aun así queda 0,0001 de más o de menos, se ajusta en la clase con mayor resto. Se agrega la fila TOTAL.
function cierra100(filas, columnas) {
  if (!columnas.some(([k]) => k === "hi") || !filas.length || !("ni" in filas[0])) return filas;
  const n = filas.reduce((s, f) => s + +f.ni, 0);
  const exacto = filas.map(f => +f.ni / n * 1e6);
  const hi = exacto.map(e => Math.floor(Math.round(e * 1e6) / 1e6));
  const faltan = 1e6 - hi.reduce((s, h) => s + h, 0);
  exacto.map((e, i) => [e - hi[i], i]).sort((a, b) => b[0] - a[0]).slice(0, faltan).forEach(([, i]) => hi[i]++);
  const total = { total: true, [columnas[0][0]]: "TOTAL", ni: n, hi: 100 };
  return [...filas.map((f, i) => ({ ...f, hi: hi[i] / 1e4 })), total];
}

function tabla(contenedor, filas, columnas) {
  filas = cierra100(filas, columnas);
  const valor = (v, dec, k) => {
    if (v === undefined || v === "NA" || v === "Inf" || v === "-Inf" || v === "") return "—";
    return dec === undefined || isNaN(+v) ? esc(v) : fmt(+v, dec, k);
  };
  contenedor.innerHTML = `<table><thead><tr>${columnas.map(([, t, d]) => `<th${d !== undefined ? ' class="n"' : ""}>${t}</th>`).join("")}</tr></thead>
    <tbody>${filas.map(f => `<tr${f.total ? ' class="total"' : f.MC === "NA" ? ' class="abierta"' : ""}>${columnas.map(([k, , d]) =>
      `<td${d !== undefined ? ' class="n"' : ""}>${f.total && f[k] === undefined ? "" : valor(f[k], d, k)}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
}

// Estilo común de Plotly
function base(extra = {}) {
  const axis = { gridcolor: css("--grid"), linecolor: css("--axis"), zeroline: false,
                 tickfont: { color: css("--muted") }, title: { font: { color: css("--text-secondary") } } };
  return Object.assign({
    paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)",
    font: { family: '"Instrument Sans", "Segoe UI", sans-serif', color: css("--text-secondary"), size: 12 },
    margin: { l: 56, r: 16, t: 8, b: 44 }, bargap: 0.15, showlegend: false,
    hoverlabel: { bgcolor: css("--surface-2"), bordercolor: css("--axis"), font: { color: css("--text-primary") } },
    xaxis: { ...axis }, yaxis: { ...axis },
  }, extra);
}
const cfg = { displaylogo: false, responsive: true, modeBarButtonsToRemove: ["lasso2d", "select2d"] };
const bar = (x, y, extra = {}) => ({ type: "bar", x, y, marker: { color: css("--series-1"), line: { color: css("--surface-1"), width: 2 } }, ...extra });
const conPlotly = f => window.Plotly ? f() : setTimeout(() => conPlotly(f), 100);

// Botón «Código R» en cada gráfica hecha con R (img/r/*.png). El código sale de data/codigo_r.json, que arma
// scripts/codigo_r.py con el script y las funciones exactas que generaron el PNG. Las gráficas se crean con JS
// después de cargar la página, por eso se vigila el DOM en vez de recorrerlo una sola vez.
// Resaltado de sintaxis de R, con los mismos colores por tipo que RStudio o VS Code (tema oscuro).
// Un solo regex recorre el código: el primer grupo que coincide decide el color del trozo. Las cadenas van antes
// que los comentarios en el orden de lectura, así un "#3987e5" dentro de comillas no se toma como comentario.
const R_TOKENS = new RegExp([
  /("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')/,                                   // 1 cadena de texto
  /(#.*)/,                                                                   // 2 comentario
  /\b(function|if|else|for|while|in|repeat|return|next|break)\b/,            // 3 palabra reservada
  /\b(TRUE|FALSE|NULL|NA|Inf|NaN)\b/,                                        // 4 constante
  /(\b\d+(?:\.\d+)?(?:e[+-]?\d+)?L?\b|\.\d+\b)/,                             // 5 número
  /([A-Za-z_.][\w.]*)(?=\s*\()/,                                             // 6 llamada a función
  /(<<-|<-|->|%in%|%%|==|!=|<=|>=|&&|\|\||\$|[+\-*/^~!&|<>=:])/,            // 7 operador
].map(r => r.source).join("|"), "g");
const R_CLASES = [, "s", "c", "k", "b", "n", "f", "o"];
function resaltarR(texto) {
  let html = "", desde = 0;
  for (const m of texto.matchAll(R_TOKENS)) {
    const g = m.findIndex((v, i) => i > 0 && v !== undefined);
    html += esc(texto.slice(desde, m.index)) + `<span class="r-${R_CLASES[g]}">${esc(m[g])}</span>`;
    desde = m.index + m[g].length;  // el grupo 6 no incluye el "(" (lookahead): sigue como texto normal
  }
  return html + esc(texto.slice(desde));
}

let codigosR;
// Panel con el código coloreado y botón Copiar. json: ruta de codigo_r.json; clave: PNG o nombre del script.
async function panelCodigo(json, clave) {
  codigosR ??= fetch(json, { cache: "no-cache" }).then(r => r.json());  // no-cache: siempre pregunta al servidor si hay versión nueva
  const texto = (await codigosR)[clave] ?? "# Sin código registrado para " + clave;
  const caja = document.createElement("div");
  caja.className = "codigo-r";
  caja.innerHTML = `<div class="barra"><span>${esc(clave)} · R</span><span><a href="#leer-codigo">¿Cómo se lee?</a>
    <button type="button">Copiar</button></span></div><pre><code>${resaltarR(texto)}</code></pre>`;
  caja.querySelector("button").addEventListener("click", e => navigator.clipboard.writeText(texto)
    .then(() => { e.target.textContent = "Copiado"; setTimeout(() => e.target.textContent = "Copiar", 1500); }));
  return caja;
}

function botonCodigo(fig) {
  const img = fig.querySelector('img[src*="img/r/"]');
  if (!img || fig.dataset.codigo) return;
  const archivo = img.getAttribute("src").split("/").pop();
  const json = img.getAttribute("src").replace(/img\/r\/[^/]+$/, "data/codigo_r.json");
  fig.dataset.codigo = archivo;
  const boton = document.createElement("button");
  boton.type = "button"; boton.className = "ver-codigo"; boton.textContent = "</> Código R";
  boton.setAttribute("aria-expanded", "false");
  fig.append(boton);
  boton.addEventListener("click", async () => {
    const abierta = fig.querySelector(".codigo-r");
    if (abierta) { abierta.remove(); boton.setAttribute("aria-expanded", "false"); return; }
    fig.append(await panelCodigo(json, archivo));  // dentro de la figura: en .bloque un hermano nuevo desarmaría la grilla
    boton.setAttribute("aria-expanded", "true");
  });
}
new MutationObserver(() => document.querySelectorAll("figure.grafica").forEach(botonCodigo))
  .observe(document.body, { childList: true, subtree: true });
document.querySelectorAll("figure.grafica").forEach(botonCodigo);

// Botones sueltos que abren un script completo: <button data-ver-codigo="05_paso_a_paso.R" data-json="...">.
document.querySelectorAll("[data-ver-codigo]").forEach(boton => boton.addEventListener("click", async () => {
  const abierta = boton.nextElementSibling?.classList.contains("codigo-r") ? boton.nextElementSibling : null;
  if (abierta) { abierta.remove(); boton.setAttribute("aria-expanded", "false"); return; }
  boton.after(await panelCodigo(boton.dataset.json, boton.dataset.verCodigo));
  boton.setAttribute("aria-expanded", "true");
}));
// Ejemplos cortos de R escritos en la página: <pre class="r-mini"><code>...</code></pre> se colorean igual.
document.querySelectorAll("pre.r-mini code").forEach(c => { c.innerHTML = resaltarR(c.textContent); });

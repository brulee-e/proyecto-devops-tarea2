
const $ = (id) => document.getElementById(id);

async function cargarEstado() {
  try {
    const r = await fetch("/health");
    const h = await r.json();
    $("estado").textContent = `Estado: ${h.status.toUpperCase()} · v${h.version} · ${h.entorno}`;
    $("estado").className = "estado ok";
  } catch (e) {
    $("estado").textContent = "Estado: API no disponible";
    $("estado").className = "estado error";
  }
}

async function cargarDocumentos(categoria = "") {
  const url = categoria ? `/api/documentos?categoria=${encodeURIComponent(categoria)}` : "/api/documentos";
  try {
    const r = await fetch(url);
    const data = await r.json();
    $("unidad").textContent = data.unidad;
    $("total").textContent = `${data.total} documento(s)`;

    const select = $("categoria");
    if (select.options.length === 1) {
      data.categorias.forEach((c) => select.add(new Option(c, c)));
    }

    $("tabla").innerHTML = data.documentos.map((d) => `
      <tr>
        <td>${d.codigo}</td><td>${d.titulo}</td>
        <td><span class="tag">${d.categoria}</span></td>
        <td>v${d.version}</td><td>${d.actualizado}</td><td>${d.responsable}</td>
      </tr>`).join("");
  } catch (e) {
    $("tabla").innerHTML = `<tr><td colspan="6">No se pudo obtener el catálogo desde la API.</td></tr>`;
  }
}

$("categoria").addEventListener("change", (e) => cargarDocumentos(e.target.value));
cargarEstado();
cargarDocumentos();
setInterval(cargarEstado, 15000);

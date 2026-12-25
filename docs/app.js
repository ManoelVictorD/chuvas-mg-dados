"use strict";
/* Frame-buster (baseline A7): o GitHub Pages não permite header
   X-Frame-Options/frame-ancestors; se a página for embutida em iframe
   de outra origem, ela se recusa a renderizar dentro do quadro. */
if (window.top !== window.self) {
  try {
    window.top.location.href = window.self.location.href;
  } catch (e) {
    /* iframe de outra origem: limpa sem lançar erro no console (A39) */
    document.documentElement.textContent = "";
  }
}

var D = window.DADOS;
var M = D && D.metricas;

function esc(valor) {
  return String(valor == null ? "" : valor)
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}
function fmt(valor) {
  if (valor == null || valor === "") return "não publicado";
  return Number(valor).toLocaleString("pt-BR");
}
function fmtMm(valor) {
  if (valor == null || valor === "") return "-";
  return Number(valor).toLocaleString("pt-BR", { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + " mm";
}
function dataBr(iso) {
  var p = String(iso).split("-");
  return p.length === 3 ? p[2] + "/" + p[1] + "/" + p[0] : iso;
}
function el(id) { return document.getElementById(id); }

/* Estados (A95): erro se os dados não carregaram; carregando sai no render. */
if (!D || !M) {
  var estadoErro = el("carregando");
  if (estadoErro) {
    estadoErro.textContent = "Erro ao carregar os dados do dashboard. Recarregue a página; se persistir, os arquivos de dados estão indisponíveis.";
    estadoErro.classList.add("erro");
    estadoErro.removeAttribute("aria-busy");
  }
}
var estadoCarregando = el("carregando");
if (estadoCarregando && D && M) estadoCarregando.remove();
if (D && M) { /* dashboard só renderiza com dados (estado erro acima) */

/* KPIs */
el("versao").textContent = "dataset v" + M.versao;
el("gerado").textContent = "gerado em " + dataBr(M.gerado_em);
el("kpi-emergencia").textContent = fmt(M.ultimo_balanco.municipios_emergencia);
el("kpi-mortes").textContent = fmt(M.ultimo_balanco.mortes);
el("kpi-afetados").textContent = fmt(M.ultimo_balanco.afetados);
el("kpi-desalojados").textContent = fmt(M.ultimo_balanco.desalojados);
el("kpi-crescimento").textContent = "+" + String(M.crescimento_emergencia_pct).replace(".", ",") + "%";
var jfNov = M.chuvas_mensais.filter(function (c) {
  return c.local === "Juiz de Fora" && c.periodo === "2026-11";
})[0];
el("kpi-recorde").textContent = jfNov ? String(jfNov.pct_da_normal).replace(".", ",") + "%" : "-";

/* Abas */
var tabs = document.querySelectorAll(".tab");
tabs.forEach(function (tab) {
  tab.addEventListener("click", function () {
    tabs.forEach(function (t) { t.classList.remove("ativa"); });
    document.querySelectorAll(".aba").forEach(function (a) { a.classList.remove("ativa"); });
    tab.classList.add("ativa");
    el("aba-" + tab.getAttribute("data-aba")).classList.add("ativa");
  });
});

/* Gráfico de barras SVG (sem biblioteca, sem requisição externa) */
function barras(itens, cor) {
  var largura = 880, altura = 320, margemT = 34, margemB = 52, margemL = 14;
  var areaH = altura - margemT - margemB;
  var maximo = Math.max.apply(null, itens.map(function (i) { return i.valor; }).concat([1]));
  var passo = (largura - 2 * margemL) / Math.max(itens.length, 1);
  var largBarra = Math.min(72, passo * 0.62);
  var svg = '<svg viewBox="0 0 ' + largura + " " + altura + '" role="img" aria-label="Gráfico de barras">';
  [0.25, 0.5, 0.75, 1].forEach(function (fracao) {
    var y = margemT + areaH * (1 - fracao);
    svg += '<line x1="' + margemL + '" y1="' + y + '" x2="' + (largura - margemL) +
      '" y2="' + y + '" stroke="#E7E0D2" stroke-width="1"/>';
  });
  itens.forEach(function (item, idx) {
    var h = areaH * item.valor / maximo;
    var x = margemL + passo * idx + (passo - largBarra) / 2;
    var y = margemT + areaH - h;
    svg += '<rect x="' + x.toFixed(1) + '" y="' + y.toFixed(1) + '" width="' + largBarra.toFixed(1) +
      '" height="' + h.toFixed(1) + '" rx="4" fill="' + cor + '"><title>' +
      esc(item.rotulo) + ": " + esc(fmt(item.valor)) + "</title></rect>";
    svg += '<text x="' + (x + largBarra / 2).toFixed(1) + '" y="' + (y - 8).toFixed(1) +
      '" text-anchor="middle" font-size="14" font-weight="700" fill="#1C1917">' + esc(fmt(item.valor)) + "</text>";
    svg += '<text x="' + (x + largBarra / 2).toFixed(1) + '" y="' + (margemT + areaH + 22) +
      '" text-anchor="middle" font-size="12" fill="#78716C">' + esc(item.rotulo) + "</text>";
  });
  return svg + "</svg>";
}
function barrasHorizontais(itens, cor) {
  var largura = 880, alturaLinha = 34, margemL = 210, margemR = 70;
  var altura = alturaLinha * itens.length + 16;
  var maximo = Math.max.apply(null, itens.map(function (i) { return i.valor; }).concat([1]));
  var areaW = largura - margemL - margemR;
  var svg = '<svg viewBox="0 0 ' + largura + " " + altura + '" role="img" aria-label="Ranking por região">';
  itens.forEach(function (item, idx) {
    var y = 8 + idx * alturaLinha;
    var w = areaW * item.valor / maximo;
    svg += '<text x="' + (margemL - 10) + '" y="' + (y + 19) + '" text-anchor="end" font-size="13" fill="#1C1917">' + esc(item.rotulo) + "</text>";
    svg += '<rect x="' + margemL + '" y="' + (y + 4) + '" width="' + w.toFixed(1) + '" height="20" rx="4" fill="' + cor + '"><title>' + esc(item.rotulo) + ": " + esc(fmt(item.valor)) + "</title></rect>";
    svg += '<text x="' + (margemL + w + 8).toFixed(1) + '" y="' + (y + 19) + '" font-size="13" font-weight="700" fill="#1C1917">' + esc(fmt(item.valor)) + "</text>";
  });
  return svg + "</svg>";
}

/* Balanços — data divergente derivada das divergências registradas
   (item afetados_YYYY-MM-DD), nunca digitada no código. */
var divergenteAfetados = null;
(M.divergencias || []).forEach(function (d) {
  var m = /^afetados_(\d{4}-\d{2}-\d{2})$/.exec(d.item || "");
  if (m) divergenteAfetados = m[1];
});
function desenharBalancos() {
  var metrica = el("metrica").value;
  var incluirDivergente = el("incluir-divergente").checked;
  var itens = M.serie_balancos.filter(function (s) {
    if (s[metrica] == null) return false;
    if (metrica === "afetados" && s.data_balanco === divergenteAfetados && !incluirDivergente) return false;
    return true;
  }).map(function (s) {
    return { rotulo: dataBr(s.data_balanco).slice(0, 5), valor: s[metrica] };
  });
  el("grafico-balancos").innerHTML = barras(itens, metrica === "municipios_emergencia" ? "#B91C1C" : "#166534");
}
el("metrica").addEventListener("change", desenharBalancos);
el("incluir-divergente").addEventListener("change", desenharBalancos);
desenharBalancos();
el("tabela-balancos").querySelector("tbody").innerHTML = M.serie_balancos.map(function (s) {
  return "<tr><td>" + esc(dataBr(s.data_balanco)) + "</td><td>" + esc(fmt(s.municipios_emergencia)) +
    "</td><td>" + esc(fmt(s.eventos_adversos)) + "</td><td>" + esc(fmt(s.mortes)) +
    "</td><td>" + esc(fmt(s.desalojados)) + "</td><td>" + esc(fmt(s.desabrigados)) +
    "</td><td>" + esc(fmt(s.afetados)) + "</td></tr>";
}).join("");

/* Regiões e mortes */
el("grafico-regioes").innerHTML = barrasHorizontais(
  (M.municipios_emergencia_lista ? M.municipios_emergencia_lista.por_regiao
    : M.emergencia_por_regiao_2026_11_18).map(function (r) {
    return { rotulo: r.regiao, valor: r.municipios };
  }), "#B91C1C");
var regioes = [];
D.municipios.forEach(function (m) { if (regioes.indexOf(m.regiao) < 0) regioes.push(m.regiao); });
regioes.sort();
/* Opções via nós DOM + textContent (A88): dado de região nunca vira
   HTML; value e texto idênticos ao innerHTML escapado anterior. */
var filtroRegiao = el("filtro-regiao");
filtroRegiao.textContent = "";
var opcaoTodas = document.createElement("option");
opcaoTodas.value = "";
opcaoTodas.textContent = "todas";
filtroRegiao.appendChild(opcaoTodas);
regioes.forEach(function (r) {
  var opcao = document.createElement("option");
  opcao.value = r;
  opcao.textContent = r;
  filtroRegiao.appendChild(opcao);
});
function desenharMunicipios() {
  var filtro = el("filtro-regiao").value;
  var lista = D.municipios.filter(function (m) { return !filtro || m.regiao === filtro; })
    .slice().sort(function (a, b) { return a.municipio.localeCompare(b.municipio, "pt-BR"); });
  el("tabela-municipios").querySelector("tbody").innerHTML = lista.length ? lista.map(function (m) {
    return "<tr><td>" + esc(m.municipio) + "</td><td>" + esc(m.regiao) + "</td></tr>";
  }).join("") : '<tr><td colspan="2">Nenhum município nesta região no balanço. Escolha outra região ou "todas".</td></tr>';
}
el("filtro-regiao").addEventListener("change", desenharMunicipios);
desenharMunicipios();
el("tabela-mortes").querySelector("tbody").innerHTML = D.mortes.map(function (m) {
  return "<tr><td>" + esc(dataBr(m.data)) + "</td><td>" + esc(m.municipio) + "</td><td>" +
    esc(m.regiao) + "</td><td>" + esc(m.circunstancia) + "</td></tr>";
}).join("");

/* Chuva vs normal */
function desenharChuva() {
  var criterio = el("ordenar-chuva").value;
  var lista = M.chuvas_mensais.slice();
  if (criterio === "pct") lista.sort(function (a, b) { return (b.pct_da_normal || 0) - (a.pct_da_normal || 0); });
  if (criterio === "mm") lista.sort(function (a, b) { return b.acumulado_mm - a.acumulado_mm; });
  if (criterio === "local") lista.sort(function (a, b) { return a.local.localeCompare(b.local, "pt-BR"); });
  el("grafico-chuva").innerHTML = barrasHorizontais(
    lista.filter(function (c) { return c.pct_da_normal != null; }).map(function (c) {
      return { rotulo: c.local + " (" + c.periodo + ")", valor: c.pct_da_normal };
    }), "#166534");
  el("tabela-chuva").querySelector("tbody").innerHTML = lista.map(function (c) {
    return "<tr><td>" + esc(c.local) + "</td><td>" + esc(c.estacao) + "</td><td>" + esc(c.periodo) +
      "</td><td>" + esc(fmtMm(c.acumulado_mm)) + "</td><td>" + esc(fmtMm(c.normal_mm)) +
      "</td><td>" + esc(c.pct_da_normal == null ? "-" : String(c.pct_da_normal).replace(".", ",") + "%") + "</td></tr>";
  }).join("");
}
el("ordenar-chuva").addEventListener("change", desenharChuva);
desenharChuva();

/* Alertas e eventos */
el("tabela-alertas").querySelector("tbody").innerHTML = D.alertas.map(function (a) {
  return "<tr><td>" + esc(dataBr(a.data)) + "</td><td>" + esc(a.orgao) + "</td><td>" + esc(a.tipo) +
    "</td><td>" + esc(a.abrangencia) + "</td><td>" + esc(a.detalhe) + "</td></tr>";
}).join("");
el("tabela-eventos").querySelector("tbody").innerHTML = D.eventos.map(function (e) {
  return "<tr><td>" + esc(dataBr(e.data)) + "</td><td>" + esc(e.local) + "</td><td>" +
    esc(fmtMm(e.acumulado_mm)) + "</td><td>" + esc(e.janela) + "</td><td>" + esc(e.descricao) + "</td></tr>";
}).join("");

/* Divergências */
el("tabela-divergencias").querySelector("tbody").innerHTML = M.divergencias.map(function (d) {
  return "<tr><td>" + esc(d.item) + "</td><td>" + esc(d.status) + "</td><td>" + esc(d.alegacao) + "</td></tr>";
}).join("");
} /* fim do render com dados */

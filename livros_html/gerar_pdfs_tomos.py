#!/usr/bin/env python3
"""
Gerador em Lote de PDFs Editoriais A4 — Tomos Públicos de Alenia RPG (Tomos I–VI, IX–XIX)
- Gera 17 PDFs editoriais A4 em livros_html/assets/pdfs/ (excluindo estritamente os
  tomos secretos 07 e 08 e ocultando quaisquer cofres/blocos AES-256 do Mestre).
- Inclui o Tomo IV (Bestiário) em edição pública de campo: apenas pinturas e descrições
  em itálico, sem nenhuma ficha de combate ou segredo do Mestre.
- Injeta Capa Monumental A4 (Página 1) usando a arte oficial de cada tomo + tipografia
  editorial clara (Modo Pergaminho) + cabeçalho e rodapé numerado em todas as páginas.
"""
import functools
import html
import http.server
import os
import socketserver
import sys
import threading
from playwright.sync_api import sync_playwright

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
import build_livros_html as bld

PDF_DIR = os.path.join(SCRIPT_DIR, "assets", "pdfs")
os.makedirs(PDF_DIR, exist_ok=True)

# Tomos estritamente secretos do Mestre que NUNCA geram PDF público
STRICT_GM_ONLY_OUTS = {
    "07_Aventura_Inicial.html",
    "08_Acervo_Oculto_de_Sellene.html",
}

# Paleta editorial de capa por tomo
TOMO_ACCENTS = {
    "01_Livro_de_Regras.html": "#6b1d1d",
    "02_Livro_do_Cenario.html": "#24422f",
    "03_Catalogo_de_Kits.html": "#56351d",
    "04_Bestiario_de_Alenia.html": "#3a2233",
    "05_Onomastica_e_Toponimia.html": "#493424",
    "06_Guia_do_Jogador.html": "#73261f",
    "09_Catalogo_de_Equipamentos.html": "#543f27",
    "10_Herbario_de_Seleni.html": "#244a2e",
    "11_Cronica_das_Terras_e_das_Mares.html": "#523224",
    "12_Cozinhas_de_Alenia.html": "#74391d",
    "13_Grandes_Nomes_e_Feitos_de_Alenia.html": "#472434",
    "14_Mares_Frotas_e_Navegacao.html": "#1c3c52",
    "15_Casas_Nobres_e_Fortificacoes.html": "#5a1f26",
    "16_Feitos_de_Fe_Status_e_Submundo.html": "#352740",
    "17_Feudos_Regencias_e_Intrigas.html": "#5e2920",
    "18_Animais_Lendarios_de_Alenia.html": "#423020",
    "19_Guia_Cultural_de_Alenia.html": "#46314f",
}


def pdf_rel_for_book(bk: dict) -> str:
    """Retorna o caminho relativo em livros_html/ do PDF para um tomo."""
    if bk.get("pdf_asset"):
        return bk["pdf_asset"]
    out_name = bk["out"]
    if out_name in STRICT_GM_ONLY_OUTS:
        return ""
    stem = os.path.splitext(out_name)[0]
    return f"assets/pdfs/{stem}.pdf"


EDITORIAL_PRINT_CSS = r"""
@page {
  size: A4 portrait;
  margin: 15mm 13mm 15mm 13mm;
}
html, body {
  background: #faf4e8 !important;
  color: #241b14 !important;
  margin: 0 !important;
  padding: 0 !important;
  overflow: visible !important;
  height: auto !important;
}
/* Esconder toda a interface de navegação, barras, simuladores, filtros, heros duplicados e cofres GM */
.site-header, .site-left-rail, .site-right-rail, .site-footer,
.site-breadcrumbs, .page-hero, .book-hero, .city-hero,
.casas-hero, .cul-hero, .cult-hero, .feitos-hero, .feudos-hero,
.names-hero, .lend-hero, .nav-hero, .chronicle-hero, .best-hero, .herb-hero,
.cul-photo-badge, .cul-plate-btn,
.topbar, .sidebar, .mobile-toc-sheet, .global-search-modal,
.lightbox, #lightbox, #alenia-lightbox, .toast,
.gm-vault-card, .gm-vault, .gm-lock-card, .gm-lock-box, .gm-lock-banner,
[data-gm-vault], [id*="gm-vault"], [id*="gm-lock"], .gm-section-locked,
.best-locked-banner, .best-gm-vault, .best-unlock-box, .best-filter-bar, .best-toolbar,
.kits-toolbar, .herb-toolbar, .cul-toolbar, .nomes-toolbar, .cron-toolbar,
.cult-toolbar, .cult-nav-bar, .feudos-toolbar, .lend-toolbar, .nav-toolbar,
.simulador-box, #simulador-feudo, .inspetor-box, .planejador-box,
.filter-bar, .search-bar, .tool-controls, .back-to-top,
button, input, select, textarea {
  display: none !important;
}

.site-workspace, .site-main, .site-article, .book-page {
  display: block !important;
  width: 100% !important;
  max-width: 100% !important;
  margin: 0 !important;
  padding: 0 !important;
  border: none !important;
  box-shadow: none !important;
  background: transparent !important;
}

/* Capa Monumental A4 (Página 1) */
.alenia-pdf-cover {
  width: 100%;
  height: 263mm;
  box-sizing: border-box;
  border: 2px solid #8c6b2d;
  padding: 5mm;
  background: #f8f0df;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  page-break-after: always;
  break-after: page;
  overflow: hidden;
}
.alenia-pdf-cover-inner {
  flex: 1;
  border: 1px solid #c5a35c;
  padding: 7mm 8mm 6mm;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  background: #fbf6eb;
}
.alenia-pdf-top {
  text-align: center;
  font-family: 'Cinzel', Georgia, serif;
  font-size: 7.6pt;
  font-weight: 700;
  letter-spacing: 0.16em;
  color: var(--pdf-accent, #5c2020);
  padding-bottom: 3mm;
  border-bottom: 1px solid #cbb17c;
}
.alenia-pdf-art {
  margin: 4mm 0 3mm;
  padding: 2mm;
  background: var(--pdf-accent, #5c2020);
  border: 1.5px solid #a8833c;
  border-radius: 3px;
}
.alenia-pdf-art img {
  display: block;
  width: 100%;
  height: 92mm;
  object-fit: cover;
  border-radius: 2px;
}
.alenia-pdf-pill {
  display: inline-block;
  margin: 2mm auto 2mm;
  padding: 1.6mm 5mm;
  background: var(--pdf-accent, #5c2020);
  color: #fcf5e6;
  font-family: 'Cinzel', Georgia, serif;
  font-size: 8pt;
  font-weight: 700;
  letter-spacing: 0.15em;
  border: 1px solid #caa355;
  border-radius: 2px;
}
.alenia-pdf-title {
  font-family: 'Cinzel', Georgia, serif;
  font-size: 22pt;
  font-weight: 800;
  line-height: 1.12;
  color: #2c1e12;
  margin: 2mm 0 2mm;
  text-align: center;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}
.alenia-pdf-sub {
  font-family: 'Crimson Pro', Georgia, serif;
  font-style: italic;
  font-size: 11.2pt;
  line-height: 1.35;
  color: #54412e;
  text-align: center;
  margin: 0 auto 3mm;
  max-width: 92%;
}
.alenia-pdf-quote {
  margin: 3mm 0;
  padding: 3.5mm 5mm;
  background: #f2e8d4;
  border-left: 3px solid var(--pdf-accent, #5c2020);
  border-right: 1px solid #d1ba8a;
  border-top: 1px solid #d1ba8a;
  border-bottom: 1px solid #d1ba8a;
  font-family: 'Crimson Pro', Georgia, serif;
  font-style: italic;
  font-size: 9.8pt;
  line-height: 1.42;
  color: #2c2016;
}
.alenia-pdf-desc {
  font-family: 'Crimson Pro', Georgia, serif;
  font-size: 9.6pt;
  line-height: 1.42;
  color: #3a2d20;
  text-align: center;
  margin: 2mm 4mm;
}
.alenia-pdf-foot {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 3mm;
  border-top: 1px solid #cbb17c;
  font-family: 'Cinzel', Georgia, serif;
  font-size: 7.4pt;
  font-weight: 700;
  letter-spacing: 0.1em;
  color: var(--pdf-accent, #5c2020);
}

/* Legibilidade editorial limpa do conteúdo */
.site-article, .site-article p, .site-article li {
  font-size: 9.6pt !important;
  line-height: 1.44 !important;
  color: #241b14 !important;
}
.site-article h1, .site-article h2, .site-article h3, .site-article h4 {
  color: #3a1f14 !important;
  break-after: avoid !important;
  page-break-after: avoid !important;
}
.site-article h2 {
  font-size: 13.5pt !important;
  border-bottom: 1.5px solid #b5914b !important;
  padding-bottom: 2mm !important;
  margin-top: 6mm !important;
}
.site-article .table-wrap,
.site-article .cult-table-wrap,
.site-article [class*="table-wrap"] {
  overflow: visible !important;
  width: 100% !important;
  max-width: 100% !important;
  margin: 2.5mm 0 4mm !important;
}
.site-article table {
  width: 100% !important;
  min-width: 0 !important;
  max-width: 100% !important;
  table-layout: auto !important;
  overflow: visible !important;
  border-radius: 0 !important;
  border-collapse: collapse !important;
  font-size: 8.1pt !important;
  line-height: 1.32 !important;
  margin: 2.5mm 0 4mm !important;
}
.site-article thead {
  display: table-header-group !important;
}
.site-article tr {
  break-inside: avoid !important;
  page-break-inside: avoid !important;
}
.site-article thead th,
.site-article th,
.site-article td {
  white-space: normal !important;
  word-break: normal !important;
  overflow-wrap: break-word !important;
  hyphens: auto !important;
  vertical-align: top !important;
  border: 1px solid #cbb68f !important;
}
.site-article thead th,
.site-article th {
  background: #ede1c9 !important;
  color: #3a1f14 !important;
  font-size: 7.4pt !important;
  font-weight: 700 !important;
  letter-spacing: 0.02em !important;
  line-height: 1.24 !important;
  padding: 1.5mm 1.8mm !important;
}
.site-article td {
  font-size: 8.1pt !important;
  line-height: 1.34 !important;
  padding: 1.4mm 1.8mm !important;
  color: #241b14 !important;
}
/* Densidade adaptativa por largura de tabela (5, 6–7, 8–12 colunas) */
.site-article table.pdf-tbl-c5 thead th,
.site-article table.pdf-tbl-c5 th {
  font-size: 6.9pt !important;
  padding: 1.25mm 1.35mm !important;
  letter-spacing: 0.01em !important;
}
.site-article table.pdf-tbl-c5 td {
  font-size: 7.6pt !important;
  padding: 1.15mm 1.35mm !important;
}
.site-article table.pdf-tbl-c67 thead th,
.site-article table.pdf-tbl-c67 th {
  font-size: 6.3pt !important;
  padding: 1.1mm 1.05mm !important;
  letter-spacing: 0 !important;
}
.site-article table.pdf-tbl-c67 td {
  font-size: 7.0pt !important;
  padding: 1.0mm 1.05mm !important;
  line-height: 1.28 !important;
}
.site-article table.pdf-tbl-c8p thead th,
.site-article table.pdf-tbl-c8p th {
  font-size: 5.7pt !important;
  padding: 0.9mm 0.8mm !important;
  letter-spacing: 0 !important;
  overflow-wrap: anywhere !important;
}
.site-article table.pdf-tbl-c8p td {
  font-size: 6.2pt !important;
  padding: 0.85mm 0.8mm !important;
  line-height: 1.24 !important;
  overflow-wrap: anywhere !important;
}
.site-article table code,
.site-article table .codex-ref,
.site-article table a {
  white-space: normal !important;
  overflow-wrap: anywhere !important;
  word-break: break-word !important;
}
/* Preservar enquadramento nativo de cada renderizador (quadrantes 2x2 de Culinária, mapas, cover 16:9/3:4/3:2, pranchas) */
.site-article > p img,
.site-article > figure img {
  max-width: 100%;
  height: auto;
  max-height: 125mm;
  object-fit: contain;
  break-inside: avoid !important;
  page-break-inside: avoid !important;
}
.atlas-plate:not(.cul-animal-plate) img {
  width: auto !important;
  max-width: 100% !important;
  height: auto !important;
  max-height: 185mm !important;
  margin: 0 auto !important;
  display: block !important;
  object-fit: contain !important;
  break-inside: avoid !important;
  page-break-inside: avoid !important;
}
.cul-animal-plate img {
  width: 100% !important;
  height: auto !important;
  aspect-ratio: 3 / 2 !important;
  max-height: 58mm !important;
  object-fit: cover !important;
  break-inside: avoid !important;
  page-break-inside: avoid !important;
}
.cul-food-photo {
  position: relative !important;
  overflow: hidden !important;
  aspect-ratio: 3 / 2 !important;
  break-inside: avoid !important;
  page-break-inside: avoid !important;
}
.cul-food-photo img {
  position: absolute !important;
  width: 200% !important;
  height: 200% !important;
  max-width: none !important;
  max-height: none !important;
  object-fit: fill !important;
}
.cul-fauna-photo, .cul-fauna-card, .cul-recipe, .lend-plate {
  break-inside: avoid !important;
  page-break-inside: avoid !important;
}
.cul-fauna-photo img,
.best-plate img,
.cult-plate img,
.npc-portrait img,
.name-portrait img,
.casas-fort-plate img,
.nav-ship-plate img,
.lend-plate img {
  width: 100%;
  height: 100%;
  max-height: none;
  object-fit: cover;
}
.site-article figure, .best-card, .cul-card, .herb-card, .npc-card, .cult-card, .ship-card {
  break-inside: avoid !important;
  page-break-inside: avoid !important;
  background: #fcf8ef !important;
  border-color: #cbb68f !important;
  color: #241b14 !important;
}
.lend-card {
  break-inside: auto !important;
  page-break-inside: auto !important;
  background: #fcf8ef !important;
  border-color: #cbb68f !important;
  color: #241b14 !important;
}
/* Garantir que todas as abas/painéis culturais ou coleções escondidas por filtro apareçam */
[hidden].print-show, .cult-zone-panel, .tab-panel, .region-section {
  display: block !important;
}
"""


def generate_all_tomo_pdfs():
    targets = []
    for bk in bld.BOOKS:
        if bk.get("pdf_asset"):
            continue
        if bk["out"] in STRICT_GM_ONLY_OUTS:
            continue
        targets.append(bk)

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=SCRIPT_DIR)

    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=SCRIPT_DIR, **kwargs)
        def log_message(self, format, *args):
            pass

    class QuietServer(socketserver.TCPServer):
        allow_reuse_address = True

    srv = QuietServer(("127.0.0.1", 0), QuietHandler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    generated = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            # Largura exata da mancha útil A4 retrato (210mm - 2*13mm = 184mm ≈ 695px a 96dpi)
            ctx = browser.new_context(viewport={"width": 695, "height": 1000})
            page = ctx.new_page()
            page.emulate_media(media="print")

            for bk in targets:
                out_file = bk["out"]
                rel_pdf = pdf_rel_for_book(bk)
                abs_pdf = os.path.join(SCRIPT_DIR, rel_pdf.replace("/", os.sep))
                accent = TOMO_ACCENTS.get(out_file, "#5a221d")

                url = f"http://127.0.0.1:{port}/{out_file}"
                page.goto(url, wait_until="networkidle", timeout=45000)

                # Forçar modo claro Pergaminho + abrir todas as seções/detalhes públicos + remover qualquer nó GM
                cover_src = bk.get("cover_map", "")
                num_lbl = html.escape(bk.get("num", "ALENIA RPG"))
                title_lbl = html.escape(bk.get("title", ""))
                sub_lbl = html.escape(bk.get("subtitle", ""))
                epi_lbl = html.escape(bk.get("epigraph", ""))
                desc_lbl = html.escape(bk.get("desc", ""))
                is_bestiary = out_file == "04_Bestiario_de_Alenia.html"
                edition_note = (
                    "EDIÇÃO DE CAMPO DO JOGADOR • PINTURAS E RELATOS ABERTOS (FICHAS SELADAS AO MESTRE)"
                    if is_bestiary
                    else "EDIÇÃO EDITORIAL v2.0 • PADRÃO PRATA (1 PO = 10 PP = 100 PC)"
                )

                cover_html = (
                    f'<section class="alenia-pdf-cover" style="--pdf-accent:{accent};">'
                    f'<div class="alenia-pdf-cover-inner">'
                    f'<div class="alenia-pdf-top">ALENIA RPG &nbsp;•&nbsp; BIBLIOTECA OFICIAL DE SELLENE &nbsp;•&nbsp; EDIÇÃO v2.0</div>'
                    f'<div class="alenia-pdf-art"><img src="{html.escape(cover_src)}" alt=""/></div>'
                    f'<div style="text-align:center;">'
                    f'<div class="alenia-pdf-pill">{num_lbl} &nbsp;•&nbsp; ALENIA RPG</div>'
                    f'<h1 class="alenia-pdf-title">{title_lbl}</h1>'
                    f'<div class="alenia-pdf-sub">{sub_lbl}</div>'
                    f'</div>'
                    f'<blockquote class="alenia-pdf-quote">{epi_lbl}</blockquote>'
                    f'<p class="alenia-pdf-desc">{desc_lbl}</p>'
                    f'<div class="alenia-pdf-foot"><span>✦ {num_lbl} — BIBLIOTECA DE ALENIA</span>'
                    f'<span>{edition_note}</span></div>'
                    f'</div></section>'
                )

                page.evaluate(
                    """({ css, coverHtml }) => {
                        document.documentElement.setAttribute('data-theme', 'pergaminho');
                        // Remover cabeçalhos web, breadcrumbs e hero cards acima do artigo principal
                        document.querySelectorAll('.site-main > :not(article), .site-header, .site-left-rail, .site-right-rail, .site-footer, .site-breadcrumb, .breadcrumbs, .site-page-hero').forEach(el => el.remove());

                        // Remover fisicamente quaisquer cofres criptografados ou blocos GM
                        const gmSelectors = [
                            '.gm-vault-card', '.gm-vault', '.gm-lock-card', '.gm-lock-box', '.gm-lock-banner',
                            '[data-gm-vault]', '[id*="gm-vault"]', '[id*="gm-lock"]', '.gm-section-locked',
                            '.best-gm-vault', '.best-unlock-box', '.best-locked-banner',
                            '#simulador-feudo', '.feudo-sim-panel', '.inspetor-panel', '.planejador-panel'
                        ];
                        gmSelectors.forEach(sel => document.querySelectorAll(sel).forEach(el => el.remove()));

                        // Garantir que todas as imagens lazy sejam carregadas imediatamente
                        document.querySelectorAll('img[loading="lazy"]').forEach(img => img.removeAttribute('loading'));

                        // Abrir <details> públicos que não sejam GM
                        document.querySelectorAll('details').forEach(d => {
                            if (!/mestre|secreto|selado/i.test(d.textContent.slice(0, 120))) {
                                d.setAttribute('open', '');
                            }
                        });

                        // Exibir abas regionais (ex.: Guia Cultural) para que todas as regiões saiam no PDF
                        document.querySelectorAll('.cult-zone-panel, .region-panel').forEach(el => {
                            el.removeAttribute('hidden');
                            el.style.display = 'block';
                        });

                        const st = document.createElement('style');
                        st.textContent = css;
                        document.head.appendChild(st);

                        const art = document.querySelector('.site-article') || document.body;
                        document.documentElement.setAttribute('lang', 'pt-BR');
                        const wrap = document.createElement('div');
                        wrap.innerHTML = coverHtml;
                        art.insertBefore(wrap.firstElementChild, art.firstChild);

                        // Classificar todas as tabelas por número de colunas e garantir encaixe 100% na mancha A4 (695px)
                        const maxW = art.clientWidth || 695;
                        document.querySelectorAll('.site-article table').forEach(tbl => {
                            const firstRow = tbl.rows && tbl.rows[0];
                            const cols = firstRow ? firstRow.cells.length : 0;
                            if (cols >= 8) tbl.classList.add('pdf-tbl-c8p');
                            else if (cols >= 6) tbl.classList.add('pdf-tbl-c67');
                            else if (cols === 5) tbl.classList.add('pdf-tbl-c5');

                            // Guarda de segurança: se alguma tabela ainda ultrapassar a largura útil,
                            // ativa quebra de palavra e reduz fonte progressivamente até caber sem corte.
                            let curW = tbl.getBoundingClientRect().width;
                            if (curW > maxW + 1) {
                                tbl.querySelectorAll('th, td').forEach(c => {
                                    c.style.setProperty('overflow-wrap', 'anywhere', 'important');
                                    c.style.setProperty('word-break', 'break-word', 'important');
                                });
                                curW = tbl.getBoundingClientRect().width;
                            }
                            let pt = cols >= 8 ? 6.0 : (cols >= 6 ? 6.7 : 7.3);
                            while (curW > maxW + 1 && pt >= 5.2) {
                                tbl.querySelectorAll('th').forEach(c => c.style.setProperty('font-size', (pt - 0.3).toFixed(1) + 'pt', 'important'));
                                tbl.querySelectorAll('td').forEach(c => c.style.setProperty('font-size', pt.toFixed(1) + 'pt', 'important'));
                                tbl.querySelectorAll('th, td').forEach(c => c.style.setProperty('padding', '0.8mm 0.7mm', 'important'));
                                curW = tbl.getBoundingClientRect().width;
                                pt -= 0.3;
                            }
                            if (curW > maxW + 1) {
                                tbl.style.setProperty('table-layout', 'fixed', 'important');
                            }
                        });

                        // Evitar páginas quase vazias: cards mais altos que 80% da página A4 podem fluir entre páginas
                        document.querySelectorAll('.site-article article, .site-article section, .site-article div').forEach(el => {
                            if (el.classList.contains('alenia-pdf-cover') || el.closest('.alenia-pdf-cover')) return;
                            const cs = getComputedStyle(el);
                            if (cs.breakInside === 'avoid' || cs.pageBreakInside === 'avoid') {
                                if (el.getBoundingClientRect().height > 820) {
                                    el.style.setProperty('break-inside', 'auto', 'important');
                                    el.style.setProperty('page-break-inside', 'auto', 'important');
                                }
                            }
                        });
                    }""",
                    {"css": EDITORIAL_PRINT_CSS, "coverHtml": cover_html},
                )

                # Esperar todas as imagens carregarem completamente
                page.evaluate(
                    """async () => {
                        const imgs = Array.from(document.querySelectorAll('img'));
                        await Promise.all(imgs.map(img => {
                            if (img.complete) return Promise.resolve();
                            return new Promise(res => {
                                img.addEventListener('load', res, { once: true });
                                img.addEventListener('error', res, { once: true });
                                setTimeout(res, 4000);
                            });
                        }));
                    }"""
                )
                page.wait_for_timeout(200)

                hdr = (
                    '<div style="width:100%;font-size:7.5px;color:#6e5a42;padding:0 13mm;'
                    'display:flex;justify-content:space-between;border-bottom:0.5px solid #cbb68f;padding-bottom:2px;">'
                    f'<span>ALENIA RPG — {html.escape(bk["num"])}: {html.escape(bk["title"])}</span>'
                    '<span>Biblioteca Oficial de Sellene • Ano 418 EF</span></div>'
                )
                ftr = (
                    '<div style="width:100%;font-size:7.5px;color:#6e5a42;padding:0 13mm;'
                    'display:flex;justify-content:space-between;border-top:0.5px solid #cbb68f;padding-top:2px;">'
                    '<span>Edição Revisada v2.0 • Desenvolvido por Carlos Leandro Santos</span>'
                    '<span>Página <span class="pageNumber"></span> de <span class="totalPages"></span></span></div>'
                )

                page.pdf(
                    path=abs_pdf,
                    format="A4",
                    print_background=True,
                    display_header_footer=True,
                    header_template=hdr,
                    footer_template=ftr,
                    margin={"top": "15mm", "bottom": "15mm", "left": "13mm", "right": "13mm"},
                )
                # Compressão automática de imagens para PDFs > 4 MB (PyMuPDF + Pillow)
                if os.path.getsize(abs_pdf) > 4 * 1024 * 1024:
                    import io, fitz
                    from PIL import Image
                    doc = fitz.open(abs_pdf)
                    seen = set()
                    for pg_f in doc:
                        for im_info in pg_f.get_images(full=True):
                            xref = im_info[0]
                            if xref in seen:
                                continue
                            seen.add(xref)
                            try:
                                base = doc.extract_image(xref)
                                im = Image.open(io.BytesIO(base["image"])).convert("RGB")
                                w, h = im.size
                                if max(w, h) > 1050:
                                    sc = 1050 / max(w, h)
                                    im = im.resize((int(w * sc), int(h * sc)), Image.Resampling.LANCZOS)
                                buf = io.BytesIO()
                                im.save(buf, format="JPEG", quality=76, optimize=True)
                                if len(buf.getvalue()) < len(base["image"]):
                                    pg_f.replace_image(xref, stream=buf.getvalue())
                            except Exception:
                                pass
                    tmp_opt = abs_pdf + ".opt.pdf"
                    doc.save(tmp_opt, garbage=4, deflate=True)
                    doc.close()
                    if os.path.getsize(tmp_opt) < os.path.getsize(abs_pdf):
                        os.replace(tmp_opt, abs_pdf)
                    else:
                        os.remove(tmp_opt)
                mb = os.path.getsize(abs_pdf) / (1024 * 1024)
                print(f"[OK] {rel_pdf:54s} ({mb:.2f} MB)")
                generated.append((out_file, rel_pdf, mb))

            browser.close()
    finally:
        srv.shutdown()

    total_mb = sum(x[2] for x in generated)
    print(f"=== TOTAL: {len(generated)} PDFs gerados ({total_mb:.2f} MB) ===")


if __name__ == "__main__":
    generate_all_tomo_pdfs()

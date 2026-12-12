#!/usr/bin/env python3
"""
Gerador do PDF Editorial Oficial — Guia Urbano das Cidades Suspensas (Feudo L08) — Alenia RPG (v2.0)
Gera: Guia_das_Cidades_Suspensas.pdf na raiz do projeto
      e sincroniza em livros_html/assets/Guia_das_Cidades_Suspensas.pdf
Usa Playwright Chromium (page.pdf format="A4", print_background=True) com todas as 8 imagens
embutidas em base64 (zero falha de caminho), Capa monumental na página 1, Capítulos I–IV,
1 página dedicada para cada Battlemap (BM1, BM2, BM3) e Dossiê do Mestre nas páginas finais.
"""
import base64
import html
import os
import re
import shutil
from playwright.sync_api import sync_playwright

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(os.path.dirname(SCRIPT_DIR))
MD_PATH = os.path.join(ROOT_DIR, "26_Guia_das_Cidades_Suspensas.md")
OUT_PDF = os.path.join(ROOT_DIR, "Guia_das_Cidades_Suspensas.pdf")
PORTAL_PDF = os.path.join(ROOT_DIR, "livros_html", "assets", "Guia_das_Cidades_Suspensas.pdf")


def img_to_data_uri(rel_path: str) -> str:
    full = os.path.join(ROOT_DIR, rel_path.replace("/", os.sep))
    if not os.path.exists(full):
        raise FileNotFoundError(f"Imagem ausente para PDF: {full}")
    ext = os.path.splitext(full)[1].lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
    with open(full, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def inline_md(text: str) -> str:
    code_tokens = []

    def repl_code(m):
        code_tokens.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"@@CODE{len(code_tokens)-1}@@"

    s = re.sub(r"`([^`]+)`", repl_code, text)

    link_tokens = []

    def repl_link(m):
        lbl = inline_md(m.group(1))
        link_tokens.append(f'<span class="ref-link">{lbl}</span>')
        return f"@@LINK{len(link_tokens)-1}@@"

    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, s)
    s = html.escape(s)

    s = re.sub(r"\*\*\*([^\n*]+?)\*\*\*", r"<strong><em>\1</em></strong>", s)
    s = re.sub(r"\*\*([^\n]+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^\n*]+?)\*", r"<em>\1</em>", s)
    s = re.sub(r"\*\*([^\n]+?)\*\*", r"<strong>\1</strong>", s)

    for idx, tok in enumerate(link_tokens):
        s = s.replace(f"@@LINK{idx}@@", tok)
    for idx, tok in enumerate(code_tokens):
        s = s.replace(f"@@CODE{idx}@@", tok)
    return s


def parse_md_table(lines: list[str]) -> tuple[list[str], list[list[str]]]:
    def split_row(r: str) -> list[str]:
        r = r.strip()
        if r.startswith("|"):
            r = r[1:]
        if r.endswith("|"):
            r = r[:-1]
        return [c.strip() for c in r.split("|")]

    tbl = [ln for ln in lines if "|" in ln and ln.strip()]
    if len(tbl) < 3:
        return [], []
    return split_row(tbl[0]), [split_row(r) for r in tbl[2:]]


def md_blocks_to_html(md_text: str) -> str:
    lines = md_text.splitlines()
    out = []
    i = 0
    n = len(lines)
    while i < n:
        s = lines[i].strip()
        if not s or re.match(r"^---+$", s):
            i += 1
            continue

        m_h = re.match(r"^(#{2,4})\s+(.*)$", s)
        if m_h:
            lvl = len(m_h.group(1))
            out.append(f"<h{lvl}>{inline_md(m_h.group(2).strip())}</h{lvl}>")
            i += 1
            continue

        if s.startswith(">"):
            q_lines = []
            while i < n and lines[i].strip().startswith(">"):
                q_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            first = q_lines[0] if q_lines else ""
            m_call = re.match(r"^\[!(IMPORTANT|CAUTION|WARNING|NOTE|TIP)\]\s*$", first)
            if m_call:
                body = "<br/>".join(inline_md(ql) for ql in q_lines[1:] if ql.strip())
                out.append(f'<div class="callout-caution">{body}</div>')
            else:
                body = "<br/>".join(inline_md(ql) for ql in q_lines if ql.strip())
                out.append(f'<blockquote class="editorial-quote">{body}</blockquote>')
            continue

        if "|" in s and i + 1 < n and re.match(r"^\s*\|?[\s:\-|\+]+\|?\s*$", lines[i + 1]):
            t_lines = [lines[i], lines[i + 1]]
            i += 2
            while i < n and "|" in lines[i] and lines[i].strip():
                t_lines.append(lines[i])
                i += 1
            headers, rows = parse_md_table(t_lines)
            ths = "".join(f"<th>{inline_md(h)}</th>" for h in headers)
            trs = []
            for r in rows:
                tds = "".join(f"<td>{inline_md(c)}</td>" for c in r)
                trs.append(f"<tr>{tds}</tr>")
            out.append(f'<table class="ed-table"><thead><tr>{ths}</tr></thead><tbody>{"".join(trs)}</tbody></table>')
            continue

        if re.match(r"^(\s*)([-*]|\d+\.)\s+", lines[i]):
            is_ord = bool(re.match(r"^\s*\d+\.\s+", lines[i]))
            tag = "ol" if is_ord else "ul"
            out.append(f"<{tag}>")
            while i < n and re.match(r"^(\s*)([-*]|\d+\.)\s+", lines[i]):
                m_li = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", lines[i])
                indent = len(m_li.group(1))
                content = m_li.group(3)
                i += 1
                sub_items = []
                while i < n and re.match(r"^(\s+)([-*]|\d+\.)\s+", lines[i]):
                    m_sub = re.match(r"^(\s+)([-*]|\d+\.)\s+(.*)$", lines[i])
                    if len(m_sub.group(1)) > indent:
                        sub_items.append(m_sub.group(3))
                        i += 1
                    else:
                        break
                if sub_items:
                    sub_html = "<ul>" + "".join(f"<li>{inline_md(si)}</li>" for si in sub_items) + "</ul>"
                    out.append(f"<li>{inline_md(content)}{sub_html}</li>")
                else:
                    out.append(f"<li>{inline_md(content)}</li>")
            out.append(f"</{tag}>")
            continue

        p_lines = [s]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith("#")
                or nxt.startswith(">")
                or re.match(r"^---+$", nxt)
                or re.match(r"^([-*]|\d+\.)\s+", nxt)
                or ("|" in nxt and i + 1 < n and re.match(r"^\s*\|?[\s:\-|]+\|?\s*$", lines[i + 1]))
            ):
                break
            p_lines.append(nxt)
            i += 1
        out.append(f"<p>{inline_md(' '.join(p_lines))}</p>")
    return "\n".join(out)


def build_pdf_html(md_text: str) -> str:
    # Split top intro + 6 H2 sections (I, II, III, IV, V, Caderno do Mestre)
    parts = re.split(r"(?m)^(?=## )", md_text)
    header_md = parts[0].strip()
    sections = {}
    for p in parts[1:]:
        p = p.strip()
        first = p.splitlines()[0]
        if first.startswith("## I."):
            sections["I"] = p
        elif first.startswith("## II."):
            sections["II"] = p
        elif first.startswith("## III."):
            sections["III"] = p
        elif first.startswith("## IV."):
            sections["IV"] = p
        elif first.startswith("## V."):
            sections["V"] = p
        elif "Caderno reservado ao mestre" in first:
            sections["GM"] = p

    # --- PAGE 1: COVER ---
    subtitle = ""
    epigraph_lines = []
    epigraph_attr = ""
    ficha_lines = []
    for ln in header_md.splitlines():
        s = ln.strip()
        if not s or s.startswith("# ") or s.startswith("### ") or re.match(r"^---+$", s):
            continue
        if s.startswith(">"):
            q = re.sub(r"^>\s?", "", s).strip()
            if q.startswith("—"):
                epigraph_attr = q
            else:
                epigraph_lines.append(q)
        elif "|" in s:
            ficha_lines.append(s)
        elif not subtitle and s.startswith("*") and s.endswith("*"):
            subtitle = s.strip("*").strip()

    _, ficha_rows = parse_md_table(ficha_lines)
    ficha_trs = "".join(
        f'<tr><th class="ficha-key">{inline_md(r[0])}</th><td class="ficha-val">{inline_md(r[1])}</td></tr>'
        for r in ficha_rows
        if len(r) >= 2
    )
    cover_uri = img_to_data_uri("capas/capa_26_guia_cidades_suspensas.jpg")

    cover_html = f"""
    <section class="cover-sheet">
        <div class="cover-frame">
            <div class="cover-top-bar">ALENIA RPG &nbsp;•&nbsp; SUPLEMENTO OFICIAL DE CIDADE &amp; DOSSIÊ DO MESTRE &nbsp;•&nbsp; EDIÇÃO v2.0</div>
            <div class="cover-art-wrap">
                <img src="{cover_uri}" alt="Capa Oficial das Cidades Suspensas"/>
            </div>
            <div class="cover-title-block">
                <div class="cover-code-pill">FEUDO L08 &nbsp;•&nbsp; REINO DE AURORA &nbsp;•&nbsp; CONSELHO DAS COPAS</div>
                <h1 class="cover-main-title">CIDADES SUSPENSAS</h1>
                <div class="cover-subtitle">{html.escape(subtitle)}</div>
                <div class="cover-credit">Desenvolvido por Carlos Leandro Santos &nbsp;•&nbsp; Compatível com RRPG Firecast v2.8</div>
            </div>
            <blockquote class="cover-epigraph">
                {inline_md(' '.join(epigraph_lines).strip('*').strip())}
                <span class="cover-epigraph-attr">{inline_md(epigraph_attr)}</span>
            </blockquote>
            <div class="cover-ficha-wrap">
                <div class="cover-ficha-head">FICHA RÁPIDA DAS CIDADES SUSPENSAS (L08) — REGISTRO OFICIAL DO ANO 418 EF</div>
                <table class="ficha-table"><tbody>{ficha_trs}</tbody></table>
            </div>
            <div class="cover-seal-foot">
                <span>✦ TOMO XXVI — GUIA URBANO OFICIAL DE ALENIA</span>
                <span>EDIÇÃO v2.0 • PADRÃO PRATA (1 PO = 10 PP = 100 PC)</span>
            </div>
        </div>
    </section>
    """

    # --- CHAPTER I ---
    ch1_lines = sections["I"].splitlines()
    ch1_title = ch1_lines[0].lstrip("#").strip()
    ch1_body = md_blocks_to_html("\n".join(ch1_lines[1:]))
    ch1_html = f"""
    <section class="chapter-section">
        <div class="chapter-header">
            <div class="chapter-kicker">FEUDO L08 • COPAS MILENARES &amp; VERGOD • ANO 418 EF</div>
            <h2>{inline_md(ch1_title)}</h2>
        </div>
        {ch1_body}
    </section>
    """

    # --- CHAPTER II ---
    ch2_lines = sections["II"].splitlines()
    ch2_title = ch2_lines[0].lstrip("#").strip()
    ch2_sub = re.split(r"(?m)^(?=### )", "\n".join(ch2_lines[1:]).strip())
    ch2_top = ch2_sub[0]
    map_uri = img_to_data_uri("cidades/cidades_suspensas/mapa_urbano_cidades_suspensas.jpg")
    ch2_intro_paras = []
    districts = []
    for ln in ch2_top.splitlines():
        s = ln.strip()
        if not s or s.startswith("![") or re.match(r"^---+$", s):
            continue
        m_d = re.match(r"^(\d+)\.\s+\*\*(.+?)\*\*:\s*(.*)$", s)
        if m_d:
            districts.append((m_d.group(1), m_d.group(2).strip(), m_d.group(3).strip()))
        else:
            ch2_intro_paras.append(s)

    dist_cards_html = "".join(
        f'<div class="dist-card"><div class="dist-head"><span class="num-pill">{num}</span><strong>{inline_md(nm)}</strong></div><p>{inline_md(desc)}</p></div>'
        for num, nm, desc in districts
    )

    streets_html = ""
    events_html = ""
    for sub in ch2_sub[1:]:
        sl = sub.strip().splitlines()
        sh3 = sl[0].lstrip("#").strip()
        sbody = re.sub(r"\n---\s*$", "", "\n".join(sl[1:]).strip()).strip()
        if "1d6" in sh3 or "Eventos" in sh3 or "Rumores" in sh3:
            events_html = f'<div class="events-wrap"><h3 class="sub-bar">{inline_md(sh3)}</h3>{md_blocks_to_html(sbody)}</div>'
        elif "Rua" in sh3 or "Escadaria" in sh3 or "Passagens" in sh3:
            st_cards = []
            for sc in re.split(r"(?m)^(?=#### )", sbody):
                sc = sc.strip()
                if not sc.startswith("#### "):
                    continue
                scl = sc.splitlines()
                st_raw = scl[0].lstrip("#").strip()
                m_st = re.match(r"^(.*?)\s+[—–]\s+\*(.+?)\*\s*$", st_raw)
                st_nm, st_dt = (m_st.group(1).strip(), m_st.group(2).strip()) if m_st else (st_raw, "")
                st_inner = md_blocks_to_html("\n".join(scl[1:]).strip())
                st_cards.append(
                    f'<div class="street-card">'
                    f'<div class="street-head"><h4>{inline_md(st_nm)}</h4><span class="mini-tag">{html.escape(st_dt)}</span></div>'
                    f'{st_inner}</div>'
                )
            streets_html = f'<h3 class="sub-bar">{inline_md(sh3)}</h3><div class="two-col-grid">{"".join(st_cards)}</div>'

    ch2_html = f"""
    <section class="chapter-section page-break">
        <div class="chapter-header">
            <div class="chapter-kicker">TOPOGRAFIA, DISTRITOS, RUAS &amp; EVENTOS 1D6</div>
            <h2>{inline_md(ch2_title)}</h2>
        </div>
        <figure class="map-plate">
            <img src="{map_uri}" alt="Mapa Urbano das Cidades Suspensas"/>
            <figcaption>Planta Vertical das Cidades Suspensas (Feudo L08) — Grande Árvore-Mestra, Pontes Destacáveis, Entreposto de Vergod e Santuário de Derwlyn</figcaption>
        </figure>
        {"".join(f"<p>{inline_md(p)}</p>" for p in ch2_intro_paras)}
        <div class="dist-grid">{dist_cards_html}</div>
        {streets_html}
        {events_html}
    </section>
    """

    # --- CHAPTER III ---
    ch3_lines = sections["III"].splitlines()
    ch3_title = ch3_lines[0].lstrip("#").strip()
    ch3_parts = re.split(r"(?m)^(?=### )", "\n".join(ch3_lines[1:]).strip())
    ch3_intro = md_blocks_to_html(re.sub(r"\n---\s*$", "", ch3_parts[0]).strip())
    lm_cards = []
    for p in ch3_parts[1:]:
        p = re.sub(r"\n---\s*$", "", p.strip()).strip()
        pl = p.splitlines()
        h3_raw = pl[0].lstrip("#").strip()
        m_lm = re.match(r"^(.*?)\s+[—–]\s+\*(.+?)\*\s*$", h3_raw)
        lm_nm, lm_dt = (m_lm.group(1).strip(), m_lm.group(2).strip()) if m_lm else (h3_raw, "")
        lm_body = md_blocks_to_html("\n".join(pl[1:]).strip())
        lm_cards.append(
            f'<div class="landmark-card">'
            f'<div class="street-head"><h4>{inline_md(lm_nm)}</h4><span class="mini-tag">{html.escape(lm_dt)}</span></div>'
            f'{lm_body}</div>'
        )
    ch3_html = f"""
    <section class="chapter-section page-break">
        <div class="chapter-header">
            <div class="chapter-kicker">10 MARCOS CANÔNICOS DAS COPAS E DE VERGOD EM 418 EF</div>
            <h2>{inline_md(ch3_title)}</h2>
        </div>
        {ch3_intro}
        <div class="landmarks-stack">{"".join(lm_cards)}</div>
    </section>
    """

    # --- CHAPTER IV ---
    ch4_lines = sections["IV"].splitlines()
    ch4_title = ch4_lines[0].lstrip("#").strip()
    ch4_parts = re.split(r"(?m)^(?=### )", "\n".join(ch4_lines[1:]).strip())
    ch4_intro = md_blocks_to_html(re.sub(r"\n---\s*$", "", ch4_parts[0]).strip())
    npc_blocks = []
    extra_ch4 = []
    for p in ch4_parts[1:]:
        p = re.sub(r"\n---\s*$", "", p.strip()).strip()
        pl = p.splitlines()
        h3_raw = pl[0].lstrip("#").strip()
        p_body = "\n".join(pl[1:]).strip()
        if "Ficha d20" not in p_body:
            extra_ch4.append(f'<div class="tension-box"><h3>{inline_md(h3_raw)}</h3>{md_blocks_to_html(p_body)}</div>')
            continue

        img_uri = ""
        bio_lines = []
        stat_lines = []
        in_stat = False
        for ln in p_body.splitlines():
            s = ln.strip()
            m_img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", s)
            if m_img and not img_uri:
                img_uri = img_to_data_uri(m_img.group(2).strip())
                continue
            if s.startswith(">"):
                in_stat = True
                stat_lines.append(re.sub(r"^>\s?", "", s))
            elif in_stat and not s:
                stat_lines.append("")
            else:
                bio_lines.append(ln)

        bio_html = md_blocks_to_html("\n".join(bio_lines).strip())
        stat_html = md_blocks_to_html("\n".join(stat_lines).strip())
        npc_blocks.append(f"""
        <div class="npc-dossier">
            <div class="npc-top">
                <div class="npc-portrait"><img src="{img_uri}" alt="{html.escape(h3_raw)}"/></div>
                <div class="npc-bio">
                    <h3>{inline_md(h3_raw)}</h3>
                    {bio_html}
                </div>
            </div>
            <div class="npc-statblock">{stat_html}</div>
        </div>
        """)

    ch4_html = f"""
    <section class="chapter-section page-break">
        <div class="chapter-header">
            <div class="chapter-kicker">PERSONALIDADES &amp; FICHAS D20 AUDITADAS (100% CANÔNICAS)</div>
            <h2>{inline_md(ch4_title)}</h2>
        </div>
        {ch4_intro}
        {"".join(npc_blocks)}
        {"".join(extra_ch4)}
    </section>
    """

    # --- CHAPTER V: 1 DEDICATED PAGE PER BATTLEMAP (BM1, BM2, BM3) ---
    ch5_lines = sections["V"].splitlines()
    ch5_parts = re.split(r"(?m)^(?=### )", "\n".join(ch5_lines[1:]).strip())
    bm_pages = []
    for idx_bm, p in enumerate(ch5_parts[1:], 1):
        p = re.sub(r"\n---\s*$", "", p.strip()).strip()
        pl = p.splitlines()
        h3_raw = pl[0].lstrip("#").strip()
        p_body = "\n".join(pl[1:]).strip()
        h4_chunks = re.split(r"(?m)^(?=#### )", p_body)

        bm_uri = ""
        meta_items = []
        for ln in h4_chunks[0].splitlines():
            s = ln.strip()
            m_img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", s)
            if m_img:
                bm_uri = img_to_data_uri(m_img.group(2).strip())
            elif re.match(r"^[-*]\s+", s):
                meta_items.append(re.sub(r"^[-*]\s+", "", s))

        zones_html_items = []
        scen_html_items = []
        for hc in h4_chunks[1:]:
            hcl = hc.strip().splitlines()
            hct = hcl[0].lstrip("#").strip()
            if "Zona" in hct:
                for zl in hcl[1:]:
                    m_z = re.match(r"^[-*]\s+\*\*Zona\s+([A-F])\s+[—–-]\s+(.+?)\*\*:?\s*(.*)$", zl.strip())
                    if m_z:
                        zones_html_items.append(
                            f'<div class="bm-zone">'
                            f'<div class="bm-zone-h"><span class="zone-pill">{m_z.group(1)}</span><strong>{inline_md(m_z.group(2).strip().rstrip(":"))}</strong></div>'
                            f'<p>{inline_md(m_z.group(3).strip())}</p>'
                            f'</div>'
                        )
            else:
                for sl in hcl[1:]:
                    m_sc = re.match(r"^\d+\.\s+(.*)$", sl.strip())
                    if m_sc:
                        scen_html_items.append(f'<div class="bm-scen">{inline_md(m_sc.group(1).strip())}</div>')

        meta_strip = "".join(f'<div class="bm-meta-item">{inline_md(m)}</div>' for m in meta_items)
        bm_pages.append(f"""
        <section class="bm-page page-break">
            <div class="bm-banner">
                <div class="bm-banner-kicker">CAPÍTULO V • MAPA TÁTICO {idx_bm} DE 3 • VISÃO 90° TOP-DOWN (FIRECAST / MESA)</div>
                <h2>{inline_md(h3_raw)}</h2>
            </div>
            <div class="bm-art-frame">
                <img src="{bm_uri}" alt="{html.escape(h3_raw)}"/>
            </div>
            <div class="bm-meta-grid">{meta_strip}</div>
            <div class="bm-subhead">ZONAS TÁTICAS (A–F)</div>
            <div class="bm-zones-grid">{"".join(zones_html_items)}</div>
            <div class="bm-subhead">DOIS CENÁRIOS PRONTOS DE MESA</div>
            <div class="bm-scen-grid">{"".join(scen_html_items)}</div>
        </section>
        """)

    # --- GM DOSSIER (FINAL PAGES) ---
    gm_lines = sections["GM"].splitlines()
    gm_title = gm_lines[0].lstrip("#").strip()
    gm_body = md_blocks_to_html("\n".join(gm_lines[1:]).strip())
    gm_html = f"""
    <section class="chapter-section gm-chapter page-break">
        <div class="chapter-header gm-header">
            <div class="chapter-kicker">ÁREA RESTRITA AO MESTRE • BASTIDORES, SEGREDOS &amp; TRAMAS DE 418 EF</div>
            <h2>{inline_md(gm_title)}</h2>
        </div>
        {gm_body}
    </section>
    """

    css = r"""
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800&family=Source+Sans+3:ital,wght@0,400;0,600;0,700;1,400&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;0,8..60,700;1,8..60,400&display=swap');

@page {
    size: A4 portrait;
    margin: 14mm 12.5mm 14mm 12.5mm;
}

* { box-sizing: border-box; }
html, body {
    margin: 0;
    padding: 0;
    background: #f8f3e7;
    color: #1f1914;
    font-family: 'Source Serif 4', Georgia, serif;
    font-size: 9.2pt;
    line-height: 1.44;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
}

.page-break {
    page-break-before: always;
    break-before: page;
}

/* ===== PAGE 1: COVER ===== */
.cover-sheet {
    width: 100%;
    height: 264mm;
    padding: 0;
    background: radial-gradient(circle at 50% 24%, #fcf8ee 0%, #f3ead5 70%, #e7dac0 100%);
    display: flex;
    flex-direction: column;
    overflow: hidden;
}
.cover-frame {
    flex: 1;
    border: 2px solid #8c6a2b;
    outline: 1px solid rgba(29, 59, 82, 0.42);
    outline-offset: -5px;
    padding: 4.5mm 6mm 4mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: rgba(255, 252, 245, 0.52);
}
.cover-top-bar {
    text-align: center;
    font-family: 'Cinzel', Georgia, serif;
    font-size: 7.2pt;
    font-weight: 700;
    letter-spacing: 0.14em;
    color: #1d442b;
    border-bottom: 1px solid #b59452;
    padding-bottom: 2mm;
}
.cover-art-wrap {
    margin: 2.5mm 0 2mm;
    padding: 1.5mm;
    background: #1d442b;
    border: 1.5px solid #9b7733;
    border-radius: 3px;
}
.cover-art-wrap img {
    display: block;
    width: 100%;
    height: 54mm;
    object-fit: cover;
}
.cover-title-block {
    text-align: center;
    margin: 1mm 0 2mm;
}
.cover-code-pill {
    display: inline-block;
    font-family: 'Cinzel', Georgia, serif;
    font-size: 7.2pt;
    font-weight: 700;
    letter-spacing: 0.14em;
    color: #fbf5e6;
    background: #1d442b;
    border: 1px solid #b59452;
    padding: 1.4mm 4.5mm;
    border-radius: 2px;
    margin-bottom: 2mm;
}
.cover-main-title {
    font-family: 'Cinzel', Georgia, serif;
    font-size: 25pt;
    font-weight: 800;
    letter-spacing: 0.16em;
    color: #3b270e;
    margin: 0;
    line-height: 1.05;
}
.cover-subtitle {
    font-style: italic;
    font-size: 10.6pt;
    color: #5b4730;
    margin-top: 1.5mm;
}
.cover-credit {
    font-family: 'Source Sans 3', sans-serif;
    font-size: 7.8pt;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #7d211e;
    font-weight: 600;
    margin-top: 1.2mm;
}
.cover-epigraph {
    margin: 2.5mm 0 3mm;
    padding: 2.8mm 4.5mm;
    background: #f5ecda;
    border-left: 3px solid #7d211e;
    border-right: 1px solid #cdb480;
    border-top: 1px solid #cdb480;
    border-bottom: 1px solid #cdb480;
    font-style: italic;
    font-size: 8.6pt;
    line-height: 1.38;
    color: #2c2219;
}
.cover-epigraph-attr {
    display: block;
    margin-top: 1.2mm;
    font-style: normal;
    font-family: 'Source Sans 3', sans-serif;
    font-size: 7.8pt;
    font-weight: 600;
    color: #1d442b;
}
.cover-ficha-wrap {
    border: 1px solid #9b7733;
    background: #fcf8ee;
    border-radius: 2px;
    overflow: hidden;
}
.cover-ficha-head {
    background: #1d442b;
    color: #fbf5e6;
    font-family: 'Cinzel', Georgia, serif;
    font-size: 7.8pt;
    font-weight: 700;
    letter-spacing: 0.1em;
    padding: 2mm 3.5mm;
    border-bottom: 1.5px solid #c5a055;
}
.ficha-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 7.0pt;
    line-height: 1.21;
}
.ficha-table tr { border-bottom: 1px solid #dfd2b5; }
.ficha-table tr:last-child { border-bottom: none; }
.ficha-key {
    width: 24%;
    text-align: left;
    vertical-align: top;
    padding: 0.9mm 2.3mm;
    background: #f2e8d2;
    font-family: 'Source Sans 3', sans-serif;
    font-weight: 700;
    color: #1d442b;
    border-right: 1px solid #d6c5a0;
}
.ficha-val {
    padding: 1.2mm 2.6mm;
    vertical-align: top;
    color: #241c15;
}
.cover-seal-foot {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 3mm;
    padding-top: 2mm;
    border-top: 1px solid #b59452;
    font-family: 'Cinzel', Georgia, serif;
    font-size: 7pt;
    font-weight: 700;
    letter-spacing: 0.1em;
    color: #6b5224;
}

/* ===== COMMON CHAPTER ELEMENTS ===== */
.chapter-header {
    background: linear-gradient(90deg, #1d442b 0%, #2c5e3e 78%, #1d442b 100%);
    color: #fbf5e6;
    padding: 3.5mm 5mm;
    border-radius: 3px;
    border-bottom: 2px solid #c5a055;
    margin-bottom: 4.5mm;
    break-after: avoid;
}
.chapter-header.gm-header {
    background: linear-gradient(90deg, #5e1715 0%, #7d211e 75%, #4d1311 100%);
}
.chapter-kicker {
    font-family: 'Cinzel', Georgia, serif;
    font-size: 7.2pt;
    letter-spacing: 0.14em;
    color: #e3c47e;
    font-weight: 700;
    margin-bottom: 0.8mm;
}
.chapter-header h2 {
    margin: 0;
    font-family: 'Cinzel', Georgia, serif;
    font-size: 14.5pt;
    font-weight: 700;
    color: #fbf5e6;
    line-height: 1.2;
}

h3 {
    font-family: 'Cinzel', Georgia, serif;
    font-size: 10.8pt;
    color: #1d442b;
    margin: 4.5mm 0 2mm;
    padding-bottom: 1mm;
    border-bottom: 1px solid #cdb480;
    break-after: avoid;
}
.gm-chapter h3 { color: #7d211e; }
.sub-bar {
    margin-top: 5mm;
    margin-bottom: 2.5mm;
}
h4 {
    font-family: 'Cinzel', Georgia, serif;
    font-size: 9.2pt;
    color: #1d442b;
    margin: 0 0 1.2mm;
}
p { margin: 0 0 2.4mm; text-align: justify; }
ul, ol { margin: 0 0 2.8mm; padding-left: 4.8mm; }
li { margin-bottom: 1.2mm; }
code {
    font-family: 'Source Sans 3', sans-serif;
    font-size: 8.4pt;
    font-weight: 700;
    background: #efe5ce;
    border: 1px solid #d4c097;
    padding: 0 1.2mm;
    border-radius: 2px;
    color: #1d442b;
}
.ref-link {
    font-weight: 600;
    color: #7d211e;
}

.editorial-quote {
    margin: 2.2mm 0 3mm;
    padding: 2.4mm 3.8mm;
    background: #f2e8d2;
    border-left: 3px solid #9b7733;
    border-radius: 0 3px 3px 0;
    font-size: 8.6pt;
    line-height: 1.4;
    break-inside: avoid;
}
.callout-caution {
    margin: 2.5mm 0 3.5mm;
    padding: 2.8mm 4mm;
    background: #faecea;
    border: 1px solid #c98683;
    border-left: 3.5px solid #7d211e;
    border-radius: 0 3px 3px 0;
    font-size: 8.6pt;
    break-inside: avoid;
}

.ed-table {
    width: 100%;
    border-collapse: collapse;
    margin: 2.5mm 0 4mm;
    font-size: 8.1pt;
    line-height: 1.35;
}
.ed-table thead th {
    background: #1d442b;
    color: #fbf5e6;
    font-family: 'Source Sans 3', sans-serif;
    font-weight: 700;
    text-align: left;
    padding: 1.8mm 2.4mm;
    border: 1px solid #162e40;
}
.ed-table tbody td {
    padding: 1.7mm 2.4mm;
    border: 1px solid #d7c7a5;
    vertical-align: top;
}
.ed-table tbody tr:nth-child(even) { background: #f3ead6; }
.ed-table tr { break-inside: avoid; }

/* ===== CHAPTER II: MAP, DISTRICTS & STREETS ===== */
.map-plate {
    margin: 0 0 3.5mm;
    padding: 2.2mm;
    background: #fcf8ee;
    border: 1.2px solid #9b7733;
    border-radius: 3px;
    break-inside: avoid;
}
.map-plate img {
    display: block;
    width: 100%;
    aspect-ratio: 16 / 9;
    object-fit: cover;
}
.map-plate figcaption {
    margin-top: 1.6mm;
    text-align: center;
    font-family: 'Source Sans 3', sans-serif;
    font-size: 7.8pt;
    font-style: italic;
    color: #554430;
}
.dist-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 2.6mm;
    margin: 2.5mm 0 4mm;
}
.dist-card {
    background: #fcf8ee;
    border: 1px solid #d1be95;
    border-top: 2.5px solid #1d442b;
    border-radius: 3px;
    padding: 2.2mm 3mm;
    font-size: 8.2pt;
    line-height: 1.36;
    break-inside: avoid;
}
.dist-card:last-child:nth-child(odd) {
    grid-column: 1 / -1;
}
.dist-head {
    display: flex;
    align-items: center;
    gap: 2mm;
    margin-bottom: 1.2mm;
    color: #1d442b;
}
.num-pill {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 4.8mm;
    height: 4.8mm;
    border-radius: 2px;
    background: #7d211e;
    color: #fbf5e6;
    font-family: 'Cinzel', Georgia, serif;
    font-size: 7.6pt;
    font-weight: 700;
    flex-shrink: 0;
}
.dist-card p { margin: 0; text-align: left; }

.two-col-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 2.8mm;
    margin-bottom: 3.5mm;
}
.street-card,
.landmark-card {
    background: #fcf8ee;
    border: 1px solid #d1be95;
    border-radius: 3px;
    padding: 2.5mm 3.2mm;
    font-size: 8.2pt;
    line-height: 1.37;
    break-inside: avoid;
}
.street-card p,
.landmark-card p { margin: 0 0 1.5mm; text-align: left; }
.street-card .editorial-quote,
.landmark-card .editorial-quote {
    margin: 1.4mm 0 0;
    padding: 1.8mm 2.5mm;
    font-size: 7.9pt;
}
.street-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 2mm;
    padding-bottom: 1.2mm;
    margin-bottom: 1.4mm;
    border-bottom: 1px solid #dfd2b5;
}
.street-head h4 {
    margin: 0;
    font-size: 8.8pt;
    line-height: 1.22;
}
.mini-tag {
    font-family: 'Source Sans 3', sans-serif;
    font-size: 7pt;
    font-weight: 700;
    padding: 0.4mm 1.8mm;
    background: #ebe0c7;
    border: 1px solid #cbb689;
    border-radius: 2px;
    color: #1d442b;
    white-space: nowrap;
}
.landmarks-stack {
    display: flex;
    flex-direction: column;
    gap: 2.8mm;
}
.events-wrap {
    break-inside: avoid;
}

/* ===== CHAPTER IV: NPCS ===== */
.npc-dossier {
    background: #fcf8ee;
    border: 1px solid #bfa46c;
    border-radius: 4px;
    padding: 3.5mm 4mm;
    margin-bottom: 4.5mm;
    break-inside: avoid;
}
.npc-top {
    display: grid;
    grid-template-columns: 38mm minmax(0, 1fr);
    gap: 4mm;
    align-items: start;
    margin-bottom: 2.8mm;
}
.npc-portrait {
    padding: 1.2mm;
    background: #1d442b;
    border: 1px solid #9b7733;
    border-radius: 3px;
}
.npc-portrait img {
    display: block;
    width: 100%;
    aspect-ratio: 3 / 4;
    object-fit: cover;
}
.npc-bio h3 {
    margin: 0 0 1.8mm;
    font-size: 10.4pt;
}
.npc-bio ul {
    margin: 0;
    font-size: 8.2pt;
    line-height: 1.38;
}
.npc-statblock {
    background: #f3ead6;
    border: 1px solid #bfa46c;
    border-top: 2.5px solid #7d211e;
    border-radius: 3px;
    padding: 2.4mm 3.4mm;
    font-size: 8pt;
    line-height: 1.35;
}
.npc-statblock h4 {
    color: #7d211e;
    font-size: 9pt;
    margin-bottom: 1mm;
}
.npc-statblock p {
    font-style: italic;
    margin-bottom: 1.4mm;
    color: #4a3b2a;
}
.npc-statblock ul {
    margin: 0;
}
.tension-box {
    margin-top: 4mm;
    break-inside: avoid;
}

/* ===== CHAPTER V: 1 DEDICATED PAGE PER BATTLEMAP ===== */
.bm-page {
    display: flex;
    flex-direction: column;
    gap: 2.4mm;
}
.bm-banner {
    background: linear-gradient(90deg, #1d442b 0%, #b07624 80%, #1d442b 100%);
    color: #fbf5e6;
    padding: 2.6mm 4mm;
    border-radius: 3px;
    border-bottom: 2px solid #c5a055;
}
.bm-banner-kicker {
    font-family: 'Cinzel', Georgia, serif;
    font-size: 6.9pt;
    letter-spacing: 0.13em;
    color: #e3c47e;
    font-weight: 700;
}
.bm-banner h2 {
    margin: 0.6mm 0 0;
    font-family: 'Cinzel', Georgia, serif;
    font-size: 12.2pt;
    color: #fbf5e6;
    line-height: 1.18;
}
.bm-art-frame {
    padding: 1.8mm;
    background: #1d442b;
    border: 1.2px solid #9b7733;
    border-radius: 3px;
}
.bm-art-frame img {
    display: block;
    width: 100%;
    max-height: 82mm;
    aspect-ratio: 16 / 9;
    object-fit: cover;
}
.bm-meta-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 1.8mm;
}
.bm-meta-item {
    background: #f3ead6;
    border: 1px solid #d1be95;
    border-radius: 2px;
    padding: 1.4mm 2.4mm;
    font-size: 7.5pt;
    line-height: 1.3;
}
.bm-subhead {
    font-family: 'Cinzel', Georgia, serif;
    font-size: 8.2pt;
    font-weight: 700;
    letter-spacing: 0.1em;
    color: #7d211e;
    border-bottom: 1px solid #cdb480;
    padding-bottom: 0.7mm;
    margin-top: 0.5mm;
}
.bm-zones-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 2mm;
}
.bm-zone {
    background: #fcf8ee;
    border: 1px solid #d1be95;
    border-radius: 3px;
    padding: 1.8mm 2.4mm;
    font-size: 7.45pt;
    line-height: 1.32;
    break-inside: avoid;
}
.bm-zone-h {
    display: flex;
    align-items: center;
    gap: 1.6mm;
    margin-bottom: 0.8mm;
    color: #1d442b;
}
.zone-pill {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 4.4mm;
    height: 4.4mm;
    border-radius: 50%;
    background: #7d211e;
    color: #fbf5e6;
    font-family: 'Cinzel', Georgia, serif;
    font-size: 7pt;
    font-weight: 800;
    flex-shrink: 0;
}
.bm-zone p { margin: 0; text-align: left; }
.bm-scen-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 2mm;
}
.bm-scen {
    background: #f2e8d2;
    border: 1px solid #cdb480;
    border-left: 3px solid #1d442b;
    border-radius: 0 3px 3px 0;
    padding: 1.8mm 2.5mm;
    font-size: 7.5pt;
    line-height: 1.33;
    break-inside: avoid;
}
"""

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8"/>
    <title>ALENIA RPG — Guia Oficial das Cidades Suspensas (Feudo L08)</title>
    <style>{css}</style>
</head>
<body>
    {cover_html}
    {ch1_html}
    {ch2_html}
    {ch3_html}
    {ch4_html}
    {"".join(bm_pages)}
    {gm_html}
</body>
</html>
"""


def main():
    with open(MD_PATH, "r", encoding="utf-8") as f:
        md_text = f.read()

    doc_html = build_pdf_html(md_text)
    tmp_html = os.path.join(SCRIPT_DIR, "_tmp_cidades_suspensas_pdf.html")
    with open(tmp_html, "w", encoding="utf-8") as f:
        f.write(doc_html)

    header_tpl = (
        '<div style="width:100%;font-family:Georgia,serif;font-size:7.5pt;color:#5a4933;'
        'padding:0 12.5mm;display:flex;justify-content:space-between;border-bottom:0.5pt solid #cdb480;">'
        '<span>ALENIA RPG — Guia Oficial das Cidades Suspensas (Feudo L08)</span>'
        '<span>Conselho das Copas • Ano 418 EF</span></div>'
    )
    footer_tpl = (
        '<div style="width:100%;font-family:Georgia,serif;font-size:7.5pt;color:#5a4933;'
        'padding:0 12.5mm;display:flex;justify-content:space-between;border-top:0.5pt solid #cdb480;">'
        '<span>Edição Revisada v2.0 • Desenvolvido por Carlos Leandro Santos</span>'
        '<span>Página <span class="pageNumber"></span> de <span class="totalPages"></span></span></div>'
    )

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.goto("file:///" + tmp_html.replace("\\", "/"), wait_until="networkidle")
            page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
            page.pdf(
                path=OUT_PDF,
                format="A4",
                print_background=True,
                display_header_footer=True,
                header_template=header_tpl,
                footer_template=footer_tpl,
                prefer_css_page_size=True,
            )
            browser.close()
    finally:
        if os.path.exists(tmp_html):
            os.remove(tmp_html)

    os.makedirs(os.path.dirname(PORTAL_PDF), exist_ok=True)
    shutil.copy2(OUT_PDF, PORTAL_PDF)

    size_mb = os.path.getsize(OUT_PDF) / (1024 * 1024)
    print(f"[OK] PDF gerado: {OUT_PDF} ({size_mb:.2f} MB)")
    print(f"[OK] PDF copiado: {PORTAL_PDF}")


if __name__ == "__main__":
    main()

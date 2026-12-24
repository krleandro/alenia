#!/usr/bin/env python3
"""
Busca Global Unificada (Ctrl+K / Cmd+K) para a Biblioteca Oficial de Alenia RPG.
- Gera `livros_html/assets/search_index.js` a partir do HTML público compilado (100% compatível com HTTPS no Render e offline via file://, sem risco de vazamento dos cofres AES-256-GCM do Mestre).
- Fornece `GLOBAL_SEARCH_CSS`, `GLOBAL_SEARCH_MODAL_HTML` e `GLOBAL_SEARCH_JS` injetados em todas as páginas da biblioteca.
"""
from html.parser import HTMLParser
import json
import os
import re

BOOK_CATEGORY_MAP = {
    "01_Livro_de_Regras.html": "regras",
    "02_Livro_do_Cenario.html": "cenario",
    "03_Catalogo_de_Kits.html": "regras",
    "04_Bestiario_de_Alenia.html": "bestiario",
    "05_Onomastica_e_Toponimia.html": "cenario",
    "06_Guia_do_Jogador.html": "regras",
    "09_Catalogo_de_Equipamentos.html": "equip",
    "10_Herbario_de_Seleni.html": "herbario",
    "11_Cronica_das_Terras_e_das_Mares.html": "cenario",
    "12_Cozinhas_de_Alenia.html": "herbario",
    "13_Grandes_Nomes_e_Feitos_de_Alenia.html": "npcs",
    "14_Mares_Frotas_e_Navegacao.html": "naval",
    "15_Casas_Nobres_e_Fortificacoes.html": "feudos",
    "16_Feitos_de_Fe_Status_e_Submundo.html": "regras",
    "17_Feudos_Regencias_e_Intrigas.html": "feudos",
    "18_Animais_Lendarios_de_Alenia.html": "bestiario",
    "19_Guia_Cultural_de_Alenia.html": "cenario",
    "20_Guia_de_Yoketsu.html": "cenario",
    "21_Guia_de_Merlinport.html": "cenario",
    "22_Guia_de_Vaarsa.html": "cenario",
    "23_Guia_de_Dahrma.html": "cenario",
    "24_Guia_de_Altavanne.html": "cenario",
    "25_Guia_de_Fugong.html": "cenario",
    "26_Guia_das_Cidades_Suspensas.html": "cenario",
    "27_Guia_de_Naasar.html": "cenario",
}

CODEX_CODE_RE = re.compile(
    r"\b(H\d{2}|C\d{2}|A\d{2}|E\d{2}|M\d{2}|F\d{2}|D\d{2}|G\d{2}|S0[1-5]|V0[1-5]|U0[1-5]|P\d{2}|L\d{2}|Z0[1-8]|X(?:0[1-9]|1[0-2])|K(?:0[1-9]|[12][0-9]|30)|T\d{3}|N\d{3})\b"
)


def _strip_gm_vaults_and_scripts(raw_html: str) -> str:
    """Remove all <script>, <style>, and .gm-vault blocks before indexing."""
    cleaned = re.sub(r"<script\b[^>]*>.*?</script>", " ", raw_html, flags=re.S | re.I)
    cleaned = re.sub(r"<style\b[^>]*>.*?</style>", " ", cleaned, flags=re.S | re.I)
    # Remove any <div class="gm-vault"...> subtree using balanced div tracking
    out = []
    pos = 0
    vault_pat = re.compile(r'<div\b[^>]*class="[^"]*\bgm-vault\b[^"]*"[^>]*>', re.I)
    div_tok = re.compile(r"</?div\b[^>]*>", re.I)
    while True:
        m = vault_pat.search(cleaned, pos)
        if not m:
            out.append(cleaned[pos:])
            break
        out.append(cleaned[pos:m.start()])
        depth = 1
        scan = m.end()
        while depth > 0:
            dm = div_tok.search(cleaned, scan)
            if not dm:
                scan = len(cleaned)
                break
            if dm.group(0).startswith("</"):
                depth -= 1
            else:
                depth += 1
            scan = dm.end()
        pos = scan
    return "".join(out)


class _BookSectionExtractor(HTMLParser):
    """Walks <article class="book-page"> and extracts structured heading/card sections with exact IDs."""

    SKIP_CONTAINERS = {
        "lend-planner", "lend-toolbar", "feudos-explorer", "feudos-roller-bar", "feudos-toolbar",
        "feitos-inspector", "feitos-toolbar", "cn-simulator", "cn-toolbar", "nav-toolbar",
        "gn-toolbar", "cul-toolbar", "chronicle-toolbar", "cult-toolbar", "city-toolbar", "cover-page",
    }

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_book_page = 0
        self.skip_depth = 0
        self.stack = []  # (tag, id_attr, classes_set)
        self.sections = []
        self.cur = None
        self.in_heading = False
        self.heading_tag = ""
        self.heading_buf = []
        self.heading_codex_id = ""
        self.in_bold = 0
        self.bold_buf = []

    def _nearest_id(self) -> str:
        for _, eid, _ in reversed(self.stack):
            if eid:
                return eid
        return ""

    def _flush_current(self):
        if not self.cur:
            return
        title = re.sub(r"\s+", " ", "".join(self.cur["title_parts"])).strip()
        # Strip decorative codex prefix duplication if repeated
        if title and self.cur["id"]:
            body = re.sub(r"\s+", " ", " ".join(self.cur["body_parts"])).strip()
            kws = []
            seen_kw = set()
            for k in self.cur["bold_terms"]:
                ck = re.sub(r"\s+", " ", k).strip(" :—–-•·.,;()")
                if 2 <= len(ck) <= 48 and ck.lower() not in seen_kw and ck.lower() not in title.lower():
                    seen_kw.add(ck.lower())
                    kws.append(ck)
                if len(kws) >= 28:
                    break
            self.sections.append({
                "id": self.cur["id"],
                "title": title,
                "body": body[:240],
                "kw": " · ".join(kws)[:340],
                "level": self.cur["level"],
            })
        self.cur = None

    def handle_starttag(self, tag, attrs):
        ad = dict(attrs)
        cls_set = set((ad.get("class") or "").split())
        eid = (ad.get("id") or "").strip()

        if tag == "article" and "book-page" in cls_set:
            self.in_book_page = 1
            self.stack.append((tag, eid, cls_set))
            return

        if not self.in_book_page:
            return

        self.stack.append((tag, eid, cls_set))

        if self.skip_depth > 0:
            self.skip_depth += 1
            return
        if cls_set & self.SKIP_CONTAINERS:
            self.skip_depth = 1
            return

        if tag in ("h2", "h3", "h4"):
            is_card_h4 = (tag == "h4" and any("tl-card-slot" in c or "tl-title" in cls_set for _, _, c in self.stack))
            if tag in ("h2", "h3") or is_card_h4:
                self._flush_current()
                self.in_heading = True
                self.heading_tag = tag
                self.heading_buf = []
                self.heading_codex_id = eid or ""
                return

        if self.in_heading and tag == "span" and "codex-anchor" in cls_set and eid:
            self.heading_codex_id = eid
            return

        if self.cur and tag in ("strong", "b"):
            self.in_bold += 1
            self.bold_buf = []

    def handle_endtag(self, tag):
        if not self.in_book_page:
            return

        if self.skip_depth > 0:
            self.skip_depth -= 1
            if self.stack:
                self.stack.pop()
            return

        if self.in_heading and tag == self.heading_tag:
            self.in_heading = False
            anchor = self.heading_codex_id or self._nearest_id()
            lvl = 2 if tag == "h2" else 3
            self.cur = {
                "id": anchor,
                "title_parts": list(self.heading_buf),
                "body_parts": [],
                "bold_terms": [],
                "level": lvl,
            }
            if self.stack:
                self.stack.pop()
            return

        if self.cur and tag in ("strong", "b") and self.in_bold > 0:
            self.in_bold -= 1
            if self.in_bold == 0 and self.bold_buf:
                self.cur["bold_terms"].append("".join(self.bold_buf))
                self.bold_buf = []

        if self.stack:
            popped_tag, _, popped_cls = self.stack.pop()
            if popped_tag == "article" and "book-page" in popped_cls and not any(
                t == "article" and "book-page" in c for t, _, c in self.stack
            ):
                self._flush_current()
                self.in_book_page = 0

    def handle_data(self, data):
        if not self.in_book_page or self.skip_depth > 0:
            return
        if self.in_heading:
            self.heading_buf.append(data)
        elif self.cur is not None:
            txt = data.strip()
            if txt:
                if sum(len(x) for x in self.cur["body_parts"]) < 300:
                    self.cur["body_parts"].append(txt)
                if self.in_bold > 0:
                    self.bold_buf.append(data)


def build_search_index_js(out_dir: str, books_meta: list) -> int:
    """Scans compiled public HTML files and writes `assets/search_index.js`. Returns entry count."""
    entries = [
        {
            "t": "Biblioteca 3D de Sellene — Estante 3D, Luz de Vela & Leitor PDF Folheável",
            "c": "3D PDF",
            "b": "Leitor Imersivo",
            "cat": "ferramentas",
            "u": "biblioteca_3d.html",
            "s": "Estante 3D interativa estilo Folio com todos os 27 volumes de Alenia, leitor PDF em livro aberto (2 páginas), iluminação de vela/lareira/lamparina/sol/luar, textura de pergaminho, marca-texto e suporte a PDFs locais.",
            "kw": "biblioteca 3d folio estante leitor pdf vela lareira livro aberto folhear anotacoes marca-texto sellene",
        },
        {
            "t": "Escudo do Mestre Interativo — Dados, Iniciativa, PNJs, Clima & Tabelas",
            "c": "ESCUDO",
            "b": "Utilitário de Mesa",
            "cat": "ferramentas",
            "u": "escudo_mestre.html",
            "s": "Painel completo de sessão: rolador d20 com Múltiplas Ações e Golpe Devastador, rastreador tático de iniciativa/PV, gerador onomástico de PNJs nas 5 culturas, clima/encontros e tabelas rápidas.",
            "kw": "escudo mestre iniciativa rolador dados npc gerador clima viagem condicoes",
        },
        {
            "t": "Estúdio Gerador de Tokens VTT (512×512 e 1024×1024)",
            "c": "TOKENS",
            "b": "Utilitário VTT",
            "cat": "ferramentas",
            "u": "gerador_tokens.html",
            "s": "Crie tokens PNG transparentes para RRPG Firecast e VTT com 18 molduras HD esculpidas, tingimento metálico e caligrafia no pergaminho.",
            "kw": "tokens molduras firecast vtt retrato png",
        },
        {
            "t": "Simulador Interativo de Feudo, Custos, Receita & Guarnição",
            "c": "FEUDO",
            "b": "Tomo XV • Casas & Feudos",
            "cat": "feudos",
            "u": "15_Casas_Nobres_e_Fortificacoes.html#simulador-feudo",
            "s": "Calcule custos de obras novas ou ruínas (45%), defesas sem pólvora (D01–D08), obras produtivas (D09–D16) e saldo mensal em Pratas.",
            "kw": "simulador castelo casa nobre renda soldo tropas",
        },
        {
            "t": "Inspetor de Mesa — Feitos de Status, Fé Verdadeira e Submundo (1–5)",
            "c": "FEITOS",
            "b": "Tomo XVI • Feitos (1–5)",
            "cat": "regras",
            "u": "16_Feitos_de_Fe_Status_e_Submundo.html#inspetor-graus",
            "s": "Consulte privilégios mecânicos, provações e quedas nos graus 1 a 5 das 5 culturas e 5 tradições espirituais.",
            "kw": "status fe verdadeira submundo graus privilegios mancha",
        },
        {
            "t": "Explorador de Concessões Feudais & Gerador de Intrigas (1d12)",
            "c": "ATLAS",
            "b": "Tomo XVII • Feudos & Intrigas",
            "cat": "feudos",
            "u": "17_Feudos_Regencias_e_Intrigas.html#explorador-feudal",
            "s": "Navegue pelos 22 domínios (L01–L22), cadeias de vassalagem até Altavanne e as 8 frentes quentes (Voernock, Lavroga, Ferraur).",
            "kw": "vassalagem regentes altavanne voernock lavroga ferraur intrigas",
        },
        {
            "t": "Planejador Tático de Grande Caçada (X01–X12)",
            "c": "CAÇA",
            "b": "Tomo XVIII • Animais Lendários",
            "cat": "bestiario",
            "u": "18_Animais_Lendarios_de_Alenia.html#planejador-cacada",
            "s": "Prepare rastreamento, isca, terreno, lança com travessa, redes lastradas e troféus políticos dos 12 soberanos únicos.",
            "kw": "cacada rastreio isca trofeu soberanos lendarios",
        },
        {
            "t": "Guia Cultural das Cinco Terras (Higiene, Medicina, Próteses, Vestes & Festivais)",
            "c": "CULTURA",
            "b": "Tomo XIX • Guia Cultural",
            "cat": "cenario",
            "u": "19_Guia_Cultural_de_Alenia.html",
            "s": "Explore costumes de 6 regiões com 26 pranchas ilustradas: higiene (pentes, escovas, estrígis, kohl), cirurgia e próteses improvisadas, trajes, festivais, ritos funerários e catálogo K01–K30.",
            "kw": "higiene medicina proteses indumentaria calcados festivais ritos funerais etiqueta jogos musica",
        },
        {
            "t": "Guia Urbano de Yõketsu (Feudo L05) — Mapa, Ruas 1d6, 10 Marcos & 3 Battlemaps",
            "c": "L05",
            "b": "Tomo XX • Yõketsu (L05)",
            "cat": "cenario",
            "u": "20_Guia_de_Yoketsu.html",
            "s": "Suplemento urbano oficial da Casa Tsurumaru: mapa da enseada, 5 distritos, 10 ruas filtráveis, rolador 1d6, 10 marcos, Kenshin Tsurumaru, Tsunari Kose (N077), Aya Tsurin (N078) e 3 battlemaps Firecast.",
            "kw": "yoketsu tsurumaru kenshin corta-vagas voernock fugong foral das garcas battlemap firecast estaleiro casa de cha",
        },
        {
            "t": "Guia Urbano de Merlinport (Feudo L02) — Mapa, Ruas 1d6, 10 Marcos & 3 Battlemaps",
            "c": "L02",
            "b": "Tomo XXI • Merlinport (L02)",
            "cat": "cenario",
            "u": "21_Guia_de_Merlinport.html",
            "s": "Suplemento urbano oficial da Casa Scutauria: mapa da foz do Aurélio, 5 distritos, 10 ruas filtráveis, rolador 1d6, 10 marcos, Lorde Marcus Scutauria (N014), Corina das Cordas (N069) e 3 battlemaps Firecast.",
            "kw": "merlinport scutauria marcus corina ancora de cinza torre da corrente estuario aurelio battlemap firecast beren neria cera azul",
        },
        {
            "t": "Guia Urbano de Vaarsa (Feudo L04) — Mapa, Ruas 1d6, 10 Marcos & 3 Battlemaps",
            "c": "L04",
            "b": "Tomo XXII • Vaarsa (L04)",
            "cat": "cenario",
            "u": "22_Guia_de_Vaarsa.html",
            "s": "Suplemento urbano oficial da Casa Leonastis: mapa de Rubecina, Praça-Forte F09, 5 distritos, 10 ruas filtráveis, rolador 1d6, Lucian Leonastis (N006), Castelã Helga, Caelen Cinza (N049) e 3 battlemaps Firecast (incluindo Ponte do Junco Negro Z01).",
            "kw": "vaarsa leonastis lucian rubecina helga caelen cinza ponte junco negro pedagio passo gaddra trabuco battlemap firecast",
        },
        {
            "t": "Guia Urbano de Dahrma (Feudo L03) — Mapa, Ruas 1d6, 10 Marcos & 3 Battlemaps",
            "c": "L03",
            "b": "Tomo XXIII • Dahrma (L03)",
            "cat": "cenario",
            "u": "23_Guia_de_Dahrma.html",
            "s": "Suplemento urbano oficial da Casa Montavalle: mapa das várzeas, Moinhos, Ponte Seca de 43 EF, 5 distritos, 10 ruas, rolador 1d6, Lorde Lorian Montavalle (N012), Sabina Forneira (N071), Castelão Galeran (Z02) e 3 battlemaps Firecast.",
            "kw": "dahrma montavalle lorian corvus sabina forneira lavroga galeran varzea-clara ponte seca moinhos panela dourada trigo mos battlemap firecast",
        },
        {
            "t": "Guia Urbano de Altavanne (Feudo L01) — Capital Romana, Paço Real, Fórum & Subura",
            "c": "L01",
            "b": "Tomo XXIV • Altavanne (L01)",
            "cat": "cenario",
            "u": "24_Guia_de_Altavanne.html",
            "s": "Suplemento urbano oficial da Capital Imperial (Casa Valerion): Paço Real (F10), Grande Catedral, Fórum Imperial, Aqueduto, Subura da Várzea, 5 distritos, 10 vias, rolador 1d6, Valora Valerion (N004), Preboste Valen (N018), Aurelia Cinza (N050) e 3 battlemaps Firecast.",
            "kw": "altavanne valerion severor valora preboste valen aurelia cinza serena bastidores vittor sem-selo paco real catedral forum aqueduto subura viaduto cloaca moeda folhado battlemap firecast",
        },
        {
            "t": "Guia Urbano de Fugong (Feudo L22) — Vidro Negro, Raízes Orientais vs. Kalgard & Floresta",
            "c": "L22",
            "b": "Tomo XXV • Fugong (L22)",
            "cat": "cenario",
            "u": "25_Guia_de_Fugong.html",
            "s": "Suplemento urbano oficial do Feudo L22 em Kalis (Casa Skoldhavn): cidade portuária meio oriental em disputa cultural contra Kalgard (Z08), fornos de vidro negro, Floresta de Fugong (Vidraça e Toupeira-de-Pedra), Ragnar Skoldhavn, Alrun Vidreira (N085), Astrid Sombra (N064) e 3 battlemaps Firecast.",
            "kw": "fugong kalima kalis kalgard skoldhavn ragnar alrun vidreira astrid sombra vidro negro lanternas beirais orientais desorientalizacao vidraca toupeira pedra ilha safiras battlemap firecast",
        },
        {
            "t": "Guia Urbano das Cidades Suspensas (Feudo L08) — Copas Milenares, Vergod & Derwlyn",
            "c": "L08",
            "b": "Tomo XXVI • Cidades Suspensas (L08)",
            "cat": "cenario",
            "u": "26_Guia_das_Cidades_Suspensas.html",
            "s": "Suplemento urbano oficial do Feudo L08 (Conselho das Copas & Vergod): plataformas em árvores milenares, pontes destacáveis (N072), calhas pluviais (N076), Santuário de Derwlyn, Aerwen ferch Taldor (N024), Cadwyn (N025), Merion Bruma (N052) e 3 battlemaps Firecast.",
            "kw": "cidades suspensas cidade suspensa conselho copas vergod derwlyn aerwen taldor aerdor gwaedlyn merion bruma cadwyn moriel calhas gwenlin finlas pontes destacaveis arvores silvano truta ferraur battlemap firecast",
        },
        {
            "t": "Guia Urbano de Naasar (Feudo L14) — Cidade-Oásis, Dançarinas, Lago Bayd & Cisternas",
            "c": "L14",
            "b": "Tomo XXVII • Naasar (L14)",
            "cat": "cenario",
            "u": "27_Guia_de_Naasar.html",
            "s": "Suplemento urbano oficial de Naasar em Gaddra (Clã Zaharid): cidade-oásis de cúpulas turquesa, Pátio das Dançarinas, Bazar do Sal & telhados, Cisternas Profundas pré-380 EF, Qasir Zaharid (N022), Zayra al-Hajar (N080), Nadira bint Malid (N059) e 3 battlemaps Firecast.",
            "kw": "naasar gaddra zaharid qasir zayra nadira malid bayd lago sal oasis dancarinas veus bazar badgir cisternas qadim-shahr punho pedra vargheim qal-zahar battlemap firecast",
        },
    ]

    seen_urls = {e["u"] for e in entries}

    for bk in books_meta:
        fn = bk["out"]
        if bk.get("gm_only"):
            entries.append({
                "t": f"{bk['num']} — {bk['title']} (Volume Selado do Mestre)",
                "c": "MESTRE",
                "b": f"{bk['num']} • Área Restrita",
                "cat": "cenario",
                "u": fn,
                "s": bk.get("desc", "Volume criptografado em AES-256-GCM reservado ao Mestre."),
                "kw": "mestre aventura segredos sellene",
            })
            continue

        fpath = os.path.join(out_dir, fn)
        if not os.path.exists(fpath):
            continue
        raw = open(fpath, "r", encoding="utf-8").read()
        safe_html = _strip_gm_vaults_and_scripts(raw)
        parser = _BookSectionExtractor()
        parser.feed(safe_html)

        cat = BOOK_CATEGORY_MAP.get(fn, "cenario")
        badge = f"{bk['num']} • {bk['short']}"

        for sec in parser.sections:
            aid = sec["id"]
            url = f"{fn}#{aid}" if aid else fn
            if url in seen_urls:
                continue
            seen_urls.add(url)
            title = sec["title"]
            if len(title) < 2:
                continue
            m_code = CODEX_CODE_RE.search(title)
            if m_code:
                code = m_code.group(1)
            elif aid and CODEX_CODE_RE.fullmatch(aid.upper()):
                code = aid.upper()
            else:
                code = ""
            entries.append({
                "t": title,
                "c": code,
                "b": badge,
                "cat": cat,
                "u": url,
                "s": sec["body"],
                "kw": sec["kw"],
            })

    assets_dir = os.path.join(out_dir, "assets")
    os.makedirs(assets_dir, exist_ok=True)
    out_js = os.path.join(assets_dir, "search_index.js")
    payload = "window.ALENIA_SEARCH_INDEX=" + json.dumps(entries, ensure_ascii=False, separators=(",", ":")) + ";\n"
    with open(out_js, "w", encoding="utf-8") as f:
        f.write(payload)
    return len(entries)


GLOBAL_SEARCH_CSS = r"""
/* =====================================================
   BUSCA GLOBAL UNIFICADA (CTRL+K / CMD+K)
   ===================================================== */
.btn-global-search {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-family: 'Cinzel', Georgia, serif;
    font-size: 11.5px;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    padding: 6px 11px;
    border-radius: 3px;
    border: 1px solid rgba(205, 176, 110, 0.5);
    background: rgba(154, 123, 59, 0.14);
    color: #efe6d2;
    cursor: pointer;
    transition: background 0.16s ease, border-color 0.16s ease, color 0.16s ease;
    font-variant-numeric: tabular-nums;
}
.btn-global-search:hover {
    background: rgba(154, 123, 59, 0.28);
    border-color: var(--gold-light);
    color: #ffffff;
}
.btn-global-search:focus-visible {
    outline: 2px solid var(--gold-light);
    outline-offset: 2px;
}
.btn-global-search svg {
    width: 13px;
    height: 13px;
    flex-shrink: 0;
    color: var(--gold-light);
}
.btn-global-search kbd {
    font-family: Consolas, 'Courier New', monospace;
    font-size: 11px;
    letter-spacing: 0.02em;
    padding: 2px 5px;
    border-radius: 2px;
    background: rgba(12, 10, 8, 0.72);
    border: 1px solid rgba(154, 123, 59, 0.42);
    color: var(--gold-light);
}
.topbar-tool-link {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-family: 'Cinzel', Georgia, serif;
    font-size: 11.5px;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    text-decoration: none !important;
    padding: 6px 11px;
    border-radius: 3px;
    border: 1px solid rgba(154, 123, 59, 0.38);
    color: var(--gold-light) !important;
    background: rgba(255, 255, 255, 0.03);
    transition: background 0.16s ease, border-color 0.16s ease;
}
.topbar-tool-link:hover {
    background: rgba(154, 123, 59, 0.2);
    border-color: var(--gold-light);
    color: #fff !important;
}

/* HERO SEARCH TRIGGER ON INDEX.HTML */
.portal-search-trigger {
    width: 100%;
    max-width: 640px;
    margin: 10px auto 8px;
    padding: 11px 16px;
    display: flex;
    align-items: center;
    gap: 11px;
    background: #17130f;
    color: #dfd5c0;
    border: 1px solid #9a7b3b;
    border-radius: 4px;
    box-shadow: 0 8px 22px rgba(24, 16, 8, 0.22);
    cursor: pointer;
    text-align: left;
    font-family: 'EB Garamond', Georgia, serif;
    font-size: 16.5px;
    transition: border-color 0.16s ease, box-shadow 0.16s ease, transform 0.16s cubic-bezier(0.16, 1, 0.3, 1);
}
.portal-search-trigger:hover {
    border-color: #d8bc7c;
    box-shadow: 0 10px 26px rgba(24, 16, 8, 0.32);
    color: #fff8ea;
}
.portal-search-trigger svg {
    width: 18px;
    height: 18px;
    color: #d8bc7c;
    flex-shrink: 0;
}
.portal-search-trigger span {
    flex: 1;
    font-style: italic;
}
.portal-search-trigger kbd {
    font-family: Consolas, 'Courier New', monospace;
    font-size: 11px;
    font-style: normal;
    padding: 3px 8px;
    border-radius: 3px;
    background: #272019;
    border: 1px solid rgba(205, 176, 110, 0.48);
    color: #e6cc8a;
}

/* MODAL BACKDROP & DIALOG */
.gsearch-backdrop {
    display: none;
    position: fixed;
    inset: 0;
    z-index: 3200;
    background: rgba(10, 8, 6, 0.82);
    backdrop-filter: blur(3px);
    align-items: flex-start;
    justify-content: center;
    padding: 58px 16px 24px;
}
.gsearch-backdrop.open {
    display: flex;
}
.gsearch-dialog {
    width: 100%;
    max-width: 780px;
    max-height: calc(100vh - 88px);
    display: flex;
    flex-direction: column;
    background: #181410;
    color: #f3ead8;
    border: 1px solid #9a7b3b;
    border-radius: 5px;
    box-shadow: 0 28px 72px rgba(0, 0, 0, 0.82);
    overflow: hidden;
}
.gsearch-head {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 13px 16px;
    background: #211b15;
    border-bottom: 1px solid rgba(154, 123, 59, 0.42);
}
.gsearch-head svg {
    width: 19px;
    height: 19px;
    color: var(--gold-light);
    flex-shrink: 0;
}
.gsearch-input {
    flex: 1;
    border: none;
    background: transparent;
    color: #fbf5e8;
    font-family: 'EB Garamond', Georgia, serif;
    font-size: 19px;
    outline: none;
    caret-color: var(--gold-light);
}
.gsearch-input::placeholder {
    color: #a89c86;
    font-style: italic;
}
.gsearch-input::-webkit-search-cancel-button {
    -webkit-appearance: none;
    appearance: none;
}
.gsearch-close {
    font-family: 'Cinzel', Georgia, serif;
    font-size: 11.5px;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    padding: 5px 10px;
    border-radius: 3px;
    background: #2c241c;
    color: #e4d9c5;
    border: 1px solid rgba(154, 123, 59, 0.45);
    cursor: pointer;
}
.gsearch-close:hover {
    color: #fff;
    border-color: var(--gold-light);
}
.gsearch-cats {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    padding: 9px 16px;
    background: #1b1611;
    border-bottom: 1px solid rgba(154, 123, 59, 0.26);
}
.gsearch-cat {
    font-family: 'Cinzel', Georgia, serif;
    font-size: 11.5px;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    padding: 5px 10px;
    border-radius: 3px;
    border: 1px solid rgba(154, 123, 59, 0.38);
    background: rgba(255, 255, 255, 0.03);
    color: #dfd3be;
    cursor: pointer;
}
.gsearch-cat:hover {
    border-color: var(--gold-light);
    color: #fff;
}
.gsearch-cat.active {
    background: var(--crimson);
    border-color: var(--gold-light);
    color: #fff7e4;
    font-weight: 700;
}
.gsearch-results {
    flex: 1;
    overflow-y: auto;
    padding: 8px;
    scrollbar-width: thin;
    scrollbar-color: #9a7b3b #14110d;
}
.gsearch-item {
    display: block;
    padding: 10px 12px;
    margin-bottom: 4px;
    border-radius: 4px;
    border: 1px solid transparent;
    text-decoration: none !important;
    color: #efe6d2 !important;
    background: rgba(255, 255, 255, 0.02);
    transition: background 0.12s ease, border-color 0.12s ease;
}
.gsearch-item:hover,
.gsearch-item.selected {
    background: rgba(154, 123, 59, 0.17);
    border-color: rgba(205, 176, 110, 0.58);
}
.gsearch-item-top {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 3px;
}
.gsearch-item-title {
    font-family: 'Cinzel', Georgia, serif;
    font-size: 14px;
    font-weight: 700;
    color: #fbf3e2;
    line-height: 1.28;
}
.gsearch-code-pill {
    display: inline-block;
    font-family: 'Cinzel', Georgia, serif;
    font-size: 11.5px;
    font-weight: 700;
    padding: 1px 6px;
    margin-right: 6px;
    border-radius: 2px;
    background: var(--crimson);
    border: 1px solid rgba(205, 176, 110, 0.6);
    color: #fff6e2;
    font-variant-numeric: tabular-nums;
}
.gsearch-item-book {
    font-family: 'Cinzel', Georgia, serif;
    font-size: 11.5px;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: var(--gold-light);
    white-space: nowrap;
    flex-shrink: 0;
}
.gsearch-item-snip {
    font-family: 'EB Garamond', Georgia, serif;
    font-size: 15px;
    line-height: 1.34;
    color: #c9beaa;
    margin: 0;
}
.gsearch-item mark {
    background: rgba(205, 176, 110, 0.28);
    color: #fff6df;
    padding: 0 2px;
    border-radius: 2px;
}
.gsearch-empty {
    padding: 28px 16px;
    text-align: center;
    color: #bfb39d;
    font-style: italic;
    font-size: 16px;
}
.gsearch-foot {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding: 9px 16px;
    background: #14100c;
    border-top: 1px solid rgba(154, 123, 59, 0.3);
    font-family: var(--font-ui, 'Source Sans 3', sans-serif);
    font-size: 12px;
    letter-spacing: 0.01em;
    color: #c9beaa;
    font-variant-numeric: tabular-nums;
}
.gsearch-foot kbd {
    font-family: Consolas, monospace;
    font-size: 11.5px;
    padding: 2px 6px;
    background: #241e17;
    border: 1px solid rgba(154, 123, 59, 0.4);
    border-radius: 2px;
    color: var(--gold-light);
}
@media (max-width: 720px) {
    .btn-global-search kbd,
    .topbar-tool-link span.hide-sm { display: none; }
    .gsearch-backdrop { padding-top: 16px; }
    .gsearch-item-top { flex-direction: column; gap: 2px; }
}
@media print {
    .btn-global-search,
    .topbar-tool-link,
    .portal-search-trigger,
    .gsearch-backdrop {
        display: none !important;
    }
}
"""

GLOBAL_SEARCH_MODAL_HTML = """
    <div id="alenia-gsearch-backdrop" class="gsearch-backdrop" role="dialog" aria-modal="true" aria-label="Busca Global na Biblioteca de Alenia">
        <div class="gsearch-dialog">
            <div class="gsearch-head">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
                <input id="alenia-gsearch-input" class="gsearch-input" type="search" autocomplete="off" spellcheck="false" placeholder="Buscar talentos, kits, armas, ervas (H17), pratos, NPCs (N014), navios (E05), feudos (L03), feras (X01)..."/>
                <button id="alenia-gsearch-close" class="gsearch-close" type="button">ESC</button>
            </div>
            <div class="gsearch-cats" role="tablist" aria-label="Filtrar categoria da busca">
                <button class="gsearch-cat active" data-cat="ALL" type="button">Tudo</button>
                <button class="gsearch-cat" data-cat="regras" type="button">Regras, Kits &amp; Feitos</button>
                <button class="gsearch-cat" data-cat="equip" type="button">Equipamentos</button>
                <button class="gsearch-cat" data-cat="naval" type="button">Naval</button>
                <button class="gsearch-cat" data-cat="feudos" type="button">Casas &amp; Feudos</button>
                <button class="gsearch-cat" data-cat="herbario" type="button">Herbário &amp; Cozinha</button>
                <button class="gsearch-cat" data-cat="npcs" type="button">Grandes Nomes</button>
                <button class="gsearch-cat" data-cat="bestiario" type="button">Bestiário &amp; Lendários</button>
                <button class="gsearch-cat" data-cat="cenario" type="button">Cenário &amp; Crônica</button>
                <button class="gsearch-cat" data-cat="ferramentas" type="button">Utilitários</button>
            </div>
            <div id="alenia-gsearch-results" class="gsearch-results"></div>
            <div class="gsearch-foot">
                <span><kbd>↑</kbd> <kbd>↓</kbd> navegar · <kbd>Enter</kbd> abrir · <kbd>Esc</kbd> fechar</span>
                <span id="alenia-gsearch-count">Carregando índice...</span>
            </div>
        </div>
    </div>
"""

GLOBAL_SEARCH_JS = r"""
(function initAleniaGlobalSearch() {
    const backdrop = document.getElementById('alenia-gsearch-backdrop');
    const input = document.getElementById('alenia-gsearch-input');
    const resultsEl = document.getElementById('alenia-gsearch-results');
    const countEl = document.getElementById('alenia-gsearch-count');
    const closeBtn = document.getElementById('alenia-gsearch-close');
    if (!backdrop || !input || !resultsEl) return;

    let activeCat = 'ALL';
    let selectedIdx = 0;
    let currentHits = [];
    let indexReady = false;
    let loadingPromise = null;
    let prepared = [];

    function norm(s) {
        return (s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
    }

    function escHtml(s) {
        return (s || '').replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]));
    }

    function highlightText(text, terms) {
        const clean = escHtml(text || '');
        if (!terms.length) return clean;
        let out = clean;
        terms.slice(0, 4).forEach(t => {
            if (t.length < 2) return;
            const safe = t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
            try {
                out = out.replace(new RegExp(`(${safe})`, 'ig'), '<mark>$1</mark>');
            } catch (_) {}
        });
        return out;
    }

    function ensureIndexLoaded() {
        if (indexReady) return Promise.resolve();
        if (window.ALENIA_SEARCH_INDEX && Array.isArray(window.ALENIA_SEARCH_INDEX)) {
            prepared = window.ALENIA_SEARCH_INDEX.map(it => ({
                ...it,
                _nt: norm(it.t),
                _nc: norm(it.c),
                _nb: norm(it.b),
                _ns: norm((it.s || '') + ' ' + (it.kw || '')),
            }));
            indexReady = true;
            return Promise.resolve();
        }
        if (loadingPromise) return loadingPromise;
        loadingPromise = new Promise((resolve, reject) => {
            const sc = document.createElement('script');
            sc.src = 'assets/search_index.js';
            sc.async = true;
            sc.onload = () => {
                prepared = (window.ALENIA_SEARCH_INDEX || []).map(it => ({
                    ...it,
                    _nt: norm(it.t),
                    _nc: norm(it.c),
                    _nb: norm(it.b),
                    _ns: norm((it.s || '') + ' ' + (it.kw || '')),
                }));
                indexReady = true;
                resolve();
            };
            sc.onerror = () => reject(new Error('Falha ao carregar assets/search_index.js'));
            document.head.appendChild(sc);
        });
        return loadingPromise;
    }

    function runQuery() {
        if (!indexReady) return;
        const rawQ = input.value.trim();
        const nq = norm(rawQ);
        const terms = nq.split(/\s+/).filter(Boolean);
        const rawTerms = rawQ.split(/\s+/).filter(Boolean);

        const pool = activeCat === 'ALL' ? prepared : prepared.filter(it => it.cat === activeCat);
        let scored = [];

        if (!terms.length) {
            // Curated starter shortcuts when query is empty
            scored = pool.slice(0, 28).map((it, idx) => ({ it, score: 100 - idx }));
        } else {
            for (let i = 0; i < pool.length; i++) {
                const it = pool[i];
                let ok = true;
                let sc = 0;
                for (let t of terms) {
                    const inCode = it._nc === t ? 3 : (it._nc && it._nc.startsWith(t) ? 2 : 0);
                    const inTitle = it._nt.includes(t);
                    const inBody = it._ns.includes(t) || it._nb.includes(t);
                    if (!inCode && !inTitle && !inBody) {
                        ok = false;
                        break;
                    }
                    if (inCode === 3) sc += 180;
                    else if (inCode === 2) sc += 95;
                    if (inTitle) {
                        sc += it._nt.startsWith(t) ? 75 : 45;
                    }
                    if (inBody) sc += 14;
                }
                if (ok) {
                    if (it._nt.includes(nq)) sc += 35;
                    scored.push({ it, score: sc });
                }
            }
            scored.sort((a, b) => b.score - a.score);
        }

        const totalMatched = terms.length ? scored.length : pool.length;
        currentHits = scored.slice(0, 40).map(x => x.it);
        selectedIdx = 0;

        if (countEl) {
            countEl.textContent = terms.length
                ? `${totalMatched} resultado${totalMatched === 1 ? '' : 's'} de ${prepared.length} verbetes`
                : `${pool.length} verbetes indexados nos 18 Tomos`;
        }

        if (!currentHits.length) {
            resultsEl.innerHTML = '<div class="gsearch-empty">Nenhum verbete encontrado. Tente outro termo (ex.: <strong>Escória</strong>, <strong>Arpão</strong>, <strong>Lavroga</strong>, <strong>Golpe Devastador</strong>, <strong>H17</strong>, <strong>E05</strong>).</div>';
            return;
        }

        resultsEl.innerHTML = currentHits.map((it, idx) => {
            const codeBadge = it.c ? `<span class="gsearch-code-pill">${escHtml(it.c)}</span>` : '';
            const cleanTitle = it.c ? it.t.replace(new RegExp('^' + it.c + '\\s*[—–-]\\s*'), '') : it.t;
            return `<a class="gsearch-item${idx === 0 ? ' selected' : ''}" href="${escHtml(it.u)}" data-idx="${idx}">
                <div class="gsearch-item-top">
                    <span class="gsearch-item-title">${codeBadge}${highlightText(cleanTitle, rawTerms)}</span>
                    <span class="gsearch-item-book">${escHtml(it.b)}</span>
                </div>
                ${it.s ? `<p class="gsearch-item-snip">${highlightText(it.s, rawTerms)}</p>` : ''}
            </a>`;
        }).join('');
    }

    function updateSelection(newIdx) {
        if (!currentHits.length) return;
        selectedIdx = (newIdx + currentHits.length) % currentHits.length;
        const items = resultsEl.querySelectorAll('.gsearch-item');
        items.forEach((el, i) => {
            const sel = i === selectedIdx;
            el.classList.toggle('selected', sel);
            if (sel) el.scrollIntoView({ block: 'nearest' });
        });
    }

    function navigateToHit(hit, evt) {
        if (!hit) return;
        const curPage = (window.location.pathname.split('/').pop() || 'index.html');
        const [targetFile, targetHash] = hit.u.split('#');
        if (targetFile === curPage && targetHash) {
            if (evt) evt.preventDefault();
            closeSearch();
            window.location.hash = '#' + targetHash;
            return;
        }
        closeSearch();
        if (evt) {
            // allow native <a> click when clicked directly; otherwise assign href
            if (evt.type === 'keydown') {
                evt.preventDefault();
                window.location.href = hit.u;
            }
        } else {
            window.location.href = hit.u;
        }
    }

    function openSearch(prefill) {
        backdrop.classList.add('open');
        if (typeof prefill === 'string' && prefill) {
            input.value = prefill;
        }
        setTimeout(() => {
            input.focus();
            input.select();
        }, 20);
        ensureIndexLoaded().then(() => {
            runQuery();
        }).catch(() => {
            resultsEl.innerHTML = '<div class="gsearch-empty">Não foi possível carregar o índice de busca local.</div>';
        });
    }

    function closeSearch() {
        backdrop.classList.remove('open');
    }

    window.aleniaOpenSearch = openSearch;

    document.querySelectorAll('.js-open-global-search').forEach(btn => {
        btn.addEventListener('click', () => openSearch());
    });
    if (closeBtn) closeBtn.addEventListener('click', closeSearch);
    backdrop.addEventListener('click', (e) => {
        if (e.target === backdrop) closeSearch();
    });

    input.addEventListener('input', runQuery);

    backdrop.querySelectorAll('.gsearch-cat').forEach(btn => {
        btn.addEventListener('click', () => {
            activeCat = btn.dataset.cat || 'ALL';
            backdrop.querySelectorAll('.gsearch-cat').forEach(b => b.classList.toggle('active', b === btn));
            runQuery();
            input.focus();
        });
    });

    resultsEl.addEventListener('click', (e) => {
        const a = e.target.closest('.gsearch-item');
        if (!a) return;
        const idx = parseInt(a.dataset.idx || '0', 10);
        navigateToHit(currentHits[idx], e);
    });

    document.addEventListener('keydown', (e) => {
        const isOpen = backdrop.classList.contains('open');
        if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
            e.preventDefault();
            if (isOpen) closeSearch();
            else openSearch();
            return;
        }
        if (!isOpen) return;
        if (e.key === 'Escape') {
            e.preventDefault();
            closeSearch();
        } else if (e.key === 'ArrowDown') {
            e.preventDefault();
            updateSelection(selectedIdx + 1);
        } else if (e.key === 'ArrowUp') {
            e.preventDefault();
            updateSelection(selectedIdx - 1);
        } else if (e.key === 'Enter' && currentHits[selectedIdx]) {
            navigateToHit(currentHits[selectedIdx], e);
        }
    });
})();
"""

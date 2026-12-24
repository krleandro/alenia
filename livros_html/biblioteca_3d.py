#!/usr/bin/env python3
"""
Gerador da Biblioteca 3D de Sellene (Estante 3D + Leitor PDF Imersivo) — Alenia RPG
Inspirada no conceito de biblioteca física digital (estante 3D, iluminação ambiente de
vela/lareira/lamparina/sol/luar, textura de papel, folheado em livro aberto e anotações
locais), construída 100% de forma autoral sobre Three.js (MIT) e PDF.js (Apache 2.0).

Gera: livros_html/biblioteca_3d.html
- Prateleira Superior: Todos os livros com PDF oficial publicado (ex.: Atlas Urbano — 8 Cidades)
  prontos para abrir e folhear em livro aberto sob demanda (lazy-load via PDF.js).
- Prateleira Inferior: Todos os demais Tomos canônicos de Alenia (Tomos I–XIX) com capas reais,
  lombadas heráldicas e acesso direto ao portal interativo.
- Suporte a "+ Adicionar PDF" local (armazenado no navegador via IndexedDB, 100% privado).
"""
import html
import json
import os
import re


# Paleta de couro heráldico para lombadas 3D de cada tomo/cidade
SPINE_PALETTES = {
    "24_Guia_de_Altavanne.html": ("#6e1520", "#d4a84b", 16),
    "21_Guia_de_Merlinport.html": ("#1b3c59", "#d2b06a", 16),
    "23_Guia_de_Dahrma.html": ("#5c3f18", "#dfb45e", 15),
    "22_Guia_de_Vaarsa.html": ("#5e1919", "#c8a97e", 15),
    "20_Guia_de_Yoketsu.html": ("#1e3346", "#d7a960", 16),
    "26_Guia_das_Cidades_Suspensas.html": ("#1d442b", "#d8ab54", 14),
    "27_Guia_de_Naasar.html": ("#0f4c5c", "#e1ad49", 15),
    "25_Guia_de_Fugong.html": ("#1d3942", "#d48446", 15),
    "01_Livro_de_Regras.html": ("#5a1818", "#d8b062", 46),
    "02_Livro_do_Cenario.html": ("#243d2c", "#d8b062", 33),
    "03_Catalogo_de_Kits.html": ("#4b2e19", "#d4a85b", 43),
    "04_Bestiario_de_Alenia.html": ("#2b1d28", "#cf9954", 50),
    "05_Onomastica_e_Toponimia.html": ("#3c2b1e", "#d2ad6d", 14),
    "06_Guia_do_Jogador.html": ("#66221c", "#e0bc72", 12),
    "07_Aventura_Inicial.html": ("#233342", "#c8a562", 20),
    "08_Acervo_Oculto_de_Sellene.html": ("#1d1b26", "#c69e54", 22),
    "09_Catalogo_de_Equipamentos.html": ("#4a3723", "#d4b06a", 24),
    "10_Herbario_de_Seleni.html": ("#24462c", "#d6b76c", 38),
    "11_Cronica_das_Terras_e_das_Mares.html": ("#472a20", "#d9b065", 26),
    "12_Cozinhas_de_Alenia.html": ("#6b341b", "#e0b768", 28),
    "13_Grandes_Nomes_e_Feitos_de_Alenia.html": ("#3a1f2b", "#d8b060", 40),
    "14_Mares_Frotas_e_Navegacao.html": ("#183548", "#d2b16c", 28),
    "15_Casas_Nobres_e_Fortificacoes.html": ("#4d1c22", "#dfb86b", 26),
    "16_Feitos_de_Fe_Status_e_Submundo.html": ("#2d2236", "#d4ab60", 24),
    "17_Feudos_Regencias_e_Intrigas.html": ("#52241c", "#ddb463", 30),
    "18_Animais_Lendarios_de_Alenia.html": ("#36281c", "#d9a74f", 24),
    "19_Guia_Cultural_de_Alenia.html": ("#3e2c44", "#ddb468", 36),
}

# Ordem preferencial na prateleira superior (PDFs) — cidades em ordem de feudo/região
PDF_ORDER_HINT = [
    "24_Guia_de_Altavanne.html",
    "21_Guia_de_Merlinport.html",
    "23_Guia_de_Dahrma.html",
    "22_Guia_de_Vaarsa.html",
    "20_Guia_de_Yoketsu.html",
    "26_Guia_das_Cidades_Suspensas.html",
    "27_Guia_de_Naasar.html",
    "25_Guia_de_Fugong.html",
]


def _build_catalog_entries(books: list[dict], out_dir: str) -> list[dict]:
    strict_gm_only = {"07_Aventura_Inicial.html", "08_Acervo_Oculto_de_Sellene.html"}
    entries = []
    for idx, b in enumerate(books):
        out_file = b.get("out", "")
        is_city = bool(b.get("city_code")) or b.get("renderer") == "cidade"
        pdf_asset = b.get("pdf_asset") or ""
        if not pdf_asset and out_file not in strict_gm_only:
            cand = f"assets/pdfs/{os.path.splitext(out_file)[0]}.pdf"
            if os.path.exists(os.path.join(out_dir, cand.replace("/", os.sep))):
                pdf_asset = cand

        has_pdf = bool(pdf_asset and os.path.exists(os.path.join(out_dir, pdf_asset.replace("/", os.sep))))
        spine_col, gold_col, est_pages = SPINE_PALETTES.get(
            out_file, ("#3b281c", "#d4aa5a", 18)
        )
        pdf_size_mb = ""
        if has_pdf:
            sz = os.path.getsize(os.path.join(out_dir, pdf_asset.replace("/", os.sep)))
            pdf_size_mb = f"{sz / (1024 * 1024):.1f} MB".replace(".", ",")

        short_lbl = b.get("short") or b.get("title") or out_file
        num_lbl = b.get("num", f"TOMO {idx + 1}")
        city_code = b.get("city_code", "")

        shelf_group = "atlas" if is_city else "codex"
        if is_city and out_file in PDF_ORDER_HINT:
            sort_key = PDF_ORDER_HINT.index(out_file)
        else:
            sort_key = 100 + idx

        entries.append(
            {
                "id": re.sub(r"[^a-z0-9]+", "_", out_file.lower()).strip("_"),
                "num": num_lbl,
                "short": short_lbl,
                "title": b.get("title", short_lbl),
                "subtitle": b.get("subtitle", ""),
                "epigraph": b.get("epigraph", ""),
                "desc": b.get("desc", ""),
                "webUrl": out_file,
                "cover": b.get("cover_map", ""),
                "pdfUrl": pdf_asset if has_pdf else "",
                "hasPdf": has_pdf,
                "pdfSize": pdf_size_mb,
                "cityCode": city_code,
                "gmOnly": bool(b.get("gm_only", False)),
                "isCity": is_city,
                "shelf": shelf_group,
                "spineColor": spine_col,
                "goldColor": gold_col,
                "pages": est_pages,
                "sortKey": sort_key,
            }
        )

    entries.sort(key=lambda x: (0 if x["shelf"] == "atlas" else 1, x["sortKey"]))
    return entries


def build_biblioteca_3d_html(books: list[dict], out_dir: str) -> str:
    catalog = _build_catalog_entries(books, out_dir)
    catalog_json = json.dumps(catalog, ensure_ascii=False)
    pdf_count = sum(1 for e in catalog if e["hasPdf"])
    atlas_count = sum(1 for e in catalog if e["shelf"] == "atlas")
    codex_pdf_count = sum(1 for e in catalog if e["shelf"] == "codex" and e["hasPdf"])
    total_count = len(catalog)

    return f"""<!DOCTYPE html>
<html lang="pt-BR" data-light="vela" data-paper="original">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Biblioteca 3D de Sellene — Alenia RPG</title>
<meta name="description" content="Estante 3D interativa e mesa de leitura PDF de Alenia RPG com iluminação de vela, lareira, lamparina, textura de papel e anotações locais.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700;800&family=Crimson+Pro:ital,wght@0,400;0,600;1,400&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<script type="importmap">
{{
  "imports": {{
    "three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js"
  }}
}}
</script>
<style>
:root {{
  --bg-deep: #110d0a;
  --bar-bg: rgba(18, 13, 10, 0.84);
  --bar-border: rgba(212, 168, 75, 0.26);
  --panel-bg: rgba(22, 16, 12, 0.94);
  --panel-elev: rgba(34, 25, 19, 0.96);
  --gold: #d9b061;
  --gold-bright: #f2cf83;
  --crimson: #8f2424;
  --text: #f3ead8;
  --muted: #b6a68d;
  --font-display: 'Cinzel', Georgia, serif;
  --font-prose: 'Crimson Pro', Georgia, serif;
  --font-ui: 'Inter', system-ui, -apple-system, sans-serif;
}}

* {{ box-sizing: border-box; }}
html, body {{
  margin: 0;
  padding: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
  background: var(--bg-deep);
  color: var(--text);
  font-family: var(--font-ui);
  -webkit-font-smoothing: antialiased;
}}

/* ======================== 3D STAGE ======================== */
#stage-wrap {{
  position: fixed;
  inset: 0;
  background: radial-gradient(ellipse at 50% 35%, #2a1d14 0%, #140e0a 65%, #090604 100%);
  transition: background 0.55s ease;
}}
html[data-light="lareira"] #stage-wrap {{
  background: radial-gradient(ellipse at 22% 55%, #3a190d 0%, #180c08 62%, #090504 100%);
}}
html[data-light="lamparina"] #stage-wrap {{
  background: radial-gradient(ellipse at 50% 30%, #302417 0%, #17120c 68%, #0b0806 100%);
}}
html[data-light="manha"] #stage-wrap {{
  background: radial-gradient(ellipse at 50% 25%, #55483a 0%, #2d251d 68%, #19140f 100%);
}}
html[data-light="luar"] #stage-wrap {{
  background: radial-gradient(ellipse at 65% 22%, #192638 0%, #0d141f 64%, #060a10 100%);
}}

#shelf-canvas {{
  display: block;
  width: 100%;
  height: 100%;
  cursor: grab;
  touch-action: pan-y;
}}
#shelf-canvas.hovering {{ cursor: pointer !important; }}
#shelf-canvas.dragging {{ cursor: grabbing !important; }}

/* Ambient vignette overlay */
#ambient-vignette {{
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 4;
  background: radial-gradient(ellipse at 50% 45%, transparent 52%, rgba(0, 0, 0, 0.62) 100%);
  transition: opacity 0.4s ease;
}}

/* ======================== TOP BAR ======================== */
#topbar {{
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 58px;
  z-index: 30;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 0 16px;
  background: var(--bar-bg);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--bar-border);
}}
.bar-group {{
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}}
.brand-link {{
  display: inline-flex;
  align-items: center;
  gap: 9px;
  text-decoration: none;
  color: var(--gold-bright);
  font-family: var(--font-display);
  font-weight: 700;
  font-size: 14px;
  letter-spacing: 0.08em;
  padding: 6px 10px;
  border-radius: 7px;
  border: 1px solid rgba(217, 176, 97, 0.25);
  background: rgba(217, 176, 97, 0.08);
  transition: all 0.2s ease;
  white-space: nowrap;
}}
.brand-link:hover {{
  background: rgba(217, 176, 97, 0.18);
  border-color: var(--gold);
}}
.bar-title {{
  font-family: var(--font-display);
  font-size: 14.5px;
  font-weight: 600;
  letter-spacing: 0.06em;
  color: var(--text);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}}
.bar-badge {{
  font-size: 11px;
  font-weight: 600;
  color: var(--gold);
  background: rgba(217, 176, 97, 0.12);
  border: 1px solid rgba(217, 176, 97, 0.28);
  padding: 2px 8px;
  border-radius: 999px;
  white-space: nowrap;
}}

.tb-btn {{
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 36px;
  padding: 0 11px;
  border-radius: 7px;
  border: 1px solid rgba(217, 176, 97, 0.22);
  background: rgba(255, 245, 225, 0.05);
  color: var(--text);
  font-family: var(--font-ui);
  font-size: 12.5px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.18s ease;
  white-space: nowrap;
}}
.tb-btn:hover, .tb-btn[aria-expanded="true"], .tb-btn.active {{
  background: rgba(217, 176, 97, 0.18);
  border-color: var(--gold);
  color: var(--gold-bright);
}}
.tb-btn.primary {{
  background: linear-gradient(180deg, #8f2525 0%, #691717 100%);
  border-color: rgba(235, 190, 105, 0.55);
  color: #fff6e6;
}}
.tb-btn.primary:hover {{
  background: linear-gradient(180deg, #a72e2e 0%, #7c1c1c 100%);
}}
.tb-btn svg {{
  width: 15px;
  height: 15px;
  flex-shrink: 0;
}}

/* ======================== SHELF HUD & CONTROLS ======================== */
#shelf-hud {{
  position: fixed;
  left: 16px;
  right: 16px;
  bottom: 16px;
  z-index: 20;
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px;
  pointer-events: none;
}}
body[data-mode="reader"] #shelf-hud {{ display: none; }}

.hud-pill {{
  pointer-events: auto;
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 7px 11px;
  border-radius: 10px;
  background: var(--bar-bg);
  backdrop-filter: blur(10px);
  border: 1px solid var(--bar-border);
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.45);
}}
.filter-btn {{
  border: 1px solid transparent;
  background: transparent;
  color: var(--muted);
  font-size: 12px;
  font-weight: 600;
  padding: 5px 10px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.18s;
}}
.filter-btn:hover {{ color: var(--text); background: rgba(255,255,255,0.06); }}
.filter-btn.active {{
  color: var(--gold-bright);
  background: rgba(217, 176, 97, 0.16);
  border-color: rgba(217, 176, 97, 0.36);
}}

.nav-arrows {{
  pointer-events: auto;
  display: flex;
  align-items: center;
  gap: 6px;
}}
.arrow-btn {{
  width: 38px;
  height: 38px;
  border-radius: 9px;
  border: 1px solid var(--bar-border);
  background: var(--bar-bg);
  color: var(--gold-bright);
  font-size: 16px;
  cursor: pointer;
  display: grid;
  place-items: center;
  transition: all 0.18s;
}}
.arrow-btn:hover {{ background: rgba(217, 176, 97, 0.22); border-color: var(--gold); }}

#hover-card {{
  position: fixed;
  left: 50%;
  bottom: 16px;
  transform: translateX(-50%) translateY(6px);
  z-index: 25;
  pointer-events: none;
  opacity: 0;
  transition: opacity 0.18s ease, transform 0.18s ease;
  background: var(--bar-bg);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(217, 176, 97, 0.45);
  border-radius: 10px;
  padding: 6px 15px;
  max-width: min(500px, calc(100vw - 560px));
  display: flex;
  align-items: center;
  gap: 10px;
  box-shadow: 0 10px 28px rgba(0,0,0,0.55);
  white-space: nowrap;
  overflow: hidden;
}}
#hover-card.visible {{
  opacity: 1;
  transform: translateX(-50%) translateY(0);
}}
.hc-kicker {{
  font-family: var(--font-display);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.1em;
  color: var(--gold-bright);
  background: rgba(217, 176, 97, 0.14);
  border: 1px solid rgba(217, 176, 97, 0.32);
  padding: 2px 7px;
  border-radius: 5px;
  text-transform: uppercase;
  flex-shrink: 0;
}}
.hc-title {{
  font-family: var(--font-display);
  font-size: 13px;
  font-weight: 700;
  color: var(--text);
  overflow: hidden;
  text-overflow: ellipsis;
}}
.hc-sub {{
  font-size: 11.5px;
  color: var(--muted);
  flex-shrink: 0;
}}
@media (max-width: 1180px) {{
  #hover-card {{
    bottom: auto;
    top: 62px;
    max-width: calc(100vw - 24px);
    padding: 5px 12px;
  }}
  .hc-sub {{ display: none; }}
}}

/* ======================== POPOVER: LIGHT & ROOM ======================== */
#light-popover {{
  position: fixed;
  top: 66px;
  right: 16px;
  width: 295px;
  max-width: calc(100vw - 32px);
  z-index: 60;
  background: var(--panel-bg);
  border: 1px solid rgba(217, 176, 97, 0.4);
  border-radius: 12px;
  padding: 14px;
  box-shadow: 0 20px 50px rgba(0,0,0,0.7);
  backdrop-filter: blur(14px);
}}
#light-popover[hidden] {{ display: none; }}
.pop-head {{
  font-family: var(--font-display);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.1em;
  color: var(--gold);
  text-transform: uppercase;
  margin: 0 0 10px;
}}
.light-grid {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 7px;
  margin-bottom: 12px;
}}
.light-opt {{
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 8px 9px;
  border-radius: 8px;
  border: 1px solid rgba(255,255,255,0.1);
  background: rgba(255,255,255,0.04);
  color: var(--text);
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.18s;
}}
.light-opt:hover {{ border-color: rgba(217,176,97,0.45); }}
.light-opt.active {{
  background: rgba(217, 176, 97, 0.2);
  border-color: var(--gold);
  color: var(--gold-bright);
}}
.light-opt.span2 {{ grid-column: span 2; }}
.slider-row {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  font-size: 12px;
  color: var(--muted);
  margin: 8px 0;
}}
.slider-row input[type="range"] {{
  flex: 1;
  accent-color: var(--gold);
}}
.paper-row {{
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 6px;
  margin-top: 8px;
}}

/* ======================== CATALOG DRAWER ======================== */
#catalog-drawer {{
  position: fixed;
  top: 58px;
  left: 0;
  bottom: 0;
  width: 340px;
  max-width: 90vw;
  z-index: 55;
  background: var(--panel-bg);
  border-right: 1px solid var(--bar-border);
  backdrop-filter: blur(14px);
  display: flex;
  flex-direction: column;
  transform: translateX(-105%);
  transition: transform 0.28s cubic-bezier(.22,.8,.22,1);
}}
#catalog-drawer.open {{ transform: translateX(0); }}
.drawer-top {{
  padding: 12px 14px;
  border-bottom: 1px solid rgba(217,176,97,0.2);
  display: flex;
  align-items: center;
  gap: 8px;
}}
#catalog-search {{
  flex: 1;
  background: rgba(255,255,255,0.06);
  border: 1px solid rgba(217,176,97,0.25);
  border-radius: 7px;
  padding: 8px 10px;
  color: var(--text);
  font-size: 13px;
  outline: none;
}}
#catalog-search:focus {{ border-color: var(--gold); }}
#catalog-list {{
  flex: 1;
  overflow-y: auto;
  padding: 10px;
  display: flex;
  flex-direction: column;
  gap: 7px;
}}
.cat-group-lbl {{
  font-family: var(--font-display);
  font-size: 10.5px;
  letter-spacing: 0.12em;
  color: var(--gold);
  text-transform: uppercase;
  padding: 8px 6px 3px;
}}
.cat-item {{
  display: grid;
  grid-template-columns: 44px 1fr;
  gap: 10px;
  align-items: center;
  padding: 8px;
  border-radius: 8px;
  border: 1px solid rgba(255,255,255,0.06);
  background: rgba(255,255,255,0.03);
  cursor: pointer;
  text-align: left;
  color: var(--text);
  transition: all 0.18s;
}}
.cat-item:hover {{
  background: rgba(217,176,97,0.14);
  border-color: rgba(217,176,97,0.4);
}}
.cat-thumb {{
  width: 44px;
  height: 58px;
  border-radius: 4px;
  object-fit: cover;
  border: 1px solid rgba(217,176,97,0.35);
  background: #221812;
}}
.cat-item-title {{
  font-family: var(--font-display);
  font-size: 12.5px;
  font-weight: 700;
  color: var(--text);
  line-height: 1.25;
}}
.cat-item-meta {{
  font-size: 11px;
  color: var(--muted);
  margin-top: 2px;
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}}
.pill-pdf {{
  font-size: 9.5px;
  font-weight: 700;
  letter-spacing: 0.06em;
  padding: 1px 6px;
  border-radius: 4px;
  background: rgba(154, 42, 42, 0.72);
  color: #fff2dc;
  border: 1px solid rgba(235, 190, 105, 0.45);
}}
.pill-web {{
  font-size: 9.5px;
  font-weight: 600;
  padding: 1px 6px;
  border-radius: 4px;
  background: rgba(217, 176, 97, 0.14);
  color: var(--gold);
  border: 1px solid rgba(217, 176, 97, 0.28);
}}

/* ======================== CODEX INSPECTION MODAL (NON-PDF BOOKS) ======================== */
#codex-modal {{
  position: fixed;
  inset: 0;
  z-index: 70;
  background: rgba(7, 5, 3, 0.78);
  backdrop-filter: blur(8px);
  display: grid;
  place-items: center;
  padding: 20px;
}}
#codex-modal[hidden] {{ display: none; }}
.codex-card {{
  width: min(680px, 95vw);
  max-height: 88vh;
  overflow-y: auto;
  background: linear-gradient(180deg, #211812 0%, #15100c 100%);
  border: 1px solid rgba(217, 176, 97, 0.45);
  border-radius: 14px;
  padding: 22px;
  display: grid;
  grid-template-columns: 210px 1fr;
  gap: 22px;
  box-shadow: 0 28px 70px rgba(0, 0, 0, 0.8);
  position: relative;
}}
.codex-cover-wrap {{
  border-radius: 8px;
  overflow: hidden;
  border: 2px solid rgba(217, 176, 97, 0.45);
  box-shadow: 0 14px 30px rgba(0,0,0,0.6);
  background: #140e0a;
  align-self: start;
}}
.codex-cover-wrap img {{
  display: block;
  width: 100%;
  aspect-ratio: 16 / 10;
  object-fit: cover;
}}
.codex-kicker {{
  font-family: var(--font-display);
  font-size: 11px;
  letter-spacing: 0.14em;
  color: var(--gold);
  text-transform: uppercase;
}}
.codex-card h2 {{
  font-family: var(--font-display);
  font-size: 21px;
  margin: 4px 0 8px;
  color: var(--gold-bright);
}}
.codex-quote {{
  font-family: var(--font-prose);
  font-style: italic;
  font-size: 15px;
  line-height: 1.45;
  color: #e7dcc6;
  border-left: 3px solid var(--gold);
  padding: 6px 12px;
  margin: 10px 0;
  background: rgba(217,176,97,0.06);
}}
.codex-desc {{
  font-size: 13.5px;
  line-height: 1.55;
  color: var(--muted);
  margin: 0 0 16px;
}}
.codex-actions {{
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}}
.modal-close {{
  position: absolute;
  top: 12px;
  right: 12px;
  width: 32px;
  height: 32px;
  border-radius: 50%;
  border: 1px solid rgba(217,176,97,0.3);
  background: rgba(0,0,0,0.35);
  color: var(--text);
  font-size: 16px;
  cursor: pointer;
}}
.modal-close:hover {{ border-color: var(--gold); color: var(--gold-bright); }}

/* ======================== READING DESK (PDF.JS) ======================== */
#reader-overlay {{
  position: fixed;
  inset: 0;
  z-index: 45;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background: radial-gradient(ellipse at 50% 42%, #291d14 0%, #130d09 70%, #090604 100%);
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.35s ease;
}}
body[data-mode="reader"] #reader-overlay {{
  opacity: 1;
  pointer-events: auto;
}}
html[data-light="lareira"] #reader-overlay {{
  background: radial-gradient(ellipse at 18% 50%, #3a1a0e 0%, #150b07 68%, #080403 100%);
}}
html[data-light="manha"] #reader-overlay {{
  background: radial-gradient(ellipse at 50% 35%, #5b4f41 0%, #2f2720 72%, #1a1510 100%);
}}
html[data-light="luar"] #reader-overlay {{
  background: radial-gradient(ellipse at 65% 25%, #162436 0%, #0b121c 68%, #05080d 100%);
}}

#reader-bar {{
  height: 58px;
  padding: 0 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  background: var(--bar-bg);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--bar-border);
  position: relative;
  z-index: 25;
}}
.reader-book-title {{
  font-family: var(--font-display);
  font-size: 13.5px;
  font-weight: 700;
  color: var(--gold-bright);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 280px;
}}

#reader-desk {{
  flex: 1;
  position: relative;
  overflow: auto;
  scrollbar-gutter: stable both-edges;
  display: flex;
  padding: 20px 56px 76px;
}}

/* Book spread container */
#book-spread {{
  position: relative;
  margin: auto;
  flex-shrink: 0;
  display: flex;
  align-items: stretch;
  justify-content: center;
  gap: 0;
  perspective: 2200px;
  transform-style: preserve-3d;
  filter: drop-shadow(0 28px 55px rgba(0, 0, 0, 0.78));
  transition: transform 0.25s ease;
}}

/* Physical 3D Curved Paper-Turn Canvas Stage (Three.js bending mesh) */
#flip-stage {{
  position: absolute;
  inset: 0;
  pointer-events: none;
  z-index: 11;
}}
#flip-3d-canvas {{
  position: fixed;
  pointer-events: none;
  z-index: 14;
  display: none;
}}
.flip-under {{
  position: absolute;
  top: 0;
  height: 100%;
  overflow: hidden;
  background: #f6efe0;
  z-index: 12;
}}
.flip-under canvas {{
  display: block;
  width: 100%;
  height: 100%;
}}
.flip-cast-shadow {{
  position: absolute;
  inset: 0;
  pointer-events: none;
  z-index: 13;
  opacity: 0;
}}

.page-slot {{
  position: relative;
  background: #f6efe0;
  overflow: hidden;
  box-shadow: inset 0 0 0 1px rgba(90, 62, 30, 0.22);
}}
body[data-tool="read"] .page-slot {{
  cursor: pointer;
}}
body[data-tool="read"] .page-slot.right-page:hover::after {{
  content: "";
  position: absolute;
  right: 0; bottom: 0;
  width: 46px; height: 46px;
  pointer-events: none;
  z-index: 9;
  background: linear-gradient(315deg, rgba(24, 15, 7, 0.26) 0%, rgba(248, 240, 222, 0.82) 48%, transparent 52%);
  transition: opacity 0.2s ease;
}}
body[data-tool="read"] .page-slot.left-page:hover::before {{
  content: "";
  position: absolute;
  left: 0; bottom: 0;
  width: 46px; height: 46px;
  pointer-events: none;
  z-index: 9;
  background: linear-gradient(45deg, rgba(24, 15, 7, 0.26) 0%, rgba(248, 240, 222, 0.82) 48%, transparent 52%);
  transition: opacity 0.2s ease;
}}
.page-slot.hidden-slot {{ display: none; }}
.page-slot.left-page {{
  border-radius: 4px 0 0 4px;
}}
.page-slot.right-page {{
  border-radius: 0 4px 4px 0;
}}
.page-slot.single-page {{
  border-radius: 5px;
}}

/* Spine gutter shadows */
.page-slot.left-page::after {{
  content: "";
  position: absolute;
  top: 0; right: 0; bottom: 0;
  width: 34px;
  pointer-events: none;
  background: linear-gradient(90deg, transparent 0%, rgba(25, 16, 8, 0.08) 55%, rgba(18, 11, 5, 0.28) 100%);
  z-index: 4;
}}
.page-slot.right-page::before {{
  content: "";
  position: absolute;
  top: 0; left: 0; bottom: 0;
  width: 34px;
  pointer-events: none;
  background: linear-gradient(270deg, transparent 0%, rgba(25, 16, 8, 0.08) 55%, rgba(18, 11, 5, 0.26) 100%);
  z-index: 4;
}}

/* Paper & Lighting atmospheric filters on the PDF canvas */
.pdf-canvas {{
  display: block;
  transition: filter 0.35s ease;
}}
html[data-paper="pergaminho"] .pdf-canvas {{
  filter: sepia(0.26) contrast(0.98) brightness(0.97);
}}
html[data-paper="antigo"] .pdf-canvas {{
  filter: sepia(0.48) contrast(1.03) brightness(0.91) saturate(0.9);
}}
html[data-light="vela"] .page-slot::before,
html[data-light="lareira"] .page-slot::before {{
  mix-blend-mode: multiply;
}}

/* Ambient warm light cast over open book */
#book-light-wash {{
  position: absolute;
  inset: 0;
  pointer-events: none;
  z-index: 6;
  transition: background 0.4s ease;
}}
html[data-light="vela"] #book-light-wash {{
  background: radial-gradient(circle at 78% 18%, rgba(255, 200, 110, 0.14) 0%, rgba(65, 36, 12, 0.09) 70%, rgba(18, 10, 4, 0.22) 100%);
  animation: candleBreath 4.2s ease-in-out infinite;
}}
html[data-light="lareira"] #book-light-wash {{
  background: radial-gradient(circle at 12% 55%, rgba(255, 130, 55, 0.18) 0%, rgba(55, 22, 10, 0.11) 70%, rgba(16, 8, 4, 0.24) 100%);
  animation: candleBreath 3.1s ease-in-out infinite;
}}
html[data-light="lamparina"] #book-light-wash {{
  background: radial-gradient(circle at 50% 10%, rgba(255, 222, 155, 0.1) 0%, rgba(30, 22, 12, 0.08) 85%);
}}
html[data-light="manha"] #book-light-wash {{
  background: linear-gradient(135deg, rgba(255, 252, 240, 0.06) 0%, transparent 60%);
}}
html[data-light="luar"] #book-light-wash {{
  background: radial-gradient(circle at 75% 15%, rgba(145, 195, 255, 0.12) 0%, rgba(12, 22, 42, 0.26) 85%);
}}
@keyframes candleBreath {{
  0%, 100% {{ opacity: 0.92; }}
  50% {{ opacity: 1; }}
}}

/* Bookmark ribbon on book top */
#bookmark-ribbon {{
  position: absolute;
  top: -4px;
  right: 26px;
  width: 22px;
  height: 62px;
  background: linear-gradient(180deg, #a82020 0%, #6e1212 100%);
  clip-path: polygon(0 0, 100% 0, 100% 100%, 50% 80%, 0 100%);
  box-shadow: 0 6px 14px rgba(0,0,0,0.45);
  z-index: 12;
  pointer-events: none;
  display: none;
}}
#bookmark-ribbon.active {{ display: block; }}

/* Annotation canvas overlay */
.ink-canvas {{
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  z-index: 8;
  pointer-events: none;
  touch-action: none;
}}
body[data-tool="highlight"] .ink-canvas,
body[data-tool="pen"] .ink-canvas,
body[data-tool="eraser"] .ink-canvas {{
  pointer-events: auto;
  cursor: crosshair;
}}

/* Side navigation arrows in reader */
.desk-nav-btn {{
  position: fixed;
  top: 50%;
  transform: translateY(-50%);
  z-index: 15;
  width: 44px;
  height: 76px;
  border-radius: 10px;
  border: 1px solid rgba(217, 176, 97, 0.28);
  background: rgba(18, 13, 10, 0.72);
  color: var(--gold-bright);
  font-size: 22px;
  cursor: pointer;
  display: grid;
  place-items: center;
  transition: all 0.2s;
}}
.desk-nav-btn:hover:not(:disabled) {{
  background: rgba(217, 176, 97, 0.22);
  border-color: var(--gold);
}}
.desk-nav-btn:disabled {{ opacity: 0.22; cursor: default; }}
#desk-prev {{ left: 10px; }}
#desk-next {{ right: 10px; }}

/* Bottom reader dock (pagination + zoom + tools) */
#reader-dock {{
  position: fixed;
  left: 50%;
  bottom: 14px;
  transform: translateX(-50%);
  z-index: 25;
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 6px 12px;
  border-radius: 12px;
  background: var(--bar-bg);
  border: 1px solid var(--bar-border);
  backdrop-filter: blur(12px);
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.55);
  max-width: calc(100vw - 24px);
  overflow-x: auto;
}}
.dock-group {{
  display: flex;
  align-items: center;
  gap: 5px;
  flex-shrink: 0;
}}
.dock-icon-btn {{
  padding: 0 8px;
  min-width: 30px;
  justify-content: center;
}}
.dock-icon-btn:disabled {{
  opacity: 0.34;
  cursor: default;
  pointer-events: none;
}}
.dock-zoom-pct {{
  min-width: 48px;
  padding: 0 7px;
  justify-content: center;
  font-size: 12px;
  font-variant-numeric: tabular-nums;
  color: var(--text);
  background: rgba(255, 255, 255, 0.04);
  border-color: rgba(217, 176, 97, 0.22);
}}
.dock-sep {{
  width: 1px;
  height: 22px;
  background: rgba(217, 176, 97, 0.24);
  flex-shrink: 0;
}}
.swatch {{
  width: 18px;
  height: 18px;
  border-radius: 50%;
  border: 2px solid rgba(255,255,255,0.3);
  cursor: pointer;
  flex-shrink: 0;
}}
.swatch.active {{ border-color: #fff; transform: scale(1.15); }}
#page-indicator {{
  font-size: 12.5px;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
  color: var(--gold-bright);
  min-width: 92px;
  text-align: center;
  white-space: nowrap;
}}

/* Thumbnail / Outline Sidebar inside Reader */
#thumbs-drawer {{
  position: fixed;
  top: 58px;
  left: 0;
  bottom: 0;
  width: 240px;
  max-width: 80vw;
  z-index: 50;
  background: var(--panel-bg);
  border-right: 1px solid var(--bar-border);
  display: flex;
  flex-direction: column;
  transform: translateX(-105%);
  transition: transform 0.25s ease;
}}
#thumbs-drawer.open {{ transform: translateX(0); }}
#thumbs-list {{
  flex: 1;
  overflow-y: auto;
  padding: 10px;
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}}
.page-jump-btn {{
  padding: 10px 6px;
  border-radius: 7px;
  border: 1px solid rgba(217,176,97,0.22);
  background: rgba(255,255,255,0.04);
  color: var(--text);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.16s;
}}
.page-jump-btn:hover, .page-jump-btn.active {{
  background: rgba(217,176,97,0.2);
  border-color: var(--gold);
  color: var(--gold-bright);
}}

/* Loading spinner inside reader */
#reader-loader {{
  position: absolute;
  inset: 0;
  z-index: 30;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  background: rgba(14, 10, 7, 0.78);
  backdrop-filter: blur(6px);
}}
#reader-loader[hidden] {{ display: none; }}
.spinner {{
  width: 38px;
  height: 38px;
  border-radius: 50%;
  border: 3px solid rgba(217, 176, 97, 0.2);
  border-top-color: var(--gold-bright);
  animation: spin 0.8s linear infinite;
}}
@keyframes spin {{ to {{ transform: rotate(360deg); }} }}

/* ======================== CSS 2.5D FALLBACK SHELF ======================== */
#fallback-shelf {{
  position: fixed;
  inset: 58px 0 0 0;
  overflow-y: auto;
  padding: 28px 24px 96px;
  z-index: 10;
}}
#fallback-shelf[hidden] {{ display: none; }}
.fb-section {{
  max-width: 1180px;
  margin: 0 auto 30px;
}}
.fb-section h3 {{
  font-family: var(--font-display);
  font-size: 14px;
  letter-spacing: 0.12em;
  color: var(--gold);
  text-transform: uppercase;
  margin: 0 0 12px;
}}
.fb-row {{
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 16px;
  padding: 18px;
  border-radius: 10px;
  background: linear-gradient(180deg, rgba(44,30,20,0.82), rgba(26,17,11,0.92));
  border-bottom: 10px solid #4a2f1b;
  box-shadow: 0 16px 36px rgba(0,0,0,0.55);
}}
.fb-book {{
  border: 1px solid rgba(217,176,97,0.38);
  border-radius: 6px;
  overflow: hidden;
  background: #1a120d;
  cursor: pointer;
  color: var(--text);
  text-align: left;
  padding: 0;
  transition: transform 0.2s, box-shadow 0.2s;
}}
.fb-book:hover {{
  transform: translateY(-6px);
  box-shadow: 0 14px 28px rgba(0,0,0,0.65);
  border-color: var(--gold-bright);
}}
.fb-book img {{
  display: block;
  width: 100%;
  aspect-ratio: 16/10;
  object-fit: cover;
}}
.fb-book-info {{ padding: 8px 9px; }}
.fb-book-t {{
  font-family: var(--font-display);
  font-size: 12px;
  font-weight: 700;
  line-height: 1.25;
}}

/* Drop overlay */
#drop-overlay {{
  position: fixed;
  inset: 0;
  z-index: 90;
  background: rgba(15, 10, 7, 0.85);
  border: 3px dashed var(--gold-bright);
  display: grid;
  place-items: center;
  font-family: var(--font-display);
  font-size: 22px;
  color: var(--gold-bright);
}}
#drop-overlay[hidden] {{ display: none; }}

@media (max-width: 760px) {{
  .hide-sm {{ display: none !important; }}
  .codex-card {{ grid-template-columns: 1fr; }}
  #reader-desk {{ padding: 14px 10px 76px; }}
  .desk-nav-btn {{ width: 34px; height: 54px; font-size: 18px; }}
  #shelf-hud {{ flex-direction: column; align-items: stretch; bottom: 10px; }}
  .hud-pill {{ justify-content: center; overflow-x: auto; }}
  .nav-arrows {{ justify-content: center; }}
}}
</style>
</head>
<body data-mode="shelf" data-tool="read">

<!-- 3D BOOKSHELF CANVAS -->
<div id="stage-wrap">
  <canvas id="shelf-canvas" aria-label="Estante 3D da Biblioteca de Alenia"></canvas>
</div>
<div id="ambient-vignette"></div>

<!-- CSS 2.5D FALLBACK (AUTOMATIC IF WEBGL UNAVAILABLE) -->
<div id="fallback-shelf" hidden></div>

<!-- TOP NAVIGATION BAR (SHELF MODE) -->
<header id="topbar">
  <div class="bar-group">
    <a class="brand-link" href="index.html" title="Voltar ao Portal de Alenia">
      <span>←</span><span>ALENIA</span>
    </a>
    <button type="button" class="tb-btn" id="btn-catalog" title="Índice de Todos os Livros">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 6h16M4 12h16M4 18h10"/></svg>
      <span class="hide-sm">Acervo ({total_count})</span>
    </button>
    <span class="bar-title hide-sm">Biblioteca 3D de Sellene</span>
    <span class="bar-badge">{pdf_count} PDFs 3D</span>
  </div>
  <div class="bar-group">
    <button type="button" class="tb-btn" id="btn-light" aria-expanded="false" title="Iluminação e Textura do Papel">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2c2 3 4 5.2 4 8a4 4 0 1 1-8 0c0-2.8 2-5 4-8z"/><path d="M9 18h6M10 22h4"/></svg>
      <span id="light-label" class="hide-sm">Luz de Vela</span>
    </button>
    <button type="button" class="tb-btn primary" id="btn-add-pdf" title="Adicionar PDF pessoal à sua estante local (privado no navegador)">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 5v14M5 12h14"/></svg>
      <span class="hide-sm">Adicionar PDF</span>
    </button>
    <input type="file" id="pdf-file-input" accept="application/pdf,.pdf" multiple hidden>
  </div>
</header>

<!-- LIGHT & ROOM POPOVER (SHARED BY SHELF & READER) -->
<div id="light-popover" hidden>
  <div class="pop-head">Iluminação da Biblioteca</div>
  <div class="light-grid">
    <button type="button" class="light-opt active" data-light-set="vela">🕯️ Luz de Vela</button>
    <button type="button" class="light-opt" data-light-set="lareira">🔥 Lareira</button>
    <button type="button" class="light-opt" data-light-set="lamparina">🏮 Lamparina</button>
    <button type="button" class="light-opt" data-light-set="manha">☀️ Manhã</button>
    <button type="button" class="light-opt span2" data-light-set="luar">🌙 Vigília Noturna (Luar)</button>
  </div>
  <div class="slider-row">
    <span>Intensidade</span>
    <input type="range" id="light-intensity" min="50" max="150" value="100">
    <span id="light-pct">100%</span>
  </div>
  <div class="pop-head" style="margin-top:12px;">Textura de Papel (Leitura)</div>
  <div class="paper-row">
    <button type="button" class="light-opt active" data-paper-set="original" style="justify-content:center;padding:6px;">Original</button>
    <button type="button" class="light-opt" data-paper-set="pergaminho" style="justify-content:center;padding:6px;">Pergaminho</button>
    <button type="button" class="light-opt" data-paper-set="antigo" style="justify-content:center;padding:6px;">Antigo</button>
  </div>
</div>

<!-- CATALOG DRAWER -->
<aside id="catalog-drawer" aria-label="Índice do Acervo">
  <div class="drawer-top">
    <input type="search" id="catalog-search" placeholder="Filtrar cidades ou tomos...">
    <button type="button" class="tb-btn" id="btn-close-catalog" style="padding:0 9px;">✕</button>
  </div>
  <div id="catalog-list"></div>
</aside>

<!-- HOVER TOOLTIP CARD -->
<div id="hover-card">
  <div class="hc-kicker" id="hc-kicker"></div>
  <div class="hc-title" id="hc-title"></div>
  <div class="hc-sub" id="hc-sub"></div>
</div>

<!-- SHELF BOTTOM HUD -->
<div id="shelf-hud">
  <div class="hud-pill">
    <button type="button" class="filter-btn active" data-shelf-filter="all">Estante Completa</button>
    <button type="button" class="filter-btn" data-shelf-filter="atlas">Atlas Urbano ({atlas_count})</button>
    <button type="button" class="filter-btn" data-shelf-filter="codex">Códices ({codex_pdf_count} PDFs)</button>
  </div>
  <div class="nav-arrows">
    <button type="button" class="arrow-btn" id="btn-pan-left" title="Deslizar estante para a esquerda">‹</button>
    <button type="button" class="arrow-btn" id="btn-pan-center" title="Centralizar estante">◈</button>
    <button type="button" class="arrow-btn" id="btn-pan-right" title="Deslizar estante para a direita">›</button>
  </div>
</div>

<!-- CODEX PREVIEW MODAL (TOMOS WEB SEM PDF) -->
<div id="codex-modal" hidden role="dialog" aria-modal="true">
  <div class="codex-card">
    <button type="button" class="modal-close" id="btn-close-codex" aria-label="Fechar">✕</button>
    <div class="codex-cover-wrap">
      <img id="cm-cover" src="" alt="">
    </div>
    <div>
      <div class="codex-kicker" id="cm-kicker"></div>
      <h2 id="cm-title"></h2>
      <div class="codex-quote" id="cm-quote"></div>
      <p class="codex-desc" id="cm-desc"></p>
      <div class="codex-actions">
        <a class="tb-btn primary" id="cm-open-web" href="#" style="text-decoration:none;">Abrir Tomo Interativo no Portal →</a>
        <button type="button" class="tb-btn" id="cm-back-shelf">Voltar à Estante</button>
      </div>
    </div>
  </div>
</div>

<!-- IMMERSIVE PDF READING DESK -->
<section id="reader-overlay" aria-label="Mesa de Leitura PDF">
  <header id="reader-bar">
    <div class="bar-group" style="min-width:0;">
      <button type="button" class="tb-btn" id="rb-back" title="Voltar à Estante 3D (Esc)">← <span class="hide-sm">Estante</span></button>
      <button type="button" class="tb-btn" id="rb-thumbs" title="Ir para página">☰ <span class="hide-sm">Páginas</span></button>
      <span class="reader-book-title" id="rb-title">Livro</span>
    </div>
    <div class="bar-group">
      <button type="button" class="tb-btn" id="rb-spread" title="Alternar Livro Aberto (2 páginas) / Página Única">📖 <span id="rb-spread-lbl" class="hide-sm">2 Págs</span></button>
      <button type="button" class="tb-btn" id="rb-bookmark" title="Marcar / Desmarcar Página">🔖</button>
      <button type="button" class="tb-btn" id="rb-light" title="Iluminação e Papel">🕯️</button>
      <a class="tb-btn hide-sm" id="rb-web-link" href="#" style="text-decoration:none;" title="Abrir versão interativa no portal">Versão Web</a>
      <a class="tb-btn primary" id="rb-download" href="#" download style="text-decoration:none;" title="Baixar PDF">↓ <span class="hide-sm">PDF</span></a>
    </div>
  </header>

  <aside id="thumbs-drawer" aria-label="Páginas do Livro">
    <div class="drawer-top">
      <span class="pop-head" style="margin:0;flex:1;">Índice de Páginas</span>
      <button type="button" class="tb-btn" id="rb-close-thumbs" style="padding:0 9px;">✕</button>
    </div>
    <div id="thumbs-list"></div>
  </aside>

  <div id="reader-desk">
    <button type="button" class="desk-nav-btn" id="desk-prev" title="Página anterior (←)">‹</button>
    <div id="book-spread">
      <div class="page-slot left-page" id="slot-left">
        <canvas class="pdf-canvas" id="pdf-left"></canvas>
        <canvas class="ink-canvas" id="ink-left"></canvas>
      </div>
      <div class="page-slot right-page" id="slot-right">
        <canvas class="pdf-canvas" id="pdf-right"></canvas>
        <canvas class="ink-canvas" id="ink-right"></canvas>
      </div>
      <div id="flip-stage" aria-hidden="true"></div>
      <div id="book-light-wash"></div>
      <div id="bookmark-ribbon"></div>
    </div>
    <button type="button" class="desk-nav-btn" id="desk-next" title="Próxima página (→)">›</button>

    <div id="reader-loader" hidden>
      <div class="spinner"></div>
      <div id="reader-loader-txt" style="font-family:var(--font-display);font-size:13px;color:var(--gold-bright);">Abrindo volume da estante...</div>
    </div>
  </div>

  <!-- BOTTOM READING DOCK (PAGINATION + ZOOM + TOOLS) -->
  <div id="reader-dock">
    <div class="dock-group" aria-label="Navegação de páginas">
      <button type="button" class="tb-btn dock-icon-btn" id="dk-prev" title="Página anterior (←)" aria-label="Página anterior">‹</button>
      <span id="page-indicator">Pág. 1 / 1</span>
      <button type="button" class="tb-btn dock-icon-btn" id="dk-next" title="Próxima página (→)" aria-label="Próxima página">›</button>
    </div>
    <div class="dock-sep"></div>
    <div class="dock-group" aria-label="Controles de zoom">
      <button type="button" class="tb-btn dock-icon-btn" id="dk-zoom-out" title="Diminuir zoom (−)" aria-label="Diminuir zoom">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><path d="m21 21-4.35-4.35"/><path d="M8 11h6"/></svg>
      </button>
      <button type="button" class="tb-btn dock-zoom-pct" id="zoom-indicator" title="Redefinir zoom para 100%">100%</button>
      <button type="button" class="tb-btn dock-icon-btn" id="dk-zoom-in" title="Aumentar zoom (+)" aria-label="Aumentar zoom">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><path d="m21 21-4.35-4.35"/><path d="M11 8v6M8 11h6"/></svg>
      </button>
    </div>
    <div class="dock-sep"></div>
    <button type="button" class="tb-btn active" data-tool-set="read" title="Modo Leitura">👆 <span class="hide-sm">Ler</span></button>
    <button type="button" class="tb-btn" data-tool-set="highlight" title="Marca-Texto">🖍️ <span class="hide-sm">Grifar</span></button>
    <button type="button" class="tb-btn" data-tool-set="pen" title="Caneta de Tinta">✒️ <span class="hide-sm">Anotar</span></button>
    <button type="button" class="tb-btn" data-tool-set="eraser" title="Borracha">⌫</button>
    <button type="button" class="swatch active" data-ink="#e7b63a" style="background:#e7b63a;" title="Âmbar"></button>
    <button type="button" class="swatch" data-ink="#9e2a2b" style="background:#9e2a2b;" title="Carmesim"></button>
    <button type="button" class="swatch" data-ink="#246e48" style="background:#246e48;" title="Esmeralda"></button>
    <button type="button" class="swatch" data-ink="#1e1b18" style="background:#1e1b18;" title="Nanquim"></button>
    <button type="button" class="tb-btn" id="dk-clear-ink" title="Limpar anotações da página atual">Limpar</button>
  </div>
</section>

<!-- DRAG-AND-DROP PDF OVERLAY -->
<div id="drop-overlay" hidden>Solte seus arquivos PDF para adicionar à Biblioteca 3D</div>

<script type="module">
import * as THREE from 'three';

const BUILTIN_CATALOG = {catalog_json};

// =========================================================================
// INDEXEDDB STORE FOR USER-ADDED LOCAL PDFS (PRIVATE IN BROWSER)
// =========================================================================
const DB_NAME = 'alenia_biblioteca_3d_v1';
const STORE_NAME = 'local_pdfs';

function openLocalDb() {{
  return new Promise((resolve, reject) => {{
    const req = indexedDB.open(DB_NAME, 1);
    req.onupgradeneeded = () => {{
      const db = req.result;
      if (!db.objectStoreNames.contains(STORE_NAME)) {{
        db.createObjectStore(STORE_NAME, {{ keyPath: 'id' }});
      }}
    }};
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  }});
}}

async function loadUserBooks() {{
  try {{
    const db = await openLocalDb();
    return await new Promise((resolve, reject) => {{
      const tx = db.transaction(STORE_NAME, 'readonly');
      const req = tx.objectStore(STORE_NAME).getAll();
      req.onsuccess = () => resolve(req.result || []);
      req.onerror = () => reject(req.error);
    }});
  }} catch {{
    return [];
  }}
}}

async function saveUserBook(record) {{
  const db = await openLocalDb();
  return await new Promise((resolve, reject) => {{
    const tx = db.transaction(STORE_NAME, 'readwrite');
    tx.objectStore(STORE_NAME).put(record);
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  }});
}}

// =========================================================================
// GLOBAL APP STATE
// =========================================================================
let allBooks = [...BUILTIN_CATALOG];
let activeFilter = 'all';
let currentLight = localStorage.getItem('alenia_b3d_light') || 'vela';
let lightIntensityPct = Number(localStorage.getItem('alenia_b3d_int') || '100');
let currentPaper = localStorage.getItem('alenia_b3d_paper') || 'original';

// Reader state
let pdfjsLib = null;
let activeBook = null;
let activePdfDoc = null;
let currentPage = 1;
let totalPages = 1;
let spreadMode = window.innerWidth >= 900;
let zoomLevel = 1.0;
let activeTool = 'read';
let activeInkColor = '#e7b63a';
let renderToken = 0;

// =========================================================================
// LIGHTING & PAPER CONTROLS
// =========================================================================
const LIGHT_LABELS = {{
  vela: 'Luz de Vela',
  lareira: 'Lareira',
  lamparina: 'Lamparina',
  manha: 'Manhã',
  luar: 'Vigília',
}};

function applyAtmosphere() {{
  document.documentElement.setAttribute('data-light', currentLight);
  document.documentElement.setAttribute('data-paper', currentPaper);
  const lbl = document.getElementById('light-label');
  if (lbl) lbl.textContent = LIGHT_LABELS[currentLight] || 'Luz de Vela';
  document.querySelectorAll('[data-light-set]').forEach(b => {{
    b.classList.toggle('active', b.dataset.lightSet === currentLight);
  }});
  document.querySelectorAll('[data-paper-set]').forEach(b => {{
    b.classList.toggle('active', b.dataset.paperSet === currentPaper);
  }});
  const pctEl = document.getElementById('light-pct');
  if (pctEl) pctEl.textContent = lightIntensityPct + '%';
  const rng = document.getElementById('light-intensity');
  if (rng) rng.value = String(lightIntensityPct);
  localStorage.setItem('alenia_b3d_light', currentLight);
  localStorage.setItem('alenia_b3d_int', String(lightIntensityPct));
  localStorage.setItem('alenia_b3d_paper', currentPaper);
  updateThreeLighting();
}}

// =========================================================================
// PROCEDURAL WOOD & BOOK SPINE/EDGE TEXTURES
// =========================================================================
function createWoodTexture(baseHex = '#3c2516', grainHex = '#23140b') {{
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 512;
  const ctx = c.getContext('2d');
  ctx.fillStyle = baseHex;
  ctx.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 240; i++) {{
    const y = Math.random() * 512;
    const h = 1 + Math.random() * 4;
    ctx.fillStyle = i % 3 === 0 ? grainHex : 'rgba(255, 210, 155, 0.045)';
    ctx.globalAlpha = 0.25 + Math.random() * 0.35;
    ctx.fillRect(0, y, 512, h);
  }}
  ctx.globalAlpha = 1;
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}}

function createPageBlockTexture() {{
  const c = document.createElement('canvas');
  c.width = 128;
  c.height = 256;
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#e7dcc2';
  ctx.fillRect(0, 0, 128, 256);
  for (let x = 0; x < 128; x += 2) {{
    ctx.fillStyle = x % 4 === 0 ? 'rgba(95,70,40,0.22)' : 'rgba(255,250,238,0.35)';
    ctx.fillRect(x, 0, 1, 256);
  }}
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}}

function createSpineTexture(book) {{
  const c = document.createElement('canvas');
  c.width = 256;
  c.height = 1024;
  const ctx = c.getContext('2d');
  // Leather base gradient
  const grad = ctx.createLinearGradient(0, 0, 256, 0);
  grad.addColorStop(0, '#090604');
  grad.addColorStop(0.14, book.spineColor || '#4a2518');
  grad.addColorStop(0.5, book.spineColor || '#4a2518');
  grad.addColorStop(0.86, book.spineColor || '#4a2518');
  grad.addColorStop(1, '#090604');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 256, 1024);

  // Leather grain noise
  for (let i = 0; i < 1800; i++) {{
    ctx.fillStyle = i % 2 === 0 ? 'rgba(0,0,0,0.08)' : 'rgba(255,235,195,0.04)';
    ctx.fillRect(Math.random() * 256, Math.random() * 1024, 2, 2);
  }}

  const gold = book.goldColor || '#d8b062';
  // Raised gilded horizontal bands
  const bands = [76, 104, 210, 815, 920, 948];
  bands.forEach(y => {{
    ctx.fillStyle = 'rgba(0,0,0,0.45)';
    ctx.fillRect(14, y + 5, 228, 8);
    ctx.fillStyle = gold;
    ctx.fillRect(14, y, 228, 6);
  }});

  // Top roman numeral / badge
  ctx.fillStyle = gold;
  ctx.font = '700 28px Cinzel, Georgia, serif';
  ctx.textAlign = 'center';
  const topCode = (book.cityCode || book.num || '').replace('Feudo ', '').replace('TOMO ', '');
  ctx.fillText(topCode, 128, 166);

  // Vertical title along spine
  ctx.save();
  ctx.translate(128, 512);
  ctx.rotate(Math.PI / 2);
  ctx.fillStyle = '#f8ebd0';
  let titleTxt = book.short || book.title || '';
  if (titleTxt.length > 26) titleTxt = titleTxt.slice(0, 25) + '…';
  const fontSize = titleTxt.length > 18 ? 31 : (titleTxt.length > 14 ? 35 : 40);
  ctx.font = `700 ${{fontSize}}px Cinzel, Georgia, serif`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(titleTxt.toUpperCase(), 0, 0);
  ctx.restore();

  // Bottom emblem / PDF seal
  ctx.fillStyle = gold;
  ctx.font = '700 22px Inter, sans-serif';
  ctx.textAlign = 'center';
  ctx.fillText(book.hasPdf ? '✦ PDF 3D ✦' : '❖ ALENIA ❖', 128, 878);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  return tex;
}}

function createPlaqueTexture(text) {{
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 72;
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#241810';
  ctx.fillRect(0, 0, 512, 72);
  ctx.strokeStyle = '#c89e4c';
  ctx.lineWidth = 4;
  ctx.strokeRect(4, 4, 504, 64);
  ctx.fillStyle = '#e7c377';
  ctx.font = '700 24px Cinzel, Georgia, serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, 256, 37, 468);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}}

// =========================================================================
// THREE.JS 3D BOOKSHELF ENGINE
// =========================================================================
let renderer, scene, camera;
let keyLight, fillLight, ambLight, rimLight, dustPoints;
let shelfGroup = null;
let bookMeshes = [];
let hoveredBook = null;
let webglReady = false;

let camTargetX = 0;
let camCurrentX = 0;
let camMinX = -4;
let camMaxX = 4;
let isDragging = false;
let dragStartX = 0;
let dragMoved = false;

const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2(-99, -99);
const texLoader = new THREE.TextureLoader();

function initThreeShelf() {{
  const canvas = document.getElementById('shelf-canvas');
  try {{
    renderer = new THREE.WebGLRenderer({{ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' }});
  }} catch (e) {{
    enableFallbackShelf();
    return;
  }}
  webglReady = true;
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;

  scene = new THREE.Scene();
  camera = new THREE.PerspectiveCamera(37, window.innerWidth / window.innerHeight, 0.1, 80);
  camera.position.set(0, -0.05, 9.2);
  camera.lookAt(0, -0.1, 0);

  // Lights
  ambLight = new THREE.AmbientLight('#ffe8c4', 0.55);
  scene.add(ambLight);

  keyLight = new THREE.PointLight('#ffae52', 26, 26, 1.4);
  keyLight.position.set(2.2, 3.2, 5.2);
  keyLight.castShadow = true;
  scene.add(keyLight);

  fillLight = new THREE.PointLight('#d97a3a', 11, 22, 1.5);
  fillLight.position.set(-4.5, -0.5, 4.6);
  scene.add(fillLight);

  rimLight = new THREE.DirectionalLight('#ffd79a', 0.65);
  rimLight.position.set(0, 5, 4);
  scene.add(rimLight);

  // Floating golden dust motes
  const dustGeo = new THREE.BufferGeometry();
  const count = 90;
  const pos = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) {{
    pos[i * 3] = (Math.random() - 0.5) * 18;
    pos[i * 3 + 1] = (Math.random() - 0.5) * 7;
    pos[i * 3 + 2] = 0.4 + Math.random() * 4.2;
  }}
  dustGeo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const dustMat = new THREE.PointsMaterial({{
    color: '#f5cf84',
    size: 0.045,
    transparent: true,
    opacity: 0.42,
    depthWrite: false,
  }});
  dustPoints = new THREE.Points(dustGeo, dustMat);
  scene.add(dustPoints);

  rebuildShelfMeshes();
  updateThreeLighting();
  bindShelfEvents(canvas);
  animateShelf();
}}

function updateThreeLighting() {{
  if (!webglReady) return;
  const mult = lightIntensityPct / 100;
  const presets = {{
    vela:      {{ amb: ['#ffe0b2', 0.48], key: ['#ffae52', 28, [2.0, 3.0, 5.2]], fill: ['#c86b2b', 11, [-4.5, -0.3, 4.5]], rim: ['#ffd591', 0.65] }},
    lareira:   {{ amb: ['#ffb88c', 0.40], key: ['#ff6a2b', 34, [-3.8, 1.2, 5.0]], fill: ['#ffaa44', 14, [3.8, 2.2, 4.8]], rim: ['#ff8844', 0.55] }},
    lamparina: {{ amb: ['#ffebcc', 0.62], key: ['#ffd28c', 26, [0.4, 3.5, 5.4]], fill: ['#d9a664', 10, [-4.0, 0.5, 4.5]], rim: ['#fff0cc', 0.72] }},
    manha:     {{ amb: ['#fff6e8', 1.15], key: ['#fff8ea', 24, [1.5, 4.5, 6.0]], fill: ['#d8e5f5', 14, [-4.2, 2.0, 5.2]], rim: ['#ffffff', 0.95] }},
    luar:      {{ amb: ['#7ea2cc', 0.45], key: ['#9fc8ff', 24, [3.2, 3.6, 5.4]], fill: ['#3b5a82', 12, [-4.5, -0.5, 4.8]], rim: ['#b5d5ff', 0.75] }},
  }};
  const p = presets[currentLight] || presets.vela;
  ambLight.color.set(p.amb[0]);
  ambLight.intensity = p.amb[1] * mult;
  keyLight.color.set(p.key[0]);
  keyLight.intensity = p.key[1] * mult;
  keyLight.position.set(...p.key[2]);
  fillLight.color.set(p.fill[0]);
  fillLight.intensity = p.fill[1] * mult;
  fillLight.position.set(...p.fill[2]);
  rimLight.color.set(p.rim[0]);
  rimLight.intensity = p.rim[1] * mult;
}}

function rebuildShelfMeshes() {{
  if (!webglReady) {{
    renderFallbackShelf();
    return;
  }}
  if (shelfGroup) {{
    scene.remove(shelfGroup);
    shelfGroup.traverse(obj => {{
      if (obj.geometry) obj.geometry.dispose();
    }});
  }}
  shelfGroup = new THREE.Group();
  bookMeshes = [];
  hoveredBook = null;

  const woodTex = createWoodTexture('#3b2415', '#21130a');
  woodTex.repeat.set(3, 1);
  const backTex = createWoodTexture('#24160d', '#150c07');
  backTex.repeat.set(4, 2);
  const pageTex = createPageBlockTexture();

  const shelfMat = new THREE.MeshStandardMaterial({{ map: woodTex, roughness: 0.72, metalness: 0.08 }});
  const backMat = new THREE.MeshStandardMaterial({{ map: backTex, roughness: 0.88, metalness: 0.05 }});
  const pageMat = new THREE.MeshStandardMaterial({{ map: pageTex, roughness: 0.92 }});

  const filtered = allBooks.filter(b => {{
    if (activeFilter === 'atlas') return b.shelf === 'atlas' || b.localBuffer;
    if (activeFilter === 'codex') return b.shelf === 'codex';
    return true;
  }});

  const atlasBooks = filtered.filter(b => b.shelf === 'atlas' || b.localBuffer);
  const codexBooks = filtered.filter(b => b.shelf === 'codex');

  const rows = [];
  if (atlasBooks.length) rows.push({{ label: 'ATLAS URBANO • GUIAS EM PDF 3D', books: atlasBooks, y: codexBooks.length ? 1.42 : 0.2 }});
  if (codexBooks.length) rows.push({{ label: 'CÓDICES & MANUAIS DE ALENIA', books: codexBooks, y: atlasBooks.length ? -1.08 : 0.2 }});

  let maxHalfSpan = 4.2;

  // Compute wooden shelf dimensions wide enough for all books
  rows.forEach(row => {{
    const totalW = row.books.reduce((acc, b) => acc + bookThickness(b) + 0.075, 0);
    maxHalfSpan = Math.max(maxHalfSpan, totalW / 2 + 1.4);
  }});

  const cabinetW = Math.max(11.6, maxHalfSpan * 2 + 2.4);

  // Back wooden panel
  const backPanel = new THREE.Mesh(new THREE.BoxGeometry(cabinetW, 7.6, 0.25), backMat);
  backPanel.position.set(0, 0.1, -1.05);
  backPanel.receiveShadow = true;
  shelfGroup.add(backPanel);

  // Side pillars & top crown molding
  const crown = new THREE.Mesh(new THREE.BoxGeometry(cabinetW + 0.4, 0.34, 1.9), shelfMat);
  crown.position.set(0, 3.65, -0.15);
  shelfGroup.add(crown);

  rows.forEach(row => {{
    // Shelf plank
    const plank = new THREE.Mesh(new THREE.BoxGeometry(cabinetW, 0.2, 1.8), shelfMat);
    plank.position.set(0, row.y - 1.08, -0.15);
    plank.receiveShadow = true;
    plank.castShadow = true;
    shelfGroup.add(plank);

    // Brass plaque centered on front edge of plank
    const plaqueMat = new THREE.MeshStandardMaterial({{
      map: createPlaqueTexture(row.label),
      roughness: 0.45,
      metalness: 0.35,
    }});
    const plaque = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 0.16), plaqueMat);
    plaque.position.set(0, row.y - 1.08, 0.76);
    shelfGroup.add(plaque);

    // Place books along row centered at x=0
    const widths = row.books.map(b => bookThickness(b));
    const gap = 0.075;
    const totalRowW = widths.reduce((a, w) => a + w, 0) + gap * Math.max(0, widths.length - 1);
    let cursorX = -totalRowW / 2;

    row.books.forEach((book, i) => {{
      const thick = widths[i];
      const h = book.hasPdf ? 1.92 : (1.72 + (i % 3) * 0.08);
      const depth = 1.38;

      const spineTex = createSpineTexture(book);
      const spineMat = new THREE.MeshStandardMaterial({{ map: spineTex, roughness: 0.56, metalness: 0.16 }});
      const leatherMat = new THREE.MeshStandardMaterial({{ color: book.spineColor || '#4a2518', roughness: 0.65, metalness: 0.1 }});

      // Front cover material (loads real artwork onto front face!)
      let coverMat = leatherMat;
      if (book.cover) {{
        const cTex = texLoader.load(book.cover);
        cTex.colorSpace = THREE.SRGBColorSpace;
        coverMat = new THREE.MeshStandardMaterial({{ map: cTex, roughness: 0.52, metalness: 0.08 }});
      }}

      // BoxGeometry faces: +X (right/front cover), -X (left/back cover), +Y (top pages), -Y (bottom), +Z (SPINE facing viewer!), -Z (page fore-edge)
      const mats = [
        coverMat,   // +X front cover
        leatherMat, // -X back cover
        pageMat,    // +Y top page block
        pageMat,    // -Y bottom page block
        spineMat,   // +Z spine facing viewer
        pageMat,    // -Z back edge
      ];

      const mesh = new THREE.Mesh(new THREE.BoxGeometry(thick, h, depth), mats);
      const xPos = cursorX + thick / 2;
      const yPos = row.y - 0.98 + h / 2;
      const zPos = 0.04;
      mesh.position.set(xPos, yPos, zPos);
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      mesh.userData = {{
        book,
        baseX: xPos,
        baseY: yPos,
        baseZ: zPos,
        pull: 0,
        rot: 0,
      }};
      shelfGroup.add(mesh);
      bookMeshes.push(mesh);
      cursorX += thick + gap;
    }});
  }});

  scene.add(shelfGroup);
  const visibleHalf = Math.min(3.8, (window.innerWidth / window.innerHeight) * 2.4);
  const panLim = Math.max(0, maxHalfSpan - visibleHalf);
  camMinX = -panLim;
  camMaxX = panLim;
  camTargetX = Math.max(camMinX, Math.min(camMaxX, camTargetX));
}}

function bookThickness(book) {{
  const p = book.pages || 16;
  return Math.max(0.28, Math.min(0.48, 0.26 + p * 0.0045));
}}

function bindShelfEvents(canvas) {{
  let downX = 0;
  let downY = 0;
  let pointerIsDown = false;

  const updatePointerFromEvent = e => {{
    const rect = canvas.getBoundingClientRect();
    pointer.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
    pointer.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
  }};

  canvas.addEventListener('pointerdown', e => {{
    if (document.body.dataset.mode !== 'shelf') return;
    if (e.button !== undefined && e.button !== 0) return;
    pointerIsDown = true;
    isDragging = false;
    dragMoved = false;
    downX = dragStartX = e.clientX;
    downY = e.clientY;
    updatePointerFromEvent(e);
  }});

  window.addEventListener('pointermove', e => {{
    if (document.body.dataset.mode !== 'shelf') return;
    updatePointerFromEvent(e);

    if (pointerIsDown) {{
      const totalDist = Math.hypot(e.clientX - downX, e.clientY - downY);
      if (totalDist > 8) {{
        dragMoved = true;
        isDragging = true;
        canvas.classList.add('dragging');
      }}
      if (isDragging) {{
        const dx = e.clientX - dragStartX;
        dragStartX = e.clientX;
        camTargetX = Math.max(camMinX, Math.min(camMaxX, camTargetX - dx * 0.012));
      }}
    }}
  }});

  window.addEventListener('pointerup', e => {{
    if (!pointerIsDown) return;
    pointerIsDown = false;
    isDragging = false;
    canvas.classList.remove('dragging');
    if (!dragMoved && document.body.dataset.mode === 'shelf') {{
      updatePointerFromEvent(e);
      raycaster.setFromCamera(pointer, camera);
      const hits = raycaster.intersectObjects(bookMeshes, false);
      const picked = hits.length > 0 ? hits[0].object : hoveredBook;
      if (picked && picked.userData && picked.userData.book) {{
        selectBook(picked.userData.book);
      }}
    }}
  }});

  canvas.addEventListener('wheel', e => {{
    if (document.body.dataset.mode !== 'shelf') return;
    e.preventDefault();
    const delta = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY;
    camTargetX = Math.max(camMinX, Math.min(camMaxX, camTargetX + delta * 0.006));
  }}, {{ passive: false }});

  window.addEventListener('resize', () => {{
    if (!webglReady) return;
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.position.z = window.innerWidth < 760 ? 11.2 : 8.6;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  }});
  if (window.innerWidth < 760) {{
    camera.position.z = 11.2;
    camera.updateProjectionMatrix();
  }}
}}

let animClock = 0;
function animateShelf() {{
  requestAnimationFrame(animateShelf);
  if (!webglReady || document.body.dataset.mode !== 'shelf') return;
  animClock += 0.016;

  // Smooth horizontal pan
  camCurrentX += (camTargetX - camCurrentX) * 0.1;
  camera.position.x = camCurrentX;
  camera.lookAt(camCurrentX, -0.12, 0);

  // Subtle organic candle / fireplace flicker
  const mult = lightIntensityPct / 100;
  if (currentLight === 'vela') {{
    keyLight.intensity = (27 + Math.sin(animClock * 5.2) * 1.4 + Math.sin(animClock * 11.7) * 0.8) * mult;
  }} else if (currentLight === 'lareira') {{
    keyLight.intensity = (33 + Math.sin(animClock * 6.8) * 3.2 + Math.cos(animClock * 13.1) * 1.6) * mult;
  }}

  // Gentle dust drift
  if (dustPoints) {{
    dustPoints.rotation.y = Math.sin(animClock * 0.08) * 0.05;
    dustPoints.position.y = Math.sin(animClock * 0.25) * 0.14;
  }}

  // Raycast hover
  raycaster.setFromCamera(pointer, camera);
  const hits = raycaster.intersectObjects(bookMeshes, false);
  const hitMesh = (!isDragging && hits.length > 0) ? hits[0].object : null;

  if (hitMesh !== hoveredBook) {{
    hoveredBook = hitMesh;
    const canvas = document.getElementById('shelf-canvas');
    canvas.classList.toggle('hovering', Boolean(hoveredBook));
    updateHoverCard(hoveredBook ? hoveredBook.userData.book : null);
  }}

  // Animate book pull-out & slight twist to show real painted cover!
  for (const m of bookMeshes) {{
    const isHov = m === hoveredBook;
    const targetPull = isHov ? 0.62 : 0;
    const targetRot = isHov ? -0.42 : 0;
    m.userData.pull += (targetPull - m.userData.pull) * 0.14;
    m.userData.rot += (targetRot - m.userData.rot) * 0.14;
    m.position.z = m.userData.baseZ + m.userData.pull;
    m.rotation.y = m.userData.rot;
  }}

  renderer.render(scene, camera);
}}

function updateHoverCard(book) {{
  const card = document.getElementById('hover-card');
  if (!book) {{
    card.classList.remove('visible');
    return;
  }}
  document.getElementById('hc-kicker').textContent = book.hasPdf
    ? `${{book.cityCode || book.num}} • PDF 3D`
    : `${{book.num}} • 🔒 MESTRE`;
  document.getElementById('hc-title').textContent = book.title;
  document.getElementById('hc-sub').textContent = book.hasPdf
    ? (book.pdfSize ? `${{book.pdfSize}} • Clique para folhear` : 'Clique para folhear')
    : 'Área restrita no Portal';
  card.classList.add('visible');
}}

// =========================================================================
// CSS 2.5D FALLBACK SHELF (IF WEBGL UNAVAILABLE)
// =========================================================================
function enableFallbackShelf() {{
  webglReady = false;
  document.getElementById('stage-wrap').style.display = 'none';
  document.getElementById('fallback-shelf').hidden = false;
  renderFallbackShelf();
}}

function renderFallbackShelf() {{
  const el = document.getElementById('fallback-shelf');
  if (!el || el.hidden) return;
  const pdfs = allBooks.filter(b => b.hasPdf);
  const codices = allBooks.filter(b => !b.hasPdf);
  const cardHtml = b => `
    <button type="button" class="fb-book" data-book-id="${{b.id}}">
      ${{b.cover ? `<img src="${{b.cover}}" alt="" loading="lazy">` : `<div style="height:90px;background:${{b.spineColor}};"></div>`}}
      <div class="fb-book-info">
        <div class="fb-book-t">${{b.short}}</div>
        <div class="cat-item-meta">${{b.hasPdf ? '<span class="pill-pdf">PDF 3D</span>' : '<span class="pill-web">WEB</span>'}}</div>
      </div>
    </button>
  `;
  el.innerHTML = `
    <div class="fb-section"><h3>Atlas Urbano &amp; Acervo PDF 3D</h3><div class="fb-row">${{pdfs.map(cardHtml).join('')}}</div></div>
    <div class="fb-section"><h3>Códices &amp; Manuais do Portal</h3><div class="fb-row">${{codices.map(cardHtml).join('')}}</div></div>
  `;
  el.querySelectorAll('[data-book-id]').forEach(btn => {{
    btn.addEventListener('click', () => {{
      const b = allBooks.find(x => x.id === btn.dataset.bookId);
      if (b) selectBook(b);
    }});
  }});
}}

// =========================================================================
// CATALOG DRAWER
// =========================================================================
function renderCatalogDrawer(query = '') {{
  const list = document.getElementById('catalog-list');
  const q = query.trim().toLowerCase();
  const matches = allBooks.filter(b => !q || (b.title + ' ' + b.short + ' ' + b.cityCode + ' ' + b.num).toLowerCase().includes(q));
  const atlas = matches.filter(b => b.shelf === 'atlas' || b.localBuffer);
  const codices = matches.filter(b => b.shelf === 'codex');

  let htmlOut = '';
  if (atlas.length) {{
    htmlOut += `<div class="cat-group-lbl">Atlas Urbano &amp; PDFs Locais (${{atlas.length}})</div>`;
    atlas.forEach(b => {{
      htmlOut += `
        <button type="button" class="cat-item" data-open-id="${{b.id}}">
          ${{b.cover ? `<img class="cat-thumb" src="${{b.cover}}" alt="">` : `<div class="cat-thumb" style="background:${{b.spineColor}};"></div>`}}
          <div>
            <div class="cat-item-title">${{b.title}}</div>
            <div class="cat-item-meta"><span class="pill-pdf">PDF 3D</span><span>${{b.pdfSize || 'Local'}}</span></div>
          </div>
        </button>`;
    }});
  }}
  if (codices.length) {{
    htmlOut += `<div class="cat-group-lbl">Códices &amp; Manuais de Alenia (${{codices.length}})</div>`;
    codices.forEach(b => {{
      const badge = b.hasPdf
        ? `<span class="pill-pdf">PDF 3D</span><span>${{b.pdfSize}}</span>`
        : `<span class="pill-web">🔒 Câmara do Mestre</span>`;
      htmlOut += `
        <button type="button" class="cat-item" data-open-id="${{b.id}}">
          ${{b.cover ? `<img class="cat-thumb" src="${{b.cover}}" alt="">` : `<div class="cat-thumb" style="background:${{b.spineColor}};"></div>`}}
          <div>
            <div class="cat-item-title">${{b.title}}</div>
            <div class="cat-item-meta">${{badge}}</div>
          </div>
        </button>`;
    }});
  }}
  list.innerHTML = htmlOut || '<p style="color:var(--muted);padding:12px;font-size:13px;">Nenhum volume encontrado.</p>';
  list.querySelectorAll('[data-open-id]').forEach(btn => {{
    btn.addEventListener('click', () => {{
      document.getElementById('catalog-drawer').classList.remove('open');
      const b = allBooks.find(x => x.id === btn.dataset.openId);
      if (b) selectBook(b);
    }});
  }});
}}

// =========================================================================
// SELECT BOOK -> OPEN PDF READER OR CODEX MODAL
// =========================================================================
function selectBook(book) {{
  if (book.hasPdf) {{
    openPdfReader(book);
  }} else {{
    openCodexModal(book);
  }}
}}

function openCodexModal(book) {{
  document.getElementById('cm-kicker').textContent = `${{book.num}} • CÓDICE INTERATIVO DE ALENIA`;
  document.getElementById('cm-title').textContent = book.title;
  document.getElementById('cm-quote').textContent = book.epigraph || book.subtitle || '';
  document.getElementById('cm-quote').style.display = (book.epigraph || book.subtitle) ? 'block' : 'none';
  document.getElementById('cm-desc').textContent = book.desc || book.subtitle || '';
  const img = document.getElementById('cm-cover');
  if (book.cover) {{
    img.src = book.cover;
    img.style.display = 'block';
  }} else {{
    img.style.display = 'none';
  }}
  document.getElementById('cm-open-web').href = book.webUrl || 'index.html';
  document.getElementById('codex-modal').hidden = false;
}}

// =========================================================================
// PDF.JS IMMERSIVE BOOK READER + ANNOTATIONS
// =========================================================================
async function ensurePdfJs() {{
  if (pdfjsLib) return pdfjsLib;
  const mod = await import('https://cdn.jsdelivr.net/npm/pdfjs-dist@4.8.69/build/pdf.min.mjs');
  mod.GlobalWorkerOptions.workerSrc = 'https://cdn.jsdelivr.net/npm/pdfjs-dist@4.8.69/build/pdf.worker.min.mjs';
  pdfjsLib = mod;
  return pdfjsLib;
}}

async function openPdfReader(book) {{
  activeBook = book;
  document.body.dataset.mode = 'reader';
  document.getElementById('rb-title').textContent = book.title;

  const webLink = document.getElementById('rb-web-link');
  if (book.webUrl) {{
    webLink.href = book.webUrl;
    webLink.style.display = 'inline-flex';
  }} else {{
    webLink.style.display = 'none';
  }}

  const dlLink = document.getElementById('rb-download');
  if (book.pdfUrl) {{
    dlLink.href = book.pdfUrl;
    dlLink.download = book.pdfUrl.split('/').pop();
    dlLink.style.display = 'inline-flex';
  }} else {{
    dlLink.style.display = 'none';
  }}

  const loader = document.getElementById('reader-loader');
  const loaderTxt = document.getElementById('reader-loader-txt');
  loader.hidden = false;
  loaderTxt.textContent = `Abrindo "${{book.short}}" na mesa de leitura...`;

  try {{
    const lib = await ensurePdfJs();
    let srcSpec;
    if (book.localBuffer) {{
      srcSpec = {{ data: book.localBuffer.slice(0) }};
    }} else {{
      srcSpec = {{ url: book.pdfUrl }};
    }}
    const loadingTask = lib.getDocument(srcSpec);
    loadingTask.onProgress = prog => {{
      if (prog.total) {{
        const pct = Math.min(100, Math.round((prog.loaded / prog.total) * 100));
        loaderTxt.textContent = `Carregando pergaminhos... ${{pct}}%`;
      }}
    }};
    activePdfDoc = await loadingTask.promise;
    totalPages = activePdfDoc.numPages;

    // Restore last read page for this book
    const savedPg = Number(localStorage.getItem('alenia_b3d_pg_' + book.id) || '1');
    currentPage = Math.max(1, Math.min(totalPages, savedPg));
    zoomLevel = 1.0;
    updateZoomUi();
    spreadMode = window.innerWidth >= 900;
    updateSpreadButton();
    buildThumbsList();
    await renderCurrentSpread();
    loader.hidden = true;
  }} catch (err) {{
    console.error('PDF load error:', err);
    loaderTxt.textContent = 'Não foi possível carregar este PDF. Tente baixar diretamente.';
  }}
}}

function closePdfReader() {{
  cancelActiveFlip();
  document.body.dataset.mode = 'shelf';
  document.getElementById('thumbs-drawer').classList.remove('open');
  if (activePdfDoc) {{
    try {{ activePdfDoc.destroy(); }} catch {{}}
    activePdfDoc = null;
  }}
  activeBook = null;
}}

function getSpreadPages() {{
  if (!spreadMode || totalPages === 1) return [currentPage, null];
  // Page 1 is cover (can show solo or paired: Folio-style pairs 1 alone as cover, then 2-3, 4-5...)
  if (currentPage === 1) return [1, null];
  const left = currentPage % 2 === 0 ? currentPage : currentPage - 1;
  const right = left + 1 <= totalPages ? left + 1 : null;
  return [left, right];
}}

function updateSpreadButton() {{
  document.getElementById('rb-spread-lbl').textContent = spreadMode ? '2 Págs' : '1 Pág';
}}

function updateZoomUi() {{
  const pct = Math.round(zoomLevel * 100);
  const ind = document.getElementById('zoom-indicator');
  if (ind) ind.textContent = pct + '%';
  const zOut = document.getElementById('dk-zoom-out');
  const zIn = document.getElementById('dk-zoom-in');
  if (zOut) zOut.disabled = zoomLevel <= 0.65;
  if (zIn) zIn.disabled = zoomLevel >= 2.2;
}}

let flipRafId = null;
let flipRenderer = null;
let flipScene = null;
let flipCamera = null;
let flipClickRelY = 0.80; // 0 = top corner, 1 = bottom corner (natural thumb flip)
let flipScrollSync = null;

function ensureFlipThree(canvasW, canvasH) {{
  let cv = document.getElementById('flip-3d-canvas');
  if (!cv) {{
    cv = document.createElement('canvas');
    cv.id = 'flip-3d-canvas';
    // Mounted on #reader-overlay (fixed viewport layer) so it NEVER triggers scrollbars or shifts #reader-desk!
    document.getElementById('reader-overlay').appendChild(cv);
  }}
  if (!flipRenderer) {{
    try {{
      flipRenderer = new THREE.WebGLRenderer({{ canvas: cv, antialias: true, alpha: true, powerPreference: 'high-performance' }});
      flipRenderer.setClearColor(0x000000, 0);
      flipRenderer.toneMapping = THREE.NoToneMapping;
      flipRenderer.outputColorSpace = THREE.SRGBColorSpace;
      flipScene = new THREE.Scene();
    }} catch (e) {{
      flipRenderer = null;
      return null;
    }}
  }}
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  flipRenderer.setPixelRatio(dpr);
  flipRenderer.setSize(canvasW, canvasH, false);

  const fov = 32;
  flipCamera = new THREE.PerspectiveCamera(fov, canvasW / canvasH, 10, 6000);
  const camZ = (canvasH / 2) / Math.tan((fov * Math.PI / 180) / 2);
  flipCamera.position.set(0, 0, camZ);
  flipCamera.lookAt(0, 0, 0);

  return cv;
}}

function cancelActiveFlip() {{
  if (flipRafId) {{
    cancelAnimationFrame(flipRafId);
    flipRafId = null;
  }}
  if (flipScrollSync) {{
    const desk = document.getElementById('reader-desk');
    if (desk) desk.removeEventListener('scroll', flipScrollSync);
    flipScrollSync = null;
  }}
  const stage = document.getElementById('flip-stage');
  if (stage) stage.innerHTML = '';
  const cv = document.getElementById('flip-3d-canvas');
  if (cv) cv.style.display = 'none';
  if (flipScene) {{
    const toRemove = flipScene.children.filter(c => c.userData && c.userData.isFlipObj);
    toRemove.forEach(obj => {{
      flipScene.remove(obj);
      if (obj.geometry) obj.geometry.dispose();
      if (obj.material) {{
        const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
        mats.forEach(m => {{
          if (m.map) m.map.dispose();
          m.dispose();
        }});
      }}
    }});
  }}
}}

function snapshotPageComposite(pdfCanvas, inkCanvas) {{
  if (!pdfCanvas || !pdfCanvas.width || !pdfCanvas.height) return null;
  const snap = document.createElement('canvas');
  snap.className = 'pdf-canvas';
  snap.width = pdfCanvas.width;
  snap.height = pdfCanvas.height;
  const ctx = snap.getContext('2d');
  // Bake paper filter into the 3D turning leaf texture so color matches perfectly!
  if (currentPaper === 'pergaminho') {{
    ctx.filter = 'sepia(0.26) contrast(0.98) brightness(0.97)';
  }} else if (currentPaper === 'antigo') {{
    ctx.filter = 'sepia(0.48) contrast(1.03) brightness(0.91) saturate(0.9)';
  }}
  ctx.drawImage(pdfCanvas, 0, 0);
  ctx.filter = 'none';
  if (inkCanvas && inkCanvas.width && inkCanvas.height) {{
    ctx.drawImage(inkCanvas, 0, 0, snap.width, snap.height);
  }}
  return snap;
}}

function makePaperTexture(canvasEl, flipX = false) {{
  const tex = new THREE.CanvasTexture(canvasEl);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  tex.minFilter = THREE.LinearFilter;
  if (flipX) {{
    tex.wrapS = THREE.RepeatWrapping;
    tex.repeat.x = -1;
    tex.offset.x = 1;
  }}
  tex.needsUpdate = true;
  return tex;
}}

function smoothstep01(t) {{
  const c = Math.max(0, Math.min(1, t));
  return c * c * (3 - 2 * c);
}}

function playPhysicalPageTurn(turnDir, prevWasSpread, isNowSpread, oldLeft, oldRight, newLeft, newRight) {{
  cancelActiveFlip();
  const stage = document.getElementById('flip-stage');
  const spreadEl = document.getElementById('book-spread');
  if (!stage || !spreadEl) return;

  const rect = spreadEl.getBoundingClientRect();
  const spreadW = rect.width;
  const spreadH = rect.height;
  if (!spreadW || !spreadH) return;

  const isFullSpread = prevWasSpread && isNowSpread && oldLeft && oldRight && newLeft && newRight;
  const pageW = isNowSpread ? spreadW / 2 : spreadW;
  const pageH = spreadH;

  const pad = 150;
  const cvW = spreadW + pad * 2;
  const cvH = spreadH + pad * 2;
  const cv = ensureFlipThree(cvW, cvH);
  if (!cv || !flipRenderer) return;
  const syncCanvasRect = () => {{
    const r = spreadEl.getBoundingClientRect();
    cv.style.left = (r.left - pad) + 'px';
    cv.style.top = (r.top - pad) + 'px';
  }};
  cv.style.width = cvW + 'px';
  cv.style.height = cvH + 'px';
  syncCanvasRect();
  cv.style.display = 'block';
  const deskEl = document.getElementById('reader-desk');
  if (deskEl) {{
    flipScrollSync = syncCanvasRect;
    deskEl.addEventListener('scroll', flipScrollSync, {{ passive: true }});
  }}

  // Keep the non-turning side visually pinned to the OLD page until the curved leaf lands on it!
  if (isFullSpread) {{
    const under = document.createElement('div');
    under.className = 'flip-under';
    if (turnDir === 'next') {{
      under.style.left = '0';
      under.style.width = '50%';
      under.appendChild(oldLeft);
    }} else {{
      under.style.left = '50%';
      under.style.width = '50%';
      under.appendChild(oldRight);
    }}
    stage.appendChild(under);
  }}

  // Dynamic sweeping cast shadow overlay on underlying book
  const shadowEl = document.createElement('div');
  shadowEl.className = 'flip-cast-shadow';
  stage.appendChild(shadowEl);

  // Pick front & back textures for the curved physical page
  let frontCanvas, backCanvas;
  if (isFullSpread) {{
    frontCanvas = turnDir === 'next' ? oldRight : oldLeft;
    backCanvas = turnDir === 'next' ? newLeft : newRight;
  }} else {{
    frontCanvas = oldLeft || oldRight;
    backCanvas = newLeft || frontCanvas;
  }}
  if (!frontCanvas) {{
    cancelActiveFlip();
    return;
  }}

  const segX = 44;
  const segY = 18;
  const geoFront = new THREE.PlaneGeometry(pageW, pageH, segX, segY);
  const geoBack = new THREE.PlaneGeometry(pageW, pageH, segX, segY);
  const vCount = (segX + 1) * (segY + 1);
  const colF = new Float32Array(vCount * 3);
  const colB = new Float32Array(vCount * 3);
  colF.fill(1);
  colB.fill(1);
  geoFront.setAttribute('color', new THREE.BufferAttribute(colF, 3));
  geoBack.setAttribute('color', new THREE.BufferAttribute(colB, 3));

  const frontTex = makePaperTexture(frontCanvas, false);
  const backTex = makePaperTexture(backCanvas, true);

  // Vertex-colored MeshBasicMaterial guarantees 100% pixel-exact color match when flat (p=0 & p=1)
  // while rendering rich real-time paper-curl highlights and bend shadows during the arch!
  const matFront = new THREE.MeshBasicMaterial({{
    map: frontTex,
    vertexColors: true,
    side: THREE.FrontSide,
    transparent: !isFullSpread,
  }});
  const matBack = new THREE.MeshBasicMaterial({{
    map: backTex,
    vertexColors: true,
    side: THREE.BackSide,
    transparent: !isFullSpread,
  }});

  const meshFront = new THREE.Mesh(geoFront, matFront);
  const meshBack = new THREE.Mesh(geoBack, matBack);
  meshFront.userData.isFlipObj = true;
  meshBack.userData.isFlipObj = true;
  flipScene.add(meshFront);
  flipScene.add(meshBack);

  const du = pageW / segX;
  const goingNext = turnDir === 'next';
  const spineX = isNowSpread ? 0 : (goingNext ? -pageW / 2 : pageW / 2);
  const cornerLeadDir = flipClickRelY > 0.5 ? 1 : -1; // +1 = bottom corner peels first, -1 = top corner peels first
  const duration = isFullSpread ? 780 : 600;
  const t0 = performance.now();

  // Subtle lighting tint for curved arch highlights matching room atmosphere
  const warmTint = currentLight === 'luar'
    ? [0.96, 0.99, 1.04]
    : (currentLight === 'manha' ? [1.0, 1.0, 1.0] : [1.03, 1.0, 0.95]);

  // Real physical rolling paper-curl deformation (corner peels up & rolls across spine in a curved dome!)
  function deformLeaf(p) {{
    const posF = geoFront.attributes.position;
    const posB = geoBack.attributes.position;
    const cAttrF = geoFront.attributes.color;
    const cAttrB = geoBack.attributes.color;
    const bell = Math.sin(Math.PI * p);

    let shadowPivotXSum = 0;

    for (let iy = 0; iy <= segY; iy++) {{
      const vNorm = iy / segY; // 0 = top, 1 = bottom in PlaneGeometry
      const yBase = (0.5 - vNorm) * pageH;
      // Organic diagonal peel: clicked corner (top or bottom) leads ahead of opposite edge!
      const vLead = cornerLeadDir > 0 ? vNorm : (1 - vNorm);
      const pRow = Math.max(0, Math.min(1, p * 1.24 - (1 - vLead) * 0.24));
      const rowBell = Math.sin(Math.PI * pRow);

      // Rolling curl wave sweeps from outer fore-edge (u=1) across to spine (u=0)
      const halfW = 0.36;
      const rollCenter = (1 + halfW) - (1 + 2 * halfW) * pRow;

      let cx = 0;
      let cz = 0;
      let rowCrestX = 0;
      let rowMaxZ = -1;

      for (let ix = 0; ix <= segX; ix++) {{
        const u = ix / segX; // 0 at spine, 1 at outer fore-edge
        let theta = 0;

        if (ix > 0) {{
          const uMid = (ix - 0.5) / segX;
          const s = smoothstep01((uMid - (rollCenter - halfW)) / (2 * halfW));
          // Primary cylindrical curl from 0 -> PI, plus graceful downward settle arc as page lands on opposite side
          const downArc = 0.44 * rowBell * smoothstep01((s - 0.58) / 0.42);
          theta = s * Math.PI + downArc;

          let stepX = du * Math.cos(theta);
          let stepZ = du * Math.sin(theta);

          // Soft table floor constraint: once the outer edge swoops down to touch z=0, it glides flat!
          if (cz + stepZ < 0) {{
            stepZ = -cz;
            const rem = Math.sqrt(Math.max(0, du * du - stepZ * stepZ));
            stepX = Math.cos(theta) >= 0 ? rem : -rem;
            theta = Math.atan2(stepZ, stepX);
            if (theta < 0) theta += Math.PI * 2;
          }}

          cx += stepX;
          cz += stepZ;
        }} else {{
          const s0 = smoothstep01((0 - (rollCenter - halfW)) / (2 * halfW));
          theta = s0 * Math.PI;
        }}

        if (cz > rowMaxZ) {{
          rowMaxZ = cz;
          rowCrestX = cx;
        }}

        // Subtle organic vertical curl along the lifted bend (gives natural paper tension)
        const liftFactor = Math.min(1, cz / (pageW * 0.32));
        const yCurved = yBase + (vNorm - 0.5) * 14 * liftFactor * rowBell;

        // Map PlaneGeometry vertex index: ix=0 is always anchored at the spine!
        const meshIx = goingNext ? ix : (segX - ix);
        const vIdx = iy * (segX + 1) + meshIx;
        const worldX = spineX + (goingNext ? cx : -cx);

        posF.setXYZ(vIdx, worldX, yCurved, cz);
        posB.setXYZ(vIdx, worldX, yCurved, cz);

        // Real-time curved paper shading (1.0 exact match when flat, lush arch shading when curved!)
        // Surface normal in X-Z plane for front face: nx = -sin(theta) * dir, nz = cos(theta)
        const nx = (goingNext ? -Math.sin(theta) : Math.sin(theta));
        const nz = Math.cos(theta);
        const lightX = goingNext ? 0.45 : -0.45;
        const lightZ = 0.89;

        // Front face shading (visible when nz > 0, i.e., before the roll crest)
        const ndlF = Math.max(0, nx * lightX + nz * lightZ);
        const shadeF = 1 - rowBell * (0.34 * (1 - ndlF));
        const crestHiF = rowBell * Math.max(0, Math.sin(theta)) * 0.055;
        const gutterDim = u < 0.09 ? (0.86 + 0.14 * (u / 0.09)) : 1.0;
        const fLit = Math.min(1.06, (shadeF + crestHiF) * (1 - (1 - gutterDim) * (1 - rowBell * 0.4)));

        // Back face shading (visible when nz < 0, i.e., the newly revealed curling underside!)
        const ndlB = Math.max(0, (-nx) * lightX + (-nz) * lightZ);
        // Subtle warm shadow inside the inner bend of the curl so the curve pops in 3D!
        const innerFoldShadow = Math.max(0, Math.sin(theta)) * 0.16 * rowBell;
        const shadeB = 1 - rowBell * (0.30 * (1 - ndlB)) - innerFoldShadow;
        const bLit = Math.max(0.62, Math.min(1.05, shadeB * gutterDim));

        const tintMix = rowBell * 0.45;
        const rT = 1 + (warmTint[0] - 1) * tintMix;
        const gT = 1 + (warmTint[1] - 1) * tintMix;
        const bT = 1 + (warmTint[2] - 1) * tintMix;

        cAttrF.setXYZ(vIdx, Math.min(1, fLit * rT), Math.min(1, fLit * gT), Math.min(1, fLit * bT));
        cAttrB.setXYZ(vIdx, Math.min(1, bLit * rT), Math.min(1, bLit * gT), Math.min(1, bLit * bT));
      }}

      shadowPivotXSum += (spineX + (goingNext ? rowCrestX : -rowCrestX));
    }}

    posF.needsUpdate = true;
    posB.needsUpdate = true;
    cAttrF.needsUpdate = true;
    cAttrB.needsUpdate = true;

    // Update dynamic sweeping cast shadow tracking the ACTUAL curved paper crest!
    const avgCrestWorldX = shadowPivotXSum / (segY + 1);
    const crestPct = Math.max(0, Math.min(100, ((avgCrestWorldX + spreadW / 2) / spreadW) * 100));
    const shadowDir = goingNext ? 1 : -1;
    const trailPct = Math.max(0, Math.min(100, crestPct + shadowDir * 14));
    const leadPct = Math.max(0, Math.min(100, crestPct - shadowDir * 22));
    const lowP = Math.min(leadPct, trailPct);
    const highP = Math.max(leadPct, trailPct);

    const shadowAngle = goingNext
      ? (cornerLeadDir > 0 ? 81 : 99)
      : (cornerLeadDir > 0 ? 99 : 81);
    shadowEl.style.opacity = String((0.76 * bell).toFixed(3));
    shadowEl.style.background = `linear-gradient(${{shadowAngle}}deg, transparent ${{lowP.toFixed(1)}}%, rgba(14, 8, 3, 0.48) ${{crestPct.toFixed(1)}}%, transparent ${{highP.toFixed(1)}}%)`;

    // Fade out gently at end of single-page cover flip
    if (!isFullSpread) {{
      const alpha = p < 0.74 ? 1 : Math.max(0, 1 - (p - 0.74) / 0.26);
      matFront.opacity = alpha;
      matBack.opacity = alpha;
    }}
  }}

  function step(now) {{
    const raw = Math.min(1, (now - t0) / duration);
    // Smooth cosine ease-in-out so the corner peels immediately and rolls smoothly across the spread
    const eased = 0.5 - 0.5 * Math.cos(Math.PI * raw);
    const pClamped = Math.max(0, Math.min(1, raw >= 1 ? 1 : eased));

    deformLeaf(pClamped);
    flipRenderer.render(flipScene, flipCamera);

    if (raw < 1) {{
      flipRafId = requestAnimationFrame(step);
    }} else {{
      cancelActiveFlip();
    }}
  }}

  deformLeaf(0);
  flipRenderer.render(flipScene, flipCamera);
  flipRafId = requestAnimationFrame(step);
}}

async function renderCurrentSpread(turnDir = null) {{
  if (!activePdfDoc) return;
  cancelActiveFlip();
  const token = ++renderToken;
  const [pLeft, pRight] = getSpreadPages();

  const slotLeft = document.getElementById('slot-left');
  const slotRight = document.getElementById('slot-right');
  const pdfLeftEl = document.getElementById('pdf-left');
  const pdfRightEl = document.getElementById('pdf-right');
  const inkLeftEl = document.getElementById('ink-left');
  const inkRightEl = document.getElementById('ink-right');

  // Snapshot old pages BEFORE rendering new pages so we can physically flip them in 3D with ZERO flash!
  const prevWasSpread = !slotRight.classList.contains('hidden-slot') && pdfRightEl.width > 0;
  const oldLeftSnap = turnDir ? snapshotPageComposite(pdfLeftEl, inkLeftEl) : null;
  const oldRightSnap = (turnDir && prevWasSpread) ? snapshotPageComposite(pdfRightEl, inkRightEl) : null;

  const isSingle = !pRight;
  const desk = document.getElementById('reader-desk');
  const availH = Math.max(360, desk.clientHeight - 96);
  const availW = Math.max(300, desk.clientWidth - (window.innerWidth < 760 ? 28 : 136));
  const perPageW = isSingle ? availW : availW / 2;

  if (turnDir && oldLeftSnap) {{
    // Render incoming pages offscreen first so old spread NEVER flashes half-drawn before the 3D curl starts!
    const tmpLeft = document.createElement('canvas');
    const tmpRight = pRight ? document.createElement('canvas') : null;
    const tmpInkL = document.createElement('canvas');
    const tmpInkR = pRight ? document.createElement('canvas') : null;

    if (pRight) {{
      await Promise.all([
        renderPdfPage(pLeft, tmpLeft, tmpInkL, perPageW, availH, token),
        renderPdfPage(pRight, tmpRight, tmpInkR, perPageW, availH, token),
      ]);
    }} else {{
      await renderPdfPage(pLeft, tmpLeft, tmpInkL, perPageW, availH, token);
    }}
    if (token !== renderToken) return;

    // Synchronously swap new pages into live slots & launch 3D curved page turn in the exact same frame!
    slotLeft.className = 'page-slot ' + (isSingle ? 'single-page' : 'left-page');
    slotRight.className = 'page-slot right-page' + (isSingle ? ' hidden-slot' : '');

    copyRenderedPage(tmpLeft, tmpInkL, pdfLeftEl, inkLeftEl, pLeft);
    if (pRight && tmpRight) {{
      copyRenderedPage(tmpRight, tmpInkR, pdfRightEl, inkRightEl, pRight);
    }}

    const newLeftSnap = snapshotPageComposite(pdfLeftEl, inkLeftEl);
    const newRightSnap = !isSingle ? snapshotPageComposite(pdfRightEl, inkRightEl) : null;
    playPhysicalPageTurn(turnDir, prevWasSpread, !isSingle, oldLeftSnap, oldRightSnap, newLeftSnap, newRightSnap);
  }} else {{
    slotLeft.className = 'page-slot ' + (isSingle ? 'single-page' : 'left-page');
    slotRight.className = 'page-slot right-page' + (isSingle ? ' hidden-slot' : '');
    if (pRight) {{
      await Promise.all([
        renderPdfPage(pLeft, pdfLeftEl, inkLeftEl, perPageW, availH, token),
        renderPdfPage(pRight, pdfRightEl, inkRightEl, perPageW, availH, token),
      ]);
    }} else {{
      await renderPdfPage(pLeft, pdfLeftEl, inkLeftEl, perPageW, availH, token);
    }}
    if (token !== renderToken) return;
  }}

  // Update indicators & bookmark state
  const ind = pRight ? `Pág. ${{pLeft}}–${{pRight}} / ${{totalPages}}` : `Pág. ${{pLeft}} / ${{totalPages}}`;
  document.getElementById('page-indicator').textContent = ind;
  const atStart = pLeft <= 1;
  const atEnd = (pRight || pLeft) >= totalPages;
  document.getElementById('desk-prev').disabled = atStart;
  document.getElementById('desk-next').disabled = atEnd;
  const dkPrev = document.getElementById('dk-prev');
  const dkNext = document.getElementById('dk-next');
  if (dkPrev) dkPrev.disabled = atStart;
  if (dkNext) dkNext.disabled = atEnd;

  if (activeBook) {{
    localStorage.setItem('alenia_b3d_pg_' + activeBook.id, String(pLeft));
  }}
  updateBookmarkUi();
  highlightActiveThumb(pLeft, pRight);
}}

function copyRenderedPage(srcPdf, srcInk, dstPdf, dstInk, pageNum) {{
  dstPdf.width = srcPdf.width;
  dstPdf.height = srcPdf.height;
  dstPdf.style.width = srcPdf.style.width;
  dstPdf.style.height = srcPdf.style.height;
  dstPdf.getContext('2d').drawImage(srcPdf, 0, 0);
  dstInk.width = srcInk.width;
  dstInk.height = srcInk.height;
  dstInk.dataset.pageNum = String(pageNum);
  const ictx = dstInk.getContext('2d');
  ictx.clearRect(0, 0, dstInk.width, dstInk.height);
  ictx.drawImage(srcInk, 0, 0);
}}

async function renderPdfPage(pageNum, canvas, inkCanvas, maxW, maxH, token) {{
  const page = await activePdfDoc.getPage(pageNum);
  if (token !== renderToken) return;
  const vp1 = page.getViewport({{ scale: 1 }});
  const baseScale = Math.min(maxW / vp1.width, maxH / vp1.height) * zoomLevel;
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const vp = page.getViewport({{ scale: baseScale * dpr }});

  canvas.width = Math.floor(vp.width);
  canvas.height = Math.floor(vp.height);
  canvas.style.width = Math.floor(vp.width / dpr) + 'px';
  canvas.style.height = Math.floor(vp.height / dpr) + 'px';

  inkCanvas.width = canvas.width;
  inkCanvas.height = canvas.height;
  inkCanvas.dataset.pageNum = String(pageNum);

  const ctx = canvas.getContext('2d');
  ctx.fillStyle = '#fdfaf2';
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  await page.render({{ canvasContext: ctx, viewport: vp }}).promise;
  if (token !== renderToken) return;

  // Restore saved ink strokes for this book + page
  redrawInkLayer(inkCanvas, pageNum);
}}

function goNextPage() {{
  if (!activePdfDoc) return;
  const [pLeft, pRight] = getSpreadPages();
  const next = (pRight || pLeft) + 1;
  if (next <= totalPages) {{
    currentPage = next;
    renderCurrentSpread('next');
  }}
}}

function goPrevPage() {{
  if (!activePdfDoc) return;
  const [pLeft] = getSpreadPages();
  if (pLeft <= 1) return;
  if (!spreadMode) {{
    currentPage = pLeft - 1;
  }} else {{
    currentPage = pLeft <= 2 ? 1 : pLeft - 2;
  }}
  renderCurrentSpread('prev');
}}

function buildThumbsList() {{
  const list = document.getElementById('thumbs-list');
  let out = '';
  for (let i = 1; i <= totalPages; i++) {{
    const lbl = i === 1 ? '1 (Capa)' : `Pág. ${{i}}`;
    out += `<button type="button" class="page-jump-btn" data-jump-pg="${{i}}">${{lbl}}</button>`;
  }}
  list.innerHTML = out;
  list.querySelectorAll('[data-jump-pg]').forEach(btn => {{
    btn.addEventListener('click', () => {{
      currentPage = Number(btn.dataset.jumpPg);
      renderCurrentSpread();
      if (window.innerWidth < 900) document.getElementById('thumbs-drawer').classList.remove('open');
    }});
  }});
}}

function highlightActiveThumb(pL, pR) {{
  document.querySelectorAll('.page-jump-btn').forEach(b => {{
    const n = Number(b.dataset.jumpPg);
    b.classList.toggle('active', n === pL || n === pR);
  }});
}}

// =========================================================================
// BOOKMARKS & ANNOTATIONS (PERSISTED IN LOCALSTORAGE)
// =========================================================================
function bookmarkKey() {{
  return activeBook ? 'alenia_b3d_bm_' + activeBook.id : '';
}}

function updateBookmarkUi() {{
  if (!activeBook) return;
  const bms = JSON.parse(localStorage.getItem(bookmarkKey()) || '[]');
  const [pL, pR] = getSpreadPages();
  const isMarked = bms.includes(pL) || (pR && bms.includes(pR));
  document.getElementById('bookmark-ribbon').classList.toggle('active', Boolean(isMarked));
  document.getElementById('rb-bookmark').classList.toggle('active', Boolean(isMarked));
}}

function toggleBookmark() {{
  if (!activeBook) return;
  const key = bookmarkKey();
  const bms = new Set(JSON.parse(localStorage.getItem(key) || '[]'));
  const [pL] = getSpreadPages();
  if (bms.has(pL)) bms.delete(pL);
  else bms.add(pL);
  localStorage.setItem(key, JSON.stringify([...bms]));
  updateBookmarkUi();
}}

function inkStorageKey(pageNum) {{
  return activeBook ? `alenia_b3d_ink_${{activeBook.id}}_p${{pageNum}}` : '';
}}

function redrawInkLayer(inkCanvas, pageNum) {{
  const ctx = inkCanvas.getContext('2d');
  ctx.clearRect(0, 0, inkCanvas.width, inkCanvas.height);
  const raw = localStorage.getItem(inkStorageKey(pageNum));
  if (!raw) return;
  try {{
    const strokes = JSON.parse(raw);
    for (const st of strokes) {{
      if (!st.pts || st.pts.length < 2) continue;
      ctx.save();
      ctx.lineCap = 'round';
      ctx.lineJoin = 'round';
      if (st.tool === 'eraser') {{
        ctx.globalCompositeOperation = 'destination-out';
        ctx.lineWidth = inkCanvas.width * 0.03;
      }} else if (st.tool === 'highlight') {{
        ctx.globalAlpha = 0.32;
        ctx.strokeStyle = st.color;
        ctx.lineWidth = inkCanvas.width * 0.024;
      }} else {{
        ctx.globalAlpha = 0.9;
        ctx.strokeStyle = st.color;
        ctx.lineWidth = Math.max(2, inkCanvas.width * 0.004);
      }}
      ctx.beginPath();
      ctx.moveTo(st.pts[0][0] * inkCanvas.width, st.pts[0][1] * inkCanvas.height);
      for (let i = 1; i < st.pts.length; i++) {{
        ctx.lineTo(st.pts[i][0] * inkCanvas.width, st.pts[i][1] * inkCanvas.height);
      }}
      ctx.stroke();
      ctx.restore();
    }}
  }} catch {{}}
}}

function bindInkCanvas(inkCanvas) {{
  let drawing = false;
  let curStroke = null;
  const getNormPt = e => {{
    const r = inkCanvas.getBoundingClientRect();
    return [(e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height];
  }};
  inkCanvas.addEventListener('pointerdown', e => {{
    if (activeTool === 'read' || !activeBook) return;
    drawing = true;
    inkCanvas.setPointerCapture(e.pointerId);
    curStroke = {{ tool: activeTool, color: activeInkColor, pts: [getNormPt(e)] }};
  }});
  inkCanvas.addEventListener('pointermove', e => {{
    if (!drawing || !curStroke) return;
    curStroke.pts.push(getNormPt(e));
    const pg = Number(inkCanvas.dataset.pageNum || '1');
    const existing = JSON.parse(localStorage.getItem(inkStorageKey(pg)) || '[]');
    existing.push(curStroke);
    // Live draw preview
    const ctx = inkCanvas.getContext('2d');
    const pts = curStroke.pts;
    if (pts.length >= 2) {{
      ctx.save();
      ctx.lineCap = 'round';
      ctx.lineJoin = 'round';
      if (curStroke.tool === 'eraser') {{
        ctx.globalCompositeOperation = 'destination-out';
        ctx.lineWidth = inkCanvas.width * 0.03;
      }} else if (curStroke.tool === 'highlight') {{
        ctx.globalAlpha = 0.25;
        ctx.strokeStyle = curStroke.color;
        ctx.lineWidth = inkCanvas.width * 0.024;
      }} else {{
        ctx.globalAlpha = 0.9;
        ctx.strokeStyle = curStroke.color;
        ctx.lineWidth = Math.max(2, inkCanvas.width * 0.004);
      }}
      ctx.beginPath();
      ctx.moveTo(pts[pts.length - 2][0] * inkCanvas.width, pts[pts.length - 2][1] * inkCanvas.height);
      ctx.lineTo(pts[pts.length - 1][0] * inkCanvas.width, pts[pts.length - 1][1] * inkCanvas.height);
      ctx.stroke();
      ctx.restore();
    }}
  }});
  const finish = () => {{
    if (!drawing || !curStroke) return;
    drawing = false;
    const pg = Number(inkCanvas.dataset.pageNum || '1');
    const key = inkStorageKey(pg);
    const list = JSON.parse(localStorage.getItem(key) || '[]');
    list.push(curStroke);
    localStorage.setItem(key, JSON.stringify(list));
    redrawInkLayer(inkCanvas, pg);
    curStroke = null;
  }};
  inkCanvas.addEventListener('pointerup', finish);
  inkCanvas.addEventListener('pointercancel', finish);
}}

// =========================================================================
// IMPORT USER LOCAL PDFS (FILE PICKER & DRAG-AND-DROP)
// =========================================================================
async function handleLocalPdfFiles(fileList) {{
  const palette = ['#4b2840', '#243c4b', '#3a4a24', '#5c341d', '#2b2d42'];
  let lastAdded = null;
  for (const file of fileList) {{
    if (!file.name.toLowerCase().endsWith('.pdf')) continue;
    const buf = await file.arrayBuffer();
    const cleanName = file.name.replace(/\\.pdf$/i, '').replace(/[_-]+/g, ' ');
    const rec = {{
      id: 'local_' + Date.now() + '_' + Math.random().toString(36).slice(2, 6),
      num: 'LOCAL',
      short: cleanName.slice(0, 24),
      title: cleanName,
      subtitle: 'PDF pessoal salvo localmente no seu navegador',
      webUrl: '',
      cover: '',
      pdfUrl: '',
      hasPdf: true,
      pdfSize: (file.size / (1024 * 1024)).toFixed(1).replace('.', ',') + ' MB',
      cityCode: 'PDF LOCAL',
      spineColor: palette[allBooks.length % palette.length],
      goldColor: '#dfb563',
      pages: 20,
      localBuffer: buf,
    }};
    await saveUserBook(rec);
    allBooks.unshift(rec);
    lastAdded = rec;
  }}
  if (lastAdded) {{
    rebuildShelfMeshes();
    renderCatalogDrawer();
    openPdfReader(lastAdded);
  }}
}}

// =========================================================================
// UI EVENT WIRING & BOOTSTRAP
// =========================================================================
function toggleLightPopover() {{
  const pop = document.getElementById('light-popover');
  const open = pop.hidden;
  pop.hidden = !open;
  document.getElementById('btn-light').setAttribute('aria-expanded', String(open));
}}

document.getElementById('btn-light').addEventListener('click', toggleLightPopover);
document.getElementById('rb-light').addEventListener('click', toggleLightPopover);

document.querySelectorAll('[data-light-set]').forEach(btn => {{
  btn.addEventListener('click', () => {{
    currentLight = btn.dataset.lightSet;
    applyAtmosphere();
  }});
}});
document.querySelectorAll('[data-paper-set]').forEach(btn => {{
  btn.addEventListener('click', () => {{
    currentPaper = btn.dataset.paperSet;
    applyAtmosphere();
  }});
}});
document.getElementById('light-intensity').addEventListener('input', e => {{
  lightIntensityPct = Number(e.target.value);
  applyAtmosphere();
}});

// Close popover clicking outside
document.addEventListener('click', e => {{
  const pop = document.getElementById('light-popover');
  if (!pop.hidden && !pop.contains(e.target) && !e.target.closest('#btn-light') && !e.target.closest('#rb-light')) {{
    pop.hidden = true;
    document.getElementById('btn-light').setAttribute('aria-expanded', 'false');
  }}
}});

// Catalog drawer
document.getElementById('btn-catalog').addEventListener('click', () => {{
  document.getElementById('catalog-drawer').classList.toggle('open');
}});
document.getElementById('btn-close-catalog').addEventListener('click', () => {{
  document.getElementById('catalog-drawer').classList.remove('open');
}});
document.getElementById('catalog-search').addEventListener('input', e => {{
  renderCatalogDrawer(e.target.value);
}});

// Shelf filters & arrows
document.querySelectorAll('[data-shelf-filter]').forEach(btn => {{
  btn.addEventListener('click', () => {{
    document.querySelectorAll('[data-shelf-filter]').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    activeFilter = btn.dataset.shelfFilter;
    camTargetX = 0;
    rebuildShelfMeshes();
  }});
}});
document.getElementById('btn-pan-left').addEventListener('click', () => {{
  camTargetX = Math.max(camMinX, camTargetX - 2.6);
}});
document.getElementById('btn-pan-right').addEventListener('click', () => {{
  camTargetX = Math.min(camMaxX, camTargetX + 2.6);
}});
document.getElementById('btn-pan-center').addEventListener('click', () => {{
  camTargetX = 0;
}});

// Codex modal close
document.getElementById('btn-close-codex').addEventListener('click', () => {{
  document.getElementById('codex-modal').hidden = true;
}});
document.getElementById('cm-back-shelf').addEventListener('click', () => {{
  document.getElementById('codex-modal').hidden = true;
}});
document.getElementById('codex-modal').addEventListener('click', e => {{
  if (e.target.id === 'codex-modal') document.getElementById('codex-modal').hidden = true;
}});

// Reader controls
document.getElementById('rb-back').addEventListener('click', closePdfReader);
document.getElementById('desk-prev').addEventListener('click', goPrevPage);
document.getElementById('desk-next').addEventListener('click', goNextPage);
document.getElementById('dk-prev').addEventListener('click', goPrevPage);
document.getElementById('dk-next').addEventListener('click', goNextPage);

// Click directly on left/right book pages to turn pages (capturing click height so curl peels from that corner!)
document.getElementById('slot-right').addEventListener('click', e => {{
  if (activeTool !== 'read' || document.body.dataset.mode !== 'reader') return;
  const r = e.currentTarget.getBoundingClientRect();
  flipClickRelY = Math.max(0.1, Math.min(0.9, (e.clientY - r.top) / r.height));
  goNextPage();
}});
document.getElementById('slot-left').addEventListener('click', e => {{
  if (activeTool !== 'read' || document.body.dataset.mode !== 'reader') return;
  const r = e.currentTarget.getBoundingClientRect();
  flipClickRelY = Math.max(0.1, Math.min(0.9, (e.clientY - r.top) / r.height));
  const [, pRight] = getSpreadPages();
  if (pRight) {{
    goPrevPage();
  }} else {{
    const relX = (e.clientX - r.left) / r.width;
    if (relX < 0.35 && currentPage > 1) goPrevPage();
    else goNextPage();
  }}
}});
document.getElementById('rb-spread').addEventListener('click', () => {{
  spreadMode = !spreadMode;
  updateSpreadButton();
  renderCurrentSpread();
}});
document.getElementById('rb-bookmark').addEventListener('click', toggleBookmark);
document.getElementById('rb-thumbs').addEventListener('click', () => {{
  document.getElementById('thumbs-drawer').classList.toggle('open');
}});
document.getElementById('rb-close-thumbs').addEventListener('click', () => {{
  document.getElementById('thumbs-drawer').classList.remove('open');
}});
document.getElementById('dk-zoom-in').addEventListener('click', () => {{
  zoomLevel = Math.min(2.2, +(zoomLevel + 0.20).toFixed(2));
  updateZoomUi();
  renderCurrentSpread();
}});
document.getElementById('dk-zoom-out').addEventListener('click', () => {{
  zoomLevel = Math.max(0.65, +(zoomLevel - 0.20).toFixed(2));
  updateZoomUi();
  renderCurrentSpread();
}});
document.getElementById('zoom-indicator').addEventListener('click', () => {{
  if (zoomLevel === 1.0) return;
  zoomLevel = 1.0;
  updateZoomUi();
  renderCurrentSpread();
}});

// Tools & Ink swatches
document.querySelectorAll('[data-tool-set]').forEach(btn => {{
  btn.addEventListener('click', () => {{
    activeTool = btn.dataset.toolSet;
    document.body.dataset.tool = activeTool;
    document.querySelectorAll('[data-tool-set]').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
  }});
}});
document.querySelectorAll('.swatch').forEach(sw => {{
  sw.addEventListener('click', () => {{
    activeInkColor = sw.dataset.ink;
    document.querySelectorAll('.swatch').forEach(s => s.classList.remove('active'));
    sw.classList.add('active');
  }});
}});
document.getElementById('dk-clear-ink').addEventListener('click', () => {{
  if (!activeBook) return;
  const [pL, pR] = getSpreadPages();
  localStorage.removeItem(inkStorageKey(pL));
  redrawInkLayer(document.getElementById('ink-left'), pL);
  if (pR) {{
    localStorage.removeItem(inkStorageKey(pR));
    redrawInkLayer(document.getElementById('ink-right'), pR);
  }}
}});

bindInkCanvas(document.getElementById('ink-left'));
bindInkCanvas(document.getElementById('ink-right'));

// Keyboard shortcuts
window.addEventListener('keydown', e => {{
  if (e.key === 'Escape') {{
    if (!document.getElementById('codex-modal').hidden) {{
      document.getElementById('codex-modal').hidden = true;
    }} else if (document.body.dataset.mode === 'reader') {{
      closePdfReader();
    }}
  }} else if (document.body.dataset.mode === 'reader') {{
    if (e.key === 'ArrowRight' || e.key === 'PageDown') goNextPage();
    else if (e.key === 'ArrowLeft' || e.key === 'PageUp') goPrevPage();
  }}
}});

// Touch swipe on reading desk
let swipeX = 0;
document.getElementById('reader-desk').addEventListener('touchstart', e => {{
  if (activeTool !== 'read') return;
  swipeX = e.touches[0].clientX;
}}, {{ passive: true }});
document.getElementById('reader-desk').addEventListener('touchend', e => {{
  if (activeTool !== 'read') return;
  const dx = e.changedTouches[0].clientX - swipeX;
  if (dx < -55) goNextPage();
  else if (dx > 55) goPrevPage();
}}, {{ passive: true }});

// Add local PDF button & Drag-and-Drop
document.getElementById('btn-add-pdf').addEventListener('click', () => {{
  document.getElementById('pdf-file-input').click();
}});
document.getElementById('pdf-file-input').addEventListener('change', e => {{
  if (e.target.files?.length) handleLocalPdfFiles(e.target.files);
  e.target.value = '';
}});
window.addEventListener('dragover', e => {{
  e.preventDefault();
  document.getElementById('drop-overlay').hidden = false;
}});
window.addEventListener('dragleave', e => {{
  if (e.relatedTarget === null) document.getElementById('drop-overlay').hidden = true;
}});
window.addEventListener('drop', e => {{
  e.preventDefault();
  document.getElementById('drop-overlay').hidden = true;
  if (e.dataTransfer?.files?.length) handleLocalPdfFiles(e.dataTransfer.files);
}});

// Re-render spread on window resize
let resizeTimer = null;
window.addEventListener('resize', () => {{
  if (document.body.dataset.mode !== 'reader') return;
  clearTimeout(resizeTimer);
  resizeTimer = setTimeout(() => {{
    if (window.innerWidth < 800 && spreadMode) {{
      spreadMode = false;
      updateSpreadButton();
    }}
    renderCurrentSpread();
  }}, 180);
}});

// BOOT
(async function boot() {{
  const savedLocal = await loadUserBooks();
  if (savedLocal.length) {{
    allBooks = [...savedLocal, ...BUILTIN_CATALOG];
  }}
  applyAtmosphere();
  renderCatalogDrawer();
  initThreeShelf();

  // Optional deep link ?book=24_guia_de_altavanne_html
  const params = new URLSearchParams(window.location.search);
  const reqBook = params.get('book');
  if (reqBook) {{
    const found = allBooks.find(b => b.id === reqBook || b.webUrl === reqBook);
    if (found) selectBook(found);
  }}
}})();
</script>
</body>
</html>
"""

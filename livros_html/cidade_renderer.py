#!/usr/bin/env python3
"""
Renderizador Editorial Reutilizável de Guias Urbanos — Alenia RPG
- Projetado para o Tomo XX (Guia Urbano de Yõketsu — Feudo L05) e futuras cidades canônicas
- Dossiê de Abertura & Ficha Rápida + botão de download do PDF oficial da cidade
- Mapa Urbano clicável em Lightbox + legenda dos distritos
- Explorador interativo de Ruas com filtro por distrito + Rolador 1d6 ao vivo
- Cartões dos Marcos & Locais de Interesse preservando hiperlinks do Códice
- Cartões de Personalidades com retrato lateral (Lightbox) e ficha d20 auditada
- Galeria Tática dos Battlemaps (16:9) com Lightbox, botão de download p/ Firecast e grade de Zonas A–F
- Caderno Reservado ao Mestre criptografado em AES-256-GCM (zero vazamento antes da senha)
- 100% compatível com Modo Vigília (escuro) e Modo Pergaminho (claro)
"""
import html
import os
import re
import unicodedata


def _norm_txt(s: str) -> str:
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def _rewrite_city_img_path(src_raw: str) -> str:
    s = (src_raw or "").strip().replace("\\", "/")
    if s.startswith("ilustracoes/"):
        return "assets/" + s.split("/", 1)[1]
    if s.startswith("cidades/"):
        return "assets/" + s
    if s.startswith("capas/"):
        return "assets/" + s.split("/", 1)[1]
    return s


CIDADE_CSS = r"""
/* ==========================================================================
   GUIAS URBANOS OFICIAIS DE ALENIA (REUTILIZÁVEL — TOMO XX YÕKETSU E FUTURAS CIDADES)
   Compatível nativamente com Modo Vigília (escuro) e Modo Pergaminho (claro)
   ========================================================================== */
.city-hero {
    display: grid;
    grid-template-columns: minmax(260px, 420px) minmax(0, 1fr);
    gap: 24px;
    align-items: center;
    padding: 24px 26px;
    margin-bottom: 24px;
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border-strong);
    border-radius: 10px;
    box-shadow: var(--site-shadow-sm);
}
.city-hero-cover {
    margin: 0;
    padding: 7px;
    background: var(--site-surface-2);
    border: 1px solid var(--site-border-strong);
    border-radius: 8px;
}
.city-hero-cover img {
    display: block;
    width: 100%;
    aspect-ratio: 16 / 9;
    object-fit: cover;
    border-radius: 5px;
    cursor: zoom-in;
}
.city-hero-cover figcaption {
    margin-top: 7px;
    text-align: center;
    font-family: var(--font-ui);
    font-size: 11.5px;
    color: var(--site-text-muted);
}
.city-kicker {
    font-family: var(--font-display);
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--site-gold-strong);
    margin-bottom: 6px;
}
html[data-theme="pergaminho"] .city-kicker { color: var(--site-crimson); }
.city-title {
    font-family: var(--font-display) !important;
    font-size: clamp(1.7rem, 2.9vw, 2.45rem) !important;
    line-height: 1.14 !important;
    color: var(--site-heading) !important;
    margin: 0 0 8px 0 !important;
    padding: 0 !important;
    border: none !important;
}
.city-sub {
    font-family: var(--font-ui);
    font-size: 14.5px;
    line-height: 1.48;
    color: var(--site-text-muted);
    margin: 0 0 12px 0;
}
.city-epigraph {
    font-family: var(--font-prose);
    font-style: italic;
    font-size: 15.2px;
    line-height: 1.5;
    color: var(--site-text);
    margin: 0 0 14px 0;
    padding: 9px 14px;
    border-left: 3px solid var(--site-gold);
    background: var(--site-surface);
    border-radius: 0 6px 6px 0;
}
.city-epigraph-attr {
    display: block;
    margin-top: 5px;
    font-style: normal;
    font-family: var(--font-ui);
    font-size: 12.5px;
    color: var(--site-text-muted);
}
.city-stats {
    display: flex;
    flex-wrap: wrap;
    gap: 7px;
    margin-bottom: 14px;
}
.city-pill {
    font-family: var(--font-ui);
    font-size: 12px;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 5px;
    background: var(--site-surface-2);
    border: 1px solid var(--site-border);
    color: var(--site-heading);
    font-variant-numeric: tabular-nums;
}
.city-hero-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    align-items: center;
}
.city-btn-primary,
.city-btn-secondary {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 9px 15px;
    border-radius: 6px;
    font-family: var(--font-ui);
    font-size: 13px;
    font-weight: 600;
    text-decoration: none !important;
    cursor: pointer;
    transition: background-color 0.15s ease, border-color 0.15s ease, transform 0.12s ease;
}
.city-btn-primary {
    background: var(--site-crimson);
    border: 1px solid var(--site-gold);
    color: #fbf5e6 !important;
}
.city-btn-primary:hover {
    background: #b1322e;
    transform: translateY(-1px);
}
.city-btn-secondary {
    background: var(--site-surface-2);
    border: 1px solid var(--site-border-strong);
    color: var(--site-heading) !important;
}
.city-btn-secondary:hover {
    border-color: var(--site-gold);
    background: var(--site-surface-hover);
}

/* FICHA RÁPIDA DE ABERTURA */
.city-dossier-box {
    margin: 0 0 28px 0;
    padding: 20px 22px;
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border-strong);
    border-radius: 10px;
    box-shadow: var(--site-shadow-sm);
}
.city-dossier-head {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding-bottom: 10px;
    margin-bottom: 14px;
    border-bottom: 1px solid var(--site-border);
}
.city-dossier-head h2 {
    margin: 0 !important;
    padding: 0 !important;
    border: none !important;
    font-size: 1.35rem !important;
}
.city-dossier-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
}
.city-meta-item {
    background: var(--site-surface);
    border: 1px solid var(--site-border);
    border-left: 3px solid var(--site-gold);
    border-radius: 7px;
    padding: 11px 14px;
}
.city-meta-item.is-wide {
    grid-column: 1 / -1;
}
.city-meta-label {
    font-family: var(--font-display);
    font-size: 11.5px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--site-gold-strong);
    margin-bottom: 4px;
}
html[data-theme="pergaminho"] .city-meta-label { color: var(--site-crimson); }
.city-meta-val {
    font-family: var(--font-prose);
    font-size: 15.2px;
    line-height: 1.52;
    color: var(--site-text);
}

/* SEÇÕES PRINCIPAIS */
.city-section {
    margin: 0 0 32px 0;
    padding: 22px 24px 26px;
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border-strong);
    border-radius: 10px;
    scroll-margin-top: 84px;
}
.city-section > h2:first-child,
.city-section-head h2 {
    margin-top: 0 !important;
}
.city-section-head {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    justify-content: space-between;
    gap: 10px;
    padding-bottom: 10px;
    margin-bottom: 16px;
    border-bottom: 1px solid var(--site-border);
}
.city-section-head h2 {
    margin: 0 !important;
    padding: 0 !important;
    border: none !important;
}
.city-section-badge {
    font-family: var(--font-ui);
    font-size: 12px;
    font-weight: 600;
    padding: 3px 10px;
    border-radius: 5px;
    background: var(--site-surface-2);
    border: 1px solid var(--site-border);
    color: var(--site-gold-strong);
}
html[data-theme="pergaminho"] .city-section-badge { color: var(--site-crimson); }

/* MAPA URBANO EM DESTAQUE + LEGENDA DOS 5 DISTRITOS */
.city-map-figure {
    margin: 0 0 18px 0;
    padding: 10px;
    background: var(--site-surface);
    border: 1px solid var(--site-border-strong);
    border-radius: 9px;
}
.city-map-figure img {
    display: block;
    width: 100%;
    aspect-ratio: 16 / 9;
    object-fit: cover;
    border-radius: 6px;
    cursor: zoom-in;
}
.city-map-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-top: 9px;
    padding: 0 4px;
}
.city-map-caption {
    font-family: var(--font-ui);
    font-size: 12.8px;
    color: var(--site-text-muted);
}
.city-districts-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 12px;
    margin: 16px 0 24px;
}
.city-district-card {
    background: var(--site-surface);
    border: 1px solid var(--site-border);
    border-top: 3px solid #2b5b7a;
    border-radius: 8px;
    padding: 13px 15px;
}
html[data-theme="pergaminho"] .city-district-card {
    border-top-color: #1f4866;
}
.city-district-top {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 6px;
}
.city-num-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 24px;
    height: 24px;
    padding: 0 6px;
    border-radius: 5px;
    background: var(--site-crimson);
    border: 1px solid var(--site-gold);
    color: #fbf5e6;
    font-family: var(--font-display);
    font-size: 11.5px;
    font-weight: 700;
    flex-shrink: 0;
}
.city-district-name {
    font-family: var(--font-display);
    font-size: 14px;
    font-weight: 700;
    color: var(--site-heading);
    line-height: 1.25;
}
.city-district-desc {
    font-size: 14.5px;
    line-height: 1.5;
    color: var(--site-text);
    margin: 0;
}

/* EXPLORADOR DE RUAS + FILTROS POR DISTRITO */
.city-toolbar {
    background: var(--site-surface);
    border: 1px solid var(--site-border-strong);
    border-radius: 9px;
    padding: 13px 15px;
    margin: 14px 0 18px;
    display: flex;
    flex-direction: column;
    gap: 10px;
}
.city-toolbar-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 7px;
}
.city-toolbar-label {
    font-family: var(--font-display);
    font-size: 11.5px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--site-gold-strong);
    min-width: 72px;
}
html[data-theme="pergaminho"] .city-toolbar-label { color: var(--site-crimson); }
.city-chip {
    height: 31px;
    padding: 0 11px;
    border-radius: 6px;
    border: 1px solid var(--site-border);
    background: var(--site-bg-elev);
    color: var(--site-text-muted);
    font-family: var(--font-ui);
    font-size: 12.5px;
    font-weight: 500;
    cursor: pointer;
    transition: background-color 0.14s ease, border-color 0.14s ease, color 0.14s ease;
}
.city-chip:hover {
    border-color: var(--site-gold);
    color: var(--site-heading);
    background: var(--site-surface-hover);
}
.city-chip.active {
    background: var(--site-crimson);
    border-color: var(--site-gold);
    color: #fbf5e6;
    font-weight: 600;
}
.city-search-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
    padding-top: 8px;
    border-top: 1px solid var(--site-border);
}
.city-search-input {
    flex: 1 1 220px;
    height: 35px;
    padding: 0 12px;
    border-radius: 6px;
    border: 1px solid var(--site-border);
    background: var(--site-bg-elev);
    color: var(--site-text);
    font-family: var(--font-ui);
    font-size: 13.5px;
}
.city-count {
    font-family: var(--font-ui);
    font-size: 12.5px;
    color: var(--site-text-muted);
    font-variant-numeric: tabular-nums;
}

.city-streets-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 14px;
    margin-bottom: 24px;
}
.city-street-card {
    background: var(--site-surface);
    border: 1px solid var(--site-border);
    border-radius: 8px;
    padding: 15px 17px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    scroll-margin-top: 88px;
}
.city-street-head {
    display: flex;
    flex-wrap: wrap;
    align-items: flex-start;
    justify-content: space-between;
    gap: 8px;
    padding-bottom: 7px;
    border-bottom: 1px solid var(--site-border);
}
.city-street-head h4 {
    margin: 0 !important;
    font-family: var(--font-display);
    font-size: 1.02rem;
    line-height: 1.28;
    color: var(--site-heading);
}
.city-district-tag {
    font-family: var(--font-ui);
    font-size: 11px;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 4px;
    background: var(--site-surface-2);
    border: 1px solid var(--site-border);
    color: var(--site-gold-strong);
    white-space: nowrap;
}
html[data-theme="pergaminho"] .city-district-tag { color: #1f4866; }
.city-street-body p {
    margin: 0 0 8px 0;
    font-size: 15px;
    line-height: 1.54;
}
.city-street-body blockquote {
    margin: 4px 0 0 0;
    padding: 9px 12px;
    font-size: 14.3px;
    line-height: 1.48;
    background: var(--site-surface-2);
    border-left: 3px solid var(--site-gold);
    border-radius: 0 6px 6px 0;
}

/* ROLADOR 1D6 AO VIVO */
.city-roller-panel {
    margin: 22px 0 18px;
    padding: 18px 20px;
    background: var(--site-surface);
    border: 1px solid var(--site-border-strong);
    border-radius: 9px;
}
.city-roller-head {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 12px;
}
.city-roller-head h3 {
    margin: 0 !important;
}
.city-roll-btn {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 9px 16px;
    border-radius: 6px;
    background: var(--site-crimson);
    border: 1px solid var(--site-gold);
    color: #fbf5e6;
    font-family: var(--font-display);
    font-size: 12.5px;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    cursor: pointer;
    transition: transform 0.12s ease, background-color 0.15s ease;
}
.city-roll-btn:hover {
    background: #b1322e;
    transform: translateY(-1px);
}
.city-roll-result {
    display: none;
    margin: 0 0 14px 0;
    padding: 14px 16px;
    background: var(--site-surface-2);
    border: 1px solid var(--site-gold);
    border-left: 4px solid var(--site-crimson);
    border-radius: 7px;
}
.city-roll-result.visible { display: block; }
.city-roll-result-top {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 6px;
}
.city-die-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 44px;
    height: 30px;
    padding: 0 10px;
    border-radius: 5px;
    background: var(--site-crimson);
    border: 1px solid var(--site-gold);
    color: #fbf5e6;
    font-family: var(--font-display);
    font-size: 13px;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
}
.city-roll-hook {
    margin-top: 8px;
    padding-top: 7px;
    border-top: 1px dashed var(--site-border-strong);
    font-size: 14.5px;
    color: var(--site-text-muted);
}
.city-events-table tbody tr {
    cursor: pointer;
    transition: background-color 0.16s ease;
}
.city-events-table tbody tr.is-rolled {
    background: var(--site-crimson-bg) !important;
    outline: 1px solid var(--site-gold);
}

/* CARTÕES DOS 10 MARCOS & LOCAIS DE INTERESSE */
.city-landmarks-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 16px;
}
.city-landmark-card {
    background: var(--site-surface);
    border: 1px solid var(--site-border);
    border-radius: 9px;
    padding: 16px 18px;
    scroll-margin-top: 88px;
    display: flex;
    flex-direction: column;
    gap: 8px;
}
.city-landmark-head {
    display: flex;
    flex-wrap: wrap;
    align-items: flex-start;
    justify-content: space-between;
    gap: 8px;
    padding-bottom: 8px;
    border-bottom: 1px solid var(--site-border);
}
.city-landmark-head h3 {
    margin: 0 !important;
    font-size: 1.12rem !important;
    line-height: 1.3;
    flex: 1 1 200px;
}
.city-landmark-body p {
    margin: 0 0 8px 0;
    font-size: 15.2px;
    line-height: 1.55;
}
.city-landmark-body blockquote {
    margin: 6px 0 0 0;
    padding: 10px 13px;
    font-size: 14.4px;
    line-height: 1.5;
    background: var(--site-surface-2);
    border-left: 3px solid var(--site-gold);
    border-radius: 0 6px 6px 0;
}

/* CARTÕES DAS PERSONALIDADES + RETRATO + FICHA D20 */
.city-npc-stack {
    display: flex;
    flex-direction: column;
    gap: 22px;
    margin-bottom: 24px;
}
.city-npc-card {
    background: var(--site-surface);
    border: 1px solid var(--site-border-strong);
    border-radius: 10px;
    padding: 20px 22px;
    scroll-margin-top: 88px;
}
.city-npc-top {
    display: grid;
    grid-template-columns: 215px minmax(0, 1fr);
    gap: 22px;
    align-items: start;
    margin-bottom: 16px;
}
.city-npc-portrait {
    margin: 0;
    padding: 6px;
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border-strong);
    border-radius: 8px;
}
.city-npc-portrait img {
    display: block;
    width: 100%;
    aspect-ratio: 3 / 4;
    object-fit: cover;
    border-radius: 5px;
    cursor: zoom-in;
}
.city-npc-portrait figcaption {
    margin-top: 6px;
    text-align: center;
    font-family: var(--font-ui);
    font-size: 11.5px;
    color: var(--site-text-muted);
}
.city-npc-info h3 {
    margin: 0 0 10px 0 !important;
    padding-bottom: 8px;
    border-bottom: 1px solid var(--site-border);
    font-size: 1.32rem !important;
}
.city-npc-info ul {
    margin: 0;
    padding-left: 18px;
}
.city-npc-info li {
    margin-bottom: 7px;
    font-size: 15.2px;
    line-height: 1.54;
}
.city-statblock {
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border-strong);
    border-top: 3px solid var(--site-crimson);
    border-radius: 8px;
    padding: 15px 18px;
    font-variant-numeric: tabular-nums;
}
.city-statblock h4 {
    margin: 0 0 6px 0 !important;
    font-family: var(--font-display);
    font-size: 1.05rem;
    color: var(--site-gold-strong);
}
html[data-theme="pergaminho"] .city-statblock h4 {
    color: var(--site-crimson);
}
.city-statblock p {
    margin: 0 0 8px 0;
    font-size: 14.5px;
    color: var(--site-text-muted);
}
.city-statblock ul {
    margin: 0;
    padding-left: 18px;
}
.city-statblock li {
    margin-bottom: 5px;
    font-size: 14.6px;
    line-height: 1.5;
    color: var(--site-text);
}

/* GALERIA TÁTICA DOS 3 BATTLEMAPS (16:9 + DOWNLOAD FIRECAST + ZONAS A-F) */
.city-bm-stack {
    display: flex;
    flex-direction: column;
    gap: 28px;
}
.city-bm-card {
    background: var(--site-surface);
    border: 1px solid var(--site-border-strong);
    border-radius: 10px;
    padding: 20px 22px 22px;
    scroll-margin-top: 88px;
}
.city-bm-head {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding-bottom: 12px;
    margin-bottom: 14px;
    border-bottom: 1px solid var(--site-border);
}
.city-bm-title-wrap {
    display: flex;
    align-items: center;
    gap: 10px;
    flex: 1 1 320px;
}
.city-bm-code {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 4px 10px;
    border-radius: 5px;
    background: #1f4866;
    border: 1px solid var(--site-gold);
    color: #fbf5e6;
    font-family: var(--font-display);
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 0.06em;
    flex-shrink: 0;
}
.city-bm-head h3 {
    margin: 0 !important;
    font-size: 1.24rem !important;
    line-height: 1.25;
}
.city-bm-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}
.city-bm-stage {
    margin: 0 0 14px 0;
    padding: 8px;
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border-strong);
    border-radius: 8px;
}
.city-bm-stage img {
    display: block;
    width: 100%;
    aspect-ratio: 16 / 9;
    object-fit: cover;
    border-radius: 5px;
    cursor: zoom-in;
}
.city-bm-meta {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 9px;
    margin-bottom: 16px;
}
.city-bm-meta-chip {
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border);
    border-radius: 6px;
    padding: 8px 11px;
    font-size: 13.8px;
    line-height: 1.42;
}
.city-zones-title,
.city-scen-title {
    font-family: var(--font-display);
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--site-gold-strong);
    margin: 14px 0 10px 0;
}
html[data-theme="pergaminho"] .city-zones-title,
html[data-theme="pergaminho"] .city-scen-title {
    color: var(--site-crimson);
}
.city-zones-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 11px;
}
.city-zone-card {
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border);
    border-radius: 7px;
    padding: 11px 13px;
}
.city-zone-head {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 5px;
}
.city-zone-letter {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background: var(--site-crimson);
    border: 1px solid var(--site-gold);
    color: #fbf5e6;
    font-family: var(--font-display);
    font-size: 11.5px;
    font-weight: 800;
    flex-shrink: 0;
}
.city-zone-name {
    font-family: var(--font-display);
    font-size: 13.4px;
    font-weight: 700;
    color: var(--site-heading);
    line-height: 1.25;
}
.city-zone-desc {
    font-size: 14.2px;
    line-height: 1.48;
    color: var(--site-text);
    margin: 0;
}
.city-scenarios-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
}
.city-scenario-card {
    background: var(--site-surface-2);
    border: 1px solid var(--site-border);
    border-left: 3px solid var(--site-gold);
    border-radius: 0 7px 7px 0;
    padding: 11px 14px;
    font-size: 14.3px;
    line-height: 1.5;
}

@media (max-width: 900px) {
    .city-hero,
    .city-dossier-grid,
    .city-streets-grid,
    .city-landmarks-grid,
    .city-zones-grid,
    .city-scenarios-grid {
        grid-template-columns: 1fr;
    }
    .city-npc-top {
        grid-template-columns: 1fr;
    }
    .city-npc-portrait {
        max-width: 220px;
    }
}
@media (max-width: 640px) {
    .city-hero,
    .city-dossier-box,
    .city-section,
    .city-npc-card,
    .city-bm-card {
        padding: 15px 14px 18px;
    }
}
"""


CIDADE_JS = r"""
(() => {
    function initCityGuide() {
        const root = document.getElementById('city-guide-root');
        if (!root) return;

        // 1. Explorador de Ruas com filtro por distrito + busca
        const streetCards = Array.from(root.querySelectorAll('.city-street-card'));
        const chips = Array.from(root.querySelectorAll('.city-chip-district'));
        const searchInput = document.getElementById('city-street-search');
        const countEl = document.getElementById('city-street-count');
        let activeDistrict = 'all';

        function applyStreetFilters() {
            const q = (searchInput && searchInput.value ? searchInput.value : '').trim().toLowerCase();
            let visible = 0;
            streetCards.forEach(card => {
                const dist = card.dataset.district || '';
                const matchD = (activeDistrict === 'all' || dist.includes(activeDistrict));
                const matchQ = !q || card.textContent.toLowerCase().includes(q);
                const show = matchD && matchQ;
                card.style.display = show ? '' : 'none';
                if (show) visible++;
            });
            if (countEl) {
                countEl.textContent = `Exibindo ${visible} de ${streetCards.length} ruas e passagens`;
            }
        }

        chips.forEach(btn => {
            btn.addEventListener('click', () => {
                activeDistrict = btn.dataset.district || 'all';
                chips.forEach(b => b.classList.toggle('active', b === btn));
                applyStreetFilters();
            });
        });
        if (searchInput) {
            searchInput.addEventListener('input', applyStreetFilters);
        }
        applyStreetFilters();

        // 2. Rolador 1d6 ao Vivo para Eventos de Rua
        const rollBtn = document.getElementById('city-roll-1d6');
        const rollBox = document.getElementById('city-roll-result');
        const rollDieEl = document.getElementById('city-roll-die');
        const rollTitleEl = document.getElementById('city-roll-title');
        const rollDescEl = document.getElementById('city-roll-desc');
        const rollHookEl = document.getElementById('city-roll-hook');
        const eventRows = Array.from(root.querySelectorAll('.city-events-table tbody tr[data-roll]'));

        function selectEventRow(rollNum) {
            let targetRow = null;
            eventRows.forEach(tr => {
                const isMatch = Number(tr.dataset.roll) === rollNum;
                tr.classList.toggle('is-rolled', isMatch);
                if (isMatch) targetRow = tr;
            });
            if (!targetRow || !rollBox) return;
            const cells = targetRow.querySelectorAll('td');
            const sceneHtml = cells[1] ? cells[1].innerHTML : '';
            const hookHtml = cells[2] ? cells[2].innerHTML : '';
            if (rollDieEl) rollDieEl.textContent = `1d6 = ${rollNum}`;
            if (rollTitleEl) rollTitleEl.textContent = targetRow.dataset.title || `Evento #${rollNum}`;
            if (rollDescEl) rollDescEl.innerHTML = sceneHtml;
            if (rollHookEl) rollHookEl.innerHTML = `<strong>Teste-Chave &amp; Gancho:</strong> ${hookHtml}`;
            rollBox.classList.add('visible');
        }

        if (rollBtn && eventRows.length > 0) {
            rollBtn.addEventListener('click', () => {
                const roll = Math.floor(Math.random() * eventRows.length) + 1;
                selectEventRow(roll);
            });
            eventRows.forEach(tr => {
                tr.addEventListener('click', () => {
                    const num = Number(tr.dataset.roll);
                    if (num) selectEventRow(num);
                });
            });
        }

        // 3. Botões de ampliar no Lightbox universal
        root.querySelectorAll('.js-city-zoom-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const src = btn.dataset.src;
                const alt = btn.dataset.alt || 'Mapa ampliado';
                if (src && window.aleniaOpenLightbox) {
                    window.aleniaOpenLightbox(src, alt);
                }
            });
        });

        // 4. Garantir que âncoras internas destravem filtros ocultos
        window.aleniaRevealAnchor = function(anchorId) {
            const target = document.getElementById(anchorId);
            if (!target) return;
            const hiddenStreet = target.closest('.city-street-card');
            if (hiddenStreet && hiddenStreet.style.display === 'none') {
                activeDistrict = 'all';
                if (searchInput) searchInput.value = '';
                chips.forEach(b => b.classList.toggle('active', b.dataset.district === 'all'));
                applyStreetFilters();
            }
        };
    }

    document.addEventListener('DOMContentLoaded', initCityGuide);
})();
"""


def _parse_md_table(lines: list) -> tuple[list[str], list[list[str]]]:
    """Parse a markdown table block into (headers, rows)."""
    def split_row(r: str) -> list[str]:
        r = r.strip()
        if r.startswith("|"):
            r = r[1:]
        if r.endswith("|"):
            r = r[:-1]
        return [c.strip() for c in r.split("|")]

    tbl_lines = [ln for ln in lines if "|" in ln and ln.strip()]
    if len(tbl_lines) < 3:
        return [], []
    headers = split_row(tbl_lines[0])
    rows = [split_row(r) for r in tbl_lines[2:]]
    return headers, rows


def _extract_city_intro_and_meta(header_md: str):
    """Extract subtitle, epigraph, attribution, and Ficha Rápida table from the intro block before ## I."""
    lines = header_md.splitlines()
    subtitle = ""
    epigraph_lines = []
    epigraph_attr = ""
    table_lines = []
    ficha_heading = "Ficha Rápida"

    for ln in lines:
        s = ln.strip()
        if not s or s.startswith("# ") or re.match(r"^---+$", s):
            continue
        if s.startswith("### "):
            ficha_heading = s.lstrip("#").strip()
            continue
        if s.startswith(">"):
            q = re.sub(r"^>\s?", "", s).strip()
            if q.startswith("—") or q.startswith("–") or q.startswith("- "):
                epigraph_attr = q
            else:
                epigraph_lines.append(q)
            continue
        if "|" in s:
            table_lines.append(s)
            continue
        if not subtitle and s.startswith("*") and s.endswith("*"):
            subtitle = s.strip("*").strip()

    _, meta_rows = _parse_md_table(table_lines)
    return {
        "subtitle": subtitle,
        "epigraph": " ".join(epigraph_lines).strip("*").strip(),
        "epigraph_attr": epigraph_attr,
        "ficha_heading": ficha_heading,
        "meta_rows": meta_rows,
    }


def _district_slug_from_label(label: str, districts: list[dict]) -> str:
    """Match a street's district subtitle to one or more canonical district slugs."""
    norm_lbl = _norm_txt(label)
    matched = []
    for d in districts:
        # Match by main keywords of the district name
        tokens = [t for t in _norm_txt(d["short"]).split() if len(t) >= 4 and t not in ("das", "dos", "para", "pela")]
        if any(tok in norm_lbl for tok in tokens):
            matched.append(d["slug"])
    if not matched:
        return "outros"
    return " ".join(matched)


def _render_chapter_ii(sec_md: str, helpers: dict, slugify, toc_items: list) -> str:
    md_to_html = helpers["md_to_html"]
    inline_md = helpers["inline_md"]
    icons = helpers.get("icons", {})

    lines = sec_md.splitlines()
    h2_title = lines[0].lstrip("#").strip()
    h2_plain = re.sub(r"\*+|`", "", h2_title)
    h2_id = slugify(h2_plain)
    toc_items.append((2, h2_plain, h2_id))

    body_md = "\n".join(lines[1:]).strip()
    sub_sections = re.split(r"(?m)^(?=### )", body_md)
    top_chunk = sub_sections[0].strip()

    # Extract urban map image, intro paragraph, and 5 numbered districts
    map_src = ""
    map_alt = "Mapa Urbano"
    intro_paras = []
    districts = []

    for ln in top_chunk.splitlines():
        s = ln.strip()
        if not s or re.match(r"^---+$", s):
            continue
        m_img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", s)
        if m_img:
            map_alt = m_img.group(1).strip() or "Mapa Urbano"
            map_src = _rewrite_city_img_path(m_img.group(2).strip())
            continue
        m_dist = re.match(r"^(\d+)\.\s+\*\*(.+?)\*\*:\s*(.*)$", s)
        if m_dist:
            num = m_dist.group(1)
            raw_name = m_dist.group(2).strip()
            desc = m_dist.group(3).strip()
            clean_name = re.sub(r"\*+", "", raw_name).strip()
            short_name = re.sub(r"\s*\([^)]*\)\s*", "", clean_name).strip()
            short_chip = short_name.split("&")[0].strip()
            districts.append({
                "num": num,
                "name": raw_name,
                "clean": clean_name,
                "short": short_chip,
                "slug": _norm_txt(short_chip).replace(" ", "-"),
                "desc": desc,
            })
            continue
        intro_paras.append(s)

    zoom_ico = icons.get("zoom", "")
    map_html = ""
    if map_src:
        map_html = f"""
        <figure class="city-map-figure">
            <img class="js-zoomable-img" src="{html.escape(map_src, quote=True)}" alt="{html.escape(map_alt)}" decoding="async"/>
            <div class="city-map-bar">
                <span class="city-map-caption">{html.escape(map_alt)} — clique na planta para ampliar em alta resolução.</span>
                <button type="button" class="city-btn-secondary js-city-zoom-btn" data-src="{html.escape(map_src, quote=True)}" data-alt="{html.escape(map_alt)}">
                    {zoom_ico}<span>Ampliar Mapa</span>
                </button>
            </div>
        </figure>
        """

    intro_html = "".join(f"<p>{inline_md(p)}</p>" for p in intro_paras)

    districts_cards = []
    for d in districts:
        districts_cards.append(f"""
        <div class="city-district-card">
            <div class="city-district-top">
                <span class="city-num-badge">{html.escape(d['num'])}</span>
                <div class="city-district-name">{inline_md(d['name'])}</div>
            </div>
            <p class="city-district-desc">{inline_md(d['desc'])}</p>
        </div>
        """)
    districts_html = f'<div class="city-districts-grid">{"".join(districts_cards)}</div>' if districts_cards else ""

    # Process ### sub-sections: Streets Explorer + 1d6 Street Events Roller
    streets_html = ""
    events_html = ""
    extra_sub_html = []

    for sub in sub_sections[1:]:
        sub_lines = sub.strip().splitlines()
        sub_h3 = sub_lines[0].lstrip("#").strip()
        sub_h3_plain = re.sub(r"\*+|`", "", sub_h3)
        sub_id = slugify(sub_h3_plain)
        sub_body = "\n".join(sub_lines[1:]).strip()
        sub_body = re.sub(r"\n---\s*$", "", sub_body).strip()

        if "1d6" in sub_h3_plain or "Eventos" in sub_h3_plain or "Rumores" in sub_h3_plain:
            toc_items.append((3, sub_h3_plain, sub_id))
            # Split intro, table, and trailing blockquote
            ev_lines = sub_body.splitlines()
            pre_tbl = []
            tbl_lines = []
            post_tbl = []
            in_tbl = False
            seen_tbl = False
            for el in ev_lines:
                if "|" in el and el.strip():
                    in_tbl = True
                    seen_tbl = True
                    tbl_lines.append(el)
                else:
                    if in_tbl:
                        in_tbl = False
                    if not seen_tbl:
                        pre_tbl.append(el)
                    else:
                        post_tbl.append(el)

            headers, rows = _parse_md_table(tbl_lines)
            pre_html, _ = md_to_html("\n".join(pre_tbl).strip(), id_prefix="evpre-", card_h3=False, inject_maps=False)
            post_html, _ = md_to_html("\n".join(post_tbl).strip(), id_prefix="evpost-", card_h3=False, inject_maps=False)

            tbody_rows = []
            for idx_r, r in enumerate(rows, 1):
                c0 = r[0] if len(r) > 0 else str(idx_r)
                c1 = r[1] if len(r) > 1 else ""
                c2 = r[2] if len(r) > 2 else ""
                m_t = re.match(r"^\*\*(.+?)\*\*", c1)
                ev_title = m_t.group(1).strip(" :") if m_t else f"Evento #{idx_r}"
                tbody_rows.append(
                    f'<tr data-roll="{idx_r}" data-title="{html.escape(ev_title)}">'
                    f'<td style="text-align:center;font-weight:700;">{inline_md(c0)}</td>'
                    f'<td>{inline_md(c1)}</td>'
                    f'<td>{inline_md(c2)}</td>'
                    f'</tr>'
                )

            th_html = "".join(f"<th>{inline_md(h)}</th>" for h in headers)
            events_html = f"""
            <div id="{sub_id}" class="city-roller-panel">
                <div class="city-roller-head">
                    <h3>{inline_md(sub_h3)}</h3>
                    <button id="city-roll-1d6" type="button" class="city-roll-btn">Rolar Evento de Rua (1d6)</button>
                </div>
                {pre_html}
                <div id="city-roll-result" class="city-roll-result" aria-live="polite">
                    <div class="city-roll-result-top">
                        <span id="city-roll-die" class="city-die-badge">1d6</span>
                        <strong id="city-roll-title"></strong>
                    </div>
                    <div id="city-roll-desc"></div>
                    <div id="city-roll-hook" class="city-roll-hook"></div>
                </div>
                <div class="table-wrap">
                    <table class="city-events-table">
                        <thead><tr>{th_html}</tr></thead>
                        <tbody>{"".join(tbody_rows)}</tbody>
                    </table>
                </div>
                {post_html}
            </div>
            """
        elif "Rua" in sub_h3_plain or "Escadaria" in sub_h3_plain or "Passagens" in sub_h3_plain:
            toc_items.append((3, sub_h3_plain, sub_id))
            street_chunks = re.split(r"(?m)^(?=#### )", sub_body)
            street_cards = []
            for sc in street_chunks:
                sc = sc.strip()
                if not sc.startswith("#### "):
                    continue
                sc_lines = sc.splitlines()
                st_title_raw = sc_lines[0].lstrip("#").strip()
                st_body_md = "\n".join(sc_lines[1:]).strip()
                # Split "1. Nome — *Distrito*"
                m_st = re.match(r"^(.*?)\s+[—–]\s+\*(.+?)\*\s*$", st_title_raw)
                if m_st:
                    st_name = m_st.group(1).strip()
                    st_dist_lbl = m_st.group(2).strip()
                else:
                    st_name = st_title_raw
                    st_dist_lbl = "Cidade"
                st_slug = _district_slug_from_label(st_dist_lbl, districts)
                st_plain = re.sub(r"\*+|`", "", st_name)
                st_id = f"rua-{slugify(st_plain)}"
                st_body_html, _ = md_to_html(st_body_md, id_prefix=f"{st_id}-", card_h3=False, inject_maps=False)
                street_cards.append(f"""
                <article id="{st_id}" class="city-street-card" data-district="{html.escape(st_slug)}">
                    <div class="city-street-head">
                        <h4>{inline_md(st_name)}</h4>
                        <span class="city-district-tag">{html.escape(st_dist_lbl)}</span>
                    </div>
                    <div class="city-street-body">{st_body_html}</div>
                </article>
                """)

            dist_chips = [f'<button type="button" class="city-chip city-chip-district active" data-district="all">Todos ({len(street_cards)})</button>']
            for d in districts:
                dist_chips.append(
                    f'<button type="button" class="city-chip city-chip-district" data-district="{html.escape(d["slug"])}">{html.escape(d["num"] + ". " + d["short"])}</button>'
                )

            streets_html = f"""
            <div id="{sub_id}" class="city-streets-block">
                <h3>{inline_md(sub_h3)}</h3>
                <div class="city-toolbar" role="region" aria-label="Filtros do Explorador de Ruas">
                    <div class="city-toolbar-row">
                        <span class="city-toolbar-label">Distrito</span>
                        {"".join(dist_chips)}
                    </div>
                    <div class="city-search-row">
                        <input id="city-street-search" class="city-search-input" type="search" placeholder="Filtrar ruas por nome, teste (CD), cobertura, maré ou suborno..." aria-label="Filtrar ruas"/>
                        <span id="city-street-count" class="city-count">Exibindo {len(street_cards)} de {len(street_cards)} ruas e passagens</span>
                    </div>
                </div>
                <div class="city-streets-grid">{"".join(street_cards)}</div>
            </div>
            """
        else:
            toc_items.append((3, sub_h3_plain, sub_id))
            ex_html, _ = md_to_html(sub, id_prefix=f"{sub_id}-", card_h3=False, inject_maps=False)
            extra_sub_html.append(ex_html)

    return f"""
    <section id="{h2_id}" class="city-section">
        <div class="city-section-head">
            <h2>{inline_md(h2_title)}</h2>
            <span class="city-section-badge">{len(districts)} Distritos • Explorador Interativo</span>
        </div>
        {map_html}
        {intro_html}
        {districts_html}
        {streets_html}
        {events_html}
        {"".join(extra_sub_html)}
    </section>
    """


def _render_chapter_iii(sec_md: str, helpers: dict, slugify, toc_items: list) -> str:
    md_to_html = helpers["md_to_html"]
    inline_md = helpers["inline_md"]

    lines = sec_md.splitlines()
    h2_title = lines[0].lstrip("#").strip()
    h2_plain = re.sub(r"\*+|`", "", h2_title)
    h2_id = slugify(h2_plain)
    toc_items.append((2, h2_plain, h2_id))

    body_md = "\n".join(lines[1:]).strip()
    parts = re.split(r"(?m)^(?=### )", body_md)
    intro_md = re.sub(r"\n---\s*$", "", parts[0]).strip()
    intro_html, _ = md_to_html(intro_md, id_prefix="m-intro-", card_h3=False, inject_maps=False) if intro_md else ("", [])

    cards = []
    for p in parts[1:]:
        p = re.sub(r"\n---\s*$", "", p.strip()).strip()
        p_lines = p.splitlines()
        h3_raw = p_lines[0].lstrip("#").strip()
        p_body_md = "\n".join(p_lines[1:]).strip()

        m_lm = re.match(r"^(.*?)\s+[—–]\s+\*(.+?)\*\s*$", h3_raw)
        if m_lm:
            lm_name = m_lm.group(1).strip()
            lm_dist = m_lm.group(2).strip()
        else:
            lm_name = h3_raw
            lm_dist = "Marco Urbano"

        lm_plain = re.sub(r"\*+|`", "", lm_name)
        lm_id = f"marco-{slugify(lm_plain)}"
        toc_items.append((3, lm_plain, lm_id))

        lm_body_html, _ = md_to_html(p_body_md, id_prefix=f"{lm_id}-", card_h3=False, inject_maps=False)
        cards.append(f"""
        <article id="{lm_id}" class="city-landmark-card">
            <div class="city-landmark-head">
                <h3>{inline_md(lm_name)}</h3>
                <span class="city-district-tag">{html.escape(lm_dist)}</span>
            </div>
            <div class="city-landmark-body">{lm_body_html}</div>
        </article>
        """)

    return f"""
    <section id="{h2_id}" class="city-section">
        <div class="city-section-head">
            <h2>{inline_md(h2_title)}</h2>
            <span class="city-section-badge">{len(cards)} Marcos &amp; Pontos de Interesse</span>
        </div>
        {intro_html}
        <div class="city-landmarks-grid">{"".join(cards)}</div>
    </section>
    """


def _render_chapter_iv(sec_md: str, helpers: dict, slugify, toc_items: list) -> str:
    md_to_html = helpers["md_to_html"]
    inline_md = helpers["inline_md"]

    lines = sec_md.splitlines()
    h2_title = lines[0].lstrip("#").strip()
    h2_plain = re.sub(r"\*+|`", "", h2_title)
    h2_id = slugify(h2_plain)
    toc_items.append((2, h2_plain, h2_id))

    body_md = "\n".join(lines[1:]).strip()
    parts = re.split(r"(?m)^(?=### )", body_md)
    intro_md = re.sub(r"\n---\s*$", "", parts[0]).strip()
    intro_html, _ = md_to_html(intro_md, id_prefix="npc-intro-", card_h3=False, inject_maps=False) if intro_md else ("", [])

    npc_cards = []
    trailing_blocks = []

    for p in parts[1:]:
        p = re.sub(r"\n---\s*$", "", p.strip()).strip()
        p_lines = p.splitlines()
        h3_raw = p_lines[0].lstrip("#").strip()
        h3_plain = re.sub(r"\*+|`", "", h3_raw)
        p_id = f"npc-{slugify(h3_plain)}"
        p_body = "\n".join(p_lines[1:]).strip()

        # Check if this ### block is a personality (has portrait or statblock) or a tension table
        has_statblock = "Ficha d20" in p_body or re.search(r"^!\[", p_body, flags=re.M)
        toc_items.append((3, h3_plain, p_id))

        if not has_statblock:
            tr_html, _ = md_to_html(p, id_prefix=f"{p_id}-", card_h3=False, inject_maps=False)
            trailing_blocks.append(f'<div id="{p_id}" style="margin-top:18px;">{tr_html}</div>')
            continue

        # Extract portrait, narrative bullets, and > statblock
        img_src = ""
        img_alt = h3_plain
        bio_lines = []
        stat_lines = []
        in_stat = False

        for ln in p_body.splitlines():
            s = ln.strip()
            m_img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", s)
            if m_img and not img_src:
                img_alt = m_img.group(1).strip() or h3_plain
                img_src = _rewrite_city_img_path(m_img.group(2).strip())
                continue
            if s.startswith(">"):
                in_stat = True
                stat_lines.append(re.sub(r"^>\s?", "", s))
            elif in_stat and not s:
                stat_lines.append("")
            else:
                bio_lines.append(ln)

        bio_html, _ = md_to_html("\n".join(bio_lines).strip(), id_prefix=f"{p_id}-bio-", card_h3=False, inject_maps=False)
        stat_html, _ = md_to_html("\n".join(stat_lines).strip(), id_prefix=f"{p_id}-stat-", card_h3=False, inject_maps=False)

        portrait_html = ""
        if img_src:
            portrait_html = f"""
            <figure class="city-npc-portrait">
                <img class="js-zoomable-img" src="{html.escape(img_src, quote=True)}" alt="{html.escape(img_alt)}" loading="lazy" decoding="async"/>
                <figcaption>{html.escape(img_alt)} — clique para ampliar</figcaption>
            </figure>
            """

        npc_cards.append(f"""
        <article id="{p_id}" class="city-npc-card">
            <div class="city-npc-top">
                {portrait_html}
                <div class="city-npc-info">
                    <h3>{inline_md(h3_raw)}</h3>
                    {bio_html}
                </div>
            </div>
            <div class="city-statblock">
                {stat_html}
            </div>
        </article>
        """)

    return f"""
    <section id="{h2_id}" class="city-section">
        <div class="city-section-head">
            <h2>{inline_md(h2_title)}</h2>
            <span class="city-section-badge">{len(npc_cards)} Personalidades • Fichas d20 Auditadas</span>
        </div>
        {intro_html}
        <div class="city-npc-stack">{"".join(npc_cards)}</div>
        {"".join(trailing_blocks)}
    </section>
    """


def _render_chapter_v(sec_md: str, helpers: dict, slugify, toc_items: list) -> str:
    md_to_html = helpers["md_to_html"]
    inline_md = helpers["inline_md"]
    icons = helpers.get("icons", {})
    dl_ico = icons.get("download", "")
    zoom_ico = icons.get("zoom", "")

    lines = sec_md.splitlines()
    h2_title = lines[0].lstrip("#").strip()
    h2_plain = re.sub(r"\*+|`", "", h2_title)
    h2_id = slugify(h2_plain)
    toc_items.append((2, h2_plain, h2_id))

    body_md = "\n".join(lines[1:]).strip()
    parts = re.split(r"(?m)^(?=### )", body_md)
    intro_md = re.sub(r"\n---\s*$", "", parts[0]).strip()
    intro_html, _ = md_to_html(intro_md, id_prefix="bm-intro-", card_h3=False, inject_maps=False) if intro_md else ("", [])

    bm_cards = []
    for idx_bm, p in enumerate(parts[1:], 1):
        p = re.sub(r"\n---\s*$", "", p.strip()).strip()
        p_lines = p.splitlines()
        h3_raw = p_lines[0].lstrip("#").strip()
        h3_plain = re.sub(r"\*+|`", "", h3_raw)
        bm_id = f"battlemap-{idx_bm}"
        toc_items.append((3, h3_plain, bm_id))

        p_body = "\n".join(p_lines[1:]).strip()
        h4_chunks = re.split(r"(?m)^(?=#### )", p_body)
        top_part = h4_chunks[0].strip()

        img_src = ""
        img_alt = h3_plain
        meta_items = []
        for ln in top_part.splitlines():
            s = ln.strip()
            if not s:
                continue
            m_img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", s)
            if m_img:
                img_alt = m_img.group(1).strip() or h3_plain
                img_src = _rewrite_city_img_path(m_img.group(2).strip())
                continue
            m_li = re.match(r"^[-*]\s+(.*)$", s)
            if m_li:
                meta_items.append(m_li.group(1).strip())

        zones_cards = []
        scenarios_cards = []
        zones_heading = "Zonas Táticas (A–F)"
        scen_heading = "Cenários Prontos"

        for hc in h4_chunks[1:]:
            hc_lines = hc.strip().splitlines()
            hc_title = hc_lines[0].lstrip("#").strip()
            hc_body = hc_lines[1:]
            if "Zona" in hc_title:
                zones_heading = hc_title
                for zl in hc_body:
                    zs = zl.strip()
                    m_z = re.match(r"^[-*]\s+\*\*Zona\s+([A-F])\s+[—–-]\s+(.+?)\*\*:?\s*(.*)$", zs)
                    if m_z:
                        letter = m_z.group(1)
                        zname = m_z.group(2).strip().rstrip(":")
                        zdesc = m_z.group(3).strip()
                        zones_cards.append(f"""
                        <div class="city-zone-card">
                            <div class="city-zone-head">
                                <span class="city-zone-letter">{html.escape(letter)}</span>
                                <div class="city-zone-name">{inline_md(zname)}</div>
                            </div>
                            <p class="city-zone-desc">{inline_md(zdesc)}</p>
                        </div>
                        """)
            else:
                scen_heading = hc_title
                for sl in hc_body:
                    ss = sl.strip()
                    m_sc = re.match(r"^\d+\.\s+(.*)$", ss)
                    if m_sc:
                        scenarios_cards.append(
                            f'<div class="city-scenario-card">{inline_md(m_sc.group(1).strip())}</div>'
                        )

        dl_name = os.path.basename(img_src) if img_src else f"battlemap_{idx_bm}.jpg"
        stage_html = ""
        actions_html = ""
        if img_src:
            stage_html = f"""
            <figure class="city-bm-stage">
                <img class="js-zoomable-img" src="{html.escape(img_src, quote=True)}" alt="{html.escape(img_alt)}" loading="lazy" decoding="async"/>
            </figure>
            """
            actions_html = f"""
            <div class="city-bm-actions">
                <button type="button" class="city-btn-secondary js-city-zoom-btn" data-src="{html.escape(img_src, quote=True)}" data-alt="{html.escape(img_alt)}">
                    {zoom_ico}<span>Tela Cheia</span>
                </button>
                <a class="city-btn-primary" href="{html.escape(img_src, quote=True)}" download="{html.escape(dl_name, quote=True)}">
                    {dl_ico}<span>Baixar Battlemap p/ Firecast (JPG)</span>
                </a>
            </div>
            """

        meta_html = "".join(f'<div class="city-bm-meta-chip">{inline_md(m)}</div>' for m in meta_items)
        zones_html = (
            f'<div class="city-zones-title">{inline_md(zones_heading)}</div>'
            f'<div class="city-zones-grid">{"".join(zones_cards)}</div>'
            if zones_cards
            else ""
        )
        scen_html = (
            f'<div class="city-scen-title">{inline_md(scen_heading)}</div>'
            f'<div class="city-scenarios-grid">{"".join(scenarios_cards)}</div>'
            if scenarios_cards
            else ""
        )

        bm_cards.append(f"""
        <article id="{bm_id}" class="city-bm-card">
            <div class="city-bm-head">
                <div class="city-bm-title-wrap">
                    <span class="city-bm-code">BM{idx_bm}</span>
                    <h3>{inline_md(h3_raw)}</h3>
                </div>
                {actions_html}
            </div>
            {stage_html}
            <div class="city-bm-meta">{meta_html}</div>
            {zones_html}
            {scen_html}
        </article>
        """)

    return f"""
    <section id="{h2_id}" class="city-section">
        <div class="city-section-head">
            <h2>{inline_md(h2_title)}</h2>
            <span class="city-section-badge">{len(bm_cards)} Battlemaps 16:9 • Prontos p/ Firecast</span>
        </div>
        {intro_html}
        <div class="city-bm-stack">{"".join(bm_cards)}</div>
    </section>
    """


def render_cidade_page(bk: dict, md_text: str, helpers: dict):
    """
    Renderizador reutilizável para qualquer Guia Urbano de Alenia.
    Retorna (full_body_html, toc_items).
    """
    md_to_html = helpers["md_to_html"]
    inline_md = helpers["inline_md"]
    slugify = helpers["slugify"]
    make_gm_gate_block = helpers["make_gm_gate_block"]
    render_toc_items = helpers["render_toc_items"]
    icons = helpers.get("icons", {})

    # 1. Separar Caderno Reservado ao Mestre ANTES de qualquer renderização pública
    gm_secret_md = ""
    public_md = md_text
    m_gm = re.search(r"(?m)^##\s+Caderno reservado ao mestre.*$", md_text, flags=re.I)
    if m_gm:
        gm_secret_md = md_text[m_gm.start():].strip()
        public_md = md_text[:m_gm.start()].strip()

    # 2. Dividir o texto público por seções `## `
    parts = re.split(r"(?m)^(?=## )", public_md)
    header_md = parts[0].strip() if parts else ""
    h2_sections = [p.strip() for p in parts[1:] if p.strip().startswith("## ")]

    meta = _extract_city_intro_and_meta(header_md)
    toc_items = []

    # 3. Hero Editorial + Botão PDF + Ficha Rápida
    dl_ico = icons.get("download", "")
    compass_ico = icons.get("compass", "")
    pdf_href = bk.get("pdf_asset", "")
    pdf_btn_html = ""
    if pdf_href:
        pdf_fn = os.path.basename(pdf_href)
        book_out_q = html.escape(bk.get("out", ""), quote=True)
        pdf_btn_html = (
            f'<a class="city-btn-primary" href="biblioteca_3d.html?book={book_out_q}" '
            f'title="Abrir este guia na Estante &amp; Mesa de Leitura 3D">'
            f'{compass_ico}<span>Ler na Biblioteca 3D</span></a>'
            f'<a class="city-btn-secondary" href="{html.escape(pdf_href, quote=True)}" '
            f'download="{html.escape(pdf_fn, quote=True)}" target="_blank" rel="noopener">'
            f'{dl_ico}<span>Baixar PDF da Cidade</span></a>'
        )

    city_badge = bk.get("city_code", "Guia Urbano")
    epigraph_txt = meta["epigraph"] or bk.get("epigraph", "")
    epigraph_attr_html = (
        f'<span class="city-epigraph-attr">{inline_md(meta["epigraph_attr"])}</span>'
        if meta["epigraph_attr"]
        else ""
    )

    hero_html = f"""
    <header class="city-hero">
        <figure class="city-hero-cover">
            <img class="js-zoomable-img" src="{html.escape(bk['cover_map'], quote=True)}" alt="Capa — {html.escape(bk['title'])}" decoding="async"/>
            <figcaption>Arte Oficial da Cidade — clique para ampliar</figcaption>
        </figure>
        <div>
            <div class="city-kicker">{html.escape(bk['num'])} • Guia Urbano Oficial • {html.escape(city_badge)}</div>
            <h1 class="city-title">{html.escape(bk['title'])}</h1>
            <p class="city-sub">{html.escape(meta['subtitle'] or bk['subtitle'])}</p>
            <blockquote class="city-epigraph">{inline_md(epigraph_txt)}{epigraph_attr_html}</blockquote>
            <div class="city-stats">
                <span class="city-pill">5 Distritos</span>
                <span class="city-pill">10 Ruas &amp; Tabela 1d6</span>
                <span class="city-pill">10 Marcos Canônicos</span>
                <span class="city-pill">{max(1, len(re.findall(r'####\s+Ficha d20', public_md)))} Personalidades d20</span>
                <span class="city-pill">3 Battlemaps Firecast</span>
            </div>
            <div class="city-hero-actions">
                {pdf_btn_html}
                <a class="city-btn-secondary" href="#battlemap-1">{compass_ico}<span>Ir aos Battlemaps (BM1–BM3)</span></a>
            </div>
        </div>
    </header>
    """

    dossier_html = ""
    if meta["meta_rows"]:
        ficha_id = "ficha-rapida"
        ficha_plain = re.sub(r"\*+|`", "", meta["ficha_heading"])
        toc_items.append((2, ficha_plain, ficha_id))
        meta_cards = []
        total_rows = len(meta["meta_rows"])
        for idx_m, row in enumerate(meta["meta_rows"]):
            if len(row) < 2:
                continue
            wide_cls = " is-wide" if (idx_m == total_rows - 1 and total_rows % 2 == 1) else ""
            meta_cards.append(f"""
            <div class="city-meta-item{wide_cls}">
                <div class="city-meta-label">{inline_md(row[0])}</div>
                <div class="city-meta-val">{inline_md(row[1])}</div>
            </div>
            """)
        dossier_html = f"""
        <section id="{ficha_id}" class="city-dossier-box">
            <div class="city-dossier-head">
                <h2>{inline_md(meta['ficha_heading'])}</h2>
                <span class="city-section-badge">Registro Oficial • Ano 418 EF</span>
            </div>
            <div class="city-dossier-grid">{"".join(meta_cards)}</div>
        </section>
        """

    # 4. Renderizar os 5 Capítulos Públicos
    sections_html = []
    for sec_md in h2_sections:
        first_ln = sec_md.splitlines()[0].strip()
        if re.match(r"^##\s+II\.", first_ln):
            sections_html.append(_render_chapter_ii(sec_md, helpers, slugify, toc_items))
        elif re.match(r"^##\s+III\.", first_ln):
            sections_html.append(_render_chapter_iii(sec_md, helpers, slugify, toc_items))
        elif re.match(r"^##\s+IV\.", first_ln):
            sections_html.append(_render_chapter_iv(sec_md, helpers, slugify, toc_items))
        elif re.match(r"^##\s+V\.", first_ln):
            sections_html.append(_render_chapter_v(sec_md, helpers, slugify, toc_items))
        else:
            # Capítulo I ou qualquer capítulo editorial complementar
            sec_clean = re.sub(r"\n---\s*$", "", sec_md).strip()
            s_lines = sec_clean.splitlines()
            h2_raw = s_lines[0].lstrip("#").strip()
            h2_plain = re.sub(r"\*+|`", "", h2_raw)
            s_id = slugify(h2_plain)
            toc_items.append((2, h2_plain, s_id))
            inner_html, inner_toc = md_to_html("\n".join(s_lines[1:]).strip(), id_prefix=f"{s_id}-", card_h3=False, inject_maps=False)
            for lvl, lbl, hid in inner_toc:
                if lvl == 3:
                    toc_items.append((3, lbl, hid))
            sections_html.append(f"""
            <section id="{s_id}" class="city-section">
                <div class="city-section-head">
                    <h2>{inline_md(h2_raw)}</h2>
                    <span class="city-section-badge">História, Sociedade &amp; Rotas</span>
                </div>
                {inner_html}
            </section>
            """)

    # Desembrulhar <code>CODEX</code> puros para que link_codex_html gere pílulas clicáveis do Códice
    codex_code_re = re.compile(
        r"<code>((?:H\d{2}|C\d{2}|A\d{2}|B0[1-6]|E\d{2}|M\d{2}|F\d{2}|D\d{2}|G\d{2}|"
        r"S0[1-5]|V0[1-5]|U0[1-5]|P\d{2}|L\d{2}|Z0[1-8]|X(?:0[1-9]|1[0-2])|"
        r"K(?:0[1-9]|[12][0-9]|30)|T\d{3}|N\d{3}))</code>"
    )

    # 5. Caderno Reservado ao Mestre em AES-256-GCM
    gm_html = ""
    if gm_secret_md:
        gm_title_line = gm_secret_md.splitlines()[0].lstrip("#").strip()
        gm_title_plain = re.sub(r"\*+|`", "", gm_title_line)
        secret_body, secret_toc = md_to_html(gm_secret_md, id_prefix="gm-city-", card_h3=False, inject_maps=False)
        secret_body = codex_code_re.sub(r"\1", secret_body)
        gm_html = make_gm_gate_block(
            gm_title_plain,
            "Segredos políticos do Grande Concílio, sabotagem em Voernock, contrabando de Fugong e 3 ganchos prontos de aventura (AES-256-GCM).",
            secret_body,
            render_toc_items(secret_toc),
            codex_file=bk["out"],
            compendium_mode=False,
        )

    public_body = (
        f'<div id="city-guide-root">'
        + hero_html
        + dossier_html
        + "".join(sections_html)
    )
    public_body = codex_code_re.sub(r"\1", public_body)
    full_body = public_body + gm_html + "</div>"
    return full_body, toc_items

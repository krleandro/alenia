#!/usr/bin/env python3
"""
Escudo do Mestre Interativo na Web (`escudo_mestre.html`) — Alenia RPG (Edição Revisada v2.0).
Painel operacional completo de sessão (Operate mode):
1. Rolador Rápido d20 + Calculadora de Múltiplas Ações (⌊Bônus/N⌋ - N) + Calculadora de Golpe Devastador (> 2/3 PV)
2. Rastreador Tático de Iniciativa, PV, Limiar Devastador, Rodadas & Condições (persistente em localStorage)
3. Gerador Onomástico Oficial de PNJs (Tomo V: 5 Culturas + Enclave de Yõketsu, Patronímicos, Casas, Bastardos e Kits)
4. Gerador de Clima, Viagem, Rumores de 418 EF e Encontros Situacionais Sem Magia Explosiva
5. Tabelas Rápidas de Consulta do Escudo + Bloco de Notas da Sessão (Exportar/Importar JSON)
"""

GM_SCREEN_CSS = r"""
/* =====================================================
   ESCUDO DO MESTRE INTERATIVO — COCKPIT DE SESSÃO
   ===================================================== */
body.gm-screen-mode .book-shell {
    padding: 66px 16px 52px;
}
body.gm-screen-mode:not(.sidebar-hidden) .sidebar-backdrop {
    display: block;
}
body.gm-screen-mode .book-page {
    max-width: 1380px;
    padding: 26px 28px 38px;
    background: radial-gradient(circle at top center, #211b15 0%, #16120e 65%, #110e0b 100%);
    color: #efe6d2;
    border: 1px solid rgba(154, 123, 59, 0.48);
    box-shadow: 0 26px 70px rgba(0, 0, 0, 0.8);
    font-variant-numeric: tabular-nums;
}
body.gm-screen-mode .book-page::before {
    inset: 8px;
    border: 1px solid rgba(154, 123, 59, 0.2);
}
body.gm-screen-mode strong {
    color: #f3d999;
}
body.gm-screen-mode ::selection {
    background: rgba(154, 123, 59, 0.42);
    color: #fff9eb;
}

.gms-header {
    display: flex;
    flex-wrap: wrap;
    align-items: flex-end;
    justify-content: space-between;
    gap: 14px;
    padding-bottom: 16px;
    margin-bottom: 20px;
    border-bottom: 1px solid rgba(154, 123, 59, 0.38);
}
.gms-title {
    font-family: 'Cinzel', Georgia, serif !important;
    font-size: 26px !important;
    color: #f9f2e3 !important;
    margin: 0 0 4px !important;
    border: none !important;
    padding: 0 !important;
    letter-spacing: 0.04em;
}
.gms-sub {
    margin: 0;
    font-size: 15.5px;
    color: #c8bda8;
    max-width: 72ch;
}
.gms-header-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
}

/* SHARED CONTROLS */
.gms-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    font-family: 'Cinzel', Georgia, serif;
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    padding: 7px 12px;
    border-radius: 3px;
    border: 1px solid rgba(154, 123, 59, 0.52);
    background: #261f18;
    color: #efe5d0;
    cursor: pointer;
    text-decoration: none !important;
    transition: background 0.14s ease, border-color 0.14s ease, color 0.14s ease;
}
.gms-btn:hover {
    background: #352a20;
    border-color: var(--gold-light);
    color: #ffffff;
}
.gms-btn:focus-visible,
.gms-input:focus-visible,
.gms-select:focus-visible,
.gms-notes:focus-visible {
    outline: 2px solid var(--gold-light);
    outline-offset: 2px;
}
.gms-btn.primary {
    background: var(--crimson);
    border-color: var(--gold-light);
    color: #fff8e8;
}
.gms-btn.primary:hover {
    background: #942623;
}
.gms-btn.teal {
    background: #1b464b;
    border-color: #77b7bd;
    color: #effafb;
}
.gms-btn.teal:hover {
    background: #23595f;
}
.gms-btn.sm {
    padding: 4px 8px;
    font-size: 10px;
}

.gms-input,
.gms-select {
    padding: 7px 10px;
    border-radius: 3px;
    border: 1px solid rgba(154, 123, 59, 0.45);
    background: #120f0c;
    color: #f7f0e0;
    font-family: 'EB Garamond', Georgia, serif;
    font-size: 15.5px;
    font-variant-numeric: tabular-nums;
}
.gms-input.num {
    width: 68px;
    text-align: center;
    font-family: 'Cinzel', Georgia, serif;
    font-size: 13px;
    font-weight: 700;
}
.gms-label {
    display: block;
    font-family: 'Cinzel', Georgia, serif;
    font-size: 10px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #cbbd9f;
    margin-bottom: 4px;
}

/* GRID LAYOUT */
.gms-grid-top {
    display: grid;
    grid-template-columns: 420px 1fr;
    gap: 18px;
    margin-bottom: 18px;
    align-items: start;
}
.gms-grid-mid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 18px;
    margin-bottom: 18px;
    align-items: start;
}
.gms-panel {
    background: #1c1712;
    border: 1px solid rgba(154, 123, 59, 0.42);
    border-radius: 4px;
    padding: 16px 18px;
    box-shadow: 0 10px 26px rgba(0, 0, 0, 0.36);
}
.gms-panel-head {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding-bottom: 10px;
    margin-bottom: 12px;
    border-bottom: 1px solid rgba(154, 123, 59, 0.28);
}
.gms-panel-title {
    font-family: 'Cinzel', Georgia, serif !important;
    font-size: 15.5px !important;
    color: var(--gold-light) !important;
    margin: 0 !important;
    padding: 0 !important;
    border: none !important;
    letter-spacing: 0.05em;
}

/* DICE & CALCULATORS */
.gms-dice-row {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr auto;
    gap: 8px;
    align-items: end;
    margin-bottom: 10px;
}
.gms-quick-dice {
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
    margin-bottom: 12px;
}
.gms-roll-banner {
    padding: 11px 13px;
    border-radius: 4px;
    background: #130f0b;
    border: 1px solid rgba(205, 176, 110, 0.45);
    margin-bottom: 12px;
}
.gms-roll-main {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 8px;
}
.gms-roll-num {
    font-family: 'Cinzel', Georgia, serif;
    font-size: 25px;
    font-weight: 800;
    color: #fff6e0;
}
.gms-roll-verdict {
    font-family: 'Cinzel', Georgia, serif;
    font-size: 11.5px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
}
.gms-roll-verdict.ok { color: #8ad497; }
.gms-roll-verdict.fail { color: #f08a84; }
.gms-roll-verdict.crit { color: #f5d27a; }
.gms-roll-detail {
    font-size: 14px;
    color: #c2b6a0;
    margin-top: 3px;
}
.gms-calc-split {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    padding-top: 10px;
    border-top: 1px solid rgba(154, 123, 59, 0.22);
}
.gms-subbox {
    background: #15110d;
    border: 1px solid rgba(154, 123, 59, 0.26);
    border-radius: 3px;
    padding: 9px 10px;
}
.gms-subbox-out {
    margin-top: 6px;
    font-size: 13.8px;
    line-height: 1.32;
    color: #e6dbc6;
}
.gms-roll-log {
    margin-top: 10px;
    max-height: 108px;
    overflow-y: auto;
    font-size: 13.5px;
    color: #bdb19b;
    padding-right: 4px;
    scrollbar-width: thin;
    scrollbar-color: #9a7b3b #120f0c;
}
.gms-roll-log div {
    padding: 3px 0;
    border-bottom: 1px dashed rgba(154, 123, 59, 0.16);
}

/* INITIATIVE TRACKER */
.gms-init-add {
    display: grid;
    grid-template-columns: 1.5fr 72px 76px 76px auto auto;
    gap: 7px;
    align-items: end;
    margin-bottom: 10px;
}
.gms-init-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 8px 11px;
    background: #14100c;
    border: 1px solid rgba(154, 123, 59, 0.32);
    border-radius: 3px;
    margin-bottom: 10px;
}
.gms-round-badge {
    font-family: 'Cinzel', Georgia, serif;
    font-size: 12px;
    font-weight: 700;
    color: var(--gold-light);
    letter-spacing: 0.08em;
}
.gms-combat-alert {
    display: none;
    padding: 8px 12px;
    margin-bottom: 10px;
    border-radius: 3px;
    background: rgba(122, 31, 29, 0.34);
    border: 1px solid #e5736e;
    color: #ffe8e5;
    font-size: 14.5px;
}
.gms-combat-alert.show {
    display: block;
}
.gms-init-list {
    display: flex;
    flex-direction: column;
    gap: 7px;
    max-height: 430px;
    overflow-y: auto;
    padding-right: 4px;
    scrollbar-width: thin;
    scrollbar-color: #9a7b3b #120f0c;
}
.gms-comb-row {
    padding: 9px 11px;
    background: #231d17;
    border: 1px solid rgba(154, 123, 59, 0.32);
    border-radius: 4px;
    transition: border-color 0.14s ease, background 0.14s ease;
}
.gms-comb-row.active-turn {
    background: #2d2218;
    border-color: #e6cc8a;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.35);
}
.gms-comb-row.dead {
    opacity: 0.58;
}
.gms-comb-main {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
}
.gms-comb-left {
    display: flex;
    align-items: center;
    gap: 9px;
}
.gms-comb-init {
    width: 44px;
    padding: 3px 4px;
    text-align: center;
    font-family: 'Cinzel', Georgia, serif;
    font-weight: 700;
    font-size: 13px;
    background: #120f0c;
    color: var(--gold-light);
    border: 1px solid rgba(154, 123, 59, 0.45);
    border-radius: 3px;
}
.gms-comb-name {
    font-family: 'Cinzel', Georgia, serif;
    font-size: 14px;
    font-weight: 700;
    color: #fbf3e3;
}
.gms-comb-meta {
    font-size: 13.5px;
    color: #c5b8a1;
}
.gms-comb-hp {
    display: flex;
    align-items: center;
    gap: 5px;
}
.gms-hp-readout {
    min-width: 78px;
    text-align: center;
    font-family: 'Cinzel', Georgia, serif;
    font-size: 13px;
    font-weight: 700;
    padding: 3px 7px;
    border-radius: 3px;
    background: #14100c;
    border: 1px solid rgba(154, 123, 59, 0.4);
}
.gms-hp-readout.low {
    color: #f08a84;
    border-color: #c95b55;
}
.gms-cond-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
    margin-top: 7px;
}
.gms-cond-chip {
    font-family: 'Cinzel', Georgia, serif;
    font-size: 9.5px;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    padding: 2px 7px;
    border-radius: 2px;
    border: 1px solid rgba(154, 123, 59, 0.28);
    background: rgba(255, 255, 255, 0.02);
    color: #b7aa94;
    cursor: pointer;
}
.gms-cond-chip.on {
    background: var(--crimson);
    border-color: var(--gold-light);
    color: #fff7e5;
    font-weight: 700;
}

/* NPC & WORLD GENERATORS */
.gms-gen-controls {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 8px;
    margin-bottom: 10px;
}
.gms-result-sheet {
    padding: 13px 15px;
    border-radius: 4px;
    background: #f3e8d2;
    color: #1f1710;
    border: 1px solid #9a7b3b;
}
.gms-result-sheet strong {
    color: #5b1816 !important;
}
.gms-sheet-title {
    font-family: 'Cinzel', Georgia, serif;
    font-size: 17px;
    font-weight: 800;
    color: #20150d;
    margin: 0 0 2px;
}
.gms-sheet-sub {
    font-style: italic;
    font-size: 14.5px;
    color: #554231;
    margin-bottom: 8px;
    padding-bottom: 6px;
    border-bottom: 1px solid rgba(154, 123, 59, 0.45);
}
.gms-sheet-stats {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-bottom: 8px;
}
.gms-stat-badge {
    font-family: 'Cinzel', Georgia, serif;
    font-size: 10.5px;
    font-weight: 700;
    padding: 3px 8px;
    border-radius: 2px;
    background: rgba(122, 31, 29, 0.1);
    border: 1px solid rgba(122, 31, 29, 0.35);
    color: #5b1816;
}
.gms-sheet-line {
    font-size: 15px;
    line-height: 1.36;
    margin: 4px 0;
    text-align: left;
}

/* REFERENCE TABS & SESSION NOTES */
.gms-bottom-grid {
    display: grid;
    grid-template-columns: 1.45fr 1fr;
    gap: 18px;
    align-items: start;
}
.gms-ref-tabs {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-bottom: 12px;
}
.gms-ref-tab {
    font-family: 'Cinzel', Georgia, serif;
    font-size: 10px;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    padding: 6px 10px;
    border-radius: 3px;
    border: 1px solid rgba(154, 123, 59, 0.38);
    background: #14100c;
    color: #d6cab4;
    cursor: pointer;
}
.gms-ref-tab.active {
    background: var(--crimson);
    border-color: var(--gold-light);
    color: #fff8e6;
    font-weight: 700;
}
.gms-ref-pane {
    display: none;
    background: #f4ead6;
    color: #1e160f;
    padding: 12px 14px;
    border-radius: 3px;
    border: 1px solid #9a7b3b;
}
.gms-ref-pane.active {
    display: block;
}
.gms-ref-pane strong {
    color: #5b1816 !important;
}
.gms-ref-pane thead th a.codex-ref {
    color: #fff2cc !important;
    background: rgba(0, 0, 0, 0.28) !important;
    border-color: rgba(255, 242, 204, 0.55) !important;
}
.gms-ref-pane table {
    margin: 0;
    font-size: 13.6px;
}
.gms-notes {
    width: 100%;
    min-height: 290px;
    resize: vertical;
    padding: 12px;
    border-radius: 3px;
    border: 1px solid rgba(154, 123, 59, 0.45);
    background: #120f0c;
    color: #f4ebd8;
    font-family: 'EB Garamond', Georgia, serif;
    font-size: 16px;
    line-height: 1.45;
}

@media (max-width: 1080px) {
    .gms-grid-top,
    .gms-grid-mid,
    .gms-bottom-grid {
        grid-template-columns: 1fr;
    }
}
@media (max-width: 720px) {
    .gms-dice-row,
    .gms-init-add,
    .gms-gen-controls,
    .gms-calc-split {
        grid-template-columns: 1fr 1fr;
    }
}
@media print {
    body.gm-screen-mode .book-page {
        background: #ffffff !important;
        color: #111111 !important;
        box-shadow: none !important;
    }
    .gms-panel {
        background: #faf6ed !important;
        color: #111 !important;
        break-inside: avoid;
    }
    .gms-ref-pane {
        display: block !important;
        margin-bottom: 12px;
    }
}
"""

GM_SCREEN_HTML = """
<header class="gms-header">
    <div>
        <h1 class="gms-title">Escudo do Mestre Interativo</h1>
        <p class="gms-sub">Painel unificado de sessão para Alenia RPG (v2.0): rolador d20 com Múltiplas Ações e Golpe Devastador, rastreador tático de iniciativa, forja onomástica de PNJs, clima/viagem e tabelas oficiais.</p>
    </div>
    <div class="gms-header-actions">
        <a class="gms-btn primary" href="https://raw.githubusercontent.com/krleandro/alenia/main/plugins/Alenia_Escudo_Mestre.rpk">⬇ Baixar Escudo p/ Firecast (v1.0 .rpk)</a>
        <button class="gms-btn teal js-open-global-search" type="button">Buscar nos 18 Tomos (Ctrl+K)</button>
        <button id="gms-export-btn" class="gms-btn" type="button">Exportar Mesa (.json)</button>
        <label class="gms-btn" style="cursor:pointer; margin:0;">
            Importar (.json)
            <input id="gms-import-input" type="file" accept=".json,application/json" style="display:none;"/>
        </label>
    </div>
</header>

<section class="gms-grid-top">
    <!-- PAINEL 1: ROLADOR D20 & CALCULADORAS TÁTICAS -->
    <div class="gms-panel">
        <div class="gms-panel-head">
            <h2 class="gms-panel-title">Mesa de Dados d20 &amp; Calculadoras</h2>
            <button id="gms-copy-roll" class="gms-btn sm" type="button">Copiar p/ Firecast</button>
        </div>

        <div class="gms-dice-row">
            <div>
                <label class="gms-label" for="gms-d20-mod">Bônus Total</label>
                <input id="gms-d20-mod" class="gms-input num" style="width:100%;" type="number" value="5"/>
            </div>
            <div>
                <label class="gms-label" for="gms-d20-cd">CD Alvo</label>
                <select id="gms-d20-cd" class="gms-select" style="width:100%;">
                    <option value="10">CD 10 (Fácil)</option>
                    <option value="15" selected>CD 15 (Moderada)</option>
                    <option value="20">CD 20 (Difícil)</option>
                    <option value="25">CD 25 (Muito Difícil)</option>
                    <option value="30">CD 30 (Lendária)</option>
                </select>
            </div>
            <div>
                <label class="gms-label" for="gms-d20-mult">Ações no Turno</label>
                <select id="gms-d20-mult" class="gms-select" style="width:100%;">
                    <option value="1" selected>1 Ação (Normal)</option>
                    <option value="2">2 Ações (Trein.)</option>
                    <option value="3">3 Ações (Espec.)</option>
                    <option value="4">4 Ações (Mestre)</option>
                </select>
            </div>
            <button id="gms-roll-d20" class="gms-btn primary" type="button" style="height:37px;">Rolar d20</button>
        </div>

        <div class="gms-quick-dice" aria-label="Dados rápidos">
            <button class="gms-btn sm js-quick-die" data-expr="1d4" type="button">1d4</button>
            <button class="gms-btn sm js-quick-die" data-expr="1d6" type="button">1d6</button>
            <button class="gms-btn sm js-quick-die" data-expr="1d8" type="button">1d8</button>
            <button class="gms-btn sm js-quick-die" data-expr="1d10" type="button">1d10</button>
            <button class="gms-btn sm js-quick-die" data-expr="1d12" type="button">1d12</button>
            <button class="gms-btn sm js-quick-die" data-expr="2d6" type="button">2d6</button>
            <button class="gms-btn sm js-quick-die" data-expr="2d8" type="button">2d8</button>
            <button class="gms-btn sm js-quick-die" data-expr="3d8" type="button">3d8</button>
            <button class="gms-btn sm js-quick-die" data-expr="4d8" type="button">4d8</button>
            <button class="gms-btn sm js-quick-die" data-expr="4d6kh3" type="button">4d6 (Atrib.)</button>
        </div>

        <div class="gms-roll-banner" aria-live="polite">
            <div class="gms-roll-main">
                <span id="gms-roll-num" class="gms-roll-num">—</span>
                <span id="gms-roll-verdict" class="gms-roll-verdict">Pronto para rolar</span>
            </div>
            <div id="gms-roll-detail" class="gms-roll-detail">Selecione o bônus total e a CD para testar perícias, ataques ou Múltiplas Ações.</div>
        </div>

        <div class="gms-calc-split">
            <div class="gms-subbox">
                <span class="gms-label">Múltiplas Ações (⌊Bônus/N⌋ − N)</span>
                <div id="gms-mult-out" class="gms-subbox-out">Com bônus +5: 1x (+5) · 2x (+0) · 3x (inválido &lt;0)</div>
            </div>
            <div class="gms-subbox">
                <span class="gms-label">Checagem de Golpe Devastador</span>
                <div style="display:flex; gap:5px; align-items:center; margin-top:4px;">
                    <input id="gms-dev-hp" class="gms-input num" style="width:58px; padding:4px;" type="number" value="24" title="PV Máximo do Alvo" aria-label="PV Máximo"/>
                    <span style="font-size:12px; color:#b8ac96;">PV · Dano:</span>
                    <input id="gms-dev-dmg" class="gms-input num" style="width:58px; padding:4px;" type="number" value="18" title="Dano em 1 Golpe" aria-label="Dano de 1 golpe"/>
                </div>
                <div id="gms-dev-out" class="gms-subbox-out">Limiar: 17 PV → <strong>CON CD 16!</strong></div>
            </div>
        </div>

        <div id="gms-roll-log" class="gms-roll-log" aria-label="Histórico recente de dados"></div>
    </div>

    <!-- PAINEL 2: RASTREADOR DE INICIATIVA, PV & CONDIÇÕES -->
    <div class="gms-panel">
        <div class="gms-panel-head">
            <h2 class="gms-panel-title">Rastreador de Combate, Limiar Devastador &amp; Condições</h2>
            <div style="display:flex; gap:6px; flex-wrap:wrap;">
                <select id="gms-preset-mob" class="gms-select" style="padding:4px 8px; font-size:13.5px;">
                    <option value="">+ Modelo Rápido do Bestiário...</option>
                    <option value="Salteador de Estrada|18|14|2">Salteador de Estrada (18 PV, Def 14)</option>
                    <option value="Guarda de Cidade|24|16|2">Guarda de Cidade (24 PV, Def 16)</option>
                    <option value="Corsário dos Recifes|22|15|3">Corsário dos Recifes (22 PV, Def 15)</option>
                    <option value="Guerreiro de Gaddra|28|15|3">Guerreiro de Gaddra (28 PV, Def 15)</option>
                    <option value="Assassino da Floresta Negra|32|17|5">Assassino de Kalis (32 PV, Def 17)</option>
                    <option value="Inquisidor da Chama Branca|38|18|3">Inquisidor da Chama Branca (38 PV, Def 18)</option>
                    <option value="Lobo-das-Brumas|22|15|3">Lobo-das-Brumas (22 PV, Def 15)</option>
                    <option value="Urso-de-Rubecina|54|14|1">Urso-de-Rubecina (54 PV, Def 14)</option>
                    <option value="X01 Cervo-de-Escória|118|21|5">X01 Cervo-de-Escória (118 PV, Def 21)</option>
                    <option value="X04 Javali-de-Muralha|112|16|3">X04 Javali-de-Muralha (112 PV, Def 16)</option>
                </select>
                <button id="gms-add-preset" class="gms-btn sm" type="button">Inserir</button>
            </div>
        </div>

        <div class="gms-init-add">
            <div>
                <label class="gms-label" for="gms-c-name">Nome (PJ ou PNJ)</label>
                <input id="gms-c-name" class="gms-input" style="width:100%;" type="text" placeholder="Ex.: Sor Valen, Guarda #1..."/>
            </div>
            <div>
                <label class="gms-label" for="gms-c-init">Inic.</label>
                <input id="gms-c-init" class="gms-input num" style="width:100%;" type="number" value="12"/>
            </div>
            <div>
                <label class="gms-label" for="gms-c-hp">PV Máx.</label>
                <input id="gms-c-hp" class="gms-input num" style="width:100%;" type="number" value="24"/>
            </div>
            <div>
                <label class="gms-label" for="gms-c-def">Defesa</label>
                <input id="gms-c-def" class="gms-input num" style="width:100%;" type="number" value="15"/>
            </div>
            <button id="gms-c-add" class="gms-btn primary" type="button" style="height:37px;">+ Adicionar</button>
            <button id="gms-c-sort" class="gms-btn" type="button" style="height:37px;" title="Ordenar do maior para o menor">Ordenar</button>
        </div>

        <div class="gms-init-bar">
            <span id="gms-round-lbl" class="gms-round-badge">RODADA 1 · TURNO ATIVO</span>
            <div style="display:flex; gap:6px; flex-wrap:wrap;">
                <button id="gms-prev-turn" class="gms-btn sm" type="button">‹ Anterior</button>
                <button id="gms-next-turn" class="gms-btn sm primary" type="button">Próximo Turno ›</button>
                <button id="gms-reset-round" class="gms-btn sm" type="button">Reiniciar Rodada</button>
                <button id="gms-clear-combat" class="gms-btn sm" type="button">Limpar Lista</button>
            </div>
        </div>

        <div id="gms-combat-alert" class="gms-combat-alert" role="status"></div>
        <div id="gms-init-list" class="gms-init-list"></div>
    </div>
</section>

<section class="gms-grid-mid">
    <!-- PAINEL 3: FORJA ONOMÁSTICA DE PNJS -->
    <div class="gms-panel">
        <div class="gms-panel-head">
            <h2 class="gms-panel-title">Forja Instantânea de PNJs (Tomos III &amp; V)</h2>
            <div style="display:flex; gap:6px;">
                <button id="gms-npc-to-combat" class="gms-btn sm teal" type="button">+ Enviar ao Combate</button>
                <button id="gms-npc-copy" class="gms-btn sm" type="button">Copiar PNJ</button>
            </div>
        </div>

        <div class="gms-gen-controls">
            <div>
                <label class="gms-label" for="gms-npc-cult">Cultura / Origem</label>
                <select id="gms-npc-cult" class="gms-select" style="width:100%;">
                    <option value="ALL">Qualquer Região de Alenia</option>
                    <option value="aurora">Reino Capital de Aurora (Imperial)</option>
                    <option value="silvana">Povo das Florestas (Cidade Suspensa)</option>
                    <option value="corallis">Liga de Corallis (Talassocrática)</option>
                    <option value="gaddra">Confederação de Gaddra (Solar/Árida)</option>
                    <option value="kalis">Despotado de Kalis (Setentrional)</option>
                    <option value="yoketsu">Enclave de Yõketsu (Costa Leste)</option>
                </select>
            </div>
            <div>
                <label class="gms-label" for="gms-npc-role">Círculo / Papel</label>
                <select id="gms-npc-role" class="gms-select" style="width:100%;">
                    <option value="ALL">Qualquer Ofício</option>
                    <option value="marcial">Soldado, Guarda ou Mercenário</option>
                    <option value="corte">Nobre, Emissário ou Oficial</option>
                    <option value="mar">Marinheiro, Prático ou Mercador</option>
                    <option value="erudito">Físico, Herbalista, Escriba ou Clero</option>
                    <option value="sombra">Batedor, Contrabandista ou Submundo</option>
                    <option value="plebe">Artesão, Ferreiro ou Estalajadeiro</option>
                </select>
            </div>
            <div>
                <label class="gms-label" for="gms-npc-reg">Registro de Nome (Tomo V)</label>
                <select id="gms-npc-reg" class="gms-select" style="width:100%;">
                    <option value="auto">Automático conforme Círculo</option>
                    <option value="comum">Cidadão Livre / Patronímico</option>
                    <option value="nobre">Linhagem Nobre / Clã Tradicional</option>
                    <option value="bastardo">Bastardo Regional (Cinza/Coral/Duna/Sombra/Bruma)</option>
                </select>
            </div>
            <div style="display:flex; gap:8px; align-items:end;">
                <div style="flex:1;">
                    <label class="gms-label" for="gms-npc-tier">Patamar</label>
                    <select id="gms-npc-tier" class="gms-select" style="width:100%;">
                        <option value="1">Comum / Recruta (Nív. 1–3)</option>
                        <option value="2" selected>Veterano (Nív. 4–7)</option>
                        <option value="3">Elite / Notável (Nív. 8–11)</option>
                    </select>
                </div>
                <button id="gms-gen-npc" class="gms-btn primary" type="button" style="height:37px;">Gerar PNJ</button>
            </div>
        </div>

        <div id="gms-npc-out" class="gms-result-sheet"></div>
    </div>

    <!-- PAINEL 4: GERADOR DE CLIMA, VIAGEM & ENCONTROS -->
    <div class="gms-panel">
        <div class="gms-panel-head">
            <h2 class="gms-panel-title">Clima, Estrada, Marés &amp; Rumores (418 EF)</h2>
            <button id="gms-world-copy" class="gms-btn sm" type="button">Copiar Cena</button>
        </div>

        <div class="gms-gen-controls">
            <div>
                <label class="gms-label" for="gms-w-reg">Região ou Rota</label>
                <select id="gms-w-reg" class="gms-select" style="width:100%;">
                    <option value="aurora">Estradas &amp; Rios de Aurora (Lavroga / Pontáuria)</option>
                    <option value="voernock">Pântano de Voernock &amp; Montes Ferraur (Z01/Z03)</option>
                    <option value="corallis">Mar dos Corais &amp; Portos da Liga</option>
                    <option value="gaddra">Desertos, Oásis &amp; Rota do Sal de Gaddra</option>
                    <option value="kalis">Salares, Estepes &amp; Floresta Negra de Kalis</option>
                    <option value="incognito">Mar das Cinzas &amp; Costa de Incognito / Thanatos</option>
                </select>
            </div>
            <div style="display:flex; gap:8px; align-items:end;">
                <div style="flex:1;">
                    <label class="gms-label" for="gms-w-sea">Estação</label>
                    <select id="gms-w-sea" class="gms-select" style="width:100%;">
                        <option value="primavera">Primavera (Degelo &amp; Cheias)</option>
                        <option value="verao">Verão (Poeira &amp; Calmarias)</option>
                        <option value="outono" selected>Outono (Brumas &amp; Tormentas)</option>
                        <option value="inverno">Inverno (Geada &amp; Passos Fechados)</option>
                    </select>
                </div>
                <button id="gms-gen-world" class="gms-btn primary" type="button" style="height:37px;">Sortear Cena</button>
            </div>
        </div>

        <div id="gms-world-out" class="gms-result-sheet"></div>
    </div>
</section>

<!-- PAINEL 5: TABELAS RÁPIDAS DO ESCUDO + NOTAS DA SESSÃO -->
<section class="gms-bottom-grid">
    <div class="gms-panel">
        <div class="gms-panel-head">
            <h2 class="gms-panel-title">Tabelas Rápidas de Mesa (Regras Oficiais v2.0)</h2>
        </div>

        <div class="gms-ref-tabs" role="tablist">
            <button class="gms-ref-tab active" data-rtab="cds" type="button">CDs &amp; Perícias</button>
            <button class="gms-ref-tab" data-rtab="combate" type="button">Combate &amp; Manobras</button>
            <button class="gms-ref-tab" data-rtab="cura" type="button">Moribundo &amp; Exaustão</button>
            <button class="gms-ref-tab" data-rtab="prata" type="button">Padrão Prata &amp; Custos</button>
            <button class="gms-ref-tab" data-rtab="naval" type="button">5 Postos Navais</button>
        </div>

        <div id="gms-rpane-cds" class="gms-ref-pane active">
            <div class="table-wrap">
                <table>
                    <thead><tr><th>Dificuldade (CD)</th><th>Referência em Mesa</th><th>Graus Automáticos de Perícia</th></tr></thead>
                    <tbody>
                        <tr><td><strong>CD 10 · Fácil</strong></td><td>Subir corda com nós, seguir trilha fresca em barro, acalmar animal doméstico.</td><td><strong>0:</strong> Destreinado (máx. 1 ação)</td></tr>
                        <tr><td><strong>CD 15 · Moderada</strong></td><td>Estabilizar moribundo, calafetar rombo sob fogo, nadar em ressaca leve.</td><td><strong>+1 a +2:</strong> Iniciante</td></tr>
                        <tr><td><strong>CD 20 · Difícil</strong></td><td>Arrombar fechadura de guilda, cirurgia de campo, achar porão falso de contrabando.</td><td><strong>+3 a +7:</strong> Treinado (1 pt/grad · até 2 ações)</td></tr>
                        <tr><td><strong>CD 25 · Muito Difícil</strong></td><td>Rastrear na crosta seca de Kalis sob vento, navegar recife cego à noite sem farol.</td><td><strong>+8 a +11:</strong> Especialista (2 pts · Nív. 5+ · até 3 ações)</td></tr>
                        <tr><td><strong>CD 30 · Lendária</strong></td><td>Feito quase impossível sob tempestade ou pressão mortal direta (teto externo +6).</td><td><strong>+12 a +16:</strong> Mestre (3 pts · Nív. 11+ · até 4 ações)</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div id="gms-rpane-combate" class="gms-ref-pane">
            <div class="table-wrap">
                <table>
                    <thead><tr><th>Regra / Manobra</th><th>Resolução Mecânica Exata (Tomo I)</th></tr></thead>
                    <tbody>
                        <tr><td><strong>Defesas Pessoais</strong></td><td><strong>Aparar:</strong> 10 + DES + Armadura + Escudo + Aparar · <strong>Esquiva:</strong> 10 + DES + Armadura + Escudo + Esquiva · <strong>Desprevenido:</strong> 10 + Armadura + Escudo (armaduras pessoais têm <strong>zero RD</strong>!).</td></tr>
                        <tr><td><strong>Múltiplas Ações</strong></td><td>Bônus em cada ação = <strong>⌊Bônus Total / N⌋ − N</strong>. Proibido declarar se o resultado final for <strong>&lt; 0</strong>.</td></tr>
                        <tr><td><strong>Defesa Total / Proteger</strong></td><td>Sacrifica Ação Principal: <strong>+4 Defesa</strong> (+6 Espec. / +8 Mestre) ou impõe <strong>−4</strong> (−6 / −8) contra aliado adjacente podendo interceptar.</td></tr>
                        <tr><td><strong>Caído / Flanquear / Ajudar</strong></td><td><strong>Caído:</strong> −4 Defesa corpo a corpo, +2 vs projéteis (levantar custa 4,5m). <strong>Flanquear ou Ajudar:</strong> +2 no ataque/teste.</td></tr>
                        <tr><td><strong>Golpe Devastador</strong></td><td>Dano único &gt; <strong>2/3 do PV Máximo</strong> (ou seja, ≥ ⌊PV×2/3⌋+1): exige <strong>CON CD 15 + ⌊excedente/2⌋</strong>. Falha = Morte Instantânea; Sucesso = Ferimento Grave.</td></tr>
                        <tr><td><strong>Fisgada &amp; Enredar</strong></td><td><strong>Fisgada (M01–M03):</strong> trava distância; arrancar à força (Mov.) causa 1d4/1d6 + Sangramento. <strong>Rede (vs Esquiva):</strong> Desloc. 0, −3 ataques/Esquiva, bloqueia 2 mãos.</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div id="gms-rpane-cura" class="gms-ref-pane">
            <div class="table-wrap">
                <table>
                    <thead><tr><th>Estado</th><th>Efeito em Jogo</th></tr></thead>
                    <tbody>
                        <tr><td><strong>Moribundo (0 PV)</strong></td><td>Teste de <strong>CON CD 12</strong> por turno: 3 sucessos estabiliza; 3 falhas morre; <strong>20 natural</strong> acorda com 1 PV; <strong>1 natural</strong> conta 2 falhas. <em>Medicina CD 15</em> estabiliza.</td></tr>
                        <tr><td><strong>Descanso Curto (1h)</strong></td><td>Recupera <strong>1 DV + Mod(CON)</strong> PV (máximo 2 descansos curtos por dia, exigindo água e ataduras limpas).</td></tr>
                        <tr><td><strong>Descanso Longo (8h)</strong></td><td>Recupera <strong>50% do PV Máximo</strong> e remove <strong>1 nível de Exaustão</strong> em abrigo seguro e alimentado.</td></tr>
                        <tr><td><strong>Exaustão (Graus 1 a 5)</strong></td><td><strong>1:</strong> −2 perícias · <strong>2:</strong> ½ deslocamento · <strong>3:</strong> −3 ataques, Defesa e resistências · <strong>4:</strong> ½ PV Máximo · <strong>5:</strong> Morte.</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div id="gms-rpane-prata" class="gms-ref-pane">
            <div class="table-wrap">
                <table>
                    <thead><tr><th>Item / Serviço</th><th>Valor no Padrão Prata (1 PO = 10 PP = 100 PC)</th></tr></thead>
                    <tbody>
                        <tr><td><strong>Cunhos &amp; Câmbio</strong></td><td>Aurora (Áureo/Escudo/Vintém) · Corallis (Florim/Ducado/Cente; <em>Cera Azul 5%</em>) · Gaddra (Dinar/Dirame/Fals) · Kalis (Marco/Pfenig; <em>Talha Cifrada 8%</em>). 100 moedas = 1 kg.</td></tr>
                        <tr><td><strong>Hospedagem &amp; Mesa</strong></td><td>Refeição comum: <strong>2 PC</strong> · Caneca cerveja/vinho aguado: <strong>1 PC</strong> · Quarto estalagem: <strong>1 PP/noite</strong> · Banquete nobre: <strong>5–15 PP/pessoa</strong> · Rações viagem (7 dias): <strong>5 PP</strong>.</td></tr>
                        <tr><td><strong>Serviços &amp; Transporte</strong></td><td>Soldo guarda/mercenário: <strong>2 PP/dia</strong> · Pedágio ponte/estrada: <strong>2 PC a 1 PP</strong> · Passagem navio (Merlinport–Alineus): <strong>15 PP</strong> · Cirurgia física: <strong>20 PP</strong> · Cavalo: <strong>120 PP</strong>.</td></tr>
                        <tr><td><strong>Padrão de Vida Mensal</strong></td><td>Pobre <strong>6 PP</strong> · Modesto <strong>15 PP</strong> (Status 0–1) · Confortável <strong>45 PP</strong> (Status 2) · Abastado <strong>150 PP</strong> (Status 3) · Aristocrático <strong>450+ PP</strong> (Status 4–5, +2 Etiqueta).</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div id="gms-rpane-naval" class="gms-ref-pane">
            <div class="table-wrap">
                <table>
                    <thead><tr><th>Posto de Convés (1 min)</th><th>Ações Táticas dos PJs (Tomo XIV)</th></tr></thead>
                    <tbody>
                        <tr><td><strong>1. Comando (Popa)</strong></td><td><strong>Ordem de Convés (CD 14):</strong> +2 para até 2 outros postos · <strong>Ler Manobra (Intuição CD 15):</strong> +2 Defesa ou Timão · <strong>Intimidar Pavilhão</strong> (&lt;50% Casco).</td></tr>
                        <tr><td><strong>2. Timão (Piloto)</strong></td><td><strong>Ganhar Barlavento (oposto):</strong> muda 1 faixa (2 se vencer por 5+) · <strong>Manobra Evasiva (CD 15):</strong> +3 Defesa de Manobra · <strong>Abalroar (M17)</strong>.</td></tr>
                        <tr><td><strong>3. Artilharia &amp; Arpão</strong></td><td>Disparar <strong>M13</strong> (2d8, 90m), <strong>M14</strong> (3d8 + Fisga navio, 45m), <strong>M15</strong> (4d8 ignora 4 LE, 180m) ou <strong>M18</strong> (Alcatrão 2d6 fogo / Cal CD 15).</td></tr>
                        <tr><td><strong>4. Gávea &amp; Vigia</strong></td><td><strong>Olhos na Bruma (CD 14):</strong> evita recifes/emboscada (+2 Timão) · <strong>Fogo de Topo:</strong> +2 acerto contra timoneiro · <strong>Rede de Verga (M08)</strong>.</td></tr>
                        <tr><td><strong>5. Convés &amp; Reparos</strong></td><td><strong>Controle de Avarias (CD 14):</strong> apaga incêndio ou restaura <strong>2d6 + INT PV</strong> de Casco (máx. 3×/rombo) · <strong>Baixar o Corvo (CD 13)</strong>.</td></tr>
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <div class="gms-panel">
        <div class="gms-panel-head">
            <h2 class="gms-panel-title">Crônica &amp; Anotações da Sessão</h2>
            <span id="gms-save-status" style="font-size:12px; color:#a89b84; font-style:italic;">Salvo automaticamente</span>
        </div>
        <textarea id="gms-session-notes" class="gms-notes" placeholder="Anote pistas descobertas, dívidas em Pratas, promessas feitas aos Senhores Feudais (L01–L22), ferimentos graves e consequências da sessão..."></textarea>
    </div>
</section>
"""

GM_SCREEN_JS = r"""
(function initAleniaGmScreen() {
    const STORAGE_KEY = 'alenia_gm_screen_v1';
    const CONDITIONS = ['Caído', 'Sangrando', 'Enredado', 'Fisgado', 'Desprevenido', 'Ofuscado', 'Exausto', 'Moribundo'];

    const ONOMASTICS = {
        aurora: {
            label: 'Reino de Aurora',
            feudos: ['L01 Altavanne', 'L02 Merlinport', 'L03 Dahrma (Lavroga)', 'L04 Vaarsa', 'L06 Altrax', 'L07 Aeraneas'],
            m: ['Cassian', 'Severor', 'Aemilius', 'Valen', 'Lucian', 'Galeran', 'Octavian', 'Marcus', 'Darian', 'Aurelian', 'Lorian', 'Julian'],
            f: ['Valora', 'Sabina', 'Aurelia', 'Caelea', 'Serina', 'Vespera', 'Helena', 'Livia', 'Clarissa', 'Camilla'],
            houses: ["Casa Valerion", "Casa d'Altrax", "Casa Leonastis", "Casa Scutauria", "Casa Ferraris", "Casa Montavalle", "Casa de Pontáuria"],
            common: ['Armeiro', 'Ferraz', 'de Lavroga', 'de Pontáuria', 'de Merlinport', 'Canteiro', 'Moleiro', 'do Vau'],
            bastard: 'Cinza'
        },
        silvana: {
            label: 'Cidade Suspensa (Povo das Florestas)',
            feudos: ['L08 Cidades Suspensas & Vergod', 'Derwlyn', 'Mata de Ferraur'],
            m: ['Taldor', 'Cadwyn', 'Merion', 'Finlas', 'Aerdor', 'Gwynfor', 'Rhodri', 'Bleddyn'],
            f: ['Aerwen', 'Moriel', 'Lirys', 'Gwenlin', 'Rhianeth', 'Elowen', 'Ceinwen', 'Nia'],
            houses: ['Clã Brancaden', 'Linhagem Gwaedlyn', 'Ramo Cleddwen', 'Ramo Derwlyn'],
            common: ['ap Merion', 'ap Taldor', 'ferch Moriel', 'ap Finlas', 'ferch Gwenlin', 'de Vergod'],
            bastard: 'Bruma'
        },
        corallis: {
            label: 'Liga de Corallis',
            feudos: ['L09 Alineus', 'L10 Baldbella', 'L11 Stoneforge', 'L12 Biemont & Portocala', 'L13 Sellene & Claramar'],
            m: ['Falcenzo', 'Corardo', 'Loreo', 'Matteo', 'Sandro', 'Niccolo', 'Valerio', 'Orso', 'Enzo', 'Benvolio'],
            f: ['Fioresca', 'Vittiora', 'Corina', 'Lorenza', 'Benetta', 'Marella', 'Beatrice', 'Giulia', 'Lucia'],
            houses: ['Casa della Rocca', 'Casa dal Pelago', 'Casa Falcenzo', 'Casa Corvella', 'Casa Rupefori'],
            common: ['Cartógrafo', 'Seleni', 'dei Coralli', 'Calafate', 'de Litore', 'Veleiro', 'de Portocala'],
            bastard: 'Coral'
        },
        gaddra: {
            label: 'Confederação de Gaddra',
            feudos: ['L14 Naasar & Bayd', 'L15 OX', 'L16 Qal-Zahar & Suq-Ramad', 'L17 Marca de Vargheim'],
            m: ['Qasir', 'Tarash', 'Malid', 'Khalur', 'Rashan', 'Tarik', 'Sahir', 'Jafar', 'Halvor'],
            f: ['Nadira', 'Soraya', 'Miris', 'Zayra', 'Samira', 'Khalida', 'Yasmin', 'Noor'],
            houses: ['Clã Zaharid', 'Clã al-Hajar', 'Clã Qarsol', 'Clã al-Shams', 'Clã Sangue-Seco'],
            common: ['ibn Tarash', 'ibn Malid', 'bint Qasir', 'bint Sahir', 'de Suq-Ramad', 'do Sal'],
            bastard: 'Duna'
        },
        kalis: {
            label: 'Despotado de Kalis',
            feudos: ['L18 Cidadela de Kalgard', 'L19 Kragstad', 'L20 Drakenhall', 'L21 Dobalbek', 'L22 Fugong & Kalima'],
            m: ['Tordan', 'Halgar', 'Grimrik', 'Ragnar', 'Haksten', 'Torvald', 'Ulrik', 'Stig', 'Koldo'],
            f: ['Sigrun', 'Borhild', 'Astrid', 'Freydis', 'Alrun', 'Ingrid', 'Runa', 'Hilde'],
            houses: ['Casa Ulscold', 'Casa von Kragstad', 'Casa Hrafngard', 'Casa Drakenvorn', 'Casa Skoldhavn'],
            common: ['Torson', 'Grimsen', 'Halgarson', 'de Dobalbek', 'de Myrkholm', 'Lenhador-Negro'],
            bastard: 'Sombra'
        },
        yoketsu: {
            label: 'Enclave de Yõketsu (Aurora Leste)',
            feudos: ['L05 Feudo de Yõketsu', 'Divisa Norte de Voernock (Z01)'],
            m: ['Kenshin', 'Taro', 'Renji', 'Kazuma', 'Haruki', 'Daichi', 'Shinzo'],
            f: ['Akemi', 'Yuki', 'Hotaru', 'Kaede', 'Tomoe', 'Sora'],
            houses: ['Casa Tsurumaru', 'Linhagem Kawa-Tsurin', 'Casa Minato'],
            common: ['Veleiro-de-Esteira', 'de Yõketsu', 'Carpinteiro-Sem-Cravo', 'Pescador-da-Bruma'],
            bastard: 'Cinza'
        }
    };

    const ROLE_POOLS = {
        marcial: {
            kits: ['Homem de Armas', 'Besteiro de Cerco', 'Escudeiro Juramentado', 'Caçador de Recompensas', 'Ginete das Estepes'],
            weapons: ['Espada Longa (1d8, 19–20/×2)', 'Lança c/ Travessa (1d8, 20/×3)', 'Besta Pesada (1d10, 19–20/×2)', 'Machado de Batalha (1d8, 20/×3)'],
            skills: 'Armas Brancas, Aparar, Atletismo, Intimidação'
        },
        corte: {
            kits: ['Cortesão de Salão', 'Arauto & Emissário', 'Cavaleiro de Linhagem', 'Senescal de Casa', 'Duelista de Honra'],
            weapons: ['Estoque Obra-Prima (1d6, 18–20/×2)', 'Adaga de Misericórdia (1d4, 19–20/×2)', 'Espada Longa de Corte (1d8, 19–20/×2)'],
            skills: 'Etiqueta, Persuasão, Intuição, História & Linhagens'
        },
        mar: {
            kits: ['Piloto dos Recifes', 'Arpoador Baleeiro', 'Corsário de Carta', 'Mercador Marítimo', 'Calafate de Bordo'],
            weapons: ['Cutelo Guarda em Concha M09 (1d6, 18–20/×2)', 'Arpão Farpado M02 (1d8, 20/×3, Fisgada)', 'Besta Naval Selada M12 (1d8, 24m)'],
            skills: 'Navegação & Náutica, Atletismo, Barganha, Percepção'
        },
        erudito: {
            kits: ['Físico Cirurgião de Baldbella', 'Herbalista de Seleni', 'Cronista & Cartógrafo', 'Vigia da Chama Solar', 'Alquimista Prático'],
            weapons: ['Bordão Ferrado (1d6, 20/×2)', 'Faca Cirúrgica / Adaga (1d4, 19–20/×2)', 'Besta Leve (1d8, 19–20/×2)'],
            skills: 'Medicina & Cirurgia, Herbalismo, Investigação, História'
        },
        sombra: {
            kits: ['Batedor de Fronteira', 'Contrabandista de Cais', 'Agente de Sussurros', 'Ladrão de Telhados', 'Envenenador de Beco'],
            weapons: ['Adagas Gêmeas (1d4, 19–20/×2)', 'Faca de Mergulhador M11 (1d4)', 'Rede Chumbada M06 + Sabre Curto (1d6)'],
            skills: 'Furtividade, Ladinagem, Enganação, Submundo'
        },
        plebe: {
            kits: ['Mestre Ferreiro', 'Estalajadeiro de Estrada', 'Canteiro de Lavroga', 'Tropeiro de Caravana', 'Caçador de Matas'],
            weapons: ['Martelo de Forja (1d8, 20/×3)', 'Porrete Pesado / Croque (1d6)', 'Arco de Caça (1d8, 20/×3)'],
            skills: 'Ofícios, Sobrevivência, Intuição, Barganha'
        }
    };

    const TRAITS = [
        'Cicatriz antiga de estilhaço no queixo e voz baixa que nunca se apressa',
        'Dedos manchados de tinta de noz-de-galha e mania de pesar moedas na palma',
        'Olhar desconfiado de quem dorme com a bota calçada; manca levemente na chuva',
        'Capa encerada impecável apesar da lama; carrega um medalhão das Seis Personas',
        'Riso rouco e dentes lascados; conhece pelo nome cada barqueiro do estuário',
        'Cheiro forte de alcatrão, cravo e resina H19; não suporta promessas vagas',
        'Postura rígida de ex-soldado de fronteira; observa sempre as saídas antes de sentar',
        'Luvas de pelica fina escondendo queimadura de forja ou ácido alquímico'
    ];

    const GOALS = [
        'Quitar uma Letra em Cera Azul de 180 PP antes que o navio/oficina seja penhorado',
        'Comprar escolta discreta para atravessar uma carga sem passar pela vistoria do Regente',
        'Descobrir quem subornou o vigia noturno na última semana',
        'Recuperar um anel de sinete familiar perdido num naufrágio ou emboscada',
        'Provar um feito concreto para conquistar patente ou perdão junto ao Senhor Feudal local',
        'Vender informação quente ao maior comprador antes que os batedores rivais cheguem'
    ];

    const SECRETS = [
        'Guarda no forro do gibão uma Talha Cifrada de Dobalbek com selo ainda intacto.',
        'Reconheceu no cais um marinheiro dado como morto há três anos perto de Thanatos.',
        'Está repassando relatórios semanais de movimento de tropas para um feudo vizinho.',
        'Esconde no porão duas caixas de pontas desviadas durante a greve de Aeraneas.',
        'Deve hospitalidade de sangue a um clã de Gaddra e não pode recusar pedido deles.',
        'Sabe o caminho seco exato por trás da fortificação local por ter trabalhado na reforma.'
    ];

    const WORLD_DATA = {
        aurora: {
            weather: [
                ['Chuva Fria de Estuário', 'Estradas argilosas viram lamaçal: carroças a ½ velocidade; arcos comuns sofrem −2 no tiro; rastros visíveis (+2 Sobrevivência, mas apagam em 3h).'],
                ['Neblina Espessa do Rio Aurélio', 'Visibilidade reduzida a 12m até o meio-dia: −3 em Percepção visual à distância e +2 em Furtividade para emboscadas em pontes e vaus.'],
                ['Céu Limpo e Vento Norte Cortante', 'Boa visibilidade nas colinas; fogueiras denunciam acampamento a quilômetros de distância à noite.']
            ],
            enc: [
                'Patrulha fiscal de Dahrma escoltando carroças de pedra de Lavroga com eixo quebrado — o sargento desconfia de batedores na mata.',
                'Dois mensageiros com librés rivais (Vaarsa e Yõketsu) discutindo pelo último cavalo de muda numa estalagem murada.',
                'Peregrinos da Chama Solar carregando um ferido com mordida infeccionada (pede Medicina CD 15 ou erva anti-infecciosa do Tomo X).'
            ],
            rumor: 'Dizem nos fornos de Pontáuria que o Alto Rei Severor III não assina um despacho do próprio punho há doze dias.'
        },
        voernock: {
            weather: [
                ['Miasma Úmido e Chuvisco Ácido', 'Dormir sem tenda seca ou chá de Casca-amarga (H17) exige CON CD 13 contra febre do pântano (−2 perícias).'],
                ['Rajadas Geladas nos Desfiladeiros de Ferraur', 'Em pontes suspensas e encostas estreitas: Acrobacia/Atletismo CD 13 ao correr; virotes leves sofrem −2 além de 18m.'],
                ['Cerração Baixa sobre os Canais', 'Pirogas E01 ganham +2 extra em Furtividade; cavalos pesados afundam até o jarrete fora dos aterros (−3m desloc.).']
            ],
            enc: [
                'Marcos de divisa recém-arrancados na lama entre vigias de Vaarsa (L04) e arqueiros de Yõketsu (L05), prestes a trocar tiros.',
                'Garimpeiros clandestinos fugindo encosta abaixo em Ferraur após ouvirem o raspar metálico de algo imenso entre os pinheiros.',
                'Canoa silvana emborcada sem sangue, mas com três lanças quebradas ao meio e rastro cilíndrico largo rumo às raízes submersas.'
            ],
            rumor: 'O Conselho das Copas teria fechado a trilha alta após encontrarem mulas arremessadas do penhasco sem marca de flecha.'
        },
        corallis: {
            weather: [
                ['Vento de Través e Mar Picado', 'Embarcações menores (E01–E03) sofrem −2 em Navegação; excelente barlavento (+15 km/dia) para Escunas E05 e Cúteres E04.'],
                ['Calmaria Abafada de Verão', 'Navios exclusivamente a vela ficam a ¼ da velocidade! Galés E10 e Bergantins E08 a remo dominam o canal; consumo de água +50%.'],
                ['Tormenta Súbita dos Recifes', 'Ondas varrem o convés (−2 tiro/Acrobacia sem Lobo do Mar); Navegação CD 16 a cada vigia para evitar rasgar a quilha nos corais.']
            ],
            enc: [
                'Cúter de fiscalização de Alineus exigindo inspecionar manifestos de carga no meio do canal sob protesto de mercadores de Baldbella.',
                'Destroços flutuantes de uma barcaça com barris selados em cera azul — mas um barco de sucateiros de O Ferro Velho já se aproxima reclamando salvamento.',
                'À noite, um brilho azul-pálido silencioso passa sob a quilha (avistamento da Manta-Fantasma X10: marujos exigem apagar arpões em respeito!).'
            ],
            rumor: 'A Casa Falcenzo comprou em segredo três hipotecas vencidas de capitães que faziam a rota norte para Syleth.'
        },
        gaddra: {
            weather: [
                ['Sol a Pino e Reverberação Branca', 'Sem turbante/manto claro e 4 litros de água/dia, viajantes de armadura metálica testam CON CD 14 por marcha contra Exaustão.'],
                ['Vento de Areia e Sal (Sahl)', 'Visibilidade cai a 6m; −4 em Percepção e Armas à Distância; apaga todo rastro em 15 minutos.'],
                ['Noite Estrelada e Geada do Deserto', 'Queda térmica brusca nas gargantas de Vargheim: exige abrigo ou fogo baixo; som viaja longe pelos cânions (+2 Percepção auditiva).']
            ],
            enc: [
                'Tenda de parada sob a Lei da Hospitalidade dos 3 Dias — onde um batedor ferido encontra cara a cara o homem que jurou cobrá-lo fora dali.',
                'Caravana de mulas de sal estancada diante de pedras recém-roladas de um desfiladeiro alto sem nenhum bandido à vista.',
                'Emissário do Clã Zaharid oferecendo prata limpa para quem escoltar um juiz tribal até o Passo de Rubecina.'
            ],
            rumor: 'Os ferreiros de Vargheim juram que alguém tentou comprar banha falsificada de urso para temperar espadas destinadas a Vaarsa.'
        },
        kalis: {
            weather: [
                ['Poeira Salgada nos Cânions Calcários', 'Ofusca olhos desprotegidos (−2 Percepção ao meio-dia); garganta seca dobra necessidade de cantis.'],
                ['Geada Escura na Borda da Floresta Negra', 'Chão duro estala sob botas pesadas (−2 Furtividade de placa/malha); neblina fria prende o cheiro de fumaça.'],
                ['Vento Gélido do Mar Intransponível', 'Embarcações sem abrigo fechado (exceto E07/E11) testam CON CD 13 no turno da madrugada contra frio.']
            ],
            enc: [
                'Posto de guarda kalita em silêncio inquietante: fogueira ainda morna, lança fincada no sal e marcas de botas arrastadas para o cânion.',
                'Comboio fechado de toras de Madeira Negra escoltado por besteiros de Drakenhall que proíbem qualquer viajante de chegar a menos de 15 metros.',
                'Mercador de Fugong propondo trocar uma Talha Cifrada por transporte imediato sem registro no livro do porto.'
            ],
            rumor: 'Em Dobalbek comenta-se aos sussurros que o Déspota Grimrik mandou lacrar um navio inteiro que voltou do norte com metade da tripulação.'
        },
        incognito: {
            weather: [
                ['Chuva de Cinza Fina e Mar Chumbo', 'Água salobra suja cabos e velas; descanso curto a céu aberto exige limpeza cuidadosa de feridas (Medicina CD 14) para não infeccionar.'],
                ['Cerração Negra Sem Vento', 'Bússolas de agulha simples oscilam perto de veios ferrosos submersos: Navegação exige sondagem a prumo (CD 17).'],
                ['Frio Cortante das Fossas Abissais', 'Cheiro súbito de amônia na espuma noturna; vigias de gávea sentem calafrios e exigem dobrar as lanternas de óleo.']
            ],
            enc: [
                'Bote costeiro à deriva sem remos, trazendo um único homem desidratado vestindo uniforme de uma frota naufragada há dez anos.',
                'Mancha espessa de piche iridescente flutuando sobre ruínas submersas onde aves marinhas se recusam a pousar.',
                'Marcas frescas de ganchos quitinosos do tamanho de punhais arrancadas na amurada de uma baleeira abandonada.'
            ],
            rumor: 'No Acervo de Sellene pagam 100 Pratas à vista por qualquer diário náutico recuperado ao norte do Cabo dos Náufragos — sem abrir para ler.'
        }
    };

    let state = {
        round: 1,
        turnIdx: 0,
        combatants: [
            { id: 1, name: 'Sor Valen (PJ Exemplo)', init: 16, hp: 28, hpMax: 28, def: 17, conds: [] },
            { id: 2, name: 'Salteador Veterano', init: 13, hp: 22, hpMax: 22, def: 15, conds: [] }
        ],
        notes: '',
        rollLog: []
    };

    let lastRollCopy = '';
    let lastGeneratedNpc = null;

    function loadState() {
        try {
            const raw = localStorage.getItem(STORAGE_KEY);
            if (raw) {
                const parsed = JSON.parse(raw);
                if (parsed && Array.isArray(parsed.combatants)) {
                    state = { ...state, ...parsed };
                }
            }
        } catch (_) {}
    }

    function saveState() {
        try {
            localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
            const st = document.getElementById('gms-save-status');
            if (st) {
                const now = new Date();
                st.textContent = `Salvo às ${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;
            }
        } catch (_) {}
    }

    function pick(arr) {
        return arr[Math.floor(Math.random() * arr.length)];
    }

    function rInt(min, max) {
        return Math.floor(Math.random() * (max - min + 1)) + min;
    }

    function esc(s) {
        return String(s || '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    }

    /* 1. DICE & TACTICAL CALCULATORS */
    function updateCalculators() {
        const mod = parseInt(document.getElementById('gms-d20-mod').value || '0', 10);
        const parts = [1, 2, 3, 4].map(n => {
            const eff = n === 1 ? mod : (Math.floor(mod / n) - n);
            if (n > 1 && eff < 0) return `${n}× (proibido <0)`;
            return `${n}× (${eff >= 0 ? '+' + eff : eff})`;
        });
        document.getElementById('gms-mult-out').textContent = parts.join(' · ');

        const hpMax = Math.max(1, parseInt(document.getElementById('gms-dev-hp').value || '1', 10));
        const dmg = Math.max(0, parseInt(document.getElementById('gms-dev-dmg').value || '0', 10));
        const thresh = Math.floor((hpMax * 2) / 3) + 1;
        const twoThirds = Math.floor((hpMax * 2) / 3);
        const devEl = document.getElementById('gms-dev-out');
        if (dmg >= thresh) {
            const exc = dmg - twoThirds;
            const cd = 15 + Math.floor(exc / 2);
            devEl.innerHTML = `Limiar: ${thresh} PV → <strong>GOLPE DEVASTADOR! CON CD ${cd}</strong>`;
        } else {
            devEl.innerHTML = `Limiar: ${thresh} PV → Sem Golpe Devastador (faltam ${thresh - dmg} pts).`;
        }
    }

    function pushRollLog(line, copyStr) {
        lastRollCopy = copyStr;
        state.rollLog.unshift(line);
        state.rollLog = state.rollLog.slice(0, 14);
        saveState();
        renderRollLog();
    }

    function renderRollLog() {
        const logEl = document.getElementById('gms-roll-log');
        if (!logEl) return;
        logEl.innerHTML = state.rollLog.map(l => `<div>${esc(l)}</div>`).join('');
    }

    document.getElementById('gms-roll-d20').addEventListener('click', () => {
        const baseMod = parseInt(document.getElementById('gms-d20-mod').value || '0', 10);
        const cd = parseInt(document.getElementById('gms-d20-cd').value || '15', 10);
        const nActions = parseInt(document.getElementById('gms-d20-mult').value || '1', 10);
        const effMod = nActions === 1 ? baseMod : (Math.floor(baseMod / nActions) - nActions);

        const numEl = document.getElementById('gms-roll-num');
        const verdEl = document.getElementById('gms-roll-verdict');
        const detEl = document.getElementById('gms-roll-detail');

        if (nActions > 1 && effMod < 0) {
            numEl.textContent = 'INVÁLIDO';
            verdEl.className = 'gms-roll-verdict fail';
            verdEl.textContent = 'Múltiplas Ações Bloqueadas';
            detEl.textContent = `Pelo Tomo I, ${nActions} ações com bônus +${baseMod} resultam em ${effMod} (< 0), o que não pode ser declarado.`;
            return;
        }

        const rolls = [];
        for (let i = 0; i < nActions; i++) {
            const nat = rInt(1, 20);
            rolls.push({ nat, total: nat + effMod });
        }

        if (nActions === 1) {
            const r = rolls[0];
            const ok = r.nat === 20 || (r.nat !== 1 && r.total >= cd);
            numEl.textContent = String(r.total);
            verdEl.className = 'gms-roll-verdict ' + (r.nat === 20 ? 'crit' : (ok ? 'ok' : 'fail'));
            verdEl.textContent = r.nat === 20 ? '20 Natural · Crítico!' : (r.nat === 1 ? '1 Natural · Falha Automática' : (ok ? `Sucesso vs CD ${cd} (+${r.total - cd})` : `Falha vs CD ${cd} (${r.total - cd})`));
            const sign = effMod >= 0 ? `+ ${effMod}` : `- ${Math.abs(effMod)}`;
            detEl.textContent = `Dado natural [${r.nat}] ${sign} = ${r.total} (CD ${cd})`;
            pushRollLog(`[d20] ${r.total} (dado ${r.nat} ${sign} vs CD ${cd}) — ${ok ? 'SUCESSO' : 'FALHA'}`, `🎲 [Escudo Alenia] 1d20 ${sign} => ${r.total} (natural ${r.nat} vs CD ${cd})`);
        } else {
            const hits = rolls.filter(r => r.nat === 20 || (r.nat !== 1 && r.total >= cd)).length;
            numEl.textContent = rolls.map(r => r.total).join(' / ');
            verdEl.className = 'gms-roll-verdict ' + (hits > 0 ? 'ok' : 'fail');
            verdEl.textContent = `${hits} de ${nActions} sucessos vs CD ${cd}`;
            detEl.textContent = `Bônus por ação: +${effMod} · Dados: ${rolls.map(r => `[${r.nat}]→${r.total}`).join(', ')}`;
            pushRollLog(`[${nActions}× d20 +${effMod}] ${rolls.map(r => r.total).join(', ')} (${hits}/${nActions} vs CD ${cd})`, `🎲 [Múltiplas Ações ${nActions}× (+${effMod})] => ${rolls.map(r => r.total).join(' | ')} (${hits}/${nActions} sucessos vs CD ${cd})`);
        }
    });

    document.querySelectorAll('.js-quick-die').forEach(btn => {
        btn.addEventListener('click', () => {
            const expr = btn.dataset.expr;
            const numEl = document.getElementById('gms-roll-num');
            const verdEl = document.getElementById('gms-roll-verdict');
            const detEl = document.getElementById('gms-roll-detail');
            if (expr === '4d6kh3') {
                const ds = [rInt(1, 6), rInt(1, 6), rInt(1, 6), rInt(1, 6)].sort((a, b) => a - b);
                const sum = ds[1] + ds[2] + ds[3];
                const mod = Math.floor((sum - 10) / 2);
                numEl.textContent = `${sum} (${mod >= 0 ? '+' + mod : mod})`;
                verdEl.className = 'gms-roll-verdict crit';
                verdEl.textContent = 'Atributo 4d6 (descarta menor)';
                detEl.textContent = `Dados: [${ds[3]}, ${ds[2]}, ${ds[1]}] e descartado (${ds[0]})`;
                pushRollLog(`[4d6 Atrib.] ${sum} (${mod >= 0 ? '+' + mod : mod}) — [${ds.join(', ')}]`, `🎲 [Atributo 4d6] ${sum} => [${ds[3]}, ${ds[2]}, ${ds[1]}] (descartou ${ds[0]})`);
                return;
            }
            const [cnt, faces] = expr.split('d').map(Number);
            const ds = [];
            for (let i = 0; i < cnt; i++) ds.push(rInt(1, faces));
            const sum = ds.reduce((a, b) => a + b, 0);
            numEl.textContent = String(sum);
            verdEl.className = 'gms-roll-verdict ok';
            verdEl.textContent = `Rolagem ${expr}`;
            detEl.textContent = `Dados rolados: [${ds.join(', ')}] = ${sum}`;
            pushRollLog(`[${expr}] = ${sum} [${ds.join(', ')}]`, `🎲 [Escudo Alenia — ${expr}] => ${sum} [${ds.join(', ')}]`);
        });
    });

    ['gms-d20-mod', 'gms-dev-hp', 'gms-dev-dmg'].forEach(id => {
        document.getElementById(id).addEventListener('input', updateCalculators);
    });

    document.getElementById('gms-copy-roll').addEventListener('click', () => {
        if (!lastRollCopy) return;
        navigator.clipboard?.writeText(lastRollCopy);
    });

    /* 2. INITIATIVE & COMBAT TRACKER */
    function showCombatAlert(htmlMsg) {
        const el = document.getElementById('gms-combat-alert');
        if (!htmlMsg) {
            el.classList.remove('show');
            return;
        }
        el.innerHTML = htmlMsg;
        el.classList.add('show');
    }

    function renderCombat() {
        const listEl = document.getElementById('gms-init-list');
        const roundLbl = document.getElementById('gms-round-lbl');
        if (state.turnIdx >= state.combatants.length) state.turnIdx = 0;
        const activeName = state.combatants[state.turnIdx] ? state.combatants[state.turnIdx].name : 'Sem combatentes';
        roundLbl.textContent = `RODADA ${state.round} · VEZ DE: ${activeName.toUpperCase()}`;

        if (!state.combatants.length) {
            listEl.innerHTML = '<div style="padding:18px; text-align:center; color:#b8ab95; font-style:italic;">Adicione os PJs e adversários acima ou escolha um modelo rápido do Bestiário.</div>';
            return;
        }

        listEl.innerHTML = state.combatants.map((c, idx) => {
            const thresh = Math.floor((c.hpMax * 2) / 3) + 1;
            const isAct = idx === state.turnIdx;
            const isLow = c.hp <= Math.ceil(c.hpMax / 3);
            const isZero = c.hp <= 0;
            const condHtml = CONDITIONS.map(cd => {
                const on = (c.conds || []).includes(cd);
                return `<button class="gms-cond-chip${on ? ' on' : ''}" data-act="cond" data-idx="${idx}" data-cond="${cd}" type="button">${cd}</button>`;
            }).join('');

            return `<div class="gms-comb-row${isAct ? ' active-turn' : ''}${isZero ? ' dead' : ''}">
                <div class="gms-comb-main">
                    <div class="gms-comb-left">
                        <input class="gms-comb-init" type="number" value="${c.init}" data-act="init" data-idx="${idx}" title="Iniciativa" aria-label="Iniciativa de ${esc(c.name)}"/>
                        <div>
                            <div class="gms-comb-name">${isAct ? '▸ ' : ''}${esc(c.name)}</div>
                            <div class="gms-comb-meta">Defesa <strong>${c.def}</strong> · Limiar Devastador <strong>${thresh} PV</strong></div>
                        </div>
                    </div>
                    <div class="gms-comb-hp">
                        <button class="gms-btn sm" data-act="hp" data-idx="${idx}" data-delta="-5" type="button">−5</button>
                        <button class="gms-btn sm" data-act="hp" data-idx="${idx}" data-delta="-1" type="button">−1</button>
                        <span class="gms-hp-readout${isLow ? ' low' : ''}">${c.hp} / ${c.hpMax} PV</span>
                        <button class="gms-btn sm" data-act="hp" data-idx="${idx}" data-delta="1" type="button">+1</button>
                        <button class="gms-btn sm" data-act="hp" data-idx="${idx}" data-delta="5" type="button">+5</button>
                        <input class="gms-input num" style="width:56px; padding:3px 5px; font-size:12px;" type="number" placeholder="Dano" id="gms-hit-${c.id}" aria-label="Dano de golpe único"/>
                        <button class="gms-btn sm primary" data-act="hit" data-idx="${idx}" data-cid="${c.id}" type="button" title="Aplicar golpe único e testar Golpe Devastador">Golpe</button>
                        <button class="gms-btn sm" data-act="del" data-idx="${idx}" type="button" title="Remover">✕</button>
                    </div>
                </div>
                <div class="gms-cond-bar">${condHtml}</div>
            </div>`;
        }).join('');
    }

    function addCombatant(name, init, hpMax, def) {
        const cleanHp = Math.max(1, parseInt(hpMax || '20', 10));
        state.combatants.push({
            id: Date.now() + Math.floor(Math.random() * 999),
            name: (name || 'Combatente').trim(),
            init: parseInt(init || '10', 10),
            hp: cleanHp,
            hpMax: cleanHp,
            def: parseInt(def || '14', 10),
            conds: []
        });
        saveState();
        renderCombat();
    }

    document.getElementById('gms-c-add').addEventListener('click', () => {
        const n = document.getElementById('gms-c-name').value.trim() || `Combatente #${state.combatants.length + 1}`;
        addCombatant(
            n,
            document.getElementById('gms-c-init').value,
            document.getElementById('gms-c-hp').value,
            document.getElementById('gms-c-def').value
        );
        document.getElementById('gms-c-name').value = '';
    });

    document.getElementById('gms-add-preset').addEventListener('click', () => {
        const sel = document.getElementById('gms-preset-mob');
        if (!sel.value) return;
        const [name, hp, def, initBonus] = sel.value.split('|');
        const rolledInit = rInt(1, 20) + parseInt(initBonus, 10);
        addCombatant(name, rolledInit, hp, def);
        sel.value = '';
    });

    document.getElementById('gms-c-sort').addEventListener('click', () => {
        state.combatants.sort((a, b) => b.init - a.init);
        state.turnIdx = 0;
        saveState();
        renderCombat();
    });

    document.getElementById('gms-next-turn').addEventListener('click', () => {
        if (!state.combatants.length) return;
        state.turnIdx += 1;
        if (state.turnIdx >= state.combatants.length) {
            state.turnIdx = 0;
            state.round += 1;
        }
        saveState();
        renderCombat();
    });

    document.getElementById('gms-prev-turn').addEventListener('click', () => {
        if (!state.combatants.length) return;
        state.turnIdx -= 1;
        if (state.turnIdx < 0) {
            state.turnIdx = state.combatants.length - 1;
            state.round = Math.max(1, state.round - 1);
        }
        saveState();
        renderCombat();
    });

    document.getElementById('gms-reset-round').addEventListener('click', () => {
        state.round = 1;
        state.turnIdx = 0;
        showCombatAlert('');
        saveState();
        renderCombat();
    });

    document.getElementById('gms-clear-combat').addEventListener('click', () => {
        state.combatants = [];
        state.round = 1;
        state.turnIdx = 0;
        showCombatAlert('');
        saveState();
        renderCombat();
    });

    document.getElementById('gms-init-list').addEventListener('click', (e) => {
        const btn = e.target.closest('button[data-act]');
        if (!btn) return;
        const idx = parseInt(btn.dataset.idx, 10);
        const c = state.combatants[idx];
        if (!c) return;
        const act = btn.dataset.act;

        if (act === 'hp') {
            const d = parseInt(btn.dataset.delta, 10);
            c.hp = Math.max(0, Math.min(c.hpMax, c.hp + d));
            if (c.hp === 0 && !c.conds.includes('Moribundo')) c.conds.push('Moribundo');
            saveState();
            renderCombat();
        } else if (act === 'hit') {
            const inp = document.getElementById('gms-hit-' + btn.dataset.cid);
            const dmg = Math.max(0, parseInt(inp ? inp.value : '0', 10));
            if (!dmg) return;
            c.hp = Math.max(0, c.hp - dmg);
            const twoThirds = Math.floor((c.hpMax * 2) / 3);
            const thresh = twoThirds + 1;
            let alerts = [];
            if (dmg >= thresh) {
                const cd = 15 + Math.floor((dmg - twoThirds) / 2);
                alerts.push(`⚠️ <strong>GOLPE DEVASTADOR em ${esc(c.name)}!</strong> Sofreu ${dmg} de dano num único golpe (limiar ${thresh}): exigir teste de <strong>CON CD ${cd}</strong>!`);
            }
            if (c.hp === 0) {
                if (!c.conds.includes('Moribundo')) c.conds.push('Moribundo');
                alerts.push(`💀 <strong>${esc(c.name)} caiu a 0 PV (Moribundo)!</strong> Testar <strong>CON CD 12</strong> por turno (Medicina CD 15 estabiliza).`);
            }
            showCombatAlert(alerts.join('<br/>'));
            saveState();
            renderCombat();
        } else if (act === 'cond') {
            const cd = btn.dataset.cond;
            c.conds = c.conds || [];
            if (c.conds.includes(cd)) c.conds = c.conds.filter(x => x !== cd);
            else c.conds.push(cd);
            saveState();
            renderCombat();
        } else if (act === 'del') {
            state.combatants.splice(idx, 1);
            if (state.turnIdx >= state.combatants.length) state.turnIdx = 0;
            saveState();
            renderCombat();
        }
    });

    document.getElementById('gms-init-list').addEventListener('change', (e) => {
        const inp = e.target.closest('input[data-act="init"]');
        if (!inp) return;
        const idx = parseInt(inp.dataset.idx, 10);
        if (state.combatants[idx]) {
            state.combatants[idx].init = parseInt(inp.value || '0', 10);
            saveState();
        }
    });

    /* 3. CANONICAL ONOMASTIC NPC GENERATOR */
    function generateNpc() {
        const cultSel = document.getElementById('gms-npc-cult').value;
        const roleSel = document.getElementById('gms-npc-role').value;
        const regSel = document.getElementById('gms-npc-reg').value;
        const tier = parseInt(document.getElementById('gms-npc-tier').value || '2', 10);

        const cultKey = cultSel === 'ALL' ? pick(Object.keys(ONOMASTICS)) : cultSel;
        const roleKey = roleSel === 'ALL' ? pick(Object.keys(ROLE_POOLS)) : roleSel;
        const cult = ONOMASTICS[cultKey];
        const role = ROLE_POOLS[roleKey];

        const isFem = Math.random() < 0.48;
        const firstName = pick(isFem ? cult.f : cult.m);
        let effReg = regSel;
        if (effReg === 'auto') {
            effReg = roleKey === 'corte' ? 'nobre' : (Math.random() < 0.14 ? 'bastardo' : 'comum');
        }

        let fullName = firstName;
        if (effReg === 'bastardo') {
            fullName = `${firstName} ${cult.bastard}`;
        } else if (effReg === 'nobre') {
            const house = pick(cult.houses);
            fullName = `${firstName} (${house})`;
        } else {
            fullName = `${firstName} ${pick(cult.common)}`;
        }

        const kit = pick(role.kits);
        const weapon = pick(role.weapons);
        const feudo = pick(cult.feudos);
        const hp = tier === 1 ? rInt(16, 24) : (tier === 2 ? rInt(28, 42) : rInt(46, 68));
        const def = tier === 1 ? rInt(13, 15) : (tier === 2 ? rInt(15, 18) : rInt(18, 21));
        const atk = tier === 1 ? rInt(3, 5) : (tier === 2 ? rInt(6, 9) : rInt(10, 13));
        const initMod = tier === 1 ? 1 : (tier === 2 ? 3 : 4);
        const thresh = Math.floor((hp * 2) / 3) + 1;
        const trait = pick(TRAITS);
        const goal = pick(GOALS);
        const secret = pick(SECRETS);

        lastGeneratedNpc = {
            name: fullName,
            hp,
            def,
            initMod,
            text: `${fullName} — ${kit} (${cult.label} • ${feudo}) | PV ${hp} (Limiar ${thresh}) | Defesa ${def} | Ataque +${atk} com ${weapon} | Perícias: ${role.skills} | Aparência: ${trait}. | Busca: ${goal}. | Segredo: ${secret}`
        };

        document.getElementById('gms-npc-out').innerHTML = `
            <div class="gms-sheet-title">${esc(fullName)}</div>
            <div class="gms-sheet-sub">${esc(kit)} · ${esc(cult.label)} (${esc(feudo)})</div>
            <div class="gms-sheet-stats">
                <span class="gms-stat-badge">PV ${hp} (Devastador ≥ ${thresh})</span>
                <span class="gms-stat-badge">Defesa ${def}</span>
                <span class="gms-stat-badge">Ataque +${atk}</span>
                <span class="gms-stat-badge">Perícias +${atk - 1}</span>
            </div>
            <p class="gms-sheet-line"><strong>Armamento &amp; Perícias:</strong> ${esc(weapon)} · <em>${esc(role.skills)}</em>.</p>
            <p class="gms-sheet-line"><strong>Presença:</strong> ${esc(trait)}.</p>
            <p class="gms-sheet-line"><strong>Motivação Imediata:</strong> ${esc(goal)}.</p>
            <p class="gms-sheet-line"><strong>Segredo na Manga:</strong> ${esc(secret)}</p>
        `;
    }

    document.getElementById('gms-gen-npc').addEventListener('click', generateNpc);
    document.getElementById('gms-npc-to-combat').addEventListener('click', () => {
        if (!lastGeneratedNpc) return;
        addCombatant(lastGeneratedNpc.name, rInt(1, 20) + lastGeneratedNpc.initMod, lastGeneratedNpc.hp, lastGeneratedNpc.def);
    });
    document.getElementById('gms-npc-copy').addEventListener('click', () => {
        if (lastGeneratedNpc) navigator.clipboard?.writeText(lastGeneratedNpc.text);
    });

    /* 4. WEATHER, TRAVEL & ENCOUNTER GENERATOR */
    let lastWorldText = '';
    function generateWorldScene() {
        const reg = document.getElementById('gms-w-reg').value;
        const seaEl = document.getElementById('gms-w-sea');
        const seaLbl = seaEl.options[seaEl.selectedIndex].text;
        const data = WORLD_DATA[reg] || WORLD_DATA.aurora;
        const [wTitle, wRule] = pick(data.weather);
        const enc = pick(data.enc);
        lastWorldText = `[Cena de Viagem — ${seaLbl}] Clima: ${wTitle} (${wRule}) | Encontro: ${enc} | Rumor em 418 EF: ${data.rumor}`;

        document.getElementById('gms-world-out').innerHTML = `
            <div class="gms-sheet-title">${esc(wTitle)}</div>
            <div class="gms-sheet-sub">${esc(seaLbl)}</div>
            <p class="gms-sheet-line"><strong>Impacto Mecânico na Viagem:</strong> ${esc(wRule)}</p>
            <p class="gms-sheet-line"><strong>Cena na Estrada / Mar:</strong> ${esc(enc)}</p>
            <p class="gms-sheet-line"><strong>Boato de Estalagem ou Cais:</strong> <em>“${esc(data.rumor)}”</em></p>
        `;
    }

    document.getElementById('gms-gen-world').addEventListener('click', generateWorldScene);
    document.getElementById('gms-world-copy').addEventListener('click', () => {
        if (lastWorldText) navigator.clipboard?.writeText(lastWorldText);
    });

    /* 5. REFERENCE TABS, NOTES & BACKUP */
    document.querySelectorAll('.gms-ref-tab').forEach(btn => {
        btn.addEventListener('click', () => {
            const key = btn.dataset.rtab;
            document.querySelectorAll('.gms-ref-tab').forEach(b => b.classList.toggle('active', b === btn));
            document.querySelectorAll('.gms-ref-pane').forEach(p => p.classList.toggle('active', p.id === 'gms-rpane-' + key));
        });
    });

    const notesEl = document.getElementById('gms-session-notes');
    notesEl.addEventListener('input', () => {
        state.notes = notesEl.value;
        saveState();
    });

    document.getElementById('gms-export-btn').addEventListener('click', () => {
        const blob = new Blob([JSON.stringify(state, null, 2)], { type: 'application/json' });
        const a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = 'alenia_escudo_sessao.json';
        a.click();
    });

    document.getElementById('gms-import-input').addEventListener('change', (e) => {
        const file = e.target.files && e.target.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = () => {
            try {
                const parsed = JSON.parse(String(reader.result));
                if (parsed && Array.isArray(parsed.combatants)) {
                    state = { ...state, ...parsed };
                    notesEl.value = state.notes || '';
                    saveState();
                    renderCombat();
                    renderRollLog();
                }
            } catch (_) {}
        };
        reader.readAsText(file);
    });

    // Boot
    loadState();
    notesEl.value = state.notes || '';
    updateCalculators();
    renderCombat();
    renderRollLog();
    generateNpc();
    generateWorldScene();
})();
"""

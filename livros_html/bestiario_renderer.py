#!/usr/bin/env python3
"""
Renderizador Editorial Ilustrado do Tomo IV — Bestiário & Ameaças de Alenia
- Exibição em COLUNA ÚNICA (1 criatura por linha) com pinturas 16:9 em largura total sem esmagamento
- Trava Seletiva em AES-256-GCM: Título, Pintura (ampliável no Lightbox) e Descrição em itálico ficam ABERTOS;
  APENAS a Ficha de Combate e o bloco Em Cena permanecem criptografados em pacote único AES-256-GCM (PBKDF2 120k),
  destrancando instantaneamente todas as 49 fichas de uma só vez com a senha do Mestre!
- Filtros por Parte (I a VI) + busca ao vivo em Modo Vigília e Modo Pergaminho
"""
import html
import json
import re

PARTS_META = [
    ("parte-1", "Parte I", "I. Humanos"),
    ("parte-2", "Parte II", "II. Feras & Mar"),
    ("parte-3", "Parte III", "III. Folclore"),
    ("parte-4", "Parte IV", "IV. Incognito"),
    ("parte-5", "Parte V", "V. Comunhão"),
    ("parte-6", "Parte VI", "VI. Fauna Genérica"),
]

BESTIARIO_CSS = r"""
/* ==========================================================================
   TOMO IV — BESTIÁRIO EM COLUNA ÚNICA + TRAVA SELETIVA DAS FICHAS (AES-256)
   ========================================================================== */
.best-unlock-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    padding: 16px 20px;
    margin: 0 0 20px 0;
    border-radius: 10px;
    background: linear-gradient(135deg, rgba(158, 42, 39, 0.18) 0%, var(--site-bg-elev) 75%);
    border: 1px solid var(--site-border-strong);
    box-shadow: var(--site-shadow-sm);
}
html[data-theme="pergaminho"] .best-unlock-bar {
    background: linear-gradient(135deg, rgba(122, 31, 29, 0.08) 0%, var(--site-bg-elev) 75%);
}
.best-unlock-bar.unlocked {
    border-color: var(--site-gold);
    background: var(--site-bg-elev);
}
.best-unlock-info {
    flex: 1 1 280px;
}
.best-unlock-title {
    font-family: var(--font-display);
    font-size: 14.5px;
    font-weight: 700;
    color: var(--site-heading);
    margin: 0 0 3px 0;
}
.best-unlock-sub {
    font-family: var(--font-ui);
    font-size: 13px;
    color: var(--site-text-muted);
    margin: 0;
}
.best-unlock-form {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
}
.best-unlock-bar.unlocked .best-unlock-form {
    display: none;
}
.best-unlocked-badge {
    display: none;
    align-items: center;
    gap: 8px;
    font-family: var(--font-ui);
    font-size: 13px;
    font-weight: 600;
    color: var(--site-gold-strong);
}
html[data-theme="pergaminho"] .best-unlocked-badge { color: var(--site-crimson); }
.best-unlock-bar.unlocked .best-unlocked-badge { display: inline-flex; }
.best-unlock-err {
    width: 100%;
    font-family: var(--font-ui);
    font-size: 12.5px;
    color: #f08c88;
    min-height: 0;
}
html[data-theme="pergaminho"] .best-unlock-err { color: #9c1d1a; }

/* BARRA DE FILTROS POR PARTE & BUSCA */
.best-toolbar {
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border-strong);
    border-radius: 10px;
    padding: 14px 16px;
    margin: 0 0 26px 0;
    display: flex;
    flex-direction: column;
    gap: 10px;
    box-shadow: var(--site-shadow-sm);
}
.best-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 7px;
}
.best-chip {
    height: 31px;
    padding: 0 11px;
    border-radius: 6px;
    border: 1px solid var(--site-border);
    background: var(--site-surface);
    color: var(--site-text-muted);
    font-family: var(--font-ui);
    font-size: 12.5px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.14s ease;
}
.best-chip:hover {
    border-color: var(--site-gold);
    color: var(--site-heading);
    background: var(--site-surface-hover);
}
.best-chip.active {
    background: var(--site-crimson);
    border-color: var(--site-gold);
    color: #fbf5e6;
    font-weight: 600;
}
.best-search-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
}
.best-search-input {
    flex: 1 1 240px;
    height: 36px;
    padding: 0 12px;
    border-radius: 6px;
    border: 1px solid var(--site-border);
    background: var(--site-surface);
    color: var(--site-text);
    font-family: var(--font-ui);
    font-size: 13.5px;
}
.best-search-input::placeholder { color: var(--site-text-dim); }
.best-count {
    font-family: var(--font-ui);
    font-size: 12.5px;
    color: var(--site-text-muted);
    font-variant-numeric: tabular-nums;
}

/* SEÇÕES E CARTÕES EM COLUNA ÚNICA (PINTURA EM LARGURA TOTAL!) */
.best-part-section {
    margin: 0 0 36px 0;
}
.best-part-section > h2 {
    margin-top: 0 !important;
}
.best-stack {
    display: flex;
    flex-direction: column;
    gap: 24px;
}
.best-card {
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border-strong);
    border-radius: 10px;
    padding: 20px 24px 22px;
    box-shadow: var(--site-shadow-sm);
    scroll-margin-top: 84px;
}
.best-card-head {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    justify-content: space-between;
    gap: 10px;
    padding-bottom: 10px;
    margin-bottom: 14px;
    border-bottom: 1px solid var(--site-border);
}
.best-card-head h3 {
    margin: 0 !important;
    font-size: 1.35rem !important;
    color: var(--site-gold-strong) !important;
}
html[data-theme="pergaminho"] .best-card-head h3 { color: var(--site-crimson) !important; }
.best-part-pill {
    font-family: var(--font-ui);
    font-size: 11.5px;
    font-weight: 600;
    padding: 3px 9px;
    border-radius: 5px;
    background: var(--site-surface-2);
    border: 1px solid var(--site-border);
    color: var(--site-text-muted);
}

/* PINTURA EM LARGURA TOTAL (ZERO ESMAGAMENTO EM 2 COLUNAS) */
.best-plate {
    margin: 0 0 14px 0;
    padding: 6px;
    background: #120f0d;
    border: 1px solid var(--site-border-strong);
    border-radius: 8px;
}
.best-plate img {
    display: block;
    width: 100%;
    height: auto;
    aspect-ratio: 16 / 9;
    object-fit: cover;
    border-radius: 5px;
    cursor: zoom-in;
}

/* DESCRIÇÃO EM ITÁLICO SEMPRE VISÍVEL */
.best-lore {
    font-family: var(--font-prose);
    font-style: italic;
    font-size: 17px;
    line-height: 1.56;
    color: var(--site-text);
    margin: 0 0 14px 0;
    padding: 10px 15px;
    border-left: 3px solid var(--site-gold);
    background: var(--site-surface);
    border-radius: 0 6px 6px 0;
    max-width: 100% !important;
}

/* SLOT DA FICHA DE COMBATE (TRANCADO POR PADRÃO EM AES-256-GCM) */
.best-stat-slot[data-locked="true"] .best-stat-unlocked { display: none; }
.best-stat-slot[data-locked="false"] .best-stat-locked { display: none; }

.best-stat-locked {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding: 10px 14px;
    border-radius: 7px;
    background: var(--site-surface);
    border: 1px dashed var(--site-border-strong);
    font-family: var(--font-ui);
    font-size: 13px;
    color: var(--site-text-muted);
}
.best-stat-locked-lbl {
    display: inline-flex;
    align-items: center;
    gap: 8px;
}
.best-stat-locked-lbl svg {
    width: 15px;
    height: 15px;
    color: var(--site-gold);
    flex-shrink: 0;
}
.best-card-unlock-trigger {
    height: 30px;
    padding: 0 12px;
    border-radius: 5px;
    border: 1px solid var(--site-gold);
    background: var(--site-crimson);
    color: #fbf5e6;
    font-family: var(--font-ui);
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
}
.best-card-unlock-trigger:hover { background: #b2302c; }

.best-stat-unlocked {
    padding: 14px 18px 6px;
    border-radius: 7px;
    background: var(--site-surface);
    border: 1px solid var(--site-border);
}
.best-stat-unlocked ul {
    margin: 0 0 8px 0;
    padding-left: 20px;
    max-width: 100% !important;
}
.best-stat-unlocked li {
    margin-bottom: 6px;
}

.best-intro-box {
    margin: 0 0 22px 0;
    padding: 18px 22px;
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border);
    border-radius: 10px;
}
.best-intro-box h2 { margin-top: 0 !important; }

@media (max-width: 680px) {
    .best-card { padding: 15px 14px 16px; }
    .best-unlock-bar { padding: 14px; }
}
"""

BESTIARIO_JS = r"""
(() => {
    const SESSION_KEY = 'alenia_gm_pwd_v2';

    function b64ToBytes(b64) {
        const bin = atob(b64);
        const arr = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
        return arr;
    }

    async function decryptBestiaryBundle(cipherObj, password) {
        const enc = new TextEncoder();
        const keyMat = await crypto.subtle.importKey('raw', enc.encode(password), 'PBKDF2', false, ['deriveKey']);
        const key = await crypto.subtle.deriveKey(
            { name: 'PBKDF2', salt: b64ToBytes(cipherObj.s), iterations: cipherObj.it, hash: 'SHA-256' },
            keyMat,
            { name: 'AES-GCM', length: 256 },
            false,
            ['decrypt']
        );
        const plainBuf = await crypto.subtle.decrypt(
            { name: 'AES-GCM', iv: b64ToBytes(cipherObj.i) },
            key,
            b64ToBytes(cipherObj.c)
        );
        return JSON.parse(new TextDecoder().decode(plainBuf));
    }

    async function unlockBestiaryStats(password, silent) {
        const cipherEl = document.getElementById('bestiary-stats-cipher');
        const bar = document.getElementById('best-unlock-bar');
        const errEl = document.getElementById('best-unlock-err');
        if (!cipherEl) return false;
        try {
            const cipherObj = JSON.parse(cipherEl.textContent);
            const map = await decryptBestiaryBundle(cipherObj, password);
            document.querySelectorAll('.best-stat-slot[data-stat-id]').forEach(slot => {
                const sid = slot.dataset.statId;
                const box = slot.querySelector('.best-stat-unlocked');
                if (box && map[sid]) {
                    box.innerHTML = map[sid];
                    slot.setAttribute('data-locked', 'false');
                }
            });
            if (bar) bar.classList.add('unlocked');
            if (errEl) errEl.textContent = '';
            try { sessionStorage.setItem(SESSION_KEY, password); } catch (_) {}
            const lockBtn = document.getElementById('btn-lock-gm');
            if (lockBtn) lockBtn.classList.add('visible');
            return true;
        } catch (_) {
            if (silent) {
                try { sessionStorage.removeItem(SESSION_KEY); } catch (_) {}
            } else if (errEl) {
                errEl.textContent = 'Senha incorreta — as fichas de combate permanecem seladas.';
            }
            return false;
        }
    }

    function initBestiary() {
        const root = document.getElementById('bestiary-explorer');
        if (!root) return;

        // 1. Formulário de Desbloqueio das Fichas
        const form = document.getElementById('best-unlock-form');
        const pwdInput = document.getElementById('best-pwd-input');
        const errEl = document.getElementById('best-unlock-err');
        if (form && pwdInput) {
            form.addEventListener('submit', async (e) => {
                e.preventDefault();
                const pwd = pwdInput.value || '';
                if (!pwd) return;
                if (!window.crypto || !window.crypto.subtle) {
                    if (errEl) errEl.textContent = 'Abra via HTTPS (Render) ou localhost para descriptografar via WebCrypto.';
                    return;
                }
                await unlockBestiaryStats(pwd, false);
            });
        }

        // Botões em cada cartão rolam e focam o campo de senha no topo
        root.querySelectorAll('.best-card-unlock-trigger').forEach(btn => {
            btn.addEventListener('click', () => {
                const bar = document.getElementById('best-unlock-bar');
                if (bar) bar.scrollIntoView({ behavior: 'smooth', block: 'center' });
                if (pwdInput) setTimeout(() => pwdInput.focus(), 220);
            });
        });

        // Auto-desbloqueio se a senha do Mestre já estiver em sessionStorage
        try {
            const saved = sessionStorage.getItem(SESSION_KEY);
            if (saved && window.crypto && window.crypto.subtle) {
                unlockBestiaryStats(saved, true);
            }
        } catch (_) {}

        // 2. Filtros por Parte + Busca Instantânea (funciona tanto trancado quanto destrancado!)
        let activePart = 'all';
        const searchInput = document.getElementById('best-search');
        const countEl = document.getElementById('best-count');
        const sections = Array.from(root.querySelectorAll('.best-part-section'));
        const cards = Array.from(root.querySelectorAll('.best-card'));

        function runFilter() {
            const q = (searchInput && searchInput.value ? searchInput.value : '').trim().toLowerCase();
            let visTotal = 0;
            sections.forEach(sec => {
                const matchPart = (activePart === 'all' || sec.dataset.part === activePart);
                let secVis = 0;
                sec.querySelectorAll('.best-card').forEach(c => {
                    const matchQ = !q || c.textContent.toLowerCase().includes(q);
                    const ok = matchPart && matchQ;
                    c.style.display = ok ? '' : 'none';
                    if (ok) { secVis++; visTotal++; }
                });
                sec.style.display = secVis > 0 ? '' : 'none';
            });
            if (countEl) countEl.textContent = `${visTotal} de ${cards.length} criaturas`;
        }

        root.querySelectorAll('.best-chip').forEach(btn => {
            btn.addEventListener('click', () => {
                activePart = btn.dataset.part;
                root.querySelectorAll('.best-chip').forEach(b => b.classList.toggle('active', b === btn));
                runFilter();
            });
        });
        if (searchInput) searchInput.addEventListener('input', runFilter);

        window.aleniaRevealAnchor = function(anchorId) {
            const el = document.getElementById(anchorId);
            if (!el) return;
            const hiddenCard = el.closest('.best-card');
            if (hiddenCard && hiddenCard.style.display === 'none') {
                activePart = 'all';
                if (searchInput) searchInput.value = '';
                root.querySelectorAll('.best-chip').forEach(b => b.classList.toggle('active', b.dataset.part === 'all'));
                runFilter();
            }
        };

        runFilter();
    }

    document.addEventListener('DOMContentLoaded', initBestiary);
})();
"""


def _find_plate_src(h3_plain: str, bestiary_plates: dict) -> str:
    for key, src in bestiary_plates.items():
        if h3_plain.startswith(key):
            return src
    return ""


def render_bestiario_page(bk: dict, md_text: str, helpers: dict):
    md_to_html = helpers["md_to_html"]
    inline_md = helpers["inline_md"]
    slugify = helpers["slugify"]
    encrypt_payload = helpers["encrypt_payload"]
    gm_password = helpers["gm_password"]
    bestiary_plates = helpers["bestiary_plates"]
    link_codex_fn = helpers["link_codex_fn"]
    lock_svg = helpers["lock_svg"]

    # Dividir por seções `## `
    sections = re.split(r"(?m)^(?=## )", md_text)
    intro_html = ""
    toc_items = []
    parts_html = []
    secret_stats_map = {}

    for sec in sections:
        sec = sec.strip()
        if not sec.startswith("## "):
            continue
        first_line = sec.splitlines()[0]
        h2_raw = first_line[3:].strip()
        h2_plain = re.sub(r"\*+|`", "", h2_raw).strip()

        if h2_plain.startswith("Como Ler as Fichas"):
            h_intro, i_toc = md_to_html(sec, id_prefix="intro-", card_h3=False, inject_maps=False)
            intro_html = f'<section class="best-intro-box">{h_intro}</section>'
            for lvl, lbl, hid in i_toc:
                if lvl == 2:
                    toc_items.append((2, lbl, hid))
            continue

        # Identificar qual Parte (I..VI)
        part_slug = slugify(h2_plain)
        part_short = h2_plain
        for p_slug, p_match, p_short in PARTS_META:
            if re.match(rf"^{re.escape(p_match)}\b", h2_plain):
                part_slug = p_slug
                part_short = p_short
                break

        toc_items.append((2, h2_plain, part_slug))

        # Separar preâmbulo da Parte (ex. callout WARNING/NOTE) e as criaturas `### N. ...`
        sub_blocks = re.split(r"(?m)^(?=### \d+\.)", sec)
        part_head_md = "\n".join(sub_blocks[0].splitlines()[1:]).strip()
        part_head_md = re.sub(r"^---\s*$|\n---\s*$", "", part_head_md, flags=re.M).strip()
        part_note_html = ""
        if part_head_md:
            part_note_html, _ = md_to_html(part_head_md, id_prefix=f"{part_slug}-note-", card_h3=False, inject_maps=False)

        cards_html = []
        for cb in sub_blocks[1:]:
            lines = cb.strip().splitlines()
            h3_raw = lines[0][4:].strip()
            h3_plain = re.sub(r"\*+|`", "", h3_raw).strip()
            m_num = re.match(r"^(\d+)\.", h3_plain)
            num_id = m_num.group(1) if m_num else slugify(h3_plain)
            stat_key = f"b-{num_id}"
            card_id = slugify(h3_plain)
            toc_items.append((3, h3_plain, card_id))

            # Extrair a linha de descrição em itálico (pública) e separar do bloco de ficha (selado)
            body_lines = [ln for ln in lines[1:] if ln.strip() != "---"]
            lore_line = ""
            stat_start = 0
            for idx_ln, ln in enumerate(body_lines):
                s = ln.strip()
                if not s:
                    continue
                if s.startswith("*") and s.endswith("*") and not s.startswith("**"):
                    lore_line = s[1:-1].strip()
                    stat_start = idx_ln + 1
                else:
                    stat_start = idx_ln
                break

            stat_md = "\n".join(body_lines[stat_start:]).strip()
            stat_html, _ = md_to_html(stat_md, id_prefix=f"{stat_key}-", card_h3=False, inject_maps=False)
            stat_html = link_codex_fn(stat_html)

            plate_src = _find_plate_src(h3_plain, bestiary_plates)
            plate_html = (
                f'<figure class="best-plate">'
                f'<img class="js-zoomable-img" src="{plate_src}" alt="Ilustração — {html.escape(h3_plain)}" loading="lazy" decoding="async"/>'
                f'</figure>'
                if plate_src
                else ""
            )
            lore_html = f'<p class="best-lore">{inline_md(lore_line)}</p>' if lore_line else ""

            if gm_password:
                secret_stats_map[stat_key] = stat_html
                stat_slot_html = f"""
                <div class="best-stat-slot" data-stat-id="{stat_key}" data-locked="true">
                    <div class="best-stat-locked">
                        <span class="best-stat-locked-lbl">{lock_svg}<span>Ficha de Combate, Atributos &amp; Em Cena (Selo do Mestre • AES-256)</span></span>
                        <button type="button" class="best-card-unlock-trigger">Destrancar Fichas</button>
                    </div>
                    <div class="best-stat-unlocked"></div>
                </div>
                """
            else:
                stat_slot_html = f"""
                <div class="best-stat-slot" data-stat-id="{stat_key}" data-locked="false">
                    <div class="best-stat-unlocked">{stat_html}</div>
                </div>
                """

            cards_html.append(f"""
            <article id="{card_id}" class="best-card">
                <div class="best-card-head">
                    <h3>{inline_md(h3_raw)}</h3>
                    <span class="best-part-pill">{html.escape(part_short)}</span>
                </div>
                {plate_html}
                {lore_html}
                {stat_slot_html}
            </article>
            """)

        parts_html.append(f"""
        <section id="{part_slug}" class="best-part-section" data-part="{part_slug}">
            <h2>{inline_md(h2_raw)}</h2>
            {part_note_html}
            <div class="best-stack">{"".join(cards_html)}</div>
        </section>
        """)

    # Pacote criptografado único AES-256-GCM contendo TODAS as fichas de combate
    total_cards = len(secret_stats_map)
    cipher_tag = ""
    unlock_bar_html = ""
    if gm_password and secret_stats_map:
        cipher_json = encrypt_payload(json.dumps(secret_stats_map, ensure_ascii=False), gm_password)
        safe_cipher = cipher_json.replace("</", "<\\/")
        cipher_tag = f'<script id="bestiary-stats-cipher" type="application/json">{safe_cipher}</script>'
        unlock_bar_html = f"""
        <div id="best-unlock-bar" class="best-unlock-bar">
            <div class="best-unlock-info">
                <div class="best-unlock-title">Galeria Pública &amp; Fichas Seladas do Mestre</div>
                <p class="best-unlock-sub">Todas as {total_cards} pinturas e descrições em itálico estão abertas. Insira a senha do Mestre para revelar todas as fichas de combate e notas <em>Em Cena</em> de uma só vez.</p>
            </div>
            <form id="best-unlock-form" class="best-unlock-form">
                <input id="best-pwd-input" type="password" class="gm-pwd-input" placeholder="Senha do Mestre..." autocomplete="current-password" required/>
                <button type="submit" class="gm-unlock-btn">Destrancar {total_cards} Fichas</button>
            </form>
            <div class="best-unlocked-badge">{lock_svg}<span>{total_cards} Fichas de Combate Destrancadas nesta Sessão</span></div>
            <div id="best-unlock-err" class="best-unlock-err" aria-live="polite"></div>
        </div>
        """

    part_chips = [f'<button type="button" class="best-chip active" data-part="all">Todas ({total_cards})</button>']
    for p_slug, _p_match, p_short in PARTS_META:
        part_chips.append(f'<button type="button" class="best-chip" data-part="{p_slug}">{html.escape(p_short)}</button>')

    toolbar_html = f"""
    <div class="best-toolbar" role="region" aria-label="Filtros do Bestiário">
        <div class="best-chips">{"".join(part_chips)}</div>
        <div class="best-search-row">
            <input id="best-search" class="best-search-input" type="search" placeholder="Filtrar criatura por nome, região, ataque ou palavra-chave..." aria-label="Filtrar criaturas do Bestiário"/>
            <span id="best-count" class="best-count">{total_cards} de {total_cards} criaturas</span>
        </div>
    </div>
    """

    full_body = (
        cipher_tag
        + intro_html
        + f'<div id="bestiary-explorer">{unlock_bar_html}{toolbar_html}{"".join(parts_html)}</div>'
    )
    return full_body, toc_items

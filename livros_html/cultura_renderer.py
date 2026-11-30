#!/usr/bin/env python3
"""
Renderizador Editorial Interativo do Tomo XIX — Guia Cultural das Cinco Terras de Alenia
- 6 Zonas Culturais (Aurora, Conselho das Copas, Corallis, Gaddra, Kalis, Fronteira & Gente do Mar)
- 7 Cadernos Temáticos por Região (42 cadernos completos) + 26 Pranchas Renascentistas em Alta Resolução
- Filtro Cruzado Região × Tema + Busca Instantânea (permite ler uma região completa OU comparar um tema entre as 6 culturas!)
- Catálogo Prático K01–K30 (Padrão Prata) com âncoras do Códice + Caderno Reservado ao Mestre em AES-256-GCM
- Compatível nativamente com Modo Vigília (escuro) e Modo Pergaminho (claro)
"""
import html
import re

REGIONS_META = [
    {
        "slug": "aurora",
        "match": "Região I",
        "short": "Aurora",
        "title": "Reino Capital de Aurora",
        "badge": "Feudal • Temperado",
        "captions": {
            "higiene": "Prancha I-A — Higiene em Aurora: pente duplo de chifre bovino, escova de cerdas de javali, sabão de sebo e alfazema, navalha dobrável, bacia de cobre estanhado e molho de latão.",
            "medicina": "Prancha I-B — Medicina & Próteses de Aurora: serra de amputação em arco, cautério de ferro, lancetas de latão, perna de freixo articulada em couro fervido, muleta axilar e tinturas.",
            "indumentaria": "Prancha I-C — Indumentária & Calçados de Aurora: lã cardada, gibão de corte, botas altas pregueadas de montaria, capuz-chaperon de feltro e faixa de luto em cinza-chumbo.",
            "festivais": "Prancha I-D — Festivais, Música & Jogos de Aurora: Vigília da Chama de Inverno sob lanternas de chifre, alaúde, viola de arco, dados de osso e tabuleiro Cerco de Altavanne.",
        },
    },
    {
        "slug": "copas",
        "match": "Região II",
        "short": "Conselho das Copas",
        "title": "Conselho das Copas (Cidades Suspensas)",
        "badge": "Arborícola • Pontes Pênseis",
        "captions": {
            "higiene": "Prancha II-A — Higiene nas Copas: pente largo de cedro, gravetos mastigáveis de bétula/salgueiro, esponja vegetal, jarra de água da chuva filtrada em carvão, pente fino de osso e bálsamo de pinheiro.",
            "medicina": "Prancha II-B — Medicina & Próteses das Copas: talas flexíveis de casca de salgueiro, tipóia de suspensão com roldana, ventosas de cabaça, agulhas de espinho com tendão, bengala-gancho de raiz e cataplasmas de musgo.",
            "indumentaria": "Prancha II-C — Indumentária & Calçados das Copas: túnicas curtas e calças reforçadas para escalada, capas impermeabilizadas, botas macias de sola ranhurada antiderrapante, mitenes sem dedos e contas de madeira.",
            "festivais": "Prancha II-D — Festivais, Música & Jogos das Copas: Festival das Pontes Iluminadas no Equinócio, flautas de madeira doce, tambores de moldura e Equilíbrio de Galhos sobre seixos de rio.",
        },
    },
    {
        "slug": "corallis",
        "match": "Região III",
        "short": "Corallis",
        "title": "Liga Talassocrática de Corallis",
        "badge": "Marítimo • Baldbella & Stoneforge",
        "captions": {
            "higiene": "Prancha III-A — Higiene & Termas de Corallis: estrígil curvo de bronze, frascos de vidro soprado com óleo de oliva e água floral, esponja marinha, pedra-pomes, espelho de prata-estanho e sal esfoliante.",
            "medicina": "Prancha III-B — Escola Cirúrgica de Baldbella & Próteses de Stoneforge: mão mecânica articulada de latão e couro com trava de catraca, mangote porta-pena, fórceps calibrados, lupa de cristal e estojo de suturas de seda.",
            "indumentaria": "Prancha III-C — Indumentária & Calçados de Corallis: linho plissado e seda índigo/coral, chapéus de aba contra o sol, sandálias trançadas, sapatos baixos de mercador e anel-sinete para cera azul.",
            "festivais": "Prancha III-D — Festivais, Música & Jogos de Corallis: Procissão das Barcas de Coral nos canais, máscaras pintadas de Baldbella, bandolim, cítara marítima e tabuleiro mercantil Conto de Coral.",
        },
    },
    {
        "slug": "gaddra",
        "match": "Região IV",
        "short": "Gaddra",
        "title": "Confederação Tribal de Gaddra",
        "badge": "Deserto • Rota do Sal",
        "captions": {
            "higiene": "Prancha IV-A — Higiene do Deserto em Gaddra: gravetos miswak, pote de latão de kohl com aplicador contra o reflexo solar, bandeja de areia perfumada para ablução seca, pente de osso de camelo, sabão de sal de Bayd e tesoura de mola.",
            "medicina": "Prancha IV-B — Botica & Próteses de Gaddra: ventosas de cobre martelado, almofariz de basalto com mel cru e especiarias, cauterizador fino, perna-de-duna de madeira oca com pé alargado de couro e tapa-olho ventilado de latão.",
            "indumentaria": "Prancha IV-C — Indumentária & Calçados de Gaddra: túnicas amplas em camadas, método de dobra do turbante e véu facial contra poeira, manto listrado de lã de cabra, botas baixas com polainas amarradas e braceletes de cobre.",
            "festivais": "Prancha IV-D — Festivais, Música & Jogos de Gaddra: Noite das Cisternas Cheias sob fogueiras e palmeiras, alaúde ud, tambor de cálice em barro pintado e jogo estratégico Covas do Oásis.",
        },
    },
    {
        "slug": "kalis",
        "match": "Região V",
        "short": "Kalis",
        "title": "Despotado Velado de Kalis",
        "badge": "Floresta Negra • Inverno & Vidro",
        "captions": {
            "higiene": "Prancha V-A — Higiene & Vapor em Kalis: escova dura de crina para fricção a seco, balde de carvalho e concha de vapor com feixe de bétula (venik), cera negra de barba, cristal de pedra-ume, pente de ferro escurecido e lenço de zimbro.",
            "medicina": "Prancha V-B — Físicos Velados & Próteses de Kalis: bisturis em vidro negro temperado, máscara de linho contra miasmas, torniquete de pino giratório, mangote de ferro escurecido com gancho/broquel intercambiável e frascos de carvão ativado.",
            "indumentaria": "Prancha V-C — Indumentária & Calçados de Kalis: sobretudos pesados de lã carvão e verde-pinho com gola de pele, véu facial de inverno, luvas espessas, botas com tachas de ferro para gelo e broche de prata escurecida.",
            "festivais": "Prancha V-D — Festivais, Música & Jogos de Kalis: Noite das Velas Negras e do Degelo à margem do rio, harpa de colo em ferro e madeira, sinos de bronze e tabuleiro tático Sombra no Tabuleiro.",
        },
    },
    {
        "slug": "mar",
        "match": "Região VI",
        "short": "Fronteira & Mar",
        "title": "Terras de Fronteira & Gente do Mar",
        "badge": "Estuários • Ravena & Costa Norte",
        "captions": {
            "higiene": "Prancha VI-A — Higiene de Convés & Fronteira: navalha larga em couro engraxado, sabão grosso de salmoura com alça de cabo, pente de osso/barbatana de baleia, escova de mão, saco de cinza contra alcatrão e unguento de óleo de foca.",
            "medicina": "Prancha VI-B — Cirurgia de Bordo & Próteses Navais: gancho de abordagem em lona alcatroada, perna de carvalho com ponta encordoada antiderrapante, serra curta de convés, saca-farpas de arpão, ferro de breu e aguardente.",
            "indumentaria": "Prancha VI-C — Indumentária & Calçados do Mar: casaco de lona encerada e alcatroada, camisola grossa de lã crua, botas dobráveis de pescador até a coxa, capa de pele do Norte e o brinco de prata de sepultamento.",
            "festivais": "Prancha VI-D — Festivais, Música & Jogos do Mar: Queima do Barco-Efígie ao crepúsculo no cais, gaita de foles rústica de couro, tambor de barril e caneca de couro com dados de osso para Maré Alta.",
        },
    },
]

THEMES_META = [
    ("higiene", "1. Higiene", "Higiene & Cuidados Pessoais"),
    ("medicina", "2. Medicina & Próteses", "Medicina, Cirurgia & Próteses"),
    ("indumentaria", "3. Indumentária", "Indumentária, Calçados & Adornos"),
    ("festivais", "4. Festivais", "Festivais & Calendário Sazonal"),
    ("ritos", "5. Ritos de Passagem", "Ritos de Passagem & Funerais"),
    ("etiqueta", "6. Etiqueta & Tabus", "Etiqueta, Hospitalidade & Tabus"),
    ("jogos", "7. Jogos & Música", "Jogos de Taverna, Música & Lazer"),
]

THEME_PREFIX_TO_SLUG = {
    "1.": "higiene",
    "2.": "medicina",
    "3.": "indumentaria",
    "4.": "festivais",
    "5.": "ritos",
    "6.": "etiqueta",
    "7.": "jogos",
}

CULTURA_CSS = r"""
/* ==========================================================================
   TOMO XIX — GUIA CULTURAL DAS CINCO TERRAS DE ALENIA
   Compatível nativamente com Modo Vigília (escuro) e Modo Pergaminho (claro)
   ========================================================================== */
.cult-hero {
    display: grid;
    grid-template-columns: 215px minmax(0, 1fr);
    gap: 24px;
    align-items: center;
    padding: 24px 26px;
    margin-bottom: 24px;
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border-strong);
    border-radius: 10px;
    box-shadow: var(--site-shadow-sm);
}
.cult-hero-cover {
    margin: 0;
    padding: 6px;
    background: var(--site-surface-2);
    border: 1px solid var(--site-border-strong);
    border-radius: 7px;
}
.cult-hero-cover img {
    display: block;
    width: 100%;
    aspect-ratio: 3 / 4;
    object-fit: cover;
    border-radius: 4px;
    cursor: zoom-in;
}
.cult-kicker {
    font-family: var(--font-display);
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--site-gold-strong);
    margin-bottom: 6px;
}
html[data-theme="pergaminho"] .cult-kicker { color: var(--site-crimson); }
.cult-title {
    font-family: var(--font-display) !important;
    font-size: clamp(1.65rem, 2.8vw, 2.35rem) !important;
    line-height: 1.15 !important;
    color: var(--site-heading) !important;
    margin: 0 0 8px 0 !important;
    padding: 0 !important;
    border: none !important;
}
.cult-sub {
    font-family: var(--font-ui);
    font-size: 14.5px;
    line-height: 1.48;
    color: var(--site-text-muted);
    margin: 0 0 12px 0;
}
.cult-epigraph {
    font-family: var(--font-prose);
    font-style: italic;
    font-size: 15.5px;
    line-height: 1.5;
    color: var(--site-text);
    margin: 0 0 14px 0;
    padding: 9px 14px;
    border-left: 3px solid var(--site-gold);
    background: var(--site-surface);
    border-radius: 0 6px 6px 0;
}
.cult-stats {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}
.cult-pill {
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

/* BARRA DE FILTROS CRUZADOS (REGIÃO × TEMA + BUSCA) */
.cult-toolbar {
    position: relative;
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border-strong);
    border-radius: 10px;
    padding: 14px 16px;
    margin: 0 0 26px 0;
    box-shadow: var(--site-shadow-sm);
    display: flex;
    flex-direction: column;
    gap: 10px;
}
.cult-toolbar-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 7px;
}
.cult-toolbar-label {
    font-family: var(--font-display);
    font-size: 11.5px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--site-gold-strong);
    min-width: 74px;
}
html[data-theme="pergaminho"] .cult-toolbar-label { color: var(--site-crimson); }
.cult-chip {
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
    transition: background-color 0.14s ease, border-color 0.14s ease, color 0.14s ease;
}
.cult-chip:hover {
    border-color: var(--site-gold);
    color: var(--site-heading);
    background: var(--site-surface-hover);
}
.cult-chip.active {
    background: var(--site-crimson);
    border-color: var(--site-gold);
    color: #fbf5e6;
    font-weight: 600;
}
.cult-search-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
    padding-top: 6px;
    border-top: 1px solid var(--site-border);
}
.cult-search-input {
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
.cult-search-input::placeholder { color: var(--site-text-dim); }
.cult-count {
    font-family: var(--font-ui);
    font-size: 12.5px;
    color: var(--site-text-muted);
    font-variant-numeric: tabular-nums;
}
.cult-reset-btn {
    height: 34px;
    padding: 0 12px;
    border-radius: 6px;
    border: 1px solid var(--site-border);
    background: var(--site-surface-2);
    color: var(--site-heading);
    font-family: var(--font-ui);
    font-size: 12.5px;
    font-weight: 600;
    cursor: pointer;
}
.cult-reset-btn:hover { border-color: var(--site-gold); }

/* BLOCOS REGIONAIS & CARTÕES TEMÁTICOS ILUSTRADOS */
.cult-region-block {
    margin: 0 0 36px 0;
    padding: 22px 24px 26px;
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border-strong);
    border-radius: 10px;
    scroll-margin-top: 84px;
}
.cult-region-head {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    justify-content: space-between;
    gap: 10px;
    padding-bottom: 10px;
    margin-bottom: 12px;
    border-bottom: 1px solid var(--site-border);
}
.cult-region-head h2 {
    margin: 0 !important;
    padding: 0 !important;
    border: none !important;
}
.cult-region-badge {
    font-family: var(--font-ui);
    font-size: 12px;
    font-weight: 600;
    padding: 3px 10px;
    border-radius: 5px;
    background: var(--site-surface-2);
    border: 1px solid var(--site-border);
    color: var(--site-gold-strong);
}
html[data-theme="pergaminho"] .cult-region-badge { color: var(--site-crimson); }
.cult-region-intro {
    font-family: var(--font-prose);
    font-style: italic;
    font-size: 16.5px;
    color: var(--site-text-muted);
    margin: 0 0 18px 0;
    max-width: 76ch;
}

.cult-topics-stack {
    display: flex;
    flex-direction: column;
    gap: 18px;
}
.cult-topic-card {
    background: var(--site-surface);
    border: 1px solid var(--site-border);
    border-radius: 9px;
    padding: 18px 22px 20px;
    scroll-margin-top: 88px;
}
.cult-topic-head {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 12px;
    padding-bottom: 8px;
    border-bottom: 1px solid var(--site-border);
}
.cult-topic-head h3 {
    margin: 0 !important;
    font-size: 1.28rem !important;
}
.cult-topic-region-tag {
    font-family: var(--font-ui);
    font-size: 11.5px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    padding: 3px 9px;
    border-radius: 4px;
    background: var(--site-surface-2);
    color: var(--site-text-muted);
    border: 1px solid var(--site-border);
}
.cult-plate {
    margin: 0 0 16px 0;
    padding: 8px;
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border-strong);
    border-radius: 8px;
}
.cult-plate img {
    display: block;
    width: 100%;
    height: auto;
    max-height: 490px;
    object-fit: contain;
    border-radius: 5px;
    cursor: zoom-in;
}
.cult-plate figcaption {
    margin-top: 8px;
    text-align: center;
    font-family: var(--font-ui);
    font-size: 12.5px;
    line-height: 1.42;
    color: var(--site-text-muted);
}
.cult-topic-body p,
.cult-topic-body ul,
.cult-topic-body ol {
    max-width: 74ch;
}
.cult-topic-body p:last-child,
.cult-topic-body ul:last-child {
    margin-bottom: 0;
}

.cult-empty-msg {
    display: none;
    padding: 28px 20px;
    text-align: center;
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border);
    border-radius: 8px;
    color: var(--site-text-muted);
    font-family: var(--font-ui);
    font-size: 14.5px;
    margin-bottom: 24px;
}

.cult-special-section {
    margin: 0 0 32px 0;
    padding: 22px 24px;
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border-strong);
    border-radius: 10px;
}
.cult-special-section h2 { margin-top: 0 !important; }

@media (max-width: 760px) {
    .cult-hero {
        grid-template-columns: 1fr;
        padding: 18px;
        gap: 16px;
    }
    .cult-hero-cover {
        max-width: 170px;
    }
    .cult-toolbar {
        position: static;
        padding: 12px;
    }
    .cult-region-block,
    .cult-special-section {
        padding: 16px 14px 18px;
    }
    .cult-topic-card {
        padding: 14px 14px 16px;
    }
}
"""

CULTURA_JS = r"""
(() => {
    function initCulturaFilters() {
        const root = document.getElementById('cultura-explorer');
        if (!root) return;

        let activeRegion = 'all';
        let activeTheme = 'all';
        const searchInput = document.getElementById('cult-search');
        const countEl = document.getElementById('cult-count');
        const emptyEl = document.getElementById('cult-empty');
        const resetBtn = document.getElementById('cult-reset');
        const regionBlocks = Array.from(root.querySelectorAll('.cult-region-block'));
        const topicCards = Array.from(root.querySelectorAll('.cult-topic-card'));

        function applyFilters() {
            const q = (searchInput && searchInput.value ? searchInput.value : '').trim().toLowerCase();
            let visibleCards = 0;

            regionBlocks.forEach(rb => {
                const reg = rb.dataset.region;
                const matchReg = (activeRegion === 'all' || reg === activeRegion);
                let regVisCount = 0;
                const cards = Array.from(rb.querySelectorAll('.cult-topic-card'));
                cards.forEach(card => {
                    const th = card.dataset.theme;
                    const matchTheme = (activeTheme === 'all' || th === activeTheme);
                    const matchQ = !q || card.textContent.toLowerCase().includes(q) || rb.dataset.regionName.toLowerCase().includes(q);
                    const show = matchReg && matchTheme && matchQ;
                    card.style.display = show ? '' : 'none';
                    if (show) {
                        regVisCount++;
                        visibleCards++;
                    }
                });
                rb.style.display = regVisCount > 0 ? '' : 'none';
            });

            if (countEl) {
                countEl.textContent = `Exibindo ${visibleCards} de ${topicCards.length} cadernos culturais`;
            }
            if (emptyEl) {
                emptyEl.style.display = visibleCards === 0 ? 'block' : 'none';
            }
        }

        root.querySelectorAll('.cult-chip-region').forEach(btn => {
            btn.addEventListener('click', () => {
                activeRegion = btn.dataset.region;
                root.querySelectorAll('.cult-chip-region').forEach(b => b.classList.toggle('active', b === btn));
                applyFilters();
            });
        });

        root.querySelectorAll('.cult-chip-theme').forEach(btn => {
            btn.addEventListener('click', () => {
                activeTheme = btn.dataset.theme;
                root.querySelectorAll('.cult-chip-theme').forEach(b => b.classList.toggle('active', b === btn));
                applyFilters();
            });
        });

        if (searchInput) {
            searchInput.addEventListener('input', applyFilters);
        }

        if (resetBtn) {
            resetBtn.addEventListener('click', () => {
                activeRegion = 'all';
                activeTheme = 'all';
                if (searchInput) searchInput.value = '';
                root.querySelectorAll('.cult-chip-region').forEach(b => b.classList.toggle('active', b.dataset.region === 'all'));
                root.querySelectorAll('.cult-chip-theme').forEach(b => b.classList.toggle('active', b.dataset.theme === 'all'));
                applyFilters();
            });
        }

        // Permitir que saltos de âncora (#k01, #regiao-..., #aurora-higiene) destravem filtros ocultos
        window.aleniaRevealAnchor = function(anchorId) {
            const target = document.getElementById(anchorId);
            if (!target) return;
            const hiddenCard = target.closest('.cult-topic-card');
            const hiddenReg = target.closest('.cult-region-block');
            if ((hiddenCard && hiddenCard.style.display === 'none') || (hiddenReg && hiddenReg.style.display === 'none')) {
                if (resetBtn) resetBtn.click();
            }
        };

        applyFilters();
    }

    document.addEventListener('DOMContentLoaded', initCulturaFilters);
})();
"""


def _inject_k_anchors(table_html: str, id_prefix: str = "") -> str:
    """Injeta âncoras id='k01'..'k30' (ou 't19-k01'..'t19-k30') na primeira coluna da tabela do Catálogo K01–K30."""
    def repl(m):
        td_attrs = m.group(1)
        code = m.group(2).upper()
        cid = f"{id_prefix}{code.lower()}"
        return f'<tr><td id="{cid}"{td_attrs}><span class="codex-anchor" id="codex-{cid}"></span><code>{code}</code></td>'
    return re.sub(r"<tr><td([^>]*)><code>(K\d{2})</code></td>", repl, table_html)


def render_cultura_page(bk: dict, md_text: str, helpers: dict):
    md_to_html = helpers["md_to_html"]
    inline_md = helpers["inline_md"]
    make_gm_gate_block = helpers["make_gm_gate_block"]
    render_toc_items = helpers["render_toc_items"]

    # 1. Separar Caderno Reservado ao Mestre (<!-- GM_SECRET_START --> ... <!-- GM_SECRET_END -->)
    gm_secret_md = ""
    public_md = md_text
    m_gm = re.search(r"<!--\s*GM_SECRET_START\s*-->(.*?)<!--\s*GM_SECRET_END\s*-->", md_text, flags=re.S)
    if m_gm:
        gm_secret_md = m_gm.group(1).strip()
        public_md = (md_text[:m_gm.start()] + md_text[m_gm.end():]).strip()

    # 2. Dividir o texto público por seções `## `
    parts = re.split(r"(?m)^(?=## )", public_md)
    intro_sec_md = ""
    region_mds = {}
    funeral_sec_md = ""
    catalog_sec_md = ""

    for p in parts:
        p = p.strip()
        if not p.startswith("## "):
            continue
        first_line = p.splitlines()[0]
        matched_reg = None
        for rm in REGIONS_META:
            if re.search(rf"\b{re.escape(rm['match'])}\b", first_line):
                matched_reg = rm["slug"]
                break
        if matched_reg:
            region_mds[matched_reg] = p
        elif "Como Usar Este Guia" in first_line:
            intro_sec_md = p
        elif "Prancha Comparativa" in first_line:
            funeral_sec_md = p
        elif "Catálogo Prático" in first_line:
            catalog_sec_md = p

    toc_items = []

    # 3. Hero Editorial
    hero_html = f"""
    <header class="cult-hero">
        <figure class="cult-hero-cover">
            <img class="js-zoomable-img" src="{bk['cover_map']}" alt="Capa — {html.escape(bk['title'])}" decoding="async"/>
        </figure>
        <div>
            <div class="cult-kicker">Tomo XIX • Almanaque Etnográfico &amp; Artes do Corpo</div>
            <h1 class="cult-title">{html.escape(bk['title'])}</h1>
            <p class="cult-sub">{html.escape(bk['subtitle'])}</p>
            <blockquote class="cult-epigraph">{html.escape(bk['epigraph'])}</blockquote>
            <div class="cult-stats">
                <span class="cult-pill">6 Zonas Culturais</span>
                <span class="cult-pill">42 Cadernos Temáticos</span>
                <span class="cult-pill">26 Pranchas Ilustradas</span>
                <span class="cult-pill">Catálogo K01–K30</span>
            </div>
        </div>
    </header>
    """

    # 4. Seção Introdutória + Quadro Comparativo
    intro_html = ""
    if intro_sec_md:
        i_html, i_toc = md_to_html(intro_sec_md, id_prefix="intro-", card_h3=False, inject_maps=False)
        intro_html = f'<section class="cult-special-section">{i_html}</section>'
        for lvl, lbl, hid in i_toc:
            if lvl == 2:
                toc_items.append((2, lbl, hid))

    # 5. Toolbar de Filtros Cruzados (Região × Tema)
    reg_chips = ['<button type="button" class="cult-chip cult-chip-region active" data-region="all">Todas (6)</button>']
    for rm in REGIONS_META:
        reg_chips.append(
            f'<button type="button" class="cult-chip cult-chip-region" data-region="{rm["slug"]}">{html.escape(rm["short"])}</button>'
        )

    theme_chips = ['<button type="button" class="cult-chip cult-chip-theme active" data-theme="all">Todos os 7 Temas</button>']
    for t_slug, t_short, _t_full in THEMES_META:
        theme_chips.append(
            f'<button type="button" class="cult-chip cult-chip-theme" data-theme="{t_slug}">{html.escape(t_short)}</button>'
        )

    toolbar_html = f"""
    <div class="cult-toolbar" role="region" aria-label="Filtros do Guia Cultural">
        <div class="cult-toolbar-row">
            <span class="cult-toolbar-label">Região</span>
            {"".join(reg_chips)}
        </div>
        <div class="cult-toolbar-row">
            <span class="cult-toolbar-label">Costume</span>
            {"".join(theme_chips)}
        </div>
        <div class="cult-search-row">
            <input id="cult-search" class="cult-search-input" type="search" placeholder="Filtrar por item, prótese, pente, sabão, bota, festival, rito ou tabu..." aria-label="Buscar no Guia Cultural"/>
            <span id="cult-count" class="cult-count">Exibindo 42 de 42 cadernos culturais</span>
            <button id="cult-reset" class="cult-reset-btn" type="button">Limpar Filtros</button>
        </div>
    </div>
    <div id="cult-empty" class="cult-empty-msg">Nenhum caderno cultural corresponde à combinação atual de filtros. Clique em <strong>Limpar Filtros</strong> para ver todas as regiões.</div>
    """

    # 6. Renderizar cada uma das 6 Regiões com seus 7 subcapítulos e 4 pranchas exclusivas
    regions_html_parts = []
    for rm in REGIONS_META:
        slug = rm["slug"]
        raw_reg = region_mds.get(slug, "")
        if not raw_reg:
            continue

        reg_id = f"regiao-{slug}"
        toc_items.append((2, rm["title"], reg_id))

        # Separar introdução da região (antes do primeiro ###) e os 7 ### subcapítulos
        sub_parts = re.split(r"(?m)^(?=### )", raw_reg)
        header_chunk = sub_parts[0]
        intro_lines = [ln.strip() for ln in header_chunk.splitlines()[1:] if ln.strip() and not ln.strip().startswith("---")]
        reg_intro_md = " ".join(intro_lines)
        reg_intro_html = inline_md(reg_intro_md) if reg_intro_md else ""

        cards_html = []
        for sp in sub_parts[1:]:
            lines = sp.strip().splitlines()
            h3_title = lines[0].lstrip("#").strip()
            body_md = "\n".join(lines[1:]).strip()
            body_md = re.sub(r"\n---\s*$", "", body_md).strip()

            # Identificar slug do tema pelo prefixo numérico "1." .. "7."
            t_slug = "outro"
            for pref, ts in THEME_PREFIX_TO_SLUG.items():
                if h3_title.startswith(pref):
                    t_slug = ts
                    break

            card_id = f"{slug}-{t_slug}"
            toc_items.append((3, f"{rm['short']} — {h3_title}", card_id))

            plate_html = ""
            if t_slug in ("higiene", "medicina", "indumentaria", "festivais"):
                img_path = f"assets/cultura/{t_slug}_{slug}.jpg"
                cap = rm["captions"].get(t_slug, f"{h3_title} — {rm['title']}")
                plate_html = (
                    f'<figure class="cult-plate">'
                    f'<img class="js-zoomable-img" src="{img_path}" alt="{html.escape(cap)}" loading="lazy" decoding="async"/>'
                    f'<figcaption>{html.escape(cap)}</figcaption>'
                    f'</figure>'
                )

            body_rendered, _ = md_to_html(body_md, id_prefix=f"{card_id}-", card_h3=False, inject_maps=False)
            cards_html.append(f"""
            <article id="{card_id}" class="cult-topic-card" data-theme="{t_slug}">
                <div class="cult-topic-head">
                    <h3>{html.escape(h3_title)}</h3>
                    <span class="cult-topic-region-tag">{html.escape(rm['short'])}</span>
                </div>
                {plate_html}
                <div class="cult-topic-body">{body_rendered}</div>
            </article>
            """)

        regions_html_parts.append(f"""
        <section id="{reg_id}" class="cult-region-block" data-region="{slug}" data-region-name="{html.escape(rm['title'])}">
            <div class="cult-region-head">
                <h2>{html.escape(rm['title'])}</h2>
                <span class="cult-region-badge">{html.escape(rm['badge'])}</span>
            </div>
            <p class="cult-region-intro">{reg_intro_html}</p>
            <div class="cult-topics-stack">{"".join(cards_html)}</div>
        </section>
        """)

    # 7. Prancha Comparativa de Ritos Funerários (418 EF)
    funeral_html = ""
    if funeral_sec_md:
        f_html, f_toc = md_to_html(funeral_sec_md, id_prefix="fun-", card_h3=False, inject_maps=False)
        for lvl, lbl, hid in f_toc:
            if lvl == 2:
                toc_items.append((2, lbl, hid))
        funeral_plate = (
            '<figure class="cult-plate">'
            '<img class="js-zoomable-img" src="assets/cultura/ritos_funerarios_418ef.jpg" '
            'alt="Prancha Comparativa — Ritos Funerários e Proteções contra os Mortos em 418 EF" loading="lazy" decoding="async"/>'
            '<figcaption>Prancha Especial — Ritos Funerários e Proteções contra o Retorno dos Mortos nas Cinco Terras (418 EF): '
            'lápide com prego de ferro em Aurora, esquife aéreo nas Copas, cripta caiada com sino em Corallis, câmara de arenito e sal em Gaddra e pira negra em Kalis.</figcaption>'
            '</figure>'
        )
        funeral_html = f'<section id="ritos-funerarios-comparativo" class="cult-special-section">{f_html}{funeral_plate}</section>'

    # 8. Catálogo Prático K01–K30 com âncoras de Códice
    catalog_html = ""
    if catalog_sec_md:
        c_html, c_toc = md_to_html(catalog_sec_md, id_prefix="cat-", card_h3=False, inject_maps=False)
        c_html = _inject_k_anchors(c_html)
        for lvl, lbl, hid in c_toc:
            if lvl == 2:
                toc_items.append((2, lbl, hid))
        catalog_html = f'<section id="catalogo-cultural" class="cult-special-section">{c_html}</section>'

    # 9. Caderno Reservado ao Mestre (AES-256-GCM)
    gm_html = ""
    if gm_secret_md:
        secret_body, secret_toc = md_to_html(gm_secret_md, id_prefix="gm-cult-", card_h3=False, inject_maps=False)
        gm_html = make_gm_gate_block(
            "Caderno Reservado ao Mestre — Códigos Ocultos & Próteses Secretas",
            "Sinais do Submundo em roupas e pentes, próteses modificadas com compartimentos ocultos e gafes diplomáticas das crises de 418 EF.",
            secret_body,
            render_toc_items(secret_toc),
            codex_file=bk["out"],
            compendium_mode=False,
        )

    full_body = (
        hero_html
        + intro_html
        + f'<div id="cultura-explorer">{toolbar_html}{"".join(regions_html_parts)}</div>'
        + funeral_html
        + catalog_html
        + gm_html
    )
    return full_body, toc_items

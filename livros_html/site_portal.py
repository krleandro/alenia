#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Design, Navegação Responsiva e Portal Web de Alenia RPG.
Substitui o antigo leitor de livros simulados (`book-mode`) por uma arquitetura moderna de site:
- Chassi responsivo Mobile-First (360px -> 768px -> 1440px+) em 3 zonas (Pilar Lateral, Palco Fluido, Índice ScrollSpy)
- Duplo modo de superfície: Modo Vigília (escuro sépia/nogueira padrão) e Modo Pergaminho (leitura clara)
- Barra superior com Mega-Menus dos 5 Pilares do Mundo, Busca Global (Ctrl+K) e Selo do Mestre (AES-256-GCM)
- Mapa-Múndi Interativo na Home com dossiês vivos dos 4 Reinos + Incognito
- Filtros instantâneos para catálogos (Kits, Bestiário, Equipamentos, Herbário) e Popover de Referências do Códice
"""
import html
import json
import os
import re

# ==============================================================================
# 1. CONJUNTO DE ÍCONES VETORIAIS (TRAÇO UNIFORME 1.5PX — ZERO EMOJIS NA UI)
# ==============================================================================
ICONS = {
    "crest": '<svg class="ui-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2L4 5.5v6c0 5.25 3.4 9.75 8 11 4.6-1.25 8-5.75 8-11v-6L12 2z"/><path d="M12 6.5v11"/><path d="M8.5 10.5L12 7l3.5 3.5"/></svg>',
    "search": '<svg class="ui-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.8-3.8"/></svg>',
    "moon": '<svg class="ui-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.5 14.5A8.5 8.5 0 0 1 9.5 3.5a8.5 8.5 0 1 0 11 11z"/></svg>',
    "sun": '<svg class="ui-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2.5M12 19.5V22M4.93 4.93l1.77 1.77M17.3 17.3l1.77 1.77M2 12h2.5M19.5 12H22M4.93 19.07l1.77-1.77M17.3 6.7l1.77-1.77"/></svg>',
    "lock": '<svg class="ui-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/><circle cx="12" cy="16" r="1"/></svg>',
    "unlock": '<svg class="ui-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 7.4-2"/></svg>',
    "menu": '<svg class="ui-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
    "close": '<svg class="ui-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6L6 18M6 6l12 12"/></svg>',
    "toc": '<svg class="ui-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 6h16M4 12h10M4 18h13"/></svg>',
    "compass": '<svg class="ui-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><polygon points="15.5 8.5 13.5 13.5 8.5 15.5 10.5 10.5 15.5 8.5"/></svg>',
    "swords": '<svg class="ui-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.5 17.5L3 6V3h3l11.5 11.5"/><path d="M13 19l6-6"/><path d="M16 16l4 4"/><path d="M9.5 17.5L21 6V3h-3L6.5 14.5"/><path d="M11 19l-6-6"/><path d="M8 16l-4 4"/></svg>',
    "codex": '<svg class="ui-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 5.5A2.5 2.5 0 0 1 5.5 3H11v17H5.5A2.5 2.5 0 0 0 3 22.5v-17z"/><path d="M21 5.5A2.5 2.5 0 0 0 18.5 3H13v17h5.5a2.5 2.5 0 0 1 2.5 2.5v-17z"/></svg>',
    "anvil": '<svg class="ui-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 10H3l2 4h2"/><path d="M7 6h11a3 3 0 0 1 3 3v1H7V6z"/><path d="M9 10v5l-3 4h12l-3-4v-5"/></svg>',
    "chevron_down": '<svg class="ui-icon ui-icon-xs" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>',
    "arrow_right": '<svg class="ui-icon ui-icon-xs" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    "download": '<svg class="ui-icon ui-icon-sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12m0 0l-4-4m4 4l4-4"/><path d="M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/></svg>',
    "printer": '<svg class="ui-icon ui-icon-sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9V3h12v6"/><rect x="6" y="14" width="12" height="7"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/></svg>',
    "zoom": '<svg class="ui-icon ui-icon-sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M11 8v6M8 11h6M20 20l-3.8-3.8"/></svg>',
    "arrow_up": '<svg class="ui-icon ui-icon-sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M6 11l6-6 6 6"/></svg>',
}

# ==============================================================================
# 2. ARQUITETURA DE INFORMAÇÃO — OS 5 PILARES DO PORTAL DE ALENIA
# ==============================================================================
PILLARS = [
    {
        "id": "mundo",
        "label": "O Mundo",
        "icon": "compass",
        "summary": "Geopolítica, mapas, feudos, linha do tempo e culturas humanas",
        "items": [
            ("02_Livro_do_Cenario.html", "Cenário & Atlas Continental", "Os 4 reinos, 6 crises de 418 EF e mapas regionais"),
            ("20_Guia_de_Yoketsu.html", "Guia Urbano de Yõketsu (L05)", "5 distritos, 10 ruas com rolador 1d6, 10 marcos, 3 fichas d20 e 3 battlemaps"),
            ("21_Guia_de_Merlinport.html", "Guia Urbano de Merlinport (L02)", "Estuário do Aurélio, 5 distritos, 10 marcos, Marcus Scutauria, Corina e 3 battlemaps"),
            ("22_Guia_de_Vaarsa.html", "Guia Urbano de Vaarsa (L04)", "Garganta de Rubecina, Praça-Forte F09, Lucian Leonastis, Helga, Caelen e 3 battlemaps"),
            ("23_Guia_de_Dahrma.html", "Guia Urbano de Dahrma (L03)", "Celeiro de Aurora, Moinhos, Ponte Seca de 43 EF, Lorian, Sabina, Galeran (Z02) e 3 battlemaps"),
            ("24_Guia_de_Altavanne.html", "Guia Urbano de Altavanne (L01)", "Capital Romana, Paço Real (F10), Fórum Imperial, Subura da Várzea, Valora, Valen, Aurelia e 3 battlemaps"),
            ("25_Guia_de_Fugong.html", "Guia Urbano de Fugong (L22)", "Baía do Vidro Negro em Kalis, choque oriental vs. Kalgard (Z08), Alrun, Astrid, Ragnar e 3 battlemaps"),
            ("26_Guia_das_Cidades_Suspensas.html", "Guia das Cidades Suspensas (L08)", "Copas milenares, Vergod, Derwlyn, pontes destacáveis, Aerwen, Aerdor, Merion (Z03) e 3 battlemaps"),
            ("27_Guia_de_Naasar.html", "Guia Urbano de Naasar (L14)", "Cidade-oásis em Gaddra, Dançarinas dos Véus, Lago Bayd, Cisternas pré-380, Qasir, Zayra, Nadira (Z07) e 3 battlemaps"),
            ("19_Guia_Cultural_de_Alenia.html", "Guia Cultural & Costumes", "Higiene, medicina, próteses, vestes, festivais e ritos nas 6 regiões"),
            ("17_Feudos_Regencias_e_Intrigas.html", "Feudos, Regências & Intrigas", "22 domínios (L01–L22) e 8 frentes quentes (Z01–Z08)"),
            ("11_Cronica_das_Terras_e_das_Mares.html", "Crônica das Terras e das Marés", "Linha do tempo interativa com 100 marcos (T001–T100)"),
            ("16_Feitos_de_Fe_Status_e_Submundo.html", "Fé, Status & Submundo", "Progressão por Feitos nos graus 1 a 5 e tradições"),
            ("05_Onomastica_e_Toponimia.html", "Onomástica & Toponímia", "Línguas, linhagens, patronímicos e etimologia"),
        ],
    },
    {
        "id": "regras",
        "label": "Regras & Criação",
        "icon": "swords",
        "summary": "Sistema d20 sombrio, criação de personagens, kits e domínios",
        "items": [
            ("06_Guia_do_Jogador.html", "Guia Rápido do Jogador", "Comece em minutos: 6 passos de criação e resumo de mesa"),
            ("01_Livro_de_Regras.html", "Sistema de Regras Completo", "Combate tático, perícias livres, 44 talentos, doenças e cura"),
            ("03_Catalogo_de_Kits.html", "Catálogo dos 36 Kits", "Ofícios universais de exploradores com filtro rápido"),
            ("15_Casas_Nobres_e_Fortificacoes.html", "Casas Nobres & Fortificações", "10 fortalezas (F01–F10), guarnições, cercos e simulador"),
        ],
    },
    {
        "id": "enciclopedia",
        "label": "Enciclopédia",
        "icon": "codex",
        "summary": "Figuras históricas, frotas, empório, botânica, culinária e colossos",
        "items": [
            ("13_Grandes_Nomes_e_Feitos_de_Alenia.html", "Grandes Nomes de Alenia", "Galeria biográfica ilustrada de 100 personalidades (N001–N100)"),
            ("18_Animais_Lendarios_de_Alenia.html", "Colossos & Caças Lendárias", "Os 12 soberanos únicos do continente (X01–X12) e planejador"),
            ("14_Mares_Frotas_e_Navegacao.html", "Mares, Frotas & Navegação", "12 navios (E01–E12), artilharia sem pólvora e postos de convés"),
            ("09_Catalogo_de_Equipamentos.html", "Empório & Ofícios", "Mais de 120 equipamentos, ferramentas e preços no Padrão Prata"),
            ("10_Herbario_de_Seleni.html", "Herbário de Seleni", "64 espécies botânicas (H01–H64), preparos e evidência clínica"),
            ("12_Cozinhas_de_Alenia.html", "Cozinhas de Alenia", "44 pratos regionais (C01–C44), fauna e despensa histórica"),
        ],
    },
    {
        "id": "ferramentas",
        "label": "Ferramentas & VTT",
        "icon": "anvil",
        "summary": "Aplicativos web de sessão e plugins oficiais para RRPG Firecast",
        "items": [
            ("biblioteca_3d.html", "Biblioteca 3D de Sellene", "Estante 3D com luz de vela, leitor PDF folheável e anotações locais"),
            ("escudo_mestre.html", "Escudo do Mestre Interativo", "Rolador d20, iniciativa, Golpe Devastador, PNJs e clima ao vivo"),
            ("gerador_tokens.html", "Estúdio Gerador de Tokens", "Crie tokens PNG transparentes em 18 molduras esculpidas HD"),
            ("index.html#firecast-hub", "Plugins RRPG Firecast (.rpk)", "Ficha v2.8, Escudo do Mestre, Casa Nobre, Embarcação e Tokens"),
            ("Alenia_Compendio_Completo.html", "Compêndio Integral (Impressão)", "Edição unificada contínua para consulta única ou exportação PDF"),
        ],
    },
    {
        "id": "mestre",
        "label": "Câmara do Mestre",
        "icon": "lock",
        "summary": "Dossiês criptografados em AES-256-GCM exclusivos para condução",
        "items": [
            ("04_Bestiario_de_Alenia.html", "Bestiário & Ameaças do Mundo", "49 pinturas e descrições abertas em coluna única • fichas seladas ao Mestre"),
            ("07_Aventura_Inicial.html", "Aventura: Cinzas no Estuário", "Campanha introdutória completa entre Merlinport e Specula (Selado)"),
            ("08_Acervo_Oculto_de_Sellene.html", "O Acervo Oculto de Sellene", "Segredos da Coroa, A Sombra, Ferraur, Thanatos e Incognito (Selado)"),
        ],
    },
]

FILE_TO_PILLAR = {}
for _p in PILLARS:
    for _href, _lbl, _sub in _p["items"]:
        _base = _href.split("#")[0]
        if _base != "index.html" and _base not in FILE_TO_PILLAR:
            FILE_TO_PILLAR[_base] = (_p["id"], _p["label"])

# Dados interativos do Mapa-Múndi na Home
REALMS_MAP_DATA = [
    {
        "id": "aurora",
        "name": "Reino Capital de Aurora",
        "x": "44%",
        "y": "46%",
        "ruler": "Alto Rei Severor III Valerion (enfermo) • Regente Valora Valerion",
        "capital": "Altavanne (Vale do Rio Aurélio)",
        "currency": "Áureo (PO) • Escudo de Prata (PP) • Vintém (PC)",
        "feudos": "Altavanne (L01) + 7 Feudos Diretos: Merlinport (L02), Dahrma/Lavroga (L03), Vaarsa (L04), Yõketsu (L05), Altrax (L06), Aeraneas (L07) e Cidades Suspensas (L08)",
        "summary": "Coração político e agrícola do continente, unificado em 356 EF após o abate do dragão A Sombra. Detém o monopólio das Minas de Adamante de Ferraur, mas ferve entre a sucessão contestada em Altavanne, a greve mineradora e disputas em Voernock e nos Pântanos Nebulosos.",
        "map_img": "assets/mapa_regional_aurora.jpg",
        "links": [
            ("02_Livro_do_Cenario.html#2-reino-capital-de-aurora", "Ler Capítulo no Atlas"),
            ("17_Feudos_Regencias_e_Intrigas.html", "Ver os 7 Feudos (L02–L08)"),
            ("07_Aventura_Inicial.html", "Aventura no Estuário"),
        ],
    },
    {
        "id": "corallis",
        "name": "Liga Talassocrática de Corallis",
        "x": "25%",
        "y": "66%",
        "ruler": "Arconte-Regente Corardo della Rocca (em equilíbrio com as 4 Cidades)",
        "capital": "Alineus & Academia de Sellene",
        "currency": "Florim de Coral • Ducado de Prata • Letras em Cera Azul",
        "feudos": "Alineus (L09), Baldbella (L10), Stoneforge (L11), Biemont & Portocala (L12) e Claustro de Sellene (L13)",
        "summary": "Potência marítima, bancária e científica vassala à Coroa. Seus estaleiros em Alineus, cirurgiões em Baldbella, artilharia mecânica sem pólvora em Stoneforge e eruditos em Sellene contrastam com a lei selvagem dos sucateiros de O Ferro Velho e corsários de Ravena.",
        "map_img": "assets/mapa_regional_corallis.jpg",
        "links": [
            ("02_Livro_do_Cenario.html#3-liga-talassocratica-de-corallis", "Explorar Corallis"),
            ("14_Mares_Frotas_e_Navegacao.html", "Frotas & Navegação"),
            ("10_Herbario_de_Seleni.html", "Herbário de Seleni"),
        ],
    },
    {
        "id": "gaddra",
        "name": "Confederação Tribal de Gaddra",
        "x": "57%",
        "y": "76%",
        "ruler": "Regente das Dunas Qasir Zaharid (Naasar) vs. Clãs Livres",
        "capital": "Naasar (Aquífero Artesiano & Lago Bayd)",
        "currency": "Dinar Solar • Dirame Furado • Blocos de Sal de Bayd (1 kg = 1 PP)",
        "feudos": "Naasar & Bayd (L14), Suq-Ramad (L15), Oásis de OX (L16) e Clãs de Vargheim (L17)",
        "summary": "Terras áridas de cânions rubros, salinas brancas e cisternas sagradas ao sul dos Picos de Rubecina. Enquanto Naasar mantém o pacto da Rota do Sal com Aurora, o assassinato de um Árbitro do Sangue ameaça fechar o passo montanhoso em guerra aberta.",
        "map_img": "assets/mapa_regional_gaddra.jpg",
        "links": [
            ("02_Livro_do_Cenario.html#4-confederacao-tribal-de-gaddra", "Explorar Gaddra"),
            ("17_Feudos_Regencias_e_Intrigas.html", "Emirados & Rota do Sal"),
            ("12_Cozinhas_de_Alenia.html", "Mesa das Dunas"),
        ],
    },
    {
        "id": "kalis",
        "name": "Despotado Velado de Kalis",
        "x": "78%",
        "y": "50%",
        "ruler": "Déspota-Regente Grimrik Ulscold (Cidadela de Kalgard)",
        "capital": "Kalgard & Estaleiros de Dobalbek",
        "currency": "Marco Negro • Marco de Prata • Talhas Cifradas de Madeira Negra",
        "feudos": "Kalgard (L18), Kragstad (L19), Drakenhall (L20), Dobalbek (L21) e Fugong & Kalima (L22)",
        "summary": "Separado pelo brutal Mar Intransponível, Kalis governa florestas negras impenetráveis, vidro temperado, bancos cifrados e redes de contraespionagem. Presta tributo formal a Altavanne enquanto envia navios discretos para desvendar o segredo de Thanatos.",
        "map_img": "assets/mapa_regional_kalis.jpg",
        "links": [
            ("02_Livro_do_Cenario.html#5-despotado-velado-de-kalis", "Explorar Kalis"),
            ("16_Feitos_de_Fe_Status_e_Submundo.html", "Talhas & Submundo"),
            ("13_Grandes_Nomes_e_Feitos_de_Alenia.html", "Agentes & Linhagens"),
        ],
    },
    {
        "id": "incognito",
        "name": "Incognito & Ilha de Thanatos",
        "x": "48%",
        "y": "16%",
        "ruler": "Sem soberano humano • Quarentena Marítima e Ecos Antigos",
        "capital": "Farol Apagado de Thanatos & Ruínas Geladas",
        "currency": "Nenhuma (Expedições levam suprimento integral)",
        "feudos": "Fronteira interditada além de Aeraneas, Altrax e Syleth",
        "summary": "Ao norte do Mar das Cinzas jazem costas vulcânicas negras e gelo perpétuo de onde ninguém deveria voltar. Em 418 EF, marinheiros comprovadamente mortos foram avistados caminhando sob o Farol Apagado — acendendo o pavor da Inquisição e a cobiça dos Regentes.",
        "map_img": "assets/mapa_regional_incognito.jpg",
        "links": [
            ("02_Livro_do_Cenario.html#6-incognito", "Relatos de Fronteira"),
            ("18_Animais_Lendarios_de_Alenia.html", "Colossos Abissais"),
            ("08_Acervo_Oculto_de_Sellene.html", "Dossiê Selado de Sellene"),
        ],
    },
]

# ==============================================================================
# 3. FOLHA DE ESTILOS DO PORTAL WEB (MODO VIGÍLIA & MODO PERGAMINHO)
# ==============================================================================
SITE_CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700;800&family=Source+Sans+3:ital,wght@0,400;0,500;0,600;0,700;1,400&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,500;0,8..60,600;0,8..60,700;1,8..60,400;1,8..60,600&display=swap');

:root {
    /* Tokens preservados para compatibilidade integral com pranchas de velino dos renderizadores 11-18 */
    --desk: #110f0d;
    --vellum: #f7f1e3;
    --vellum-alt: #efe6d2;
    --vellum-card: #f2ead8;
    --ink: #221c16;
    --ink-soft: #4e4336;
    --crimson: #8c2320;
    --crimson-dark: #5c1513;
    --gold: #a68038;
    --gold-light: #d4ad60;
    --border: #cfc2a5;

    /* Tokens do Novo Portal Web — Modo Vigília (Padrão: Chancelaria Noturna) */
    --site-bg: #110f0d;
    --site-bg-elev: #191613;
    --site-surface: #1e1a16;
    --site-surface-2: #26211c;
    --site-surface-hover: #2e2721;
    --site-header-bg: rgba(16, 13, 11, 0.94);
    --site-text: #ece3d0;
    --site-text-muted: #bfb199;
    --site-text-dim: #a1927b;
    --site-heading: #f6efe0;
    --site-gold: #cfa454;
    --site-gold-strong: #e5c17a;
    --site-crimson: #9e2a27;
    --site-crimson-bg: rgba(158, 42, 39, 0.16);
    --site-border: rgba(207, 164, 84, 0.22);
    --site-border-strong: rgba(207, 164, 84, 0.44);
    --site-shadow: 0 14px 36px rgba(0, 0, 0, 0.46);
    --site-shadow-sm: 0 6px 18px rgba(0, 0, 0, 0.30);
    --site-code-bg: rgba(207, 164, 84, 0.12);
    --site-table-stripe: rgba(255, 244, 220, 0.03);
    --site-table-head: #251f19;

    --topbar-h: 60px;
    --left-rail-w: 258px;
    --right-rail-w: 228px;
    --font-display: 'Cinzel', Georgia, serif;
    --font-prose: 'Source Serif 4', Georgia, serif;
    --font-ui: 'Source Sans 3', 'Segoe UI', sans-serif;
}

html[data-theme="pergaminho"] {
    --site-bg: #eae1cf;
    --site-bg-elev: #f3ecdc;
    --site-surface: #fbf7ee;
    --site-surface-2: #f1e8d5;
    --site-surface-hover: #e8dec6;
    --site-header-bg: rgba(246, 239, 224, 0.95);
    --site-text: #1f1914;
    --site-text-muted: #524536;
    --site-text-dim: #5d4f3f;
    --site-heading: #18120d;
    --site-gold: #785616;
    --site-gold-strong: #63460f;
    --site-crimson: #7a1f1d;
    --site-crimson-bg: rgba(122, 31, 29, 0.09);
    --site-border: rgba(120, 92, 42, 0.24);
    --site-border-strong: rgba(120, 92, 42, 0.48);
    --site-shadow: 0 12px 32px rgba(36, 24, 12, 0.12);
    --site-shadow-sm: 0 4px 14px rgba(36, 24, 12, 0.08);
    --site-code-bg: rgba(132, 96, 28, 0.10);
    --site-table-stripe: rgba(120, 92, 42, 0.045);
    --site-table-head: #241c15;
}

/* SUPERFÍCIES DO NAVEGADOR PERSONALIZADAS */
*, *::before, *::after { box-sizing: border-box; }

html {
    scroll-behavior: smooth;
    background: var(--site-bg);
    color: var(--site-text);
    caret-color: var(--site-gold);
    scrollbar-width: thin;
    scrollbar-color: var(--site-border-strong) var(--site-bg);
}

::-webkit-scrollbar { width: 9px; height: 9px; }
::-webkit-scrollbar-track { background: var(--site-bg); }
::-webkit-scrollbar-thumb { background: rgba(166, 128, 56, 0.42); border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: var(--site-gold); }

::selection {
    background: rgba(207, 164, 84, 0.30);
    color: var(--site-heading);
}

:focus-visible {
    outline: 2px solid var(--site-gold);
    outline-offset: 2px;
}

body {
    margin: 0;
    min-height: 100vh;
    background: var(--site-bg);
    color: var(--site-text);
    font-family: var(--font-prose);
    font-size: 17.5px;
    line-height: 1.66;
    overflow-x: hidden;
    transition: background-color 0.2s ease, color 0.2s ease;
}

a {
    color: var(--site-gold-strong);
    text-underline-offset: 3px;
    text-decoration-thickness: 1px;
}
html[data-theme="pergaminho"] a {
    color: var(--site-crimson);
}

.ui-icon { width: 18px; height: 18px; flex-shrink: 0; vertical-align: middle; }
.ui-icon-sm { width: 15px; height: 15px; }
.ui-icon-xs { width: 13px; height: 13px; }

/* BARRA DE PROGRESSO DE LEITURA NO TOPO */
.reading-progress {
    position: fixed;
    top: 0; left: 0;
    height: 2px;
    width: 0%;
    background: var(--site-gold);
    z-index: 1200;
    transition: width 0.08s linear;
    pointer-events: none;
}

/* ==========================================================================
   HEADER GLOBAL COM MEGA-MENU DOS 5 PILARES
   ========================================================================== */
.site-header {
    position: sticky;
    top: 0;
    z-index: 1100;
    height: var(--topbar-h);
    background: var(--site-header-bg);
    border-bottom: 1px solid var(--site-border);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
}

.site-header-inner {
    max-width: 1520px;
    height: 100%;
    margin: 0 auto;
    padding: 0 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
}

.brand-cluster {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-shrink: 0;
}

.btn-mobile-drawer {
    display: none;
    align-items: center;
    justify-content: center;
    width: 38px;
    height: 38px;
    border-radius: 6px;
    border: 1px solid var(--site-border);
    background: transparent;
    color: var(--site-text);
    cursor: pointer;
}
.btn-mobile-drawer:hover {
    border-color: var(--site-gold);
    color: var(--site-gold);
}

.site-brand {
    display: inline-flex;
    align-items: center;
    gap: 9px;
    text-decoration: none;
    color: var(--site-heading) !important;
    font-family: var(--font-display);
    font-weight: 700;
    font-size: 15.5px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}
.site-brand svg { color: var(--site-gold); width: 21px; height: 21px; }

/* NAVEGAÇÃO DESKTOP DOS 5 PILARES */
.pillar-nav {
    display: flex;
    align-items: center;
    gap: 2px;
    height: 100%;
}

.pillar-item {
    position: relative;
    height: 100%;
    display: flex;
    align-items: center;
}

.pillar-trigger {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    height: 38px;
    padding: 0 12px;
    border-radius: 6px;
    border: 1px solid transparent;
    background: transparent;
    color: var(--site-text-muted);
    font-family: var(--font-ui);
    font-size: 13px;
    font-weight: 500;
    cursor: pointer;
    transition: color 0.16s ease, background-color 0.16s ease, border-color 0.16s ease;
    white-space: nowrap;
}
.pillar-trigger:hover,
.pillar-item.open .pillar-trigger,
.pillar-trigger.active {
    color: var(--site-heading);
    background: var(--site-surface-2);
    border-color: var(--site-border);
}
.pillar-trigger.active {
    color: var(--site-gold-strong);
}

.pillar-dropdown {
    position: absolute;
    top: calc(100% - 4px);
    left: 0;
    width: 350px;
    background: var(--site-surface);
    border: 1px solid var(--site-border-strong);
    border-radius: 8px;
    box-shadow: var(--site-shadow);
    padding: 10px;
    opacity: 0;
    visibility: hidden;
    transform: translateY(6px);
    transition: opacity 0.16s ease-out, transform 0.16s ease-out, visibility 0.16s;
    z-index: 1150;
}
.pillar-item:hover .pillar-dropdown,
.pillar-item:focus-within .pillar-dropdown,
.pillar-item.open .pillar-dropdown {
    opacity: 1;
    visibility: visible;
    transform: translateY(0);
}
.pillar-item:last-child .pillar-dropdown {
    left: auto;
    right: 0;
}

.pillar-drop-link {
    display: block;
    padding: 9px 11px;
    border-radius: 6px;
    text-decoration: none;
    transition: background-color 0.14s ease;
}
.pillar-drop-link:hover,
.pillar-drop-link.active {
    background: var(--site-surface-hover);
}
.pillar-drop-title {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-family: var(--font-ui);
    font-size: 13.5px;
    font-weight: 600;
    color: var(--site-heading);
    margin-bottom: 2px;
}
.pillar-drop-link.active .pillar-drop-title {
    color: var(--site-gold-strong);
}
.pillar-drop-desc {
    font-family: var(--font-ui);
    font-size: 12px;
    line-height: 1.38;
    color: var(--site-text-muted);
}

/* AÇÕES À DIREITA NA TOPBAR */
.header-actions {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-shrink: 0;
}

.btn-search-omni {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    height: 36px;
    padding: 0 11px;
    border-radius: 6px;
    border: 1px solid var(--site-border);
    background: var(--site-bg-elev);
    color: var(--site-text-muted);
    font-family: var(--font-ui);
    font-size: 12.5px;
    cursor: pointer;
    transition: border-color 0.15s ease, color 0.15s ease;
}
.btn-search-omni:hover {
    border-color: var(--site-gold);
    color: var(--site-heading);
}
.btn-search-omni kbd {
    font-family: var(--font-ui);
    font-size: 11.5px;
    font-weight: 600;
    padding: 2px 6px;
    border-radius: 4px;
    border: 1px solid var(--site-border);
    color: var(--site-text-dim);
    background: var(--site-surface);
}

.btn-icon-action {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    height: 36px;
    padding: 0 10px;
    border-radius: 6px;
    border: 1px solid var(--site-border);
    background: transparent;
    color: var(--site-text-muted);
    font-family: var(--font-ui);
    font-size: 12px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.15s ease;
    white-space: nowrap;
}
.btn-icon-action:hover {
    border-color: var(--site-gold);
    color: var(--site-heading);
    background: var(--site-surface-2);
}

.btn-lock { display: none; }
.btn-lock.visible {
    display: inline-flex;
    border-color: rgba(158, 42, 39, 0.55);
    background: var(--site-crimson-bg);
    color: var(--site-gold-strong);
}

/* ==========================================================================
   GAVETA DE NAVEGAÇÃO MOBILE / TABLET
   ========================================================================== */
.mobile-drawer-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(8, 6, 5, 0.68);
    backdrop-filter: blur(3px);
    z-index: 1250;
    opacity: 0;
    visibility: hidden;
    transition: opacity 0.2s ease, visibility 0.2s;
}
.mobile-drawer {
    position: fixed;
    top: 0; left: 0; bottom: 0;
    width: min(330px, 88vw);
    background: var(--site-surface);
    border-right: 1px solid var(--site-border-strong);
    z-index: 1300;
    transform: translateX(-100%);
    transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1);
    display: flex;
    flex-direction: column;
    box-shadow: var(--site-shadow);
}
body.drawer-open .mobile-drawer-backdrop { opacity: 1; visibility: visible; }
body.drawer-open .mobile-drawer { transform: translateX(0); }

.mobile-drawer-head {
    min-height: var(--topbar-h);
    padding: 11px 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid var(--site-border);
}
.mobile-drawer-body {
    flex: 1;
    overflow-y: auto;
    padding: 14px 14px 32px;
}
.drawer-group { margin-bottom: 16px; }
.drawer-group-heading {
    font-family: var(--font-display);
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--site-gold);
    padding: 4px 8px;
    margin-bottom: 4px;
}
.drawer-link {
    display: block;
    padding: 8px 10px;
    border-radius: 6px;
    text-decoration: none;
    color: var(--site-text);
    font-family: var(--font-ui);
    font-size: 13.5px;
    font-weight: 500;
}
.drawer-link:hover, .drawer-link.active {
    background: var(--site-surface-2);
    color: var(--site-gold-strong);
}

/* ==========================================================================
   LAYOUT DE 3 ZONAS EM PÁGINAS INTERNAS (LEFT RAIL + PALCO + RIGHT SCROLLSPY)
   ========================================================================== */
.site-workspace {
    max-width: 1500px;
    margin: 0 auto;
    padding: 24px 20px 64px;
    display: grid;
    grid-template-columns: var(--left-rail-w) minmax(0, 1fr) var(--right-rail-w);
    gap: 28px;
    align-items: start;
}

.site-workspace.layout-wide {
    grid-template-columns: var(--left-rail-w) minmax(0, 1fr);
}

.site-workspace.layout-full {
    grid-template-columns: minmax(0, 1fr);
    max-width: 1440px;
}

.left-rail, .right-rail {
    position: sticky;
    top: calc(var(--topbar-h) + 22px);
    max-height: calc(100vh - var(--topbar-h) - 38px);
    overflow-y: auto;
    scrollbar-width: thin;
}

.rail-panel {
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border);
    border-radius: 8px;
    padding: 14px;
}

.rail-heading {
    font-family: var(--font-display);
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: var(--site-gold);
    margin: 0 0 10px 0;
    padding-bottom: 8px;
    border-bottom: 1px solid var(--site-border);
}

.rail-pillar-group { margin-bottom: 12px; }
.rail-pillar-group:last-child { margin-bottom: 0; }
.rail-pillar-title {
    font-family: var(--font-ui);
    font-size: 11.5px;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: var(--site-text-dim);
    margin: 8px 6px 4px;
}

.rail-nav-list, .toc-list {
    list-style: none;
    margin: 0;
    padding: 0;
}
.rail-nav-link {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 6px 8px;
    border-radius: 5px;
    text-decoration: none;
    font-family: var(--font-ui);
    font-size: 12.8px;
    line-height: 1.35;
    color: var(--site-text-muted);
    transition: background-color 0.14s ease, color 0.14s ease;
}
.rail-nav-link:hover {
    background: var(--site-surface);
    color: var(--site-heading);
}
.rail-nav-link.active {
    background: var(--site-surface-2);
    color: var(--site-gold-strong);
    font-weight: 600;
    border: 1px solid var(--site-border);
}

/* TOC SCROLLSPY À DIREITA */
.toc-list li { margin: 2px 0; }
.toc-list a {
    display: block;
    padding: 5px 8px;
    border-radius: 5px;
    text-decoration: none;
    font-family: var(--font-ui);
    font-size: 12.3px;
    line-height: 1.36;
    color: var(--site-text-muted);
    border-left: 1px solid transparent;
    transition: color 0.14s ease, background-color 0.14s ease, border-color 0.14s ease;
}
.toc-list a:hover {
    color: var(--site-heading);
    background: var(--site-surface);
}
.toc-list a.toc-active {
    color: var(--site-gold-strong);
    background: var(--site-surface-2);
    border-left-color: var(--site-gold);
    font-weight: 600;
}
.toc-h3 a {
    padding-left: 18px;
    font-size: 11.7px;
    color: var(--site-text-dim);
}

/* ==========================================================================
   PALCO DE CONTEÚDO (.site-article / .book-page) & BANNER DE PÁGINA
   ========================================================================== */
.site-main { min-width: 0; }

.breadcrumbs {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 7px;
    margin-bottom: 14px;
    font-family: var(--font-ui);
    font-size: 12.5px;
    color: var(--site-text-dim);
}
.breadcrumbs a {
    color: var(--site-text-muted);
    text-decoration: none;
}
.breadcrumbs a:hover { color: var(--site-gold-strong); }

.web-page-hero {
    display: grid;
    grid-template-columns: 180px minmax(0, 1fr);
    gap: 24px;
    align-items: center;
    background: var(--site-surface);
    border: 1px solid var(--site-border-strong);
    border-radius: 10px;
    padding: 22px 26px;
    margin-bottom: 24px;
    box-shadow: var(--site-shadow-sm);
    position: relative;
    overflow: hidden;
}
.web-page-hero.no-thumb {
    grid-template-columns: minmax(0, 1fr);
}
.web-hero-thumb {
    width: 100%;
    aspect-ratio: 3 / 4;
    max-height: 220px;
    object-fit: cover;
    border-radius: 6px;
    border: 1px solid var(--site-border-strong);
    box-shadow: var(--site-shadow-sm);
    cursor: zoom-in;
}
.web-hero-body h1 {
    font-family: var(--font-display);
    font-size: clamp(1.65rem, 2.8vw, 2.45rem);
    line-height: 1.15;
    color: var(--site-heading);
    margin: 0 0 8px 0;
    text-wrap: balance;
}
.web-hero-sub {
    font-family: var(--font-ui);
    font-size: 14px;
    color: var(--site-text-muted);
    margin: 0 0 12px 0;
    line-height: 1.48;
}
.web-hero-epigraph {
    font-family: var(--font-prose);
    font-style: italic;
    font-size: 15.5px;
    color: var(--site-text);
    margin: 0;
    padding-top: 10px;
    border-top: 1px solid var(--site-border);
}

/* SUPERFÍCIE DO ARTIGO */
.site-article.book-page {
    background: var(--site-surface);
    color: var(--site-text);
    border: 1px solid var(--site-border);
    border-radius: 10px;
    padding: 32px 38px 44px;
    box-shadow: var(--site-shadow-sm);
    max-width: 100%;
}

/* Tipografia Editorial interna (medida 66-74ch em parágrafos, largura total em tabelas/grades) */
.site-article > p,
.site-article > ul,
.site-article > ol,
.site-article > blockquote {
    max-width: 72ch;
}

/* Quando o cabeçalho web (.web-page-hero) já exibe o H1 da página, suprime o # H1 repetido do Markdown */
.web-page-hero + .site-article > h1.book-h1:first-child {
    display: none;
}

.site-article h1.book-h1 {
    font-family: var(--font-display);
    font-size: clamp(1.75rem, 2.5vw, 2.25rem);
    color: var(--site-heading);
    margin: 28px 0 12px;
    padding-bottom: 10px;
    border-bottom: 1px solid var(--site-border-strong);
    text-wrap: balance;
}
.site-article h1.book-h1:first-child { margin-top: 0; }

.site-article h2 {
    font-family: var(--font-display);
    font-size: clamp(1.42rem, 2.15vw, 1.78rem);
    color: var(--site-gold-strong);
    margin: 34px 0 12px;
    padding-bottom: 8px;
    border-bottom: 1px solid var(--site-border);
    scroll-margin-top: 82px;
    text-wrap: balance;
}
html[data-theme="pergaminho"] .site-article h2 {
    color: var(--site-crimson);
}

.site-article h3 {
    font-family: var(--font-display);
    font-size: 1.32rem;
    color: var(--site-heading);
    margin: 24px 0 8px;
    scroll-margin-top: 82px;
    text-wrap: balance;
}

.site-article h4 {
    font-family: var(--font-ui);
    font-size: 1.03rem;
    font-weight: 700;
    color: var(--site-gold);
    margin: 18px 0 6px;
}

.site-article p { margin: 0 0 14px; }
.site-article ul, .site-article ol { margin: 0 0 16px; padding-left: 22px; }
.site-article li { margin-bottom: 6px; }
.site-article hr {
    border: 0;
    height: 1px;
    background: var(--site-border);
    margin: 28px 0;
}

.site-article code {
    font-family: var(--font-ui);
    font-variant-numeric: tabular-nums;
    font-size: 0.86em;
    font-weight: 600;
    padding: 2px 6px;
    border-radius: 4px;
    background: var(--site-code-bg);
    color: var(--site-gold-strong);
}
html[data-theme="pergaminho"] .site-article code {
    color: var(--site-crimson);
}

.site-article blockquote,
.site-article .callout {
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border-strong);
    border-radius: 8px;
    padding: 14px 18px;
    margin: 18px 0;
    color: var(--site-text);
}

/* TABELAS RESPONSIVAS MODERNAS COM NÚMEROS TABULARES */
.table-wrap {
    width: 100%;
    overflow-x: auto;
    margin: 18px 0 24px;
}
.site-article table {
    width: 100%;
    border-collapse: collapse;
    border: 1px solid var(--site-border);
    border-radius: 8px;
    overflow: hidden;
    background: var(--site-bg-elev);
    color: var(--site-text);
    font-family: var(--font-ui);
    font-size: 14px;
    line-height: 1.48;
    font-variant-numeric: tabular-nums;
}
.site-article thead th {
    background: var(--site-table-head);
    color: #f4ecdc;
    font-family: var(--font-display);
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    text-align: left;
    padding: 11px 14px;
    border-bottom: 1px solid var(--site-border-strong);
    white-space: nowrap;
}
.site-article tbody td {
    padding: 10px 14px;
    border-bottom: 1px solid var(--site-border);
    vertical-align: top;
}
.site-article tbody tr:last-child td { border-bottom: none; }
.site-article tbody tr:nth-child(even) td { background: var(--site-table-stripe); }
.site-article tbody tr:hover td { background: var(--site-surface-hover); }

.site-article img:not(.no-zoom) {
    cursor: zoom-in;
}
.site-article a img {
    cursor: pointer;
}

/* PRANCHAS ILUSTRADAS E MAPAS */
.atlas-plate {
    margin: 20px 0 24px;
    padding: 10px;
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border-strong);
    border-radius: 8px;
    box-shadow: var(--site-shadow-sm);
}
.atlas-plate img {
    display: block;
    width: 100%;
    max-height: 560px;
    object-fit: contain;
    border-radius: 4px;
    cursor: zoom-in;
}
.atlas-caption {
    margin-top: 8px;
    text-align: center;
    font-family: var(--font-ui);
    font-size: 12.5px;
    color: var(--site-text-muted);
}

/* CARDS DE KITS & BESTIÁRIO (GRID FILTRÁVEL) */
.catalog-filter-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
    padding: 14px 16px;
    margin: 0 0 22px;
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border-strong);
    border-radius: 8px;
    position: sticky;
    top: calc(var(--topbar-h) + 8px);
    z-index: 40;
    box-shadow: var(--site-shadow-sm);
}
.catalog-search-input {
    flex: 1 1 220px;
    height: 38px;
    padding: 0 12px;
    border-radius: 6px;
    border: 1px solid var(--site-border);
    background: var(--site-surface);
    color: var(--site-text);
    font-family: var(--font-ui);
    font-size: 13.5px;
}
.catalog-search-input::placeholder { color: var(--site-text-dim); }
.catalog-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
}
.catalog-chip {
    height: 32px;
    padding: 0 11px;
    border-radius: 6px;
    border: 1px solid var(--site-border);
    background: var(--site-surface);
    color: var(--site-text-muted);
    font-family: var(--font-ui);
    font-size: 12px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.14s ease;
}
.catalog-chip:hover { color: var(--site-heading); border-color: var(--site-gold); }
.catalog-chip.active {
    background: var(--site-crimson);
    border-color: var(--site-gold);
    color: #fbf5e6;
    font-weight: 600;
}
.catalog-count {
    font-family: var(--font-ui);
    font-size: 12px;
    color: var(--site-text-dim);
    font-variant-numeric: tabular-nums;
    margin-left: auto;
}

.cards-grid-auto {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
    gap: 16px;
    margin: 16px 0 28px;
}
.entry-card {
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border);
    border-radius: 8px;
    padding: 16px 18px;
    transition: border-color 0.16s ease, box-shadow 0.16s ease, transform 0.16s ease;
}
.entry-card:hover {
    border-color: var(--site-border-strong);
    box-shadow: var(--site-shadow-sm);
    transform: translateY(-1px);
}
.entry-card h3 {
    margin-top: 0;
    padding-bottom: 8px;
    border-bottom: 1px solid var(--site-border);
    color: var(--site-gold-strong);
}
html[data-theme="pergaminho"] .entry-card h3 { color: var(--site-crimson); }
.entry-card .creature-plate {
    margin: 8px 0 12px;
    padding: 4px;
    background: #14110e;
    border: 1px solid var(--site-border-strong);
    border-radius: 6px;
}
.entry-card .creature-plate img {
    width: 100%;
    aspect-ratio: 16 / 9;
    object-fit: cover;
    border-radius: 4px;
    display: block;
    cursor: zoom-in;
}

/* HARMONIZAÇÃO DAS PÁGINAS ESPECIALIZADAS (11 A 18) NO NOVO SHELL WEB */
body.chronicle-mode .site-article.book-page,
body.culinaria-mode .site-article.book-page,
body.names-mode .site-article.book-page,
body.navegacao-mode .site-article.book-page,
body.casas-mode .site-article.book-page,
body.feitos-mode .site-article.book-page,
body.feudos-mode .site-article.book-page,
body.lendarios-mode .site-article.book-page {
    background: radial-gradient(circle at top center, #faf4e6 0%, #f3e9d4 60%, #eadec3 100%);
    color: #221c16;
    border-radius: 10px;
    padding: 28px 32px 42px;
}
body.chronicle-mode .site-article.book-page code,
body.culinaria-mode .site-article.book-page code,
body.names-mode .site-article.book-page code,
body.navegacao-mode .site-article.book-page code,
body.casas-mode .site-article.book-page code,
body.feitos-mode .site-article.book-page code,
body.feudos-mode .site-article.book-page code,
body.lendarios-mode .site-article.book-page code {
    color: #6b1b19;
    background: rgba(122, 31, 29, 0.09);
}
body.chronicle-mode .site-article.book-page a:not(.codex-ref):not(.gn-btn),
body.culinaria-mode .site-article.book-page a:not(.codex-ref),
body.names-mode .site-article.book-page a:not(.codex-ref),
body.navegacao-mode .site-article.book-page a:not(.codex-ref),
body.casas-mode .site-article.book-page a:not(.codex-ref),
body.feitos-mode .site-article.book-page a:not(.codex-ref),
body.feudos-mode .site-article.book-page a:not(.codex-ref),
body.lendarios-mode .site-article.book-page a:not(.codex-ref) {
    color: #7a1f1d;
}
body.chronicle-mode .site-article.book-page h2,
body.culinaria-mode .site-article.book-page h2,
body.names-mode .site-article.book-page h2,
body.navegacao-mode .site-article.book-page h2,
body.casas-mode .site-article.book-page h2,
body.feitos-mode .site-article.book-page h2,
body.feudos-mode .site-article.book-page h2,
body.lendarios-mode .site-article.book-page h2 {
    color: #6b1d1d;
    border-bottom-color: rgba(120, 92, 42, 0.32);
}
body.chronicle-mode .site-article.book-page h3,
body.culinaria-mode .site-article.book-page h3,
body.names-mode .site-article.book-page h3,
body.navegacao-mode .site-article.book-page h3,
body.casas-mode .site-article.book-page h3,
body.feitos-mode .site-article.book-page h3,
body.feudos-mode .site-article.book-page h3,
body.lendarios-mode .site-article.book-page h3 {
    color: #1f1812;
}
body.chronicle-mode .site-article.book-page table,
body.culinaria-mode .site-article.book-page table,
body.names-mode .site-article.book-page table,
body.navegacao-mode .site-article.book-page table,
body.casas-mode .site-article.book-page table,
body.feitos-mode .site-article.book-page table,
body.feudos-mode .site-article.book-page table,
body.lendarios-mode .site-article.book-page table {
    background: #fbf7ee;
    color: #221c16;
    border-color: #cfc2a5;
}
body.chronicle-mode .site-article.book-page tbody tr:hover td,
body.culinaria-mode .site-article.book-page tbody tr:hover td,
body.names-mode .site-article.book-page tbody tr:hover td,
body.navegacao-mode .site-article.book-page tbody tr:hover td,
body.casas-mode .site-article.book-page tbody tr:hover td,
body.feitos-mode .site-article.book-page tbody tr:hover td,
body.feudos-mode .site-article.book-page tbody tr:hover td,
body.lendarios-mode .site-article.book-page tbody tr:hover td {
    background: rgba(166, 128, 56, 0.12);
}

/* Contraste de codex-ref sobre Modo Vigília (superfícies escuras nas páginas 01-10) */
html[data-theme="vigilia"] body:not(.chronicle-mode):not(.culinaria-mode):not(.names-mode):not(.navegacao-mode):not(.casas-mode):not(.feitos-mode):not(.feudos-mode):not(.lendarios-mode) a.codex-ref {
    background: rgba(207, 164, 84, 0.14);
    border-color: rgba(207, 164, 84, 0.36);
    color: #ebd096;
}
html[data-theme="vigilia"] body:not(.chronicle-mode):not(.culinaria-mode):not(.names-mode):not(.navegacao-mode):not(.casas-mode):not(.feitos-mode):not(.feudos-mode):not(.lendarios-mode) a.codex-ref:hover {
    background: var(--site-crimson);
    border-color: var(--site-gold);
    color: #fff8ea;
}

/* Cockpits Operacionais (Escudo do Mestre & Estúdio de Tokens permanecem sempre em contraste tático escuro) */
body.gm-screen-mode .site-article.book-page,
body.token-studio-mode .site-article.book-page {
    background: radial-gradient(circle at top center, #211b15 0%, #16120e 65%, #110e0b 100%);
    color: #efe6d2;
    border-color: rgba(207, 164, 84, 0.38);
}
body.gm-screen-mode .site-article.book-page::before,
body.token-studio-mode .site-article.book-page::before,
body.chronicle-mode .site-article.book-page::before,
body.culinaria-mode .site-article.book-page::before,
body.names-mode .site-article.book-page::before,
body.navegacao-mode .site-article.book-page::before,
body.casas-mode .site-article.book-page::before,
body.feitos-mode .site-article.book-page::before,
body.feudos-mode .site-article.book-page::before,
body.lendarios-mode .site-article.book-page::before {
    display: none !important;
}

/* COFRE SELO DO MESTRE (AES-256-GCM) */
.gm-vault[data-locked="true"] .gm-unlocked-content { display: none; }
.gm-vault[data-locked="false"] .gm-gate-box { display: none; }
.gm-gate-box {
    max-width: 580px;
    margin: 28px auto;
    padding: 28px 26px;
    text-align: center;
    background: linear-gradient(180deg, #1d1614 0%, #14100e 100%);
    color: #efe5d2;
    border: 1px solid rgba(207, 164, 84, 0.45);
    border-radius: 10px;
    box-shadow: var(--site-shadow);
}
.gm-seal-badge {
    width: 48px;
    height: 48px;
    margin: 0 auto 12px;
    border-radius: 50%;
    background: rgba(158, 42, 39, 0.28);
    border: 1px solid var(--site-gold);
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--site-gold-strong);
}
.gm-gate-title {
    font-family: var(--font-display) !important;
    font-size: 1.4rem !important;
    color: #f8f0df !important;
    border: none !important;
    margin: 0 0 8px !important;
    padding: 0 !important;
}
.gm-gate-desc {
    font-family: var(--font-ui);
    font-size: 13.5px;
    color: #bfae94;
    margin: 0 auto 18px !important;
}
.gm-unlock-form {
    display: flex;
    gap: 8px;
    justify-content: center;
    flex-wrap: wrap;
}
.gm-pwd-input {
    height: 40px;
    min-width: 230px;
    padding: 0 12px;
    border-radius: 6px;
    border: 1px solid rgba(207, 164, 84, 0.4);
    background: #0e0c0a;
    color: #f6efe0;
    font-family: var(--font-ui);
    font-size: 14px;
}
.gm-unlock-btn {
    height: 40px;
    padding: 0 18px;
    border-radius: 6px;
    border: 1px solid var(--site-gold);
    background: var(--site-crimson);
    color: #fbf5e6;
    font-family: var(--font-display);
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    cursor: pointer;
}
.gm-unlock-btn:hover { background: #b2302c; }
.gm-gate-error {
    margin-top: 10px;
    font-family: var(--font-ui);
    font-size: 12.5px;
    color: #f08c88;
    min-height: 18px;
}

/* ==========================================================================
   PORTAL INICIAL (HOME: HERO, MAPA INTERATIVO, TRILHAS & PILARES)
   ========================================================================== */
.home-hero {
    position: relative;
    border-radius: 14px;
    overflow: hidden;
    border: 1px solid var(--site-border-strong);
    box-shadow: var(--site-shadow);
    margin-bottom: 42px;
    min-height: 470px;
    display: flex;
    align-items: center;
    background: #120f0d;
}
.home-hero-picture {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    display: block;
}
.home-hero-bg {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: 60% 35%;
    opacity: 0.96;
}
.home-hero-fx {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: 1;
}
.home-hero-scrim {
    position: absolute;
    inset: 0;
    z-index: 1;
    background: linear-gradient(
        96deg,
        rgba(14, 11, 9, 0.86) 0%,
        rgba(16, 13, 10, 0.62) 36%,
        rgba(16, 13, 10, 0.16) 62%,
        rgba(16, 13, 10, 0.02) 100%
    );
}
.home-hero-content {
    position: relative;
    z-index: 2;
    width: 100%;
    min-width: 0;
    max-width: 720px;
    padding: 48px 46px;
    color: #fbf5e8;
}
.home-hero-content h1 {
    font-family: var(--font-display);
    font-size: clamp(2.3rem, 4.6vw, 3.85rem);
    font-weight: 800;
    letter-spacing: 0.03em;
    line-height: 1.05;
    margin: 0 0 14px 0;
    color: #fff9ec;
    text-shadow: 0 3px 18px rgba(8, 6, 4, 0.85);
}
.home-hero-lead {
    font-family: var(--font-prose);
    font-size: clamp(1.08rem, 1.45vw, 1.26rem);
    line-height: 1.55;
    color: #f0e6d2;
    margin: 0 0 22px 0;
    max-width: 58ch;
    text-shadow: 0 2px 12px rgba(8, 6, 4, 0.90);
}
.home-omni-bar {
    display: flex;
    align-items: center;
    gap: 12px;
    width: 100%;
    max-width: 580px;
    height: 48px;
    padding: 0 16px;
    border-radius: 8px;
    border: 1px solid rgba(212, 173, 96, 0.48);
    background: rgba(15, 12, 10, 0.85);
    color: #cbbba0;
    font-family: var(--font-ui);
    font-size: 14px;
    cursor: pointer;
    margin-bottom: 22px;
    transition: border-color 0.16s ease, background-color 0.16s ease;
    text-align: left;
}
.home-omni-bar:hover {
    border-color: #e6c177;
    background: rgba(24, 19, 15, 0.95);
    color: #fff8ea;
}
.home-omni-bar span { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.home-omni-bar kbd {
    font-family: var(--font-ui);
    font-size: 11.5px;
    padding: 3px 7px;
    border-radius: 4px;
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(212, 173, 96, 0.3);
    color: #e2bc73;
}
.home-cta-row {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    align-items: center;
}
.btn-primary-medieval {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    height: 44px;
    padding: 0 20px;
    border-radius: 7px;
    background: var(--crimson);
    border: 1px solid var(--gold-light);
    color: #fbf5e6 !important;
    text-decoration: none;
    font-family: var(--font-display);
    font-size: 12.5px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.4);
    transition: background-color 0.16s ease, transform 0.16s ease;
}
.btn-primary-medieval:hover {
    background: #a42926;
    transform: translateY(-1px);
}
.btn-secondary-medieval {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    height: 44px;
    padding: 0 18px;
    border-radius: 7px;
    background: rgba(255, 248, 232, 0.07);
    border: 1px solid rgba(212, 173, 96, 0.45);
    color: #f3e6ce !important;
    text-decoration: none;
    font-family: var(--font-ui);
    font-size: 13.5px;
    font-weight: 600;
    transition: background-color 0.16s ease, border-color 0.16s ease;
}
.btn-secondary-medieval:hover {
    background: rgba(212, 173, 96, 0.16);
    border-color: #e6c177;
}
.home-credit {
    margin-top: 18px;
    font-family: var(--font-ui);
    font-size: 12.5px;
    color: #bfb097;
}

/* SEÇÕES DA HOME */
.home-section { margin-bottom: 52px; }
.home-section-head {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 18px;
    padding-bottom: 10px;
    border-bottom: 1px solid var(--site-border);
}
.home-section-head h2 {
    font-family: var(--font-display);
    font-size: clamp(1.35rem, 2.2vw, 1.85rem);
    color: var(--site-heading);
    margin: 0;
}
.home-section-head p {
    font-family: var(--font-ui);
    font-size: 13.5px;
    color: var(--site-text-muted);
    margin: 0;
}

/* TRILHAS DE JORNADA (3 CAMINHOS DISTINTOS) */
.journey-strip {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 16px;
}
.journey-panel {
    background: var(--site-surface);
    border: 1px solid var(--site-border);
    border-radius: 10px;
    padding: 20px 22px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 14px;
    box-shadow: var(--site-shadow-sm);
}
.journey-panel h3 {
    font-family: var(--font-display);
    font-size: 1.15rem;
    color: var(--site-gold-strong);
    margin: 0 0 6px 0;
}
html[data-theme="pergaminho"] .journey-panel h3 { color: var(--site-crimson); }
.journey-panel p {
    font-family: var(--font-ui);
    font-size: 13.5px;
    line-height: 1.5;
    color: var(--site-text-muted);
    margin: 0;
}
.journey-links {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}
.journey-pill {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 6px 11px;
    border-radius: 6px;
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border);
    color: var(--site-heading) !important;
    text-decoration: none;
    font-family: var(--font-ui);
    font-size: 12.2px;
    font-weight: 500;
    transition: border-color 0.15s ease, background-color 0.15s ease;
}
.journey-pill:hover {
    border-color: var(--site-gold);
    background: var(--site-surface-hover);
}

/* ATLAS INTERATIVO NA HOME (MAPA + DOSSIÊ AO VIVO) */
.interactive-atlas {
    display: grid;
    grid-template-columns: minmax(0, 1.35fr) minmax(320px, 0.85fr);
    gap: 20px;
    background: var(--site-surface);
    border: 1px solid var(--site-border-strong);
    border-radius: 12px;
    padding: 18px;
    box-shadow: var(--site-shadow);
}
.atlas-map-stage {
    position: relative;
    border-radius: 8px;
    overflow: hidden;
    border: 1px solid var(--site-border);
    background: #0f0d0b;
    align-self: start;
}
.atlas-map-stage img {
    display: block;
    width: 100%;
    height: auto;
    cursor: zoom-in;
}
.map-pin {
    position: absolute;
    transform: translate(-50%, -50%);
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 11px;
    border-radius: 999px;
    background: rgba(16, 13, 11, 0.90);
    border: 1px solid #d4ad60;
    color: #fbf4e4;
    font-family: var(--font-display);
    font-size: 11.5px;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    cursor: pointer;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.65);
    transition: transform 0.16s ease, background-color 0.16s ease, border-color 0.16s ease;
    z-index: 5;
}
.map-pin::before {
    content: "";
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #d4ad60;
}
.map-pin:hover,
.map-pin.active {
    background: var(--crimson);
    border-color: #fff3d6;
    transform: translate(-50%, -50%) scale(1.06);
    z-index: 6;
}
.map-pin.active::before { background: #fff; }

.atlas-dossier {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 14px;
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border);
    border-radius: 8px;
    padding: 18px 20px;
}
.atlas-dossier h3 {
    font-family: var(--font-display);
    font-size: 1.32rem;
    color: var(--site-heading);
    margin: 0 0 8px 0;
}
.atlas-meta-grid {
    display: grid;
    gap: 7px;
    font-family: var(--font-ui);
    font-size: 12.6px;
    line-height: 1.42;
    color: var(--site-text-muted);
    padding-bottom: 10px;
    border-bottom: 1px solid var(--site-border);
}
.atlas-meta-grid strong { color: var(--site-gold-strong); }
html[data-theme="pergaminho"] .atlas-meta-grid strong { color: var(--site-crimson); }
.atlas-dossier-desc {
    font-family: var(--font-prose);
    font-size: 15.8px;
    line-height: 1.55;
    color: var(--site-text);
    margin: 8px 0;
}
.atlas-reg-preview {
    position: relative;
    border-radius: 6px;
    overflow: hidden;
    border: 1px solid var(--site-border-strong);
    cursor: zoom-in;
}
.atlas-reg-preview img {
    display: block;
    width: 100%;
    height: 138px;
    object-fit: cover;
}
.atlas-reg-zoom-hint {
    position: absolute;
    right: 8px;
    bottom: 8px;
    padding: 4px 8px;
    border-radius: 4px;
    background: rgba(14, 11, 9, 0.84);
    color: #f4ead5;
    font-family: var(--font-ui);
    font-size: 11.5px;
    display: inline-flex;
    align-items: center;
    gap: 4px;
}

/* GALERIAS DE MÓDULOS POR PILAR NA HOME */
.module-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(295px, 1fr));
    gap: 18px;
}
.module-card {
    display: flex;
    flex-direction: column;
    background: var(--site-surface);
    border: 1px solid var(--site-border);
    border-radius: 10px;
    overflow: hidden;
    text-decoration: none;
    color: var(--site-text) !important;
    box-shadow: var(--site-shadow-sm);
    transition: transform 0.18s ease-out, border-color 0.18s ease-out, box-shadow 0.18s ease-out;
}
.module-card:hover {
    transform: translateY(-3px);
    border-color: var(--site-gold);
    box-shadow: var(--site-shadow);
}
.module-card-art {
    position: relative;
    width: 100%;
    height: 168px;
    overflow: hidden;
    background: #120f0d;
    border-bottom: 1px solid var(--site-border);
}
.module-card-art img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.32s ease-out;
}
.module-card:hover .module-card-art img {
    transform: scale(1.04);
}
.module-lock-tag {
    position: absolute;
    top: 10px;
    right: 10px;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 4px 9px;
    border-radius: 5px;
    background: rgba(18, 12, 12, 0.88);
    border: 1px solid rgba(207, 164, 84, 0.5);
    color: #ebd096;
    font-family: var(--font-ui);
    font-size: 11.5px;
    font-weight: 600;
}
.module-card-body {
    flex: 1;
    padding: 16px 18px 18px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 12px;
}
.module-card-body h3 {
    font-family: var(--font-display);
    font-size: 1.12rem;
    line-height: 1.25;
    color: var(--site-heading);
    margin: 0 0 6px 0;
}
.module-card-body p {
    font-family: var(--font-ui);
    font-size: 13px;
    line-height: 1.48;
    color: var(--site-text-muted);
    margin: 0;
}
.module-card-foot {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-top: 10px;
    border-top: 1px solid var(--site-border);
    font-family: var(--font-ui);
    font-size: 12.2px;
    font-weight: 600;
    color: var(--site-gold-strong);
}
html[data-theme="pergaminho"] .module-card-foot { color: var(--site-crimson); }

/* CENTRAL FIRECAST & FERRAMENTAS VTT */
.vtt-hub-box {
    background: var(--site-surface);
    border: 1px solid var(--site-border-strong);
    border-radius: 12px;
    padding: 24px 26px;
    box-shadow: var(--site-shadow-sm);
}
.rpk-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 12px;
    margin-top: 16px;
}
.rpk-item {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 10px;
    padding: 14px 16px;
    border-radius: 8px;
    background: var(--site-bg-elev);
    border: 1px solid var(--site-border);
    text-decoration: none;
    transition: border-color 0.15s ease, background-color 0.15s ease;
}
.rpk-item:hover {
    border-color: var(--site-gold);
    background: var(--site-surface-hover);
}
.rpk-item strong {
    font-family: var(--font-display);
    font-size: 13.5px;
    color: var(--site-heading);
}
.rpk-item span {
    font-family: var(--font-ui);
    font-size: 12px;
    color: var(--site-text-muted);
    line-height: 1.4;
}
.rpk-dl-row {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-family: var(--font-ui);
    font-size: 12px;
    font-weight: 600;
    color: var(--site-gold-strong);
}
html[data-theme="pergaminho"] .rpk-dl-row { color: var(--site-crimson); }

/* POPOVER DE PRÉ-VISUALIZAÇÃO DO CÓDICE */
.codex-popover {
    position: fixed;
    z-index: 1400;
    max-width: 320px;
    padding: 11px 14px;
    border-radius: 8px;
    background: #171310;
    border: 1px solid rgba(212, 173, 96, 0.55);
    color: #f3ead8;
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.65);
    font-family: var(--font-ui);
    font-size: 12.5px;
    line-height: 1.42;
    pointer-events: none;
    opacity: 0;
    transform: translateY(4px);
    transition: opacity 0.14s ease, transform 0.14s ease;
}
.codex-popover.visible {
    opacity: 1;
    transform: translateY(0);
}
.codex-pop-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 4px;
}
.codex-pop-code {
    font-family: var(--font-display);
    font-size: 11.5px;
    font-weight: 700;
    color: #e2bc73;
}
.codex-pop-cat {
    font-size: 11.5px;
    color: #c4b69e;
}
.codex-pop-title {
    font-weight: 600;
    color: #fff8ea;
    font-size: 13.2px;
}

/* LIGHTBOX TELA CHEIA */
.lightbox {
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(8, 6, 5, 0.92);
    z-index: 1500;
    align-items: center;
    justify-content: center;
    padding: 24px;
    cursor: zoom-out;
}
.lightbox.open { display: flex; }
.lightbox img {
    max-width: 95vw;
    max-height: 92vh;
    object-fit: contain;
    border-radius: 6px;
    border: 1px solid rgba(212, 173, 96, 0.45);
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.85);
}

/* BOTÃO FLUTUANTE DE SUMÁRIO MOBILE + VOLTAR AO TOPO */
.mobile-toc-fab {
    display: none;
    position: fixed;
    right: 16px;
    bottom: 18px;
    z-index: 1050;
    height: 42px;
    padding: 0 14px;
    border-radius: 999px;
    border: 1px solid var(--site-gold);
    background: var(--site-surface);
    color: var(--site-heading);
    box-shadow: var(--site-shadow);
    font-family: var(--font-ui);
    font-size: 12.5px;
    font-weight: 600;
    align-items: center;
    gap: 7px;
    cursor: pointer;
}
.mobile-toc-sheet {
    position: fixed;
    left: 0; right: 0; bottom: 0;
    max-height: 72vh;
    background: var(--site-surface);
    border-top: 1px solid var(--site-border-strong);
    border-radius: 14px 14px 0 0;
    z-index: 1320;
    transform: translateY(100%);
    transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1);
    display: flex;
    flex-direction: column;
    box-shadow: var(--site-shadow);
}
body.toc-sheet-open .mobile-drawer-backdrop { opacity: 1; visibility: visible; }
body.toc-sheet-open .mobile-toc-sheet { transform: translateY(0); }
.mobile-toc-sheet-head {
    padding: 14px 18px;
    border-bottom: 1px solid var(--site-border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-family: var(--font-display);
    font-size: 13px;
    font-weight: 700;
    color: var(--site-gold);
}
.mobile-toc-sheet-body {
    overflow-y: auto;
    padding: 12px 16px 28px;
}

/* DESTAQUE DE SALTO EM ÂNCORA */
@keyframes codexPulse {
    0% { box-shadow: 0 0 0 3px rgba(207, 164, 84, 0.65); }
    100% { box-shadow: 0 0 0 0 rgba(207, 164, 84, 0); }
}
.codex-target-flash {
    animation: codexPulse 1.6s ease-out;
    border-radius: 4px;
}

/* RODAPÉ DO PORTAL */
.site-footer {
    border-top: 1px solid var(--site-border);
    background: var(--site-bg-elev);
    padding: 36px 20px 44px;
    margin-top: 40px;
}
.site-footer-inner {
    max-width: 1440px;
    margin: 0 auto;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 18px;
    font-family: var(--font-ui);
    font-size: 12.8px;
    color: var(--site-text-muted);
}
.site-footer-brand {
    font-family: var(--font-display);
    font-weight: 700;
    color: var(--site-heading);
    letter-spacing: 0.05em;
    text-transform: uppercase;
}
.site-footer-links {
    display: flex;
    flex-wrap: wrap;
    gap: 16px;
}
.site-footer-links a {
    color: var(--site-text-muted);
    text-decoration: none;
}
.site-footer-links a:hover { color: var(--site-gold-strong); }

/* ==========================================================================
   RESPONSIVIDADE (TABLET & SMARTPHONE)
   ========================================================================== */
@media (max-width: 1280px) {
    .site-workspace {
        grid-template-columns: 230px minmax(0, 1fr);
    }
    .right-rail { display: none; }
    .mobile-toc-fab.has-items { display: inline-flex; }
}

@media (max-width: 1024px) {
    .pillar-nav { display: none; }
    .btn-mobile-drawer { display: inline-flex; }
    .site-workspace,
    .site-workspace.layout-wide {
        grid-template-columns: minmax(0, 1fr);
        padding: 18px 14px 56px;
    }
    .left-rail { display: none; }
    .interactive-atlas {
        grid-template-columns: 1fr;
    }
    .journey-strip {
        grid-template-columns: 1fr;
    }
}

@media (max-width: 680px) {
    body { font-size: 16.5px; }
    .btn-search-omni span,
    .btn-search-omni kbd,
    .hide-mobile-label {
        display: none;
    }
    .btn-search-omni { padding: 0 9px; }
    .home-hero { min-height: 390px; }
    .home-hero-scrim {
        background: linear-gradient(180deg, rgba(14, 11, 9, 0.72) 0%, rgba(14, 11, 9, 0.56) 55%, rgba(14, 11, 9, 0.78) 100%);
    }
    .home-hero-content { padding: 28px 20px; }
    .home-hero-content h1 { font-size: clamp(1.78rem, 7.2vw, 2.35rem); }
    .home-omni-bar kbd { display: none; }
    .web-page-hero {
        grid-template-columns: 1fr;
        padding: 18px;
        gap: 16px;
    }
    .web-hero-thumb {
        max-width: 140px;
        max-height: 180px;
    }
    .site-article.book-page,
    body.chronicle-mode .site-article.book-page,
    body.culinaria-mode .site-article.book-page,
    body.names-mode .site-article.book-page,
    body.navegacao-mode .site-article.book-page,
    body.casas-mode .site-article.book-page,
    body.feitos-mode .site-article.book-page,
    body.feudos-mode .site-article.book-page,
    body.lendarios-mode .site-article.book-page {
        padding: 20px 16px 30px;
    }
    .cards-grid-auto,
    .module-grid {
        grid-template-columns: 1fr;
    }
    .map-pin {
        font-size: 11px;
        padding: 4px 9px;
    }
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration: 0.01ms !important;
        transition-duration: 0.01ms !important;
        scroll-behavior: auto !important;
    }
}

/* IMPRESSÃO A4 LIMPA (tema Pergaminho ativado em beforeprint para contraste editorial real) */
@media print {
    @page { size: A4 portrait; margin: 14mm; }
    .site-header, .left-rail, .right-rail, .mobile-drawer, .mobile-drawer-backdrop,
    .mobile-toc-fab, .mobile-toc-sheet, .reading-progress, .catalog-filter-bar,
    .site-footer, .gm-vault[data-locked="true"] {
        display: none !important;
    }
    .site-workspace { display: block !important; padding: 0 !important; max-width: 100% !important; }
    .site-article.book-page {
        border: none !important;
        box-shadow: none !important;
        padding: 0 !important;
    }
}
"""

# ==============================================================================
# 4. JAVASCRIPT UNIFICADO DO PORTAL WEB (TEMA, SCROLLSPY, MAPA, FILTROS & COFRE)
# ==============================================================================
SITE_JS = r"""
(() => {
    const SESSION_KEY = 'alenia_gm_pwd_v2';
    const THEME_KEY = 'alenia_portal_theme_v1';

    /* 1. TEMA VIGÍLIA (ESCURO) <-> PERGAMINHO (CLARO) */
    function applyTheme(theme, persist = false) {
        const valid = (theme === 'pergaminho') ? 'pergaminho' : 'vigilia';
        document.documentElement.setAttribute('data-theme', valid);
        if (persist) {
            try { localStorage.setItem(THEME_KEY, valid); } catch (_) {}
        }
        document.querySelectorAll('.js-theme-toggle').forEach(btn => {
            const lbl = btn.querySelector('.js-theme-label');
            const icoMoon = btn.querySelector('.ico-moon');
            const icoSun = btn.querySelector('.ico-sun');
            if (valid === 'vigilia') {
                if (lbl) lbl.textContent = 'Pergaminho';
                if (icoMoon) icoMoon.style.display = 'none';
                if (icoSun) icoSun.style.display = 'inline-block';
                btn.title = 'Alternar para Modo Pergaminho (Claro)';
            } else {
                if (lbl) lbl.textContent = 'Vigília';
                if (icoMoon) icoMoon.style.display = 'inline-block';
                if (icoSun) icoSun.style.display = 'none';
                btn.title = 'Alternar para Modo Vigília (Escuro)';
            }
        });
    }

    try {
        const savedTheme = localStorage.getItem(THEME_KEY);
        applyTheme(savedTheme || 'vigilia', false);
    } catch (_) {
        applyTheme('vigilia', false);
    }

    /* 2. CRIPTOGRAFIA AES-256-GCM DO COFRE DO MESTRE */
    function b64ToBytes(b64) {
        const bin = atob(b64);
        const arr = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
        return arr;
    }

    async function decryptBlock(cipherObj, password) {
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

    async function unlockAllVaults(password, silent) {
        const sourceRoot = document.querySelector('.book-page') || document;
        const vaults = sourceRoot.querySelectorAll('.gm-vault[data-locked="true"]');
        let anyUnlocked = false;
        let failed = false;

        for (const v of vaults) {
            const scriptEl = v.querySelector('script.gm-cipher');
            const outEl = v.querySelector('.gm-unlocked-content');
            if (!scriptEl || !outEl) continue;
            try {
                const cipherObj = JSON.parse(scriptEl.textContent);
                const data = await decryptBlock(cipherObj, password);
                outEl.innerHTML = data.html || '';
                v.setAttribute('data-locked', 'false');
                if (data.toc) {
                    document.querySelectorAll('.js-toc-list').forEach(tocList => {
                        const tmp = document.createElement('div');
                        tmp.innerHTML = data.toc;
                        while (tmp.firstChild) tocList.appendChild(tmp.firstChild);
                    });
                }
                anyUnlocked = true;
            } catch (_) {
                failed = true;
            }
        }

        if (anyUnlocked) {
            try { sessionStorage.setItem(SESSION_KEY, password); } catch (_) {}
            const lockBtn = document.getElementById('btn-lock-gm');
            if (lockBtn) lockBtn.classList.add('visible');
            initCatalogEnhancers();
            initScrollSpy();
            document.dispatchEvent(new CustomEvent('alenia:gm-unlocked'));
        } else if (failed) {
            if (silent) {
                try { sessionStorage.removeItem(SESSION_KEY); } catch (_) {}
            } else {
                document.querySelectorAll('.gm-gate-error').forEach(el => {
                    el.textContent = 'Senha incorreta — o selo do Mestre permanece fechado.';
                });
            }
        }
    }

    /* 3. BARRA DE PROGRESSO & SCROLLSPY LATERAL */
    let scrollSpyTargets = [];
    function initScrollSpy() {
        const links = Array.from(document.querySelectorAll('.right-rail .toc-list a[href^="#"]'));
        scrollSpyTargets = links.map(a => {
            const id = decodeURIComponent(a.getAttribute('href').slice(1));
            const el = document.getElementById(id);
            return el ? { id, el, a } : null;
        }).filter(Boolean);
    }

    function onScrollUpdate() {
        const prog = document.getElementById('reading-progress');
        if (prog) {
            const docH = document.documentElement.scrollHeight - window.innerHeight;
            const pct = docH > 20 ? Math.min(100, Math.max(0, (window.scrollY / docH) * 100)) : 0;
            prog.style.width = pct.toFixed(1) + '%';
        }
        if (scrollSpyTargets.length > 0) {
            let activeItem = scrollSpyTargets[0];
            const threshold = window.scrollY + 120;
            for (const item of scrollSpyTargets) {
                if (item.el.offsetTop <= threshold) activeItem = item;
                else break;
            }
            for (const item of scrollSpyTargets) {
                item.a.classList.toggle('toc-active', item === activeItem);
            }
        }
    }

    /* 4. NAVEGAÇÃO DE ÂNCORAS DO CÓDICE */
    function focusCodexHash(rawId, smooth) {
        const id = decodeURIComponent((rawId || '').replace(/^#/, ''));
        if (!id) return false;
        if (typeof window.aleniaRevealAnchor === 'function') {
            window.aleniaRevealAnchor(id);
        }
        const el = document.getElementById(id);
        if (!el) return false;
        const target = el.classList.contains('codex-anchor')
            ? (el.closest('h1,h2,h3,h4,article,tr,section') || el)
            : el;
        target.scrollIntoView({ behavior: smooth ? 'smooth' : 'auto', block: 'start' });
        target.classList.remove('codex-target-flash');
        void target.offsetWidth;
        target.classList.add('codex-target-flash');
        return true;
    }

    /* 5. MAPA INTERATIVO DA HOME */
    function initInteractiveHomeMap() {
        const stage = document.getElementById('alenia-home-atlas');
        if (!stage) return;
        const dataEl = document.getElementById('alenia-realms-json');
        if (!dataEl) return;
        let realms = [];
        try { realms = JSON.parse(dataEl.textContent); } catch (_) { return; }
        const byId = {};
        realms.forEach(r => { byId[r.id] = r; });

        const titleEl = document.getElementById('dossier-name');
        const rulerEl = document.getElementById('dossier-ruler');
        const capEl = document.getElementById('dossier-capital');
        const curEl = document.getElementById('dossier-currency');
        const feudosEl = document.getElementById('dossier-feudos');
        const descEl = document.getElementById('dossier-summary');
        const imgEl = document.getElementById('dossier-map-img');
        const linksEl = document.getElementById('dossier-links');

        function selectRealm(id) {
            const r = byId[id];
            if (!r) return;
            stage.querySelectorAll('.map-pin').forEach(p => p.classList.toggle('active', p.dataset.realm === id));
            if (titleEl) titleEl.textContent = r.name;
            if (rulerEl) rulerEl.textContent = r.ruler;
            if (capEl) capEl.textContent = r.capital;
            if (curEl) curEl.textContent = r.currency;
            if (feudosEl) feudosEl.textContent = r.feudos;
            if (descEl) descEl.textContent = r.summary;
            if (imgEl) {
                imgEl.src = r.map_img;
                imgEl.alt = 'Mapa Regional — ' + r.name;
            }
            if (linksEl) {
                linksEl.innerHTML = (r.links || []).map(pair =>
                    `<a class="journey-pill" href="${pair[0]}">${pair[1]}</a>`
                ).join('');
            }
        }

        stage.querySelectorAll('.map-pin').forEach(btn => {
            btn.addEventListener('click', () => selectRealm(btn.dataset.realm));
        });
        if (realms[0]) selectRealm(realms[0].id);
    }

    /* 5b. ANIMAÇÃO ATMOSFÉRICA 60FPS DA SOMBRA (BRASAS, CINZAS & CONTROLE DE MOVIMENTO) */
    function initSombraHeroFx() {
        const canvas = document.getElementById('sombra-fx-canvas');
        if (!canvas) return;

        const reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        if (reduceMotion) return;

        const ctx = canvas.getContext('2d');
        if (!ctx) return;

        let w = 0, h = 0, running = true, rafId = 0;
        const EMBER_COUNT = 54;
        const ASH_COUNT = 26;
        const particles = [];

        function resize() {
            const rect = canvas.getBoundingClientRect();
            const dpr = Math.min(window.devicePixelRatio || 1, 2);
            w = Math.max(300, Math.floor(rect.width));
            h = Math.max(240, Math.floor(rect.height));
            canvas.width = Math.floor(w * dpr);
            canvas.height = Math.floor(h * dpr);
            ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        }

        function spawn(isEmber, randomY) {
            // Concentra nascimento das brasas na metade direita/centro (incêndios de Altavanne)
            const xBase = isEmber
                ? (Math.random() < 0.72 ? (0.32 + Math.random() * 0.68) : Math.random()) * w
                : Math.random() * w;
            const yBase = randomY ? Math.random() * h : (h * (0.62 + Math.random() * 0.42));
            return {
                ember: isEmber,
                x: xBase,
                y: yBase,
                vx: (isEmber ? -0.15 : 0.12) + (Math.random() - 0.5) * 0.55,
                vy: -(isEmber ? (0.45 + Math.random() * 1.15) : (0.18 + Math.random() * 0.45)),
                r: isEmber ? (1.1 + Math.random() * 2.1) : (1.2 + Math.random() * 2.2),
                life: Math.random() * Math.PI * 2,
                freq: 0.03 + Math.random() * 0.05,
                alpha: isEmber ? (0.45 + Math.random() * 0.50) : (0.16 + Math.random() * 0.24),
            };
        }

        resize();
        for (let i = 0; i < EMBER_COUNT; i++) particles.push(spawn(true, true));
        for (let i = 0; i < ASH_COUNT; i++) particles.push(spawn(false, true));
        window.addEventListener('resize', resize, { passive: true });

        if ('IntersectionObserver' in window) {
            const io = new IntersectionObserver((entries) => {
                const vis = entries[0] && entries[0].isIntersecting;
                running = Boolean(vis);
                if (running && !rafId) tick();
            }, { threshold: 0.05 });
            io.observe(canvas);
        }

        function tick() {
            if (!running) { rafId = 0; return; }
            ctx.clearRect(0, 0, w, h);
            for (let i = 0; i < particles.length; i++) {
                const p = particles[i];
                p.life += p.freq;
                p.x += p.vx + Math.sin(p.life) * (p.ember ? 0.42 : 0.28);
                p.y += p.vy;

                if (p.y < -12 || p.x < -16 || p.x > w + 16) {
                    particles[i] = spawn(p.ember, false);
                    continue;
                }

                const fadeTop = Math.min(1, p.y / (h * 0.24));
                const fadeBot = Math.min(1, (h - p.y + 30) / (h * 0.18));
                const flick = p.ember ? (0.65 + 0.35 * Math.sin(p.life * 2.7)) : 1;
                const a = p.alpha * fadeTop * fadeBot * flick;

                if (p.ember) {
                    const grad = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r * 3.1);
                    grad.addColorStop(0, `rgba(255, 232, 168, ${a.toFixed(3)})`);
                    grad.addColorStop(0.4, `rgba(246, 134, 42, ${(a * 0.72).toFixed(3)})`);
                    grad.addColorStop(1, 'rgba(210, 62, 18, 0)');
                    ctx.fillStyle = grad;
                    ctx.beginPath();
                    ctx.arc(p.x, p.y, p.r * 3.1, 0, Math.PI * 2);
                    ctx.fill();
                } else {
                    ctx.fillStyle = `rgba(222, 210, 192, ${a.toFixed(3)})`;
                    ctx.beginPath();
                    ctx.ellipse(p.x, p.y, p.r * 1.4, p.r * 0.7, p.life * 0.5, 0, Math.PI * 2);
                    ctx.fill();
                }
            }
            rafId = requestAnimationFrame(tick);
        }
        tick();
    }

    /* 6. FILTRO INSTANTÂNEO EM CATÁLOGOS DE CARDS (KITS, BESTIÁRIO) E TABELAS (EMPÓRIO) */
    function initCatalogEnhancers() {
        const article = document.querySelector('.site-article.book-page');
        if (!article || article.querySelector('.catalog-filter-bar')) return;

        // Caso B: Catálogo de tabelas extensas (Empório & Ofícios — Tomo IX)
        const cards = Array.from(article.querySelectorAll('.entry-card'));
        const tables = Array.from(article.querySelectorAll('.table-wrap'));
        const allRows = Array.from(article.querySelectorAll('.table-wrap tbody tr'));
        const isEmporio = /09_Catalogo_de_Equipamentos\.html/i.test(window.location.pathname);
        if (isEmporio && tables.length >= 5 && allRows.length >= 40) {
            const bar = document.createElement('div');
            bar.className = 'catalog-filter-bar';
            bar.innerHTML = `
                <input type="search" class="catalog-search-input" placeholder="Filtrar itens, ferramentas, pacotes, peso ou preço no Empório..." aria-label="Filtrar itens das tabelas"/>
                <span class="catalog-count">${allRows.length} itens tabelados</span>
            `;
            const firstH2 = article.querySelector('h2') || article.firstElementChild;
            if (firstH2 && firstH2.parentNode) firstH2.parentNode.insertBefore(bar, firstH2);
            else article.prepend(bar);
            const input = bar.querySelector('.catalog-search-input');
            const countEl = bar.querySelector('.catalog-count');
            input.addEventListener('input', () => {
                const q = (input.value || '').trim().toLowerCase();
                let visCount = 0;
                tables.forEach(tw => {
                    const rows = Array.from(tw.querySelectorAll('tbody tr'));
                    let tblHits = 0;
                    rows.forEach(tr => {
                        const ok = !q || tr.textContent.toLowerCase().includes(q);
                        tr.style.display = ok ? '' : 'none';
                        if (ok) { tblHits++; visCount++; }
                    });
                    tw.style.display = (tblHits > 0 || !q) ? '' : 'none';
                });
                countEl.textContent = q ? `${visCount} de ${allRows.length} itens` : `${allRows.length} itens tabelados`;
            });
            return;
        }

        if (cards.length < 6) return;

        // Agrupar cards consecutivos em uma grade responsiva real (.cards-grid-auto)
        let i = 0;
        while (i < cards.length) {
            const first = cards[i];
            if (first.parentElement && !first.parentElement.classList.contains('cards-grid-auto')) {
                const grid = document.createElement('div');
                grid.className = 'cards-grid-auto';
                first.parentNode.insertBefore(grid, first);
                let cur = grid.nextSibling;
                while (cur) {
                    if (cur.nodeType === 1 && cur.classList.contains('entry-card')) {
                        const next = cur.nextSibling;
                        grid.appendChild(cur);
                        cur = next;
                    } else if (cur.nodeType === 3 && !cur.textContent.trim()) {
                        const next = cur.nextSibling;
                        cur.remove();
                        cur = next;
                    } else {
                        break;
                    }
                }
            }
            i++;
        }

        // Detectar se há Dados de Vida (1d6, 1d8, 1d10, 1d12) nos Kits ou seções H2 no Bestiário
        const hasHitDice = cards.some(c => /\b1d(6|8|10|12)\b/i.test(c.textContent));
        const chipsHtml = hasHitDice
            ? [
                ['all', 'Todos'],
                ['1d12', 'DV 1d12'],
                ['1d10', 'DV 1d10'],
                ['1d8', 'DV 1d8'],
                ['1d6', 'DV 1d6'],
              ]
            : [['all', 'Todos']];

        const bar = document.createElement('div');
        bar.className = 'catalog-filter-bar';
        bar.innerHTML = `
            <input type="search" class="catalog-search-input" placeholder="Filtrar cartões por nome, habilidade, arma ou palavra-chave..." aria-label="Filtrar catálogo"/>
            <div class="catalog-chips">
                ${chipsHtml.map(([val, lbl], idx) =>
                    `<button type="button" class="catalog-chip${idx === 0 ? ' active' : ''}" data-filter="${val}">${lbl}</button>`
                ).join('')}
            </div>
            <span class="catalog-count">${cards.length} itens</span>
        `;
        const firstH2 = article.querySelector('.gm-unlocked-content h2') || article.querySelector('h2:not(.gm-gate-title)') || article.firstElementChild;
        if (firstH2 && firstH2.parentNode) firstH2.parentNode.insertBefore(bar, firstH2);
        else article.prepend(bar);

        const input = bar.querySelector('.catalog-search-input');
        const countEl = bar.querySelector('.catalog-count');
        let activeChip = 'all';

        function runFilter() {
            const q = (input.value || '').trim().toLowerCase();
            let shown = 0;
            cards.forEach(card => {
                const txt = card.textContent.toLowerCase();
                const matchQ = !q || txt.includes(q);
                const matchChip = activeChip === 'all' || txt.includes(activeChip.toLowerCase());
                const vis = matchQ && matchChip;
                card.style.display = vis ? '' : 'none';
                if (vis) shown++;
            });
            countEl.textContent = `${shown} de ${cards.length}`;
        }

        input.addEventListener('input', runFilter);
        bar.querySelectorAll('.catalog-chip').forEach(btn => {
            btn.addEventListener('click', () => {
                activeChip = btn.dataset.filter;
                bar.querySelectorAll('.catalog-chip').forEach(b => b.classList.toggle('active', b === btn));
                runFilter();
            });
        });
    }

    /* 7. POPOVER DE PRÉ-VISUALIZAÇÃO DOS HIPERLINKS DO CÓDICE */
    function initCodexPopover() {
        const pop = document.createElement('div');
        pop.className = 'codex-popover';
        pop.setAttribute('role', 'tooltip');
        document.body.appendChild(pop);

        let activeRef = null;
        document.addEventListener('mouseover', (e) => {
            const ref = e.target.closest('a.codex-ref');
            if (!ref) {
                if (activeRef) {
                    activeRef = null;
                    pop.classList.remove('visible');
                }
                return;
            }
            if (ref === activeRef) return;
            const titleAttr = ref.getAttribute('title') || '';
            const label = ref.textContent.trim();
            if (!titleAttr && !label) return;
            activeRef = ref;
            const parts = titleAttr.split('—').map(s => s.trim());
            const headCode = parts.length > 1 ? parts[0] : label;
            const descTxt = parts.length > 1 ? parts.slice(1).join(' — ') : (titleAttr || 'Abrir referência canônica no Códice');
            pop.innerHTML = `
                <div class="codex-pop-head">
                    <span class="codex-pop-code">${headCode}</span>
                    <span class="codex-pop-cat">Códice de Alenia</span>
                </div>
                <div class="codex-pop-title">${descTxt}</div>
            `;
            const rect = ref.getBoundingClientRect();
            const left = Math.min(window.innerWidth - 332, Math.max(12, rect.left));
            const top = rect.top > 96 ? (rect.top - 68) : (rect.bottom + 8);
            pop.style.left = left + 'px';
            pop.style.top = top + 'px';
            pop.classList.add('visible');
        });

        window.addEventListener('scroll', () => {
            if (activeRef) {
                activeRef = null;
                pop.classList.remove('visible');
            }
        }, { passive: true });
    }

    /* 8. IMPRESSÃO / EXPORTAÇÃO PDF */
    let printPrepActive = false;
    let themeBeforePrint = null;
    function prepareForPrint() {
        if (printPrepActive) return;
        printPrepActive = true;
        themeBeforePrint = document.documentElement.getAttribute('data-theme') || 'vigilia';
        document.documentElement.setAttribute('data-theme', 'pergaminho');
        document.body.classList.remove('drawer-open', 'toc-sheet-open');
        const pageRoot = document.querySelector('.book-page') || document;
        pageRoot.querySelectorAll('details').forEach(d => {
            if (!d.open) {
                d.dataset.aleniaPrintOpened = '1';
                d.open = true;
            }
        });
        pageRoot.querySelectorAll('img').forEach(img => {
            if (img.loading === 'lazy') img.loading = 'eager';
        });
    }
    function restoreAfterPrint() {
        if (!printPrepActive) return;
        printPrepActive = false;
        if (themeBeforePrint) {
            document.documentElement.setAttribute('data-theme', themeBeforePrint);
            themeBeforePrint = null;
        }
        const pageRoot = document.querySelector('.book-page') || document;
        pageRoot.querySelectorAll('details[data-alenia-print-opened]').forEach(d => {
            d.open = false;
            delete d.dataset.aleniaPrintOpened;
        });
    }
    window.addEventListener('beforeprint', prepareForPrint);
    window.addEventListener('afterprint', restoreAfterPrint);
    window.aleniaPrint = function() {
        prepareForPrint();
        window.print();
    };

    /* 9. INICIALIZAÇÃO DOM */
    document.addEventListener('DOMContentLoaded', async () => {
        // Sincronizar rótulo do botão de tema
        applyTheme(document.documentElement.getAttribute('data-theme') || 'vigilia', false);

        document.querySelectorAll('.js-theme-toggle').forEach(btn => {
            btn.addEventListener('click', () => {
                const cur = document.documentElement.getAttribute('data-theme') || 'vigilia';
                applyTheme(cur === 'vigilia' ? 'pergaminho' : 'vigilia', true);
            });
        });

        // Mega-menu por clique em telas híbridas + fechar ao clicar fora
        document.querySelectorAll('.pillar-trigger').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const parent = btn.closest('.pillar-item');
                const wasOpen = parent.classList.contains('open');
                document.querySelectorAll('.pillar-item.open').forEach(el => el.classList.remove('open'));
                if (!wasOpen) {
                    e.stopPropagation();
                    parent.classList.add('open');
                }
            });
        });
        document.addEventListener('click', (e) => {
            if (!e.target.closest('.pillar-item')) {
                document.querySelectorAll('.pillar-item.open').forEach(el => el.classList.remove('open'));
            }
        });

        // Gaveta Mobile & Sheet de Sumário Mobile
        const closeOverlays = () => document.body.classList.remove('drawer-open', 'toc-sheet-open');
        document.querySelectorAll('.js-open-drawer').forEach(b => b.addEventListener('click', () => {
            document.body.classList.remove('toc-sheet-open');
            document.body.classList.toggle('drawer-open');
        }));
        document.querySelectorAll('.js-open-toc-sheet').forEach(b => b.addEventListener('click', () => {
            document.body.classList.remove('drawer-open');
            document.body.classList.toggle('toc-sheet-open');
        }));
        document.querySelectorAll('.js-close-overlays').forEach(b => b.addEventListener('click', closeOverlays));
        document.querySelectorAll('.mobile-toc-sheet a').forEach(a => a.addEventListener('click', closeOverlays));

        // Lightbox universal para TODAS as ilustrações, mapas, retratos, capas e pranchas do portal
        const lb = document.getElementById('atlas-lightbox');
        function openLightbox(src, alt) {
            if (!lb || !src) return;
            let lbImg = document.getElementById('atlas-lightbox-img');
            if (!lbImg) {
                lbImg = document.createElement('img');
                lbImg.id = 'atlas-lightbox-img';
                lb.appendChild(lbImg);
            }
            lbImg.src = src;
            lbImg.alt = alt || 'Ilustração ampliada';
            lb.classList.add('open');
        }
        window.aleniaOpenLightbox = openLightbox;

        document.addEventListener('click', (e) => {
            if (e.target.closest('.map-pin')) return;
            const plateBtn = e.target.closest('.cul-plate-btn, .cul-food-photo');
            if (plateBtn) {
                const pSrc = plateBtn.dataset.plateSrc || plateBtn.querySelector('img')?.src;
                if (pSrc) {
                    openLightbox(pSrc, plateBtn.getAttribute('title') || 'Prancha ilustrada');
                    return;
                }
            }
            const zoomTarget = e.target.closest(
                '.atlas-plate img, .creature-plate img, .web-hero-thumb, .atlas-map-stage img, .atlas-reg-preview img, .js-zoomable-img, .site-article img'
            );
            if (zoomTarget && !zoomTarget.closest('a') && zoomTarget.id !== 'atlas-lightbox-img' && !zoomTarget.classList.contains('home-hero-bg') && !zoomTarget.classList.contains('no-zoom')) {
                openLightbox(zoomTarget.src, zoomTarget.alt || 'Ilustração ampliada');
                return;
            }
            const a = e.target.closest('a[href^="#"]');
            if (a) {
                const id = a.getAttribute('href').slice(1);
                if (id && focusCodexHash(id, true)) {
                    e.preventDefault();
                    try { history.replaceState(null, '', '#' + id); } catch (_) {}
                }
            }
        });
        if (lb) lb.addEventListener('click', () => lb.classList.remove('open'));

        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                closeOverlays();
                if (lb) lb.classList.remove('open');
                document.querySelectorAll('.pillar-item.open').forEach(el => el.classList.remove('open'));
            }
        });

        // Submissão do Cofre AES-256-GCM
        document.addEventListener('submit', async (e) => {
            const form = e.target.closest('.gm-unlock-form');
            if (!form) return;
            e.preventDefault();
            const input = form.querySelector('.gm-pwd-input');
            const pwd = input ? input.value : '';
            if (!pwd) return;
            if (!window.crypto || !window.crypto.subtle) {
                const errEl = form.parentElement.querySelector('.gm-gate-error');
                if (errEl) errEl.textContent = 'Abra via HTTPS (Render) ou localhost para usar a criptografia WebCrypto.';
                return;
            }
            await unlockAllVaults(pwd, false);
        });

        const lockBtn = document.getElementById('btn-lock-gm');
        if (lockBtn) {
            try {
                if (sessionStorage.getItem(SESSION_KEY)) lockBtn.classList.add('visible');
            } catch (_) {}
            lockBtn.addEventListener('click', () => {
                try { sessionStorage.removeItem(SESSION_KEY); } catch (_) {}
                location.reload();
            });
        }

        try {
            const savedPwd = sessionStorage.getItem(SESSION_KEY);
            if (savedPwd && window.crypto && window.crypto.subtle) {
                await unlockAllVaults(savedPwd, true);
            }
        } catch (_) {}

        initInteractiveHomeMap();
        initSombraHeroFx();
        initCatalogEnhancers();
        initScrollSpy();
        initCodexPopover();
        window.addEventListener('scroll', onScrollUpdate, { passive: true });
        onScrollUpdate();

        if (window.location.hash) {
            setTimeout(() => focusCodexHash(window.location.hash, false), 100);
        }
    });
})();
"""


# ==============================================================================
# 5. CONSTRUTORES HTML DO NOVO PORTAL WEB
# ==============================================================================
def build_site_header(active_file: str, show_print_btn: bool = True) -> str:
    active_pillar_id = FILE_TO_PILLAR.get(active_file, ("", ""))[0]

    pillar_menus = []
    drawer_groups = []
    for p in PILLARS:
        is_p_act = " active" if p["id"] == active_pillar_id else ""
        drop_links = []
        d_links = []
        for href, title, desc in p["items"]:
            base_href = href.split("#")[0]
            is_item_act = " active" if (base_href == active_file and "#" not in href) else ""
            lock_svg = ICONS["lock"] if p["id"] == "mestre" else ""
            drop_links.append(
                f'<a class="pillar-drop-link{is_item_act}" href="{href}">'
                f'<div class="pillar-drop-title"><span>{html.escape(title)}</span>{lock_svg}</div>'
                f'<div class="pillar-drop-desc">{html.escape(desc)}</div>'
                f'</a>'
            )
            d_links.append(
                f'<a class="drawer-link{is_item_act}" href="{href}">{html.escape(title)}</a>'
            )

        pillar_menus.append(
            f'<div class="pillar-item">'
            f'<button class="pillar-trigger{is_p_act}" type="button" aria-expanded="false">'
            f'{ICONS[p["icon"]]}<span>{html.escape(p["label"])}</span>{ICONS["chevron_down"]}'
            f'</button>'
            f'<div class="pillar-dropdown" role="menu">{"".join(drop_links)}</div>'
            f'</div>'
        )
        drawer_groups.append(
            f'<div class="drawer-group">'
            f'<div class="drawer-group-heading">{html.escape(p["label"])}</div>'
            f'{"".join(d_links)}'
            f'</div>'
        )

    print_btn = (
        f'<button class="btn-icon-action" type="button" onclick="window.aleniaPrint && window.aleniaPrint()" title="Imprimir ou salvar página em PDF">'
        f'{ICONS["printer"]}<span class="hide-mobile-label">PDF</span></button>'
        if show_print_btn
        else ""
    )

    return f"""
    <div id="reading-progress" class="reading-progress"></div>
    <header class="site-header">
        <div class="site-header-inner">
            <div class="brand-cluster">
                <button class="btn-mobile-drawer js-open-drawer" type="button" aria-label="Abrir navegação do portal">
                    {ICONS["menu"]}
                </button>
                <a class="site-brand" href="index.html">
                    {ICONS["crest"]}
                    <span>ALENIA</span>
                </a>
            </div>

            <nav class="pillar-nav" aria-label="Pilares do Mundo de Alenia">
                {"".join(pillar_menus)}
            </nav>

            <div class="header-actions">
                <button class="btn-search-omni js-open-global-search" type="button" title="Buscar em todo o mundo de Alenia (Ctrl+K)">
                    {ICONS["search"]}
                    <span>Buscar no Códice...</span>
                    <kbd>Ctrl K</kbd>
                </button>
                <button class="btn-icon-action js-theme-toggle" type="button" title="Alternar tema de leitura">
                    <span class="ico-sun">{ICONS["sun"]}</span>
                    <span class="ico-moon" style="display:none;">{ICONS["moon"]}</span>
                    <span class="js-theme-label hide-mobile-label">Pergaminho</span>
                </button>
                <button id="btn-lock-gm" class="btn-icon-action btn-lock" type="button" title="Trancar novamente os segredos do Mestre">
                    {ICONS["unlock"]}<span class="hide-mobile-label">Trancar Selo</span>
                </button>
                {print_btn}
            </div>
        </div>
    </header>

    <div class="mobile-drawer-backdrop js-close-overlays"></div>
    <aside class="mobile-drawer" aria-label="Menu Completo de Alenia">
        <div class="mobile-drawer-head">
            <a class="site-brand" href="index.html">{ICONS["crest"]}<span>ALENIA RPG</span></a>
            <button class="btn-mobile-drawer js-close-overlays" type="button" style="display:inline-flex;" aria-label="Fechar menu">
                {ICONS["close"]}
            </button>
        </div>
        <div class="mobile-drawer-body">
            <div class="drawer-group">
                <a class="drawer-link{' active' if active_file == 'index.html' else ''}" href="index.html">Portal Inicial &amp; Mapa-Múndi</a>
            </div>
            {"".join(drawer_groups)}
        </div>
    </aside>
    """


def build_left_rail(active_file: str) -> str:
    active_pillar_id = FILE_TO_PILLAR.get(active_file, ("mundo", "O Mundo"))[0]
    # Exibe em destaque o Pilar atual no topo, seguido pelos demais Pilares compactos
    ordered = sorted(PILLARS, key=lambda p: 0 if p["id"] == active_pillar_id else 1)
    groups_html = []
    for p in ordered:
        links = []
        for href, title, _desc in p["items"]:
            base_href = href.split("#")[0]
            is_act = " active" if (base_href == active_file and "#" not in href) else ""
            lock_ico = ICONS["lock"] if p["id"] == "mestre" else ""
            links.append(
                f'<li><a class="rail-nav-link{is_act}" href="{href}">'
                f'<span>{html.escape(title)}</span>{lock_ico}</a></li>'
            )
        groups_html.append(
            f'<div class="rail-pillar-group">'
            f'<div class="rail-pillar-title">{html.escape(p["label"])}</div>'
            f'<ul class="rail-nav-list">{"".join(links)}</ul>'
            f'</div>'
        )
    return (
        '<aside class="left-rail" aria-label="Navegação por Pilares">'
        '<div class="rail-panel">'
        '<div class="rail-heading">Explorar Alenia</div>'
        f'{"".join(groups_html)}'
        '</div>'
        '</aside>'
    )


def build_right_toc_rail(toc_items_html: str, has_items: bool) -> tuple[str, str]:
    if not has_items:
        return "", ""
    right_html = (
        '<aside class="right-rail" aria-label="Índice desta página">'
        '<div class="rail-panel">'
        '<div class="rail-heading">Nesta Página</div>'
        f'<ul class="toc-list js-toc-list">{toc_items_html}</ul>'
        '</div>'
        '</aside>'
    )
    mobile_sheet = f"""
    <button class="mobile-toc-fab has-items js-open-toc-sheet" type="button" aria-label="Abrir índice desta página">
        {ICONS["toc"]}<span>Índice</span>
    </button>
    <div class="mobile-toc-sheet" aria-label="Índice da Página">
        <div class="mobile-toc-sheet-head">
            <span>Nesta Página</span>
            <button class="btn-mobile-drawer js-close-overlays" type="button" style="display:inline-flex; width:32px; height:32px;" aria-label="Fechar índice">
                {ICONS["close"]}
            </button>
        </div>
        <div class="mobile-toc-sheet-body">
            <ul class="toc-list js-toc-list">{toc_items_html}</ul>
        </div>
    </div>
    """
    return right_html, mobile_sheet


def build_web_hero(title: str, subtitle: str, epigraph: str, cover_map: str, active_file: str) -> str:
    pillar_lbl = FILE_TO_PILLAR.get(active_file, ("", "Códice"))[1]
    thumb_cls = "" if cover_map else " no-thumb"
    thumb_html = (
        f'<img class="web-hero-thumb" src="{cover_map}" alt="Arte — {html.escape(title)}" decoding="async"/>'
        if cover_map
        else ""
    )
    epi_html = f'<blockquote class="web-hero-epigraph">{html.escape(epigraph)}</blockquote>' if epigraph else ""
    return f"""
    <nav class="breadcrumbs" aria-label="Trilha de navegação">
        <a href="index.html">Início</a>
        <span>/</span>
        <span>{html.escape(pillar_lbl)}</span>
        <span>/</span>
        <span aria-current="page">{html.escape(title)}</span>
    </nav>
    <header class="web-page-hero{thumb_cls}">
        {thumb_html}
        <div class="web-hero-body">
            <h1>{html.escape(title)}</h1>
            <p class="web-hero-sub">{html.escape(subtitle)}</p>
            {epi_html}
        </div>
    </header>
    """


def build_site_footer() -> str:
    return """
    <footer class="site-footer">
        <div class="site-footer-inner">
            <div>
                <div class="site-footer-brand">ALENIA RPG — PORTAL OFICIAL DO CENÁRIO &amp; SISTEMA (v2.0)</div>
                <div>Desenvolvido por Carlos Leandro Santos • Fantasia Medieval Sombria • RRPG Firecast v2.8</div>
            </div>
            <div class="site-footer-links">
                <a href="index.html">Início</a>
                <a href="06_Guia_do_Jogador.html">Começar a Jogar</a>
                <a href="02_Livro_do_Cenario.html">Atlas de Alenia</a>
                <a href="biblioteca_3d.html">Biblioteca 3D</a>
                <a href="escudo_mestre.html">Escudo do Mestre</a>
                <a href="gerador_tokens.html">Gerador de Tokens</a>
                <a href="Alenia_Compendio_Completo.html">Versão de Impressão</a>
            </div>
        </div>
    </footer>
    """


def build_portal_home_html(books: list) -> str:
    books_by_out = {b["out"]: b for b in books}

    def render_module_cards(filenames: list, action_verb: str = "Explorar seção") -> str:
        cards_out = []
        for fn in filenames:
            bk = books_by_out.get(fn)
            if not bk:
                continue
            lock_badge = (
                f'<span class="module-lock-tag">{ICONS["lock"]}<span>Restrito ao Mestre</span></span>'
                if bk["gm_only"]
                else ""
            )
            cta_label = "Destrancar dossiê" if bk["gm_only"] else action_verb
            cards_out.append(f"""
            <a class="module-card" href="{bk['out']}">
                <div class="module-card-art">
                    <img src="{bk['cover_map']}" alt="{html.escape(bk['title'])}" loading="lazy" decoding="async"/>
                    {lock_badge}
                </div>
                <div class="module-card-body">
                    <div>
                        <h3>{html.escape(bk['title'])}</h3>
                        <p>{html.escape(bk['desc'])}</p>
                    </div>
                    <div class="module-card-foot">
                        <span>{cta_label}</span>
                        {ICONS["arrow_right"]}
                    </div>
                </div>
            </a>
            """)
        return "".join(cards_out)

    pins_html = "".join(
        f'<button class="map-pin" type="button" data-realm="{r["id"]}" style="left:{r["x"]}; top:{r["y"]};">'
        f'<span>{html.escape(r["name"].split(" de ")[-1].replace("Incognito & Ilha de ", ""))}</span></button>'
        for r in REALMS_MAP_DATA
    )
    realms_json = json.dumps(REALMS_MAP_DATA, ensure_ascii=False)

    mundo_cards = render_module_cards([
        "02_Livro_do_Cenario.html",
        "20_Guia_de_Yoketsu.html",
        "21_Guia_de_Merlinport.html",
        "22_Guia_de_Vaarsa.html",
        "23_Guia_de_Dahrma.html",
        "24_Guia_de_Altavanne.html",
        "25_Guia_de_Fugong.html",
        "26_Guia_das_Cidades_Suspensas.html",
        "27_Guia_de_Naasar.html",
        "19_Guia_Cultural_de_Alenia.html",
        "17_Feudos_Regencias_e_Intrigas.html",
        "11_Cronica_das_Terras_e_das_Mares.html",
        "16_Feitos_de_Fe_Status_e_Submundo.html",
        "05_Onomastica_e_Toponimia.html",
    ], "Explorar território")

    regras_cards = render_module_cards([
        "06_Guia_do_Jogador.html",
        "01_Livro_de_Regras.html",
        "03_Catalogo_de_Kits.html",
        "15_Casas_Nobres_e_Fortificacoes.html",
    ], "Consultar sistema")

    codex_cards = render_module_cards([
        "13_Grandes_Nomes_e_Feitos_de_Alenia.html",
        "18_Animais_Lendarios_de_Alenia.html",
        "14_Mares_Frotas_e_Navegacao.html",
        "09_Catalogo_de_Equipamentos.html",
        "10_Herbario_de_Seleni.html",
        "12_Cozinhas_de_Alenia.html",
    ], "Abrir catálogo")

    gm_cards = render_module_cards([
        "04_Bestiario_de_Alenia.html",
        "07_Aventura_Inicial.html",
        "08_Acervo_Oculto_de_Sellene.html",
    ], "Destrancar dossiê")

    return f"""
    <section class="home-hero">
        <img id="sombra-hero-img" class="home-hero-bg" src="assets/a_sombra_sobre_altavanne.jpg?v=3" alt="" aria-hidden="true" decoding="async" fetchpriority="high"/>
        <div class="home-hero-scrim"></div>
        <div class="home-hero-content">
            <h1>O Mundo de Alenia</h1>
            <p class="home-hero-lead">
                Um continente humano de intriga feudal, engenharia sem pólvora, mares bravios e cicatrizes antigas — onde cada moeda de prata pesa na mochila, cada ferida cobra seu preço e o norte gelado começa a devolver seus mortos.
            </p>
            <button class="home-omni-bar js-open-global-search" type="button">
                {ICONS["search"]}
                <span>Pesquisar regras, kits, feudos, personagens, navios, ervas ou feras...</span>
                <kbd>Ctrl + K</kbd>
            </button>
            <div class="home-cta-row">
                <a class="btn-primary-medieval" href="06_Guia_do_Jogador.html">
                    {ICONS["swords"]}<span>Criar Explorador</span>
                </a>
                <a class="btn-secondary-medieval" href="#atlas-interativo">
                    {ICONS["compass"]}<span>Explorar o Mapa</span>
                </a>
                <a class="btn-secondary-medieval" href="biblioteca_3d.html">
                    {ICONS["codex"]}<span>Biblioteca 3D</span>
                </a>
                <a class="btn-secondary-medieval" href="escudo_mestre.html">
                    {ICONS["anvil"]}<span>Escudo de Sessão</span>
                </a>
            </div>
            <div class="home-credit">Desenvolvido por Carlos Leandro Santos • Edição Revisada v2.0 • Compatível com RRPG Firecast v2.8</div>
        </div>
    </section>

    <section class="home-section" aria-label="Caminhos de Entrada">
        <div class="home-section-head">
            <h2>Escolha seu Caminho em Alenia</h2>
            <p>Acesso direto conforme seu papel na mesa</p>
        </div>
        <div class="journey-strip">
            <div class="journey-panel">
                <div>
                    <h3>Novo Jogador</h3>
                    <p>Entenda as premissas do mundo em cinco minutos, escolha um dos 36 Kits de ofício e monte sua ficha automatizada.</p>
                </div>
                <div class="journey-links">
                    <a class="journey-pill" href="06_Guia_do_Jogador.html">Guia em 6 Passos</a>
                    <a class="journey-pill" href="03_Catalogo_de_Kits.html">36 Kits</a>
                    <a class="journey-pill" href="01_Livro_de_Regras.html">Regras d20</a>
                </div>
            </div>

            <div class="journey-panel">
                <div>
                    <h3>Explorador do Cenário</h3>
                    <p>Navegue pelos 22 feudos, 100 figuras históricas, estaleiros navais, botânica medicinal e tradições à mesa de 418 EF.</p>
                </div>
                <div class="journey-links">
                    <a class="journey-pill" href="20_Guia_de_Yoketsu.html">Guia de Yõketsu</a>
                    <a class="journey-pill" href="21_Guia_de_Merlinport.html">Guia de Merlinport</a>
                    <a class="journey-pill" href="22_Guia_de_Vaarsa.html">Guia de Vaarsa</a>
                    <a class="journey-pill" href="23_Guia_de_Dahrma.html">Guia de Dahrma</a>
                    <a class="journey-pill" href="24_Guia_de_Altavanne.html">Guia de Altavanne</a>
                    <a class="journey-pill" href="25_Guia_de_Fugong.html">Guia de Fugong</a>
                    <a class="journey-pill" href="26_Guia_das_Cidades_Suspensas.html">Cidades Suspensas</a>
                    <a class="journey-pill" href="27_Guia_de_Naasar.html">Guia de Naasar</a>
                    <a class="journey-pill" href="19_Guia_Cultural_de_Alenia.html">Guia Cultural</a>
                    <a class="journey-pill" href="17_Feudos_Regencias_e_Intrigas.html">22 Feudos</a>
                    <a class="journey-pill" href="13_Grandes_Nomes_e_Feitos_de_Alenia.html">100 Nomes</a>
                    <a class="journey-pill" href="11_Cronica_das_Terras_e_das_Mares.html">Linha do Tempo</a>
                </div>
            </div>

            <div class="journey-panel">
                <div>
                    <h3>Mestre de Jogo</h3>
                    <p>Conduza sessões ao vivo no Escudo Digital, crie tokens personalizados e destranque ameaças e segredos protegidos por senha.</p>
                </div>
                <div class="journey-links">
                    <a class="journey-pill" href="escudo_mestre.html">Escudo Web</a>
                    <a class="journey-pill" href="04_Bestiario_de_Alenia.html">Bestiário</a>
                    <a class="journey-pill" href="07_Aventura_Inicial.html">Aventura Inicial</a>
                </div>
            </div>
        </div>
    </section>

    <section id="atlas-interativo" class="home-section">
        <div class="home-section-head">
            <h2>Atlas Vivo dos Quatro Reinos e Incognito</h2>
            <p>Selecione uma região no mapa para inspecionar governo, moeda, feudos e crises ativas no Ano 418 EF</p>
        </div>
        <div id="alenia-home-atlas" class="interactive-atlas">
            <script id="alenia-realms-json" type="application/json">{realms_json}</script>
            <div class="atlas-map-stage">
                <img src="assets/alenia_mapa_mundi_atualizado.jpg" alt="Mapa-Múndi Oficial de Alenia"/>
                {pins_html}
            </div>
            <div class="atlas-dossier" aria-live="polite">
                <div>
                    <h3 id="dossier-name">Reino Capital de Aurora</h3>
                    <div class="atlas-meta-grid">
                        <div><strong>Governo:</strong> <span id="dossier-ruler"></span></div>
                        <div><strong>Sede Principal:</strong> <span id="dossier-capital"></span></div>
                        <div><strong>Moeda &amp; Câmbio:</strong> <span id="dossier-currency"></span></div>
                        <div><strong>Domínios:</strong> <span id="dossier-feudos"></span></div>
                    </div>
                    <p id="dossier-summary" class="atlas-dossier-desc"></p>
                </div>
                <div>
                    <div class="atlas-reg-preview" title="Clique para ampliar o mapa regional em tela cheia">
                        <img id="dossier-map-img" class="js-zoomable-img" src="assets/mapa_regional_aurora.jpg" alt="Mapa Regional"/>
                        <span class="atlas-reg-zoom-hint">{ICONS["zoom"]}<span>Ampliar Mapa Regional</span></span>
                    </div>
                    <div id="dossier-links" class="journey-links" style="margin-top:12px;"></div>
                </div>
            </div>
        </div>
    </section>

    <section class="home-section">
        <div class="home-section-head">
            <h2>O Mundo, Geopolítica e Memória</h2>
            <p>Territórios, vassalagens, história profunda, prestígio social e línguas do continente</p>
        </div>
        <div class="module-grid">{mundo_cards}</div>
    </section>

    <section class="home-section">
        <div class="home-section-head">
            <h2>Sistema d20, Kits e Domínios Senhoriais</h2>
            <p>Regras táticas pé-no-chão, progressão livre de perícias, ofícios e construção de fortalezas</p>
        </div>
        <div class="module-grid">{regras_cards}</div>
    </section>

    <section class="home-section">
        <div class="home-section-head">
            <h2>Enciclopédia Viva de Alenia</h2>
            <p>Personalidades, colossos únicos, frotas marítimas, equipamentos, flora medicinal e gastronomia</p>
        </div>
        <div class="module-grid">{codex_cards}</div>
    </section>

    <section id="firecast-hub" class="home-section">
        <div class="home-section-head">
            <h2>Aplicativos Web &amp; Plugins Oficiais RRPG Firecast</h2>
            <p>Utilitários integrados para jogar presencialmente ou em mesas virtuais (SDK 3.7b)</p>
        </div>
        <div class="vtt-hub-box">
            <div class="journey-links" style="margin-bottom: 14px;">
                <a class="btn-primary-medieval" href="biblioteca_3d.html">{ICONS["codex"]}<span>Abrir Biblioteca 3D (Estante &amp; PDF)</span></a>
                <a class="btn-secondary-medieval" href="escudo_mestre.html">{ICONS["anvil"]}<span>Abrir Escudo do Mestre Web</span></a>
                <a class="btn-secondary-medieval" href="gerador_tokens.html">{ICONS["swords"]}<span>Abrir Estúdio Gerador de Tokens</span></a>
                <a class="btn-secondary-medieval" href="Alenia_Compendio_Completo.html">{ICONS["printer"]}<span>Compêndio Único de Impressão</span></a>
            </div>
            <div class="rpk-grid">
                <a class="rpk-item" href="https://raw.githubusercontent.com/krleandro/alenia/main/plugins/Alenia_RPG_Ficha.rpk">
                    <div>
                        <strong>Ficha de Personagem (v2.8)</strong>
                        <span>36 Kits, 44 Talentos, Armaduras, Doenças, Empório e Feitos 1–5 automatizados.</span>
                    </div>
                    <div class="rpk-dl-row">{ICONS["download"]}<span>Baixar .rpk</span></div>
                </a>
                <a class="rpk-item" href="https://raw.githubusercontent.com/krleandro/alenia/main/plugins/Alenia_Escudo_Mestre.rpk">
                    <div>
                        <strong>Escudo do Mestre (v1.0)</strong>
                        <span>Rolagens públicas/ocultas, rastreador de 8 slots, relógios e calculadora de XP.</span>
                    </div>
                    <div class="rpk-dl-row">{ICONS["download"]}<span>Baixar .rpk</span></div>
                </a>
                <a class="rpk-item" href="https://raw.githubusercontent.com/krleandro/alenia/main/plugins/Alenia_Casa_Nobre.rpk">
                    <div>
                        <strong>Casa Nobre &amp; Feudo (v1.1)</strong>
                        <span>Gestão senhorial, 22 suseranias, fortificações F01–F10, obras e cercos.</span>
                    </div>
                    <div class="rpk-dl-row">{ICONS["download"]}<span>Baixar .rpk</span></div>
                </a>
                <a class="rpk-item" href="https://raw.githubusercontent.com/krleandro/alenia/main/plugins/Alenia_Embarcacao_Naval.rpk">
                    <div>
                        <strong>Embarcação Naval (v1.0)</strong>
                        <span>Cascos E01–E12, Limiar Estrutural, 5 Postos de Convés e Lei dos Recifes.</span>
                    </div>
                    <div class="rpk-dl-row">{ICONS["download"]}<span>Baixar .rpk</span></div>
                </a>
                <a class="rpk-item" href="https://raw.githubusercontent.com/krleandro/alenia/main/plugins/Alenia_Token_Studio.rpk">
                    <div>
                        <strong>Token Studio Dock (.rpk)</strong>
                        <span>Acesso rápido ao criador de tokens diretamente na interface do Firecast.</span>
                    </div>
                    <div class="rpk-dl-row">{ICONS["download"]}<span>Baixar .rpk</span></div>
                </a>
            </div>
        </div>
    </section>

    <section class="home-section">
        <div class="home-section-head">
            <h2>Câmara Selada do Mestre</h2>
            <p>Conteúdo criptografado em AES-256-GCM para preservar o mistério e a descoberta em campanha</p>
        </div>
        <div class="module-grid">{gm_cards}</div>
    </section>
    """

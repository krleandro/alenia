# DESIGN.md — Portal Oficial do Mundo de Alenia RPG

## 1. Direção Estética & Persona Visual
- **Conceito Central**: *Chancelaria Noturna & Atlas Cartográfico Renascentista* — um portal web moderno, fluido e responsivo para um cenário medieval humano, pé-no-chão e sem pólvora, desenhado para harmonizar nativamente com mais de 200 gravuras em sépia, aquarela botânica e claro-escuro a óleo.
- **Anti-Referências**: Zero simulação de livro físico 3D (`book-mode` / virada de página que corta tabelas), zero gradientes neon/roxos de fantasia genérica, zero fontes superexpostas (`Inter`, `Roboto`, `Space Grotesk`).

## 2. Sistema Dual de Temas (`data-theme`)
### Modo Vigília (Padrão — Escuro Sépia / Nogueira)
- `--site-bg`: `#110f0d` (Fundo base de madeira escura)
- `--site-bg-elev`: `#191613` (Painéis laterais, barras de filtro e tabelas)
- `--site-surface`: `#1e1a16` (Superfície de leitura e cartões)
- `--site-surface-2`: `#26211c` / `--site-surface-hover`: `#2e2721`
- `--site-text`: `#ece3d0` (Creme linho — contraste AAA sem ofuscamento)
- `--site-text-muted`: `#bfb199` / `--site-text-dim`: `#a1927b` (≥ 5.3:1 WCAG AA)
- `--site-heading`: `#f6efe0`
- `--site-gold`: `#cfa454` / `--site-gold-strong`: `#e5c17a` (Latão envelhecido)
- `--site-crimson`: `#9e2a27` (Lacre de cera carmesim para ações primárias e selos do Mestre)

### Modo Pergaminho (Alternância Clara — Papel de Trapo & Tinta Ferrogálica)
- `--site-bg`: `#eae1cf` / `--site-bg-elev`: `#f3ecdc`
- `--site-surface`: `#fbf7ee` / `--site-surface-2`: `#f1e8d5`
- `--site-text`: `#1f1914` / `--site-text-muted`: `#524536` / `--site-text-dim`: `#5d4f3f`
- `--site-gold`: `#785616` / `--site-crimson`: `#7a1f1d`

## 3. Tipografia & Escala Hierárquica
- **Display & Títulos (`--font-display`)**: `'Cinzel', Georgia, serif`
- **Prosa Longa (`--font-prose`)**: `'Source Serif 4', Georgia, serif` (`17.5px` desktop / `16.5px` mobile, `line-height: 1.66`, medida máxima de `72ch` em parágrafos)
- **Interface, Tabelas & Controles (`--font-ui`)**: `'Source Sans 3', 'Segoe UI', sans-serif` com `font-variant-numeric: tabular-nums` em estatísticas, preços no Padrão Prata e dados (`1d20`, `CD`, `RD`).
- **Piso de Legibilidade**: Nenhum rótulo funcional abaixo de `11px` (`11.5px–14px` em badges, filtros, `kbd` e navegação).

## 4. Arquitetura de Informação (5 Pilares)
1. **O Mundo**: Cenário & Atlas, Feudos & Intrigas, Crônica Histórica, Fé/Status/Submundo, Onomástica.
2. **Regras & Criação**: Guia do Jogador, Livro de Regras, 36 Kits, Casas Nobres & Fortificações.
3. **Enciclopédia**: Grandes Nomes, Animais Lendários, Mares & Navegação, Empório, Herbário, Cozinhas.
4. **Ferramentas & VTT**: Escudo do Mestre Web, Gerador de Tokens, Central Firecast `.rpk` (`v2.8`), Compêndio de Impressão.
5. **Câmara do Mestre**: Bestiário, Aventura Inicial e Acervo Oculto de Sellene (criptografados em `AES-256-GCM` via WebCrypto PBKDF2 120.000 iterações).

## 5. Layout Responsivo & Componentes
- **Desktop (`> 1280px`)**: Topbar fixa (`60px`) com Mega-Menu + Busca Global (`Ctrl+K`) + 3 Zonas (`258px` Left Pillar Rail + Palco Central Fluido + `228px` Right ScrollSpy *"Nesta Página"*).
- **Tablet (`1024px–1280px`)**: 2 Zonas + botão flutuante *"Índice"* em Bottom Sheet.
- **Mobile (`≤ 1024px`)**: Coluna única sem rolagem horizontal, Gaveta Lateral deslizante, tabelas em `.table-wrap` rolável e cartões empilhados (`1fr`).

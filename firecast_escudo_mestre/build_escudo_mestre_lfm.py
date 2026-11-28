#!/usr/bin/env python3
"""
Gera a ficha oficial AleniaEscudoMestre.lfm (RRPG Firecast SDK 3.7b) — v1.0
Modelo de Ficha de Controle de Jogo & Escudo do Mestre para o RRPG Firecast:
- Barra superior fixa: Calendário de Campanha (Dia/Estação/Ano 418 EF), Região, Chave Rolagem Oculta vs Pública no Chat e Monitor de Resultado
- Aba 1: Mesa de Dados d20 + Múltiplas Ações (⌊Bônus/N⌋ - N) + Dados Rápidos/Expressão Livre + Golpe Devastador/Moribundo + Megafone Narrativo
- Aba 2: Rastreador Tático de Combate (8 Slots com Iniciativa, Ordenação, Próximo Turno no Chat, 18 Modelos do Bestiário/Lendários, Golpe c/ alerta Devastador e Ataque+Dano direto no Chat!)
- Aba 3: Forja Onomástica de PNJs (5 Culturas + Yõketsu, envio p/ Combate, anúncio sem spoilers no Chat e salvamento) + Clima, Encontros, Rumores e Intrigas (1d12)
- Aba 4: 4 Relógios de Tensão/Frentes, Calculadora de XP nos 5 Pilares (Tomo I) e Diários Persistentes da Campanha
- Aba 5: 6 Tabelas Rápidas do Escudo com botão "Enviar Regra ao Chat" + Atualizador Automático via GitHub
"""
import os
import shutil
import xml.sax.saxutils as sax

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(OUT_DIR)
LFM_PATH = os.path.join(OUT_DIR, "AleniaEscudoMestre.lfm")

BG_MAIN = "#12100E"
BG_CARD = "#1C1814"
BG_CARD_ALT = "#251F19"
BG_INPUT = "#100D0B"
BORDER_GOLD = "#9A7B3B"
BORDER_CRIMSON = "#8A2623"
BORDER_TEAL = "#2B6A70"
BORDER_DIM = "#383027"
TEXT_MAIN = "#EFE6D2"
TEXT_GOLD = "#E2C379"
TEXT_MUTED = "#B5A892"
TEXT_CRIMSON = "#EE7E77"
TEXT_GREEN = "#84CC91"
TEXT_TEAL = "#84C7D0"


def ensure_sdk_copied():
    src_proj = os.path.join(ROOT_DIR, "firecast_casa_nobre")
    dst_sdk = os.path.join(OUT_DIR, "sdk")
    if not os.path.exists(dst_sdk) and os.path.exists(os.path.join(src_proj, "sdk")):
        shutil.copytree(os.path.join(src_proj, "sdk"), dst_sdk)
    dst_rdk = os.path.join(OUT_DIR, "output", "rdkObjs")
    os.makedirs(dst_rdk, exist_ok=True)
    src_cln = os.path.join(src_proj, "output", "rdkObjs", "_rdkCompiledLang.cln")
    dst_cln = os.path.join(dst_rdk, "_rdkCompiledLang.cln")
    if os.path.exists(src_cln) and not os.path.exists(dst_cln):
        shutil.copy2(src_cln, dst_cln)


def lua_items_str(lst):
    return "{" + ", ".join("'" + s.replace("'", "\\'") + "'" for s in lst) + "}"


def xml_attr(val: str) -> str:
    return sax.escape(val, {'"': "&quot;"})


def build_lua_script() -> str:
    return r"""
local PLUGIN_MODULE_ID = "br.com.alenia.escudo_mestre";
local PLUGIN_VERSION = "1.0";
local PLUGIN_RPK_URL = "https://raw.githubusercontent.com/krleandro/alenia/main/plugins/Alenia_Escudo_Mestre.rpk";
local BIBLIOTECA_URL = "https://alenia-rpg.onrender.com/index.html";
local ESCUDO_WEB_URL = "https://alenia-rpg.onrender.com/escudo_mestre.html";

local DialogsMod = nil;
local InternetMod = nil;
local PluginsMod = nil;
pcall(function() DialogsMod = require("dialogs.lua"); end);
pcall(function() InternetMod = require("internet.lua"); end);
pcall(function() PluginsMod = require("plugins.lua"); end);

local recalcularEscudo = nil;

local MOBS_DB = {
    salteador = { nome="Salteador de Estrada", pv=18, def=14, ini=2, atk=4, dano="1d6+2" },
    guarda = { nome="Guarda de Cidade", pv=24, def=16, ini=2, atk=5, dano="1d8+2" },
    corsario = { nome="Corsario dos Recifes", pv=22, def=15, ini=3, atk=5, dano="1d6+3" },
    gaddra = { nome="Guerreiro Tribal de Gaddra", pv=28, def=15, ini=3, atk=6, dano="1d8+3" },
    assassino = { nome="Assassino da Floresta Negra", pv=32, def=17, ini=5, atk=8, dano="1d6+4" },
    espadachim = { nome="Mestre Espadachim", pv=44, def=19, ini=5, atk=10, dano="1d8+5" },
    inquisidor = { nome="Inquisidor da Chama Branca", pv=38, def=18, ini=3, atk=8, dano="1d8+4" },
    lobo = { nome="Lobo-das-Brumas", pv=22, def=15, ini=3, atk=5, dano="1d6+3" },
    urso = { nome="Urso-de-Rubecina", pv=54, def=14, ini=1, atk=8, dano="2d6+5" },
    cervo_comum = { nome="Cervo-de-Galhada-Ferrea", pv=42, def=16, ini=2, atk=7, dano="2d6+4" },
    polvo = { nome="Polvo-de-Quilha", pv=48, def=14, ini=2, atk=7, dano="1d8+4" },
    sombra_ruina = { nome="Sombra das Ruinas Perdidas", pv=52, def=17, ini=4, atk=9, dano="2d6+4" },
    x01 = { nome="X01 Cervo-de-Escoria (Unico)", pv=118, def=25, ini=5, atk=10, dano="3d8+8" },
    x02 = { nome="X02 Velho Kragh (Unico)", pv=148, def=19, ini=3, atk=12, dano="2d10+8" },
    x03 = { nome="X03 Sombra-Salobra (Unico)", pv=96, def=21, ini=8, atk=11, dano="2d6+6" },
    x04 = { nome="X04 Javali-de-Muralha (Unico)", pv=112, def=19, ini=3, atk=10, dano="2d8+6" },
    x05 = { nome="X05 Cao-Rei de Carnica (Unico)", pv=108, def=18, ini=5, atk=11, dano="2d10+6" },
    x08 = { nome="X08 Imperatriz Vermelha (Unico)", pv=164, def=18, ini=4, atk=12, dano="3d8+7" }
};

local ONOMASTICS = {
    aurora = {
        label = "Reino de Aurora",
        feudos = {"L01 Altavanne", "L02 Merlinport", "L03 Dahrma (Lavroga)", "L04 Vaarsa", "L06 Altrax", "L07 Aeraneas"},
        m = {"Cassian", "Severor", "Aemilius", "Valen", "Lucian", "Galeran", "Octavian", "Marcus", "Darian", "Aurelian", "Lorian"},
        f = {"Valora", "Sabina", "Aurelia", "Caelea", "Serina", "Vespera", "Helena", "Livia", "Clarissa"},
        houses = {"Casa Valerion", "Casa d'Altrax", "Casa Leonastis", "Casa Scutauria", "Casa Ferraris", "Casa Montavalle"},
        common = {"Armeiro", "Ferraz", "de Lavroga", "de Pontauria", "de Merlinport", "Canteiro", "Moleiro"},
        bastard = "Cinza"
    },
    silvana = {
        label = "Cidade Suspensa (Povo das Florestas)",
        feudos = {"L08 Cidades Suspensas & Vergod", "Derwlyn", "Mata de Ferraur"},
        m = {"Taldor", "Cadwyn", "Merion", "Finlas", "Aerdor", "Gwynfor", "Bleddyn"},
        f = {"Aerwen", "Moriel", "Lirys", "Gwenlin", "Rhianeth", "Elowen", "Ceinwen"},
        houses = {"Cla Brancaden", "Linhagem Gwaedlyn", "Ramo Cleddwen", "Ramo Derwlyn"},
        common = {"ap Merion", "ap Taldor", "ferch Moriel", "ap Finlas", "de Vergod"},
        bastard = "Bruma"
    },
    corallis = {
        label = "Liga de Corallis",
        feudos = {"L09 Alineus", "L10 Baldbella", "L11 Stoneforge", "L12 Biemont & Portocala", "L13 Sellene"},
        m = {"Falcenzo", "Corardo", "Loreo", "Matteo", "Sandro", "Niccolo", "Valerio", "Orso"},
        f = {"Fioresca", "Vittiora", "Corina", "Lorenza", "Benetta", "Marella", "Beatrice"},
        houses = {"Casa della Rocca", "Casa dal Pelago", "Casa Falcenzo", "Casa Corvella", "Casa Rupefori"},
        common = {"Cartografo", "Seleni", "dei Coralli", "Calafate", "de Litore", "Veleiro"},
        bastard = "Coral"
    },
    gaddra = {
        label = "Confederacao de Gaddra",
        feudos = {"L14 Naasar & Bayd", "L15 OX", "L16 Qal-Zahar", "L17 Marca de Vargheim"},
        m = {"Qasir", "Tarash", "Malid", "Khalur", "Rashan", "Tarik", "Sahir", "Halvor"},
        f = {"Nadira", "Soraya", "Miris", "Zayra", "Samira", "Khalida", "Yasmin"},
        houses = {"Cla Zaharid", "Cla al-Hajar", "Cla Qarsol", "Cla al-Shams", "Cla Sangue-Seco"},
        common = {"ibn Tarash", "ibn Malid", "bint Qasir", "bint Sahir", "de Suq-Ramad"},
        bastard = "Duna"
    },
    kalis = {
        label = "Despotado de Kalis",
        feudos = {"L18 Cidadela de Kalgard", "L19 Kragstad", "L20 Drakenhall", "L21 Dobalbek", "L22 Fugong"},
        m = {"Tordan", "Halgar", "Grimrik", "Ragnar", "Haksten", "Torvald", "Ulrik", "Stig"},
        f = {"Sigrun", "Borhild", "Astrid", "Freydis", "Alrun", "Ingrid", "Runa"},
        houses = {"Casa Ulscold", "Casa von Kragstad", "Casa Hrafngard", "Casa Drakenvorn", "Casa Skoldhavn"},
        common = {"Torson", "Grimsen", "Halgarson", "de Dobalbek", "de Myrkholm"},
        bastard = "Sombra"
    },
    yoketsu = {
        label = "Enclave de Yoketsu (Aurora Leste)",
        feudos = {"L05 Feudo de Yoketsu", "Divisa Norte de Voernock (Z01)"},
        m = {"Kenshin", "Taro", "Renji", "Kazuma", "Haruki", "Daichi"},
        f = {"Akemi", "Yuki", "Hotaru", "Kaede", "Tomoe", "Sora"},
        houses = {"Casa Tsurumaru", "Linhagem Kawa-Tsurin", "Casa Minato"},
        common = {"Veleiro-de-Esteira", "de Yoketsu", "Pescador-da-Bruma"},
        bastard = "Cinza"
    }
};

local ROLE_POOLS = {
    marcial = { kits={"Homem de Armas", "Besteiro de Cerco", "Escudeiro Juramentado", "Cacador de Recompensas"}, armas={"Espada Longa", "Lanca c/ Travessa", "Besta Pesada", "Machado de Batalha"}, dano="1d8+3", per="Armas Brancas, Aparar, Atletismo, Intimidacao" },
    corte = { kits={"Cortesao de Salao", "Arauto & Emissario", "Cavaleiro de Linhagem", "Senescal de Casa"}, armas={"Estoque Obra-Prima", "Espada de Corte", "Adaga de Misericordia"}, dano="1d6+2", per="Etiqueta, Persuasao, Intuicao, Historia" },
    mar = { kits={"Piloto dos Recifes", "Arpoador Baleeiro", "Corsario de Carta", "Mercador Maritimo"}, armas={"Cutelo M09", "Arpao Farpado M02", "Besta Naval Selada M12"}, dano="1d8+2", per="Navegacao, Atletismo, Barganha, Percepcao" },
    erudito = { kits={"Fisico de Baldbella", "Herbalista de Seleni", "Cronista & Cartografo", "Vigia da Chama Solar"}, armas={"Bordao Ferrado", "Faca Cirurgica", "Besta Leve"}, dano="1d6+1", per="Medicina, Herbalismo, Investigacao, Historia" },
    sombra = { kits={"Batedor de Fronteira", "Contrabandista de Cais", "Agente de Sussurros", "Ladrao de Telhados"}, armas={"Adagas Gemeas", "Faca de Mergulhador M11", "Sabre Curto + Rede M06"}, dano="1d6+3", per="Furtividade, Ladinagem, Enganacao, Submundo" },
    plebe = { kits={"Mestre Ferreiro", "Estalajadeiro de Estrada", "Canteiro de Lavroga", "Tropeiro de Caravana"}, armas={"Martelo de Forja", "Croque Pesado", "Arco de Caca"}, dano="1d8+2", per="Oficios, Sobrevivencia, Intuicao, Barganha" }
};

local TRAITS = {
    "Cicatriz antiga no queixo e voz baixa que nunca se apressa",
    "Dedos manchados de tinta de galha e mania de pesar moedas na palma",
    "Olhar desconfiado de quem dorme de botas; manca levemente no frio",
    "Capa encerada limpa apesar da lama; medalhao das Seis Personas ao pescoco",
    "Cheiro forte de alcatrao, cravo e resina H19; detesta promessas vagas",
    "Postura rigida de veterano; observa sempre as saidas antes de sentar",
    "Luvas de pelica escondendo queimadura antiga de forja ou alquimia",
    "Riso rouco e dentes lascados; conhece cada atalho e barqueiro local"
};

local GOALS = {
    "Quitar uma Letra em Cera Azul de 180 PP antes que tomem sua oficina/barco",
    "Contratar escolta discreta p/ cruzar a divisa sem vistoria do Regente",
    "Descobrir quem subornou o vigia noturno na semana passada",
    "Recuperar um anel de sinete perdido numa emboscada ou naufragio",
    "Conquistar carta de perdao ou favor junto ao Senhor Feudal local",
    "Vender informacao urgente antes que batedores rivais cheguem"
};

local SECRETS = {
    "Esconde no forro do gibao uma Talha Cifrada de Dobalbek intacta.",
    "Viu no cais um marinheiro dado como morto ha tres anos perto de Thanatos.",
    "Repassa relatorios semanais de tropas para o feudo vizinho.",
    "Guarda duas caixas de pontas desviadas durante a greve de Aeraneas.",
    "Deve hospitalidade de sangue a um cla de Gaddra e nao pode negar pedido deles.",
    "Conhece uma poterna seca nao vigiada nos fundos da fortificacao local."
};

local WORLD_SCENES = {
    aurora = {
        clima = {"Chuva Fria de Estuario (estradas em lama: 1/2 vel carrocas, -2 arcos comuns)", "Neblina Espessa do Rio Aurelio (visibilidade 12m, -3 Percepcao distante, +2 Furtividade)", "Vento Norte Seco e Ceu Limpo (fogueiras visiveis a quilometros a noite)"},
        enc = {"Patrulha fiscal de Dahrma escoltando carroca de pedra de Lavroga com eixo partido.", "Dois arautos rivais (Vaarsa e Yoketsu) disputando o ultimo cavalo de muda na estalagem.", "Peregrinos da Chama Solar carregando ferido com mordida infeccionada (Medicina CD 15)."},
        rumor = "Dizem em Pontauria que o Alto Rei Severor III nao assina despachos do proprio punho ha doze dias."
    },
    voernock = {
        clima = {"Miasma Umido de Pantano (sem tenda seca ou Casca-amarga H17: CON CD 13 contra febre)", "Rajadas Geladas em Ferraur (pontes estreitas exigem Acrobacia CD 13 ao correr; -2 tiros longos)", "Cerracao Baixa sobre os Canais (+2 Furtividade em pirogas E01; cavalos -3m fora de aterros)"},
        enc = {"Marcos de divisa arrancados na lama entre batedores de Vaarsa (L04) e Yoketsu (L05).", "Garimpeiros fugindo encosta abaixo em Ferraur apos ouvirem metal raspando na rocha.", "Piroga silvana virada sem sangue, mas com tres lancas partidas ao meio perto das raizes."},
        rumor = "O Conselho das Copas fechou a trilha alta apos acharem mulas arremessadas do penhasco."
    },
    corallis = {
        clima = {"Vento Forte de Traves (-2 Navegacao p/ E01-E03; +15 km/dia p/ Escunas E05)", "Calmaria Abafada (navios so a vela a 1/4 da vel; Gales E10 dominam; +50% agua)", "Tormenta dos Recifes (-2 tiro/Acrobacia no conves; Navegacao CD 16 p/ nao rasgar quilha)"},
        enc = {"Cuter fiscal de Alineus exigindo inspecao de carga sob protesto de mercadores de Baldbella.", "Barris com cera azul flutuando — mas sucateiros de O Ferro Velho chegam exigindo 50% de salvamento.", "Brilho azul-palido da Manta-Fantasma (X10) sob a quilha a noite (+4 Navegacao; tabu absoluto matar!)."},
        rumor = "A Casa Falcenzo comprou em segredo tres hipotecas vencidas de capitaes da rota norte."
    },
    gaddra = {
        clima = {"Sol a Pino e Reverberacao (armadura metalica exige CON CD 14/marcha contra Exaustao)", "Tempestade de Areia e Sal (visibilidade 6m, -4 Percepcao/tiro, apaga rastros em 15 min)", "Noite Gelada de Desfiladeiro (+2 Percepcao auditiva nos canyons; exige abrigo)"},
        enc = {"Tenda sob a Lei da Hospitalidade dos 3 Dias onde dois inimigos jurados dividem o mesmo cha.", "Caravana de sal bloqueada por pedras recem-roladas do alto sem sinal de bandidos humanos.", "Emissario Zaharid pagando prata viva por escolta ate o Passo de Rubecina."},
        rumor = "Ferreiros de Vargheim juram que tentaram vender banha falsa de urso para espadas de Vaarsa."
    },
    kalis = {
        clima = {"Poeira Salgada nos Canyons (-2 Percepcao ao meio-dia; dobra consumo de agua)", "Geada Escura na Floresta Negra (-2 Furtividade p/ malha/placas no chao gelado)", "Vento Artico do Mar Intransponivel (CON CD 13 na madrugada sem cabine fechada)"},
        enc = {"Posto kalita silencioso: fogueira morna, lanca fincada no sal e rastro arrastado p/ o canyon.", "Comboio fechado de Madeira Negra de Drakenhall proibindo aproximacao a menos de 15m.", "Mercador de Fugong oferecendo Talha Cifrada por embarque sem registro no porto."},
        rumor = "Em Dobalbek sussurram que Grimrik mandou lacrar um navio que voltou do norte com metade da tripulacao."
    },
    incognito = {
        clima = {"Chuva de Cinza Fina (feridas expostas exigem Medicina CD 14 p/ nao infeccionar)", "Cerracao Negra Sem Vento (bussolas oscilam; Navegacao exige prumo CD 17)", "Frio Abissal Noturno (cheiro de amonia na espuma; vigias dobram lanternas)"},
        enc = {"Bote a deriva trazendo um sobrevivente com uniforme de uma frota naufragada ha dez anos.", "Mancha de piche iridescente sobre ruinas submersas onde nenhuma ave pousa.", "Marcas frescas de ganchos quitinosos arrancadas na amurada de uma baleeira vazia."},
        rumor = "Sellene paga 100 PP a vista por qualquer diario nautico achado ao norte do Cabo dos Naufragos."
    }
};

local INTRIGAS_1D12 = {
    "1 - Marco de Pedra Arrancado a Noite (Z01 Voernock / Z03 Ferraur • Investigacao CD 16).",
    "2 - Comboio Retido por Vistoria Fiscal (Etiqueta/Barganha + Status CD 17).",
    "3 - Pupilo Nobre Desaparecido na Estrada (Sobrevivencia/Intuicao CD 15).",
    "4 - Dois Forais com Selos Reais Verdadeiros sobre a mesma ponte/encosta (Historia CD 18).",
    "5 - Enviado do Regente pede segredo contra Altavanne — ou vice-versa.",
    "6 - Juizo do Dia: Duelo Formal de Campeoes (Armas Brancas + Status S02+).",
    "7 - Casamento Politico Sabotado na Vespera da Alianca (Persuasao/Submundo CD 16).",
    "8 - Sublevacao Fiscal na Sub-castelania (Lavroga Z02 ou Vargheim Z07 retem cota).",
    "9 - Leilao Silencioso de Hipoteca Nobre em Biemont/Dobalbek (500 a 1.500 PP).",
    "10 - Inspecao Surpresa do Preboste ou da Chama Branca (CD 16).",
    "11 - Sinal de Lanternas Estrangeiras na Costa Fechada (Navegacao/Furtividade CD 15).",
    "12 - Convocacao Dupla de Estandarte: dois senhores exigem resposta em 72 horas!"
};

local REGRAS_REF = {
    cds = {
        tit = "TABELA 1 — CDs OFICIAIS & GRAUS AUTOMATICOS DE PERICIA (TOMO I)",
        txt = "• CD 10 (Facil): tarefa rotineira sob pressao leve.\n• CD 15 (Moderada): estabilizar moribundo (Medicina), calafetar rombo sob fogo, nadar em ressaca.\n• CD 20 (Dificil): fechadura de guilda, cirurgia de campo, achar porao falso.\n• CD 25 (Muito Dificil): rastrear em rocha/sal sob vento, recife cego a noite.\n• CD 30 (Lendaria): quase impossivel (lembre: bonus externos somam teto maximo de +6).\n\nGRAUS DE PERICIA (Graduacao Livre):\n• 0: Destreinado (max 1 acao)  |  +1 a +2: Iniciante\n• +3 a +7: Treinado (1 pt/grad, ate 2 acoes, Niv 1+)\n• +8 a +11: Especialista (2 pts/grad, ate 3 acoes, Niv 5+)\n• +12 a +16: Mestre (3 pts/grad, ate 4 acoes, Niv 11+)"
    },
    combate = {
        tit = "TABELA 2 — DEFESAS, MULTIPLAS ACOES & MANOBRAS TATICAS",
        txt = "• Defesa Aparar (Corpo a Corpo): 10 + Mod(DES) + Armadura + Escudo + Aparar\n• Defesa Esquiva (Projeteis/Redes): 10 + Mod(DES) + Armadura + Escudo + Esquiva\n• Desprevenido: 10 + Armadura + Escudo (Armaduras pessoais NUNCA dao RD passiva!).\n• Multiplas Acoes: Bonus de cada acao = floor(BonusTotal / N) - N. Proibido declarar se ficar < 0!\n• Defesa Total (Acao Principal): +4 Defesa (+6 Espec. / +8 Mestre) e -2 nos ataques corpo a corpo contra voce.\n• Proteger Aliado (Acao Principal): atacantes sofrem -4 (-6 / -8) contra aliado adjacente e permite interceptar.\n• Caido: -4 Defesa corpo a corpo, +2 contra projeteis (levantar custa 4,5m). Flanquear / Ajudar: +2."
    },
    devastador = {
        tit = "TABELA 3 — GOLPE DEVASTADOR, MORIBUNDO, CURA & EXAUSTAO",
        txt = "• GOLPE DEVASTADOR: Dano de 1 golpe > 2/3 do PV Maximo (>= floor(PV*2/3)+1) exige CON CD 15 + floor(excedente/2). Falha = Morte Instantanea; Sucesso = Ferimento Grave.\n• MORIBUNDO (0 PV): CON CD 12 por turno (3 sucessos estabiliza; 3 falhas morre; 20 natural acorda c/ 1 PV; 1 natural = 2 falhas; Medicina CD 15 estabiliza).\n• DESCANSOS: Curto (1h, max 2/dia) cura 1 DV + Mod(CON). Longo (8h) cura 50% PV Max e remove -1 Exaustao.\n• EXAUSTAO (1 a 5): 1 (-2 pericias) | 2 (1/2 desloc.) | 3 (-3 ataques/Defesa/resist.) | 4 (1/2 PV Max) | 5 (Morte)."
    },
    prata = {
        tit = "TABELA 4 — PADRAO PRATA (1 PO = 10 PP = 100 PC) & PRECOS DE MESA",
        txt = "• Moedas (100 moedas = 1 kg): Aurora (Aureo/Escudo/Vintem) • Corallis (Florim/Ducado/Cente; Cera Azul 5%) • Gaddra (Dinar/Dirame/Fals) • Kalis (Marco/Pfenig; Talha Cifrada 8%).\n• Dia a Dia: Refeicao comum 2 PC | Cerveja 1 PC | Quarto estalagem 1 PP/noite | Racoes (7d) 5 PP | Banquete nobre 5-15 PP.\n• Servicos: Mercenario/Guarda 2 PP/dia | Pedagio 2 PC a 1 PP | Cirurgia fisica 20 PP | Cavalo de sela 120 PP.\n• Custo de Vida Mensal: Pobre 6 PP | Modesto 15 PP | Confortavel 45 PP (Status 2) | Abastado 150 PP (Status 3) | Aristocratico 450+ PP (Status 4-5)."
    },
    naval = {
        tit = "TABELA 5 — COMBATE NAVAL (1 MINUTO), LE & 5 POSTOS DE CONVES",
        txt = "• Limiar Estrutural (LE): Ataques contra casco menores ou iguais ao LE apenas farpam a madeira sem tirar PV!\n• Faixas: Longa (90-180m) | Media (30-90m) | Curta (9-30m) | Costado/Abordagem (0-9m).\n• Posto 1 Comando: Ordem de Conves (CD 14 -> +2 p/ 2 postos) ou Ler Manobra (CD 15).\n• Posto 2 Timao: Ganhar Barlavento (oposto) ou Manobra Evasiva (CD 15 -> +3 Defesa Manobra).\n• Posto 3 Artilharia: M13 Escorpiao (2d8), M14 Lanca-Arpao (3d8+Fisgada), M15 Balista (4d8 ignora 4 LE), M18 Alcatrao/Cal.\n• Posto 4 Gavea: Olhos na Bruma (CD 14 -> +2 Timao) ou Fogo de Topo (+2).\n• Posto 5 Reparos: Controle de Avarias (CD 14 -> apaga fogo ou cura 2d6+INT PV no Casco)."
    },
    feitos = {
        tit = "TABELA 6 — RESUMO DOS ATRIBUTOS ESPECIAIS POR FEITOS (GRAUS 1 A 5)",
        txt = "• STATUS: 1 Reconhecido (+1 social local) | 2 Patente/Sor (credito Cera Azul) | 3 Foral/Solar (direito a feudo F04+) | 4 Grande Nome/Conselho | 5 Move Reinos.\n• FE VERDADEIRA (Zero magia explosiva): 1 Centelha (+1 resistir medo) | 2 Guardiao do Voto/Asilo | 3 Pilar Incorruptivel | 4 Vaso da Vigilia (permanece de pe a 1 PV 1x/arco) | 5 Testemunha Viva.\n• SUBMUNDO: 1 Sinal dos Becos | 2 Agio 2x & Papeis Limpos | 3 Agio 1,5x & Talhas Cifradas | 4 Bandeira de Tregua | 5 Lenda Sem Rosto."
    }
};

local function num(v, fb)
    local n = tonumber(v);
    if n == nil then return fb or 0; end;
    return n;
end;

local function pick(t)
    if t == nil or #t == 0 then return ""; end;
    return t[math.random(1, #t)];
end;

local function ehOculto()
    return (sheet ~= nil) and (sheet.modoOcultoMestre == true);
end;

local function registrarMonitor(txt)
    if sheet ~= nil then
        sheet.ultimoResultadoTop = txt;
    end;
end;

local function anunciarMesa(texto, forcarPublico)
    if sheet == nil then return; end;
    registrarMonitor(texto);
    if (not forcarPublico) and ehOculto() then
        showMessage("🔒 [OCULTO — APENAS MESTRE]\n\n" .. texto);
        return;
    end;
    local mesa = Firecast.getMesaDe(sheet);
    if mesa ~= nil and mesa.activeChat ~= nil then
        mesa.activeChat:enviarMensagem(texto);
    else
        showMessage(texto);
    end;
end;

recalcularEscudo = function()
    if sheet == nil or sheet._calcLock then return; end;
    sheet._calcLock = true;

    sheet.pluginVersaoAtual = "v" .. PLUGIN_VERSION;

    -- 1. Calculadora Multiplas Acoes
    local bTot = math.floor(num(sheet.modTesteD20, 5));
    local p1 = "1x: " .. ((bTot >= 0) and ("+" .. tostring(bTot)) or tostring(bTot));
    local parts = { p1 };
    for n = 2, 4 do
        local eff = math.floor(bTot / n) - n;
        if eff < 0 then
            table.insert(parts, tostring(n) .. "x: Bloq(" .. tostring(eff) .. ")");
        else
            table.insert(parts, tostring(n) .. "x: +" .. tostring(eff));
        end;
    end;
    sheet.resumoMultAcoesTxt = "Multiplas Acoes:  " .. table.concat(parts, "   |   ");

    -- 2. Calculadora Golpe Devastador
    local pvMax = math.max(1, math.floor(num(sheet.devPvMax, 24)));
    local dano = math.max(0, math.floor(num(sheet.devDanoUnico, 18)));
    local doisTercos = math.floor((pvMax * 2) / 3);
    local limiar = doisTercos + 1;
    if dano >= limiar then
        local cd = 15 + math.floor((dano - doisTercos) / 2);
        sheet.resumoDevastadorTxt = "Limiar: " .. tostring(limiar) .. " PV  ->  GOLPE DEVASTADOR! Exigir CON CD " .. tostring(cd) .. "!";
    else
        sheet.resumoDevastadorTxt = "Limiar: " .. tostring(limiar) .. " PV  ->  Normal (faltam " .. tostring(limiar - dano) .. " pts p/ Devastador).";
    end;

    -- 3. Atualizar Limiares dos 8 Slots de Combate
    for i = 1, 8 do
        local p = "c" .. tostring(i) .. "_";
        local mhp = math.max(1, math.floor(num(sheet[p .. "pvMax"], 20)));
        local chp = math.floor(num(sheet[p .. "pvAtual"], mhp));
        local lim = math.floor((mhp * 2) / 3) + 1;
        sheet[p .. "limTxt"] = "Lim " .. tostring(lim);
        if tostring(sheet[p .. "nome"] or "") ~= "" and chp <= 0 and tostring(sheet[p .. "cond"] or "Normal") == "Normal" then
            sheet[p .. "cond"] = "Moribundo (0 PV)";
        end;
    end;

    -- 4. Indicador de Turno Ativo
    local rod = math.max(1, math.floor(num(sheet.rodadaCombate, 1)));
    local sAt = math.max(1, math.min(8, math.floor(num(sheet.slotTurnoAtivo, 1))));
    local nomeAt = tostring(sheet["c" .. tostring(sAt) .. "_nome"] or "");
    if nomeAt == "" then nomeAt = "Slot #" .. tostring(sAt) .. " (vazio)"; end;
    sheet.resumoTurnoTxt = "RODADA " .. tostring(rod) .. "  •  VEZ DE: " .. string.upper(nomeAt) .. " (Slot #" .. tostring(sAt) .. ")";

    -- 5. Calculadora XP 5 Pilares
    local xpSoma = math.max(0, math.floor(num(sheet.xpExploracao, 0)))
        + math.max(0, math.floor(num(sheet.xpMisterios, 0)))
        + math.max(0, math.floor(num(sheet.xpSocial, 0)))
        + math.max(0, math.floor(num(sheet.xpCombate, 0)))
        + math.max(0, math.floor(num(sheet.xpContratos, 0)));
    local nJog = math.max(1, math.floor(num(sheet.xpNumJogadores, 4)));
    local xpPorPj = math.floor(xpSoma / nJog);
    sheet.resumoXpTxt = "Total da Sessao: " .. tostring(xpSoma) .. " XP  |  Dividido por " .. tostring(nJog) .. " PJs = +" .. tostring(xpPorPj) .. " XP por Personagem";

    -- 6. Tabela de Referencia Selecionada (Aba 5)
    local rKey = tostring(sheet.tabelaRefSel or "cds");
    local ref = REGRAS_REF[rKey] or REGRAS_REF.cds;
    sheet.tituloTabelaRef = ref.tit;
    sheet.corpoTabelaRef = ref.txt;

    sheet._calcLock = false;
end;

-- CALENDARIO DE CAMPANHA
local function avancarTempo(modo)
    if sheet == nil then return; end;
    local dia = math.max(1, math.floor(num(sheet.diaCampanha, 12)));
    local vigia = math.max(1, math.floor(num(sheet.vigiaHora, 1)));
    local est = tostring(sheet.estacaoCampanha or "Outono");
    local ano = math.max(1, math.floor(num(sheet.anoCampanha, 418)));
    if modo == "vigia" then
        vigia = vigia + 1;
        if vigia > 6 then
            vigia = 1;
            dia = dia + 1;
        end;
        sheet.vigiaHora = tostring(vigia);
        sheet.diaCampanha = tostring(dia);
        registrarMonitor("Tempo avancado: Dia " .. tostring(dia) .. " (" .. est .. ", " .. tostring(ano) .. " EF) — Vigia " .. tostring(vigia) .. "/6.");
    else
        dia = dia + 1;
        sheet.diaCampanha = tostring(dia);
        sheet.vigiaHora = "1";
        anunciarMesa("📅 [CALENDARIO DE ALENIA] Amanhece o Dia " .. tostring(dia) .. " de " .. est .. " do Ano " .. tostring(ano) .. " EF (" .. tostring(sheet.regiaoGrupo or "Aurora") .. ").", false);
    end;
end;

-- ABA 1: ROLAGENS D20, DADOS RAPIDOS, DEVASTADOR & MEGAFONE
local function rolarTesteEscudoD20()
    if sheet == nil then return; end;
    local rotulo = tostring(sheet.nomeTesteD20 or "Teste do Mestre");
    if rotulo == "" then rotulo = "Teste do Mestre"; end;
    local bTot = math.floor(num(sheet.modTesteD20, 5));
    local cd = math.floor(num(sheet.cdAlvoD20, 15));
    local nAc = math.max(1, math.min(4, math.floor(num(sheet.numAcoesD20, 1))));
    local eff = (nAc == 1) and bTot or (math.floor(bTot / nAc) - nAc);

    if nAc > 1 and eff < 0 then
        local msgBloq = "⛔ Multiplas Acoes Bloqueadas: " .. tostring(nAc) .. " acoes com bonus +" .. tostring(bTot) .. " resultam em " .. tostring(eff) .. " (< 0, proibido pelo Tomo I).";
        registrarMonitor(msgBloq);
        showMessage(msgBloq);
        return;
    end;

    local sign = (eff >= 0) and (" + " .. tostring(eff)) or (" - " .. tostring(math.abs(eff)));
    local expr = "1d20" .. sign;
    local mesa = Firecast.getMesaDe(sheet);

    if ehOculto() or mesa == nil or mesa.activeChat == nil then
        local partes = {};
        local sucessos = 0;
        for i = 1, nAc do
            local r = Firecast.interpretarRolagem(expr);
            r:rolarLocalmente();
            local tot = r.resultado;
            local ok = (tot >= cd);
            if ok then sucessos = sucessos + 1; end;
            table.insert(partes, "#" .. tostring(i) .. ": " .. tostring(tot) .. (ok and " [OK]" or " [Falha]"));
        end;
        local resTxt = "🎲 [" .. rotulo .. "] (" .. expr .. " vs CD " .. tostring(cd) .. ") => " .. table.concat(partes, " | ");
        registrarMonitor(resTxt);
        showMessage((ehOculto() and "🔒 [ROLAGEM OCULTA DO MESTRE]\n\n" or "") .. resTxt);
        return;
    end;

    for i = 1, nAc do
        local sufixo = (nAc > 1) and (" [Acao " .. tostring(i) .. "/" .. tostring(nAc) .. "]") or "";
        local rol = Firecast.interpretarRolagem(expr);
        mesa.activeChat:rolarDados(rol, "🎲 [" .. rotulo .. "]" .. sufixo .. " (CD " .. tostring(cd) .. ")",
            function(rolado)
                if rolado == nil then return; end;
                local v = rolado.resultado;
                local ver = (v >= cd) and ("✅ SUCESSO! (" .. tostring(v) .. " vs CD " .. tostring(cd) .. ")") or ("❌ FALHA (" .. tostring(v) .. " vs CD " .. tostring(cd) .. ")");
                registrarMonitor("[" .. rotulo .. "] " .. ver);
                mesa.activeChat:enviarMensagem("[" .. rotulo .. sufixo .. "] " .. ver);
            end);
    end;
end;

local function rolarDadoRapido(expr)
    if sheet == nil then return; end;
    local e = tostring(expr or sheet.exprLivreDados or "1d6");
    if e == "" then e = "1d6"; end;
    local rol = Firecast.interpretarRolagem(e);
    local mesa = Firecast.getMesaDe(sheet);
    if ehOculto() or mesa == nil or mesa.activeChat == nil then
        rol:rolarLocalmente();
        local txt = "🎲 Rolagem (" .. e .. ") = " .. tostring(rol.resultado);
        registrarMonitor(txt);
        showMessage((ehOculto() and "🔒 [OCULTO — MESTRE]\n\n" or "") .. txt);
    else
        mesa.activeChat:rolarDados(rol, "🎲 [Mestre] Rolagem (" .. e .. ")",
            function(r)
                if r ~= nil then registrarMonitor("Rolagem (" .. e .. ") = " .. tostring(r.resultado)); end;
            end);
    end;
end;

local function rolarResistenciaDevastador()
    if sheet == nil then return; end;
    local pvMax = math.max(1, math.floor(num(sheet.devPvMax, 24)));
    local dano = math.max(0, math.floor(num(sheet.devDanoUnico, 18)));
    local modCon = math.floor(num(sheet.devModCon, 2));
    local doisTercos = math.floor((pvMax * 2) / 3);
    local cd = 15 + math.max(0, math.floor((dano - doisTercos) / 2));
    local sign = (modCon >= 0) and (" + " .. tostring(modCon)) or (" - " .. tostring(math.abs(modCon)));
    local expr = "1d20" .. sign;
    local rol = Firecast.interpretarRolagem(expr);
    local mesa = Firecast.getMesaDe(sheet);
    if ehOculto() or mesa == nil or mesa.activeChat == nil then
        rol:rolarLocalmente();
        local ok = (rol.resultado >= cd);
        local msg = "💀 [GOLPE DEVASTADOR — CON CD " .. tostring(cd) .. "] Rolou " .. tostring(rol.resultado) .. " => " .. (ok and "SOBREVIVE COM FERIMENTO GRAVE!" or "MORTE INSTANTANEA!");
        registrarMonitor(msg);
        showMessage(msg);
    else
        mesa.activeChat:rolarDados(rol, "💀 [Golpe Devastador] Teste de CON CD " .. tostring(cd),
            function(r)
                if r == nil then return; end;
                local ok = (r.resultado >= cd);
                local msg = ok and ("🩸 SOBREVIVEU AO GOLPE DEVASTADOR (" .. tostring(r.resultado) .. " vs CD " .. tostring(cd) .. ") — Sofre Ferimento Grave!") or ("💀 MORTE INSTANTANEA PELO GOLPE DEVASTADOR (" .. tostring(r.resultado) .. " vs CD " .. tostring(cd) .. ")!");
                registrarMonitor(msg);
                mesa.activeChat:enviarMensagem(msg);
            end);
    end;
end;

local function rolarTesteMoribundo()
    if sheet == nil then return; end;
    local modCon = math.floor(num(sheet.devModCon, 2));
    local sign = (modCon >= 0) and (" + " .. tostring(modCon)) or (" - " .. tostring(math.abs(modCon)));
    local rol = Firecast.interpretarRolagem("1d20" .. sign);
    local mesa = Firecast.getMesaDe(sheet);
    if ehOculto() or mesa == nil or mesa.activeChat == nil then
        rol:rolarLocalmente();
        local ok = (rol.resultado >= 12);
        local msg = "🩸 [MORIBUNDO — CON CD 12] Total " .. tostring(rol.resultado) .. " => " .. (ok and "+1 Sucesso de Estabilizacao" or "+1 Falha de Morte");
        registrarMonitor(msg);
        showMessage(msg);
    else
        mesa.activeChat:rolarDados(rol, "🩸 [Moribundo 0 PV] Teste de CON CD 12",
            function(r)
                if r == nil then return; end;
                local ok = (r.resultado >= 12);
                mesa.activeChat:enviarMensagem(ok and ("✅ Estabilizando (" .. tostring(r.resultado) .. " vs CD 12): anote +1 Sucesso!") or ("⚠️ Sangrando (" .. tostring(r.resultado) .. " vs CD 12): anote +1 Falha!"));
            end);
    end;
end;

local function enviarMegafoneChat()
    if sheet == nil then return; end;
    local txt = tostring(sheet.textoMegafone or "");
    if txt == "" then return; end;
    local est = tostring(sheet.estiloMegafone or "cena");
    local pref = "📜 [CENA] ";
    if est == "perigo" then pref = "⚠️ [PRESSAGIO & PERIGO] ";
    elseif est == "arauto" then pref = "👑 [DECRETO & ARAUTO] ";
    elseif est == "rumor" then pref = "🕯️ [SUSSURRO NOS BECOS] ";
    end;
    anunciarMesa(pref .. txt, true);
    sheet.textoMegafone = "";
end;

-- ABA 2: RASTREADOR DE COMBATE (8 SLOTS)
local function inserirCombatenteNoSlotLivre(nome, ini, pv, def, atk, dano, tipo)
    if sheet == nil then return false; end;
    for i = 1, 8 do
        local p = "c" .. tostring(i) .. "_";
        if tostring(sheet[p .. "nome"] or "") == "" then
            sheet[p .. "nome"] = nome;
            sheet[p .. "ini"] = tostring(ini);
            sheet[p .. "pvAtual"] = tostring(pv);
            sheet[p .. "pvMax"] = tostring(pv);
            sheet[p .. "def"] = tostring(def);
            sheet[p .. "atk"] = tostring(atk);
            sheet[p .. "dano"] = dano;
            sheet[p .. "tipo"] = tipo or "PNJ";
            sheet[p .. "cond"] = "Normal";
            recalcularEscudo();
            registrarMonitor("Inserido no Slot #" .. tostring(i) .. ": " .. nome .. " (" .. tostring(pv) .. " PV, Def " .. tostring(def) .. ").");
            return true;
        end;
    end;
    showMessage("Todos os 8 slots de combate estao ocupados. Limpe um slot morto ou vazio primeiro.");
    return false;
end;

local function inserirModeloBestiario()
    if sheet == nil then return; end;
    local k = tostring(sheet.modeloBestiarioSel or "salteador");
    local m = MOBS_DB[k] or MOBS_DB.salteador;
    local iniRolada = math.random(1, 20) + m.ini;
    inserirCombatenteNoSlotLivre(m.nome, iniRolada, m.pv, m.def, m.atk, m.dano, "PNJ");
end;

local function rolarIniciativaTodosPnjs()
    if sheet == nil then return; end;
    local cont = 0;
    for i = 1, 8 do
        local p = "c" .. tostring(i) .. "_";
        if tostring(sheet[p .. "nome"] or "") ~= "" and tostring(sheet[p .. "tipo"] or "PNJ") == "PNJ" then
            local bonus = math.min(8, math.max(0, math.floor(num(sheet[p .. "atk"], 4) / 2)));
            sheet[p .. "ini"] = tostring(math.random(1, 20) + bonus);
            cont = cont + 1;
        end;
    end;
    recalcularEscudo();
    registrarMonitor("Iniciativa rolada automaticamente para " .. tostring(cont) .. " PNJs ativos!");
end;

local function ordenarSlotsIniciativa()
    if sheet == nil then return; end;
    local lista = {};
    local campos = {"nome", "tipo", "ini", "pvAtual", "pvMax", "def", "atk", "dano", "cond", "golpe"};
    for i = 1, 8 do
        local p = "c" .. tostring(i) .. "_";
        local item = { vazio = (tostring(sheet[p .. "nome"] or "") == ""), iniNum = num(sheet[p .. "ini"], 0) };
        for _, c in ipairs(campos) do item[c] = sheet[p .. c]; end;
        table.insert(lista, item);
    end;
    table.sort(lista, function(a, b)
        if a.vazio ~= b.vazio then return (not a.vazio); end;
        return a.iniNum > b.iniNum;
    end);
    sheet._calcLock = true;
    for i = 1, 8 do
        local p = "c" .. tostring(i) .. "_";
        for _, c in ipairs(campos) do sheet[p .. c] = lista[i][c]; end;
    end;
    sheet.slotTurnoAtivo = "1";
    sheet._calcLock = false;
    recalcularEscudo();
    registrarMonitor("Combatentes ordenados da maior para a menor Iniciativa!");
end;

local function proximoTurnoCombate()
    if sheet == nil then return; end;
    local atual = math.max(1, math.min(8, math.floor(num(sheet.slotTurnoAtivo, 1))));
    local rod = math.max(1, math.floor(num(sheet.rodadaCombate, 1)));
    local achou = false;
    for passo = 1, 8 do
        local cand = atual + passo;
        local virou = false;
        if cand > 8 then cand = cand - 8; virou = true; end;
        if tostring(sheet["c" .. tostring(cand) .. "_nome"] or "") ~= "" then
            sheet.slotTurnoAtivo = tostring(cand);
            if virou or cand <= atual then
                rod = rod + 1;
                sheet.rodadaCombate = tostring(rod);
            end;
            achou = true;
            break;
        end;
    end;
    recalcularEscudo();
    if achou then
        local s = math.floor(num(sheet.slotTurnoAtivo, 1));
        local nm = tostring(sheet["c" .. tostring(s) .. "_nome"] or "");
        local cd = tostring(sheet["c" .. tostring(s) .. "_cond"] or "Normal");
        local condAviso = (cd ~= "Normal") and (" [Condicao: " .. cd .. "]") or "";
        anunciarMesa("⚔️ [RODADA " .. tostring(rod) .. "] Vez de " .. nm .. " (Inic. " .. tostring(sheet["c" .. tostring(s) .. "_ini"] or "0") .. ")" .. condAviso .. "!", false);
    end;
end;

local function aplicarGolpeSlot(idx)
    if sheet == nil then return; end;
    local p = "c" .. tostring(idx) .. "_";
    local nome = tostring(sheet[p .. "nome"] or "");
    if nome == "" then return; end;
    local dmg = math.floor(num(sheet[p .. "golpe"], 0));
    if dmg == 0 then return; end;

    local pvMax = math.max(1, math.floor(num(sheet[p .. "pvMax"], 20)));
    local pvAnt = math.floor(num(sheet[p .. "pvAtual"], pvMax));
    local pvNovo = math.max(0, math.min(pvMax, pvAnt - dmg));
    sheet[p .. "pvAtual"] = tostring(pvNovo);
    sheet[p .. "golpe"] = "";

    local doisTercos = math.floor((pvMax * 2) / 3);
    local limiar = doisTercos + 1;
    local alertas = {};
    if dmg >= limiar then
        local cd = 15 + math.floor((dmg - doisTercos) / 2);
        table.insert(alertas, "⚠️ GOLPE DEVASTADOR (" .. tostring(dmg) .. " >= Limiar " .. tostring(limiar) .. ") -> Exigir CON CD " .. tostring(cd) .. "!");
    end;
    if pvNovo == 0 and dmg > 0 then
        sheet[p .. "cond"] = "Moribundo (0 PV)";
        table.insert(alertas, "💀 CAIU A 0 PV (Moribundo — CON CD 12)!");
    end;
    recalcularEscudo();

    local sufixo = (#alertas > 0) and (" | " .. table.concat(alertas, " ")) or "";
    anunciarMesa("🩸 [" .. nome .. "] PV: " .. tostring(pvAnt) .. " -> " .. tostring(pvNovo) .. "/" .. tostring(pvMax) .. sufixo, false);
end;

local function rolarAtaqueSlot(idx)
    if sheet == nil then return; end;
    local p = "c" .. tostring(idx) .. "_";
    local nome = tostring(sheet[p .. "nome"] or "");
    if nome == "" then return; end;
    local atk = math.floor(num(sheet[p .. "atk"], 4));
    local cond = tostring(sheet[p .. "cond"] or "Normal");
    local pen = 0;
    if cond:find("Enredado") or cond:find("Exausto") then pen = -3;
    elseif cond:find("Ofuscado") then pen = -2;
    end;
    local totAtk = atk + pen;
    local sign = (totAtk >= 0) and (" + " .. tostring(totAtk)) or (" - " .. tostring(math.abs(totAtk)));
    local exprAtk = "1d20" .. sign;
    local exprDano = tostring(sheet[p .. "dano"] or "1d6+2");
    if exprDano == "" then exprDano = "1d6"; end;

    local mesa = Firecast.getMesaDe(sheet);
    local rAtk = Firecast.interpretarRolagem(exprAtk);
    local rDmg = Firecast.interpretarRolagem(exprDano);

    if ehOculto() or mesa == nil or mesa.activeChat == nil then
        rAtk:rolarLocalmente();
        rDmg:rolarLocalmente();
        local msg = "⚔️ [" .. nome .. "] Ataque (" .. exprAtk .. ") = " .. tostring(rAtk.resultado) .. "  |  Dano (" .. exprDano .. ") = " .. tostring(rDmg.resultado);
        registrarMonitor(msg);
        showMessage((ehOculto() and "🔒 [ATAQUE OCULTO]\n\n" or "") .. msg);
    else
        mesa.activeChat:rolarDados(rAtk, "⚔️ [" .. nome .. "] Ataque (" .. exprAtk .. ")",
            function(r1)
                mesa.activeChat:rolarDados(rDmg, "💥 [" .. nome .. "] Dano (" .. exprDano .. ")",
                    function(r2)
                        if r1 ~= nil and r2 ~= nil then
                            registrarMonitor("[" .. nome .. "] Ataque " .. tostring(r1.resultado) .. " | Dano " .. tostring(r2.resultado));
                        end;
                    end);
            end);
    end;
end;

local function limparSlotsCombate(apenasMortos)
    if sheet == nil then return; end;
    local campos = {"nome", "ini", "pvAtual", "pvMax", "def", "atk", "dano", "golpe"};
    sheet._calcLock = true;
    for i = 1, 8 do
        local p = "c" .. tostring(i) .. "_";
        local apagar = (not apenasMortos) or (tostring(sheet[p .. "nome"] or "") ~= "" and math.floor(num(sheet[p .. "pvAtual"], 1)) <= 0 and tostring(sheet[p .. "tipo"] or "PNJ") == "PNJ");
        if apagar then
            for _, c in ipairs(campos) do sheet[p .. c] = ""; end;
            sheet[p .. "tipo"] = "PNJ";
            sheet[p .. "cond"] = "Normal";
        end;
    end;
    if not apenasMortos then
        sheet.rodadaCombate = "1";
        sheet.slotTurnoAtivo = "1";
    end;
    sheet._calcLock = false;
    recalcularEscudo();
    registrarMonitor(apenasMortos and "PNJs caidos removidos do rastreador." or "Rastreador de combate limpo.");
end;

-- ABA 3: FORJA ONOMASTICA DE PNJS & GERADOR DE CENA/INTRIGA
local function gerarNovoPnj()
    if sheet == nil then return; end;
    local cSel = tostring(sheet.pnjCulturaSel or "ALL");
    local rSel = tostring(sheet.pnjPapelSel or "ALL");
    local regSel = tostring(sheet.pnjRegistroSel or "auto");
    local pat = math.max(1, math.min(3, math.floor(num(sheet.pnjPatamarSel, 2))));

    local cKeys = {"aurora", "silvana", "corallis", "gaddra", "kalis", "yoketsu"};
    local rKeys = {"marcial", "corte", "mar", "erudito", "sombra", "plebe"};
    local cKey = (cSel == "ALL") and pick(cKeys) or cSel;
    local rKey = (rSel == "ALL") and pick(rKeys) or rSel;

    local cult = ONOMASTICS[cKey] or ONOMASTICS.aurora;
    local role = ROLE_POOLS[rKey] or ROLE_POOLS.marcial;

    local fem = (math.random(1, 100) <= 48);
    local pre = pick(fem and cult.f or cult.m);
    local reg = regSel;
    if reg == "auto" then
        if rKey == "corte" then reg = "nobre";
        elseif math.random(1, 100) <= 15 then reg = "bastardo";
        else reg = "comum"; end;
    end;

    local nomeCompleto = pre;
    if reg == "bastardo" then
        nomeCompleto = pre .. " " .. cult.bastard;
    elseif reg == "nobre" then
        nomeCompleto = pre .. " (" .. pick(cult.houses) .. ")";
    else
        nomeCompleto = pre .. " " .. pick(cult.common);
    end;

    local kit = pick(role.kits);
    local arma = pick(role.armas);
    local feudo = pick(cult.feudos);
    local pv = (pat == 1) and math.random(16, 24) or ((pat == 2) and math.random(28, 42) or math.random(46, 66));
    local def = (pat == 1) and math.random(13, 15) or ((pat == 2) and math.random(15, 18) or math.random(18, 21));
    local atk = (pat == 1) and math.random(3, 5) or ((pat == 2) and math.random(6, 9) or math.random(10, 13));
    local lim = math.floor((pv * 2) / 3) + 1;
    local traco = pick(TRAITS);
    local meta = pick(GOALS);
    local segredo = pick(SECRETS);

    sheet.pnjGeradoNome = nomeCompleto;
    sheet.pnjGeradoSub = kit .. "  •  " .. cult.label .. " (" .. feudo .. ")";
    sheet.pnjGeradoStats = "PV " .. tostring(pv) .. " (Devastador >= " .. tostring(lim) .. ")  |  Defesa " .. tostring(def) .. "  |  Ataque +" .. tostring(atk) .. " (" .. arma .. " " .. role.dano .. ")";
    sheet.pnjGeradoTraco = traco;
    sheet.pnjGeradoMeta = "Busca: " .. meta .. "  |  Pericias: " .. role.per;
    sheet.pnjGeradoSegredo = "🔒 Segredo (So Mestre): " .. segredo;

    sheet._pnjPv = pv;
    sheet._pnjDef = def;
    sheet._pnjAtk = atk;
    sheet._pnjDano = role.dano;

    registrarMonitor("PNJ forjado: " .. nomeCompleto .. " (" .. kit .. " • " .. tostring(pv) .. " PV, Def " .. tostring(def) .. ").");
end;

local function enviarPnjParaCombate()
    if sheet == nil then return; end;
    local nm = tostring(sheet.pnjGeradoNome or "");
    if nm == "" then gerarNovoPnj(); nm = tostring(sheet.pnjGeradoNome or "PNJ"); end;
    local pv = math.floor(num(sheet._pnjPv, 28));
    local def = math.floor(num(sheet._pnjDef, 15));
    local atk = math.floor(num(sheet._pnjAtk, 6));
    local dano = tostring(sheet._pnjDano or "1d8+2");
    inserirCombatenteNoSlotLivre(nm, math.random(1, 20) + 2, pv, def, atk, dano, "PNJ");
end;

local function apresentarPnjSemSpoilersChat()
    if sheet == nil then return; end;
    local nm = tostring(sheet.pnjGeradoNome or "");
    if nm == "" then gerarNovoPnj(); nm = tostring(sheet.pnjGeradoNome or "PNJ"); end;
    local sub = tostring(sheet.pnjGeradoSub or "");
    local tr = tostring(sheet.pnjGeradoTraco or "");
    anunciarMesa("👤 [PERSONAGEM EM CENA — " .. nm .. "] " .. sub .. " — " .. tr .. ".", true);
end;

local function salvarPnjNoCaderno()
    if sheet == nil then return; end;
    local nm = tostring(sheet.pnjGeradoNome or "");
    if nm == "" then return; end;
    local bloco = "• " .. nm .. " [" .. tostring(sheet.pnjGeradoSub or "") .. "]\n  " ..
        tostring(sheet.pnjGeradoStats or "") .. "\n  Presenca: " .. tostring(sheet.pnjGeradoTraco or "") ..
        "\n  " .. tostring(sheet.pnjGeradoMeta or "") .. "\n  " .. tostring(sheet.pnjGeradoSegredo or "") .. "\n\n";
    sheet.cadernoPnjsPistas = bloco .. tostring(sheet.cadernoPnjsPistas or "");
    registrarMonitor("PNJ '" .. nm .. "' salvo no Caderno da Aba 4!");
end;

local function sortearCenaMundo()
    if sheet == nil then return; end;
    local rKey = tostring(sheet.mundoRegiaoSel or "aurora");
    local w = WORLD_SCENES[rKey] or WORLD_SCENES.aurora;
    local est = tostring(sheet.estacaoCampanha or "Outono");
    sheet.cenaClimaTxt = "[" .. est .. "] " .. pick(w.clima);
    sheet.cenaEncontroTxt = "Encontro: " .. pick(w.enc);
    sheet.cenaRumorTxt = "Boato em 418 EF: \"" .. w.rumor .. "\"";
    registrarMonitor("Nova cena sorteada para " .. rKey .. " (" .. est .. ").");
end;

local function anunciarCenaMundoChat()
    if sheet == nil then return; end;
    if tostring(sheet.cenaClimaTxt or "") == "" then sortearCenaMundo(); end;
    anunciarMesa("🌦️ [CLIMA & ESTRADA] " .. tostring(sheet.cenaClimaTxt or "") .. " | " .. tostring(sheet.cenaEncontroTxt or ""), true);
end;

local function sortearIntrigaEscudo()
    if sheet == nil then return; end;
    local k = math.random(1, #INTRIGAS_1D12);
    local txt = INTRIGAS_1D12[k];
    sheet.cenaRumorTxt = "🗡️ Intriga (1d12): " .. txt;
    anunciarMesa("🗡️ [INTRIGA FEUDAL — 1d12] " .. txt, false);
end;

-- ABA 4: RELOGIOS DE TENSAO & XP
local function ajustarRelogio(idx, delta)
    if sheet == nil then return; end;
    local p = "rel" .. tostring(idx) .. "_";
    local maxV = math.max(1, math.floor(num(sheet[p .. "max"], 6)));
    local curV = math.max(0, math.min(maxV, math.floor(num(sheet[p .. "atual"], 0)) + delta));
    sheet[p .. "atual"] = tostring(curV);
    local tit = tostring(sheet[p .. "nome"] or ("Relogio #" .. tostring(idx)));
    local cheio = (curV >= maxV) and " — 🚨 RELOGIO COMPLETOU O GATILHO!" or "";
    registrarMonitor("Relogio [" .. tit .. "]: " .. tostring(curV) .. " / " .. tostring(maxV) .. cheio);
end;

local function anunciarRelogioChat(idx)
    if sheet == nil then return; end;
    local p = "rel" .. tostring(idx) .. "_";
    local tit = tostring(sheet[p .. "nome"] or ("Frente #" .. tostring(idx)));
    local curV = math.floor(num(sheet[p .. "atual"], 0));
    local maxV = math.max(1, math.floor(num(sheet[p .. "max"], 6)));
    anunciarMesa("⏳ [RELOGIO DE CAMPANHA — " .. tit .. "] Progresso: " .. tostring(curV) .. " / " .. tostring(maxV) .. ((curV >= maxV) and " (CONCLUIDO!)" or ""), true);
end;

local function anunciarXpSessaoChat()
    if sheet == nil then return; end;
    recalcularEscudo();
    anunciarMesa("🏆 [RECOMPENSA DE XP DA SESSAO — 5 PILARES DE ALENIA] " .. tostring(sheet.resumoXpTxt or ""), true);
end;

-- ABA 5: ENVIAR REGRA AO CHAT & ATUALIZADOR
local function enviarTabelaRefChat()
    if sheet == nil then return; end;
    recalcularEscudo();
    anunciarMesa("📖 [" .. tostring(sheet.tituloTabelaRef or "REGRA OFICIAL") .. "]\n" .. tostring(sheet.corpoTabelaRef or ""), true);
end;

local function abrirLinkExterno(url)
    local ok = false;
    pcall(function() GUI.openInBrowser(url); ok = true; end);
    if not ok then showMessage("Acesse no navegador:\n" .. url); end;
end;

local function verificarEAtualizarPlugin(forcar)
    if sheet == nil then return; end;
    if InternetMod == nil or PluginsMod == nil then
        sheet.statusAtualizacao = "Disponivel dentro do aplicativo Firecast conectado.";
        showMessage("Abra a ficha dentro do Firecast para usar o atualizador automatico.\nLink direto: " .. PLUGIN_RPK_URL);
        return;
    end;
    sheet.statusAtualizacao = "Baixando pacote oficial Alenia_Escudo_Mestre.rpk...";
    InternetMod.download(PLUGIN_RPK_URL,
        function(stream, contentType)
            if stream ~= nil then
                local ok = PluginsMod.installPlugin(stream, true);
                sheet.statusAtualizacao = ok and "Escudo do Mestre atualizado com sucesso!" or "Pacote baixado; confirme a instalacao no Firecast.";
            else
                sheet.statusAtualizacao = "Falha ao contatar o repositorio GitHub.";
            end;
        end,
        function(err)
            sheet.statusAtualizacao = "Erro de rede: " .. tostring(err or "desconhecido");
        end);
end;
"""


def build_lfm():
    ensure_sdk_copied()

    estacoes = lua_items_str(["Primavera", "Verao", "Outono", "Inverno"])
    regioes_top = lua_items_str([
        "Reino de Aurora", "Voernock & Montes Ferraur", "Liga de Corallis & Recifes",
        "Confederacao de Gaddra", "Despotado de Kalis", "Mar das Cinzas & Incognito"
    ])
    cds_vals = "{'10', '15', '20', '25', '30'}"
    cds_items = "{'CD 10 (Facil)', 'CD 15 (Moderada)', 'CD 20 (Dificil)', 'CD 25 (Muito Dificil)', 'CD 30 (Lendaria)'}"
    mult_vals = "{'1', '2', '3', '4'}"
    mult_items = "{'1 Acao (Normal)', '2 Acoes (Trein.)', '3 Acoes (Espec.)', '4 Acoes (Mestre)'}"

    mob_pairs = [
        ("salteador", "Salteador de Estrada (18 PV, Def 14, +4 / 1d6+2)"),
        ("guarda", "Guarda de Cidade (24 PV, Def 16, +5 / 1d8+2)"),
        ("corsario", "Corsario dos Recifes (22 PV, Def 15, +5 / 1d6+3)"),
        ("gaddra", "Guerreiro Tribal de Gaddra (28 PV, Def 15, +6 / 1d8+3)"),
        ("assassino", "Assassino da Floresta Negra (32 PV, Def 17, +8 / 1d6+4)"),
        ("espadachim", "Mestre Espadachim (44 PV, Def 19, +10 / 1d8+5)"),
        ("inquisidor", "Inquisidor da Chama Branca (38 PV, Def 18, +8 / 1d8+4)"),
        ("lobo", "Lobo-das-Brumas (22 PV, Def 15, +5 / 1d6+3)"),
        ("urso", "Urso-de-Rubecina (54 PV, Def 14, +8 / 2d6+5)"),
        ("cervo_comum", "Cervo-de-Galhada-Ferrea (42 PV, Def 16, +7 / 2d6+4)"),
        ("polvo", "Polvo-de-Quilha (48 PV, Def 14, +7 / 1d8+4)"),
        ("sombra_ruina", "Sombra das Ruinas Perdidas (52 PV, Def 17, +9 / 2d6+4)"),
        ("x01", "X01 Cervo-de-Escoria [Unico] (118 PV, Def 25, +10 / 3d8+8)"),
        ("x02", "X02 Velho Kragh [Unico] (148 PV, Def 19, +12 / 2d10+8)"),
        ("x03", "X03 Sombra-Salobra [Unico] (96 PV, Def 21, +11 / 2d6+6)"),
        ("x04", "X04 Javali-de-Muralha [Unico] (112 PV, Def 19, +10 / 2d8+6)"),
        ("x05", "X05 Cao-Rei de Carnica [Unico] (108 PV, Def 18, +11 / 2d10+6)"),
        ("x08", "X08 Imperatriz Vermelha [Unico] (164 PV, Def 18, +12 / 3d8+7)"),
    ]
    mob_vals = lua_items_str([p[0] for p in mob_pairs])
    mob_items = lua_items_str([p[1] for p in mob_pairs])

    cond_list = lua_items_str([
        "Normal", "Caido (-4 Def)", "Sangrando (1d4)", "Enredado (-3)",
        "Fisgado", "Desprevenido", "Ofuscado (-2)", "Exausto (-3)", "Moribundo (0 PV)"
    ])

    # Build 8 Combatant Rows (Tab 2)
    comb_rows_xml = []
    for i in range(1, 9):
        p = f"c{i}_"
        y = 148 + (i - 1) * 58
        comb_rows_xml.append(f"""
                        <rectangle left="6" top="{y}" width="1036" height="52" color="{BG_CARD}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="4" yradius="4">
                            <label left="8" top="14" width="22" height="24" text="#{i}" fontColor="{TEXT_GOLD}" fontSize="11" fontStyle="bold"/>
                            <edit left="30" top="11" width="44" height="30" field="{p}ini" type="number" horzTextAlign="center" fontSize="13"/>
                            <comboBox left="78" top="11" width="64" height="30" field="{p}tipo" items="{{'PJ', 'PNJ'}}" values="{{'PJ', 'PNJ'}}" fontSize="11"/>
                            <edit left="146" top="11" width="214" height="30" field="{p}nome" textPrompt="Nome do PJ ou PNJ..." fontSize="13"/>

                            <edit left="366" top="11" width="48" height="30" field="{p}pvAtual" type="number" horzTextAlign="center" fontSize="13"/>
                            <label left="415" top="14" width="10" height="24" text="/" fontColor="{TEXT_MUTED}" fontSize="13" horzTextAlign="center"/>
                            <edit left="426" top="11" width="48" height="30" field="{p}pvMax" type="number" horzTextAlign="center" fontSize="13"/>
                            <label left="476" top="14" width="54" height="24" field="{p}limTxt" fontColor="{TEXT_CRIMSON}" fontSize="10" horzTextAlign="center"/>

                            <edit left="532" top="11" width="44" height="30" field="{p}def" type="number" horzTextAlign="center" fontSize="13"/>
                            <edit left="580" top="11" width="44" height="30" field="{p}atk" type="number" horzTextAlign="center" fontSize="13"/>
                            <edit left="628" top="11" width="76" height="30" field="{p}dano" textPrompt="1d8+2" horzTextAlign="center" fontSize="12"/>

                            <comboBox left="708" top="11" width="132" height="30" field="{p}cond" items="{xml_attr(cond_list)}" values="{xml_attr(cond_list)}" fontSize="10"/>

                            <edit left="844" top="11" width="46" height="30" field="{p}golpe" type="number" textPrompt="Dano" horzTextAlign="center" fontSize="12"/>
                            <button left="894" top="10" width="64" height="32" text="Golpe" fontSize="11">
                                <event name="onClick"><![CDATA[aplicarGolpeSlot({i});]]></event>
                            </button>
                            <button left="962" top="10" width="66" height="32" text="Atacar" fontSize="11">
                                <event name="onClick"><![CDATA[rolarAtaqueSlot({i});]]></event>
                            </button>
                        </rectangle>""")

    # Build 4 Campaign Clocks (Tab 4)
    clocks_xml = []
    default_clock_names = [
        "Saude do Alto Rei & Concilio (Z05)",
        "Greve nas Minas de Aeraneas (Z03)",
        "Tensao Local / Perseguicao Ativa",
        "Sinais dos Despertos de Thanatos",
    ]
    for i in range(1, 5):
        col = (i - 1) % 2
        row = (i - 1) // 2
        x = 14 if col == 0 else 524
        y = 40 + row * 82
        p = f"rel{i}_"
        clocks_xml.append(f"""
                            <rectangle left="{x}" top="{y}" width="498" height="72" color="{BG_CARD_ALT}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="4" yradius="4">
                                <edit left="10" top="8" width="320" height="26" field="{p}nome" fontSize="12"/>
                                <button left="338" top="8" width="150" height="26" text="Anunciar Relogio" fontSize="11">
                                    <event name="onClick"><![CDATA[anunciarRelogioChat({i});]]></event>
                                </button>
                                <button left="10" top="40" width="54" height="24" text="-1" fontSize="12">
                                    <event name="onClick"><![CDATA[ajustarRelogio({i}, -1);]]></event>
                                </button>
                                <edit left="70" top="39" width="52" height="26" field="{p}atual" type="number" horzTextAlign="center" fontSize="13"/>
                                <label left="124" top="40" width="20" height="24" text="/" fontColor="{TEXT_GOLD}" fontSize="13" horzTextAlign="center"/>
                                <edit left="146" top="39" width="52" height="26" field="{p}max" type="number" horzTextAlign="center" fontSize="13"/>
                                <button left="204" top="40" width="54" height="24" text="+1" fontSize="12">
                                    <event name="onClick"><![CDATA[ajustarRelogio({i}, 1);]]></event>
                                </button>
                                <label left="270" top="40" width="218" height="24" text="Segmentos de tensao / prazo" fontColor="{TEXT_MUTED}" fontSize="11"/>
                            </rectangle>""")

    def_fields = [
        "diaCampanha", "vigiaHora", "estacaoCampanha", "anoCampanha", "regiaoGrupo",
        "modoOcultoMestre", "ultimoResultadoTop",
        "nomeTesteD20", "modTesteD20", "cdAlvoD20", "numAcoesD20", "exprLivreDados",
        "devPvMax", "devDanoUnico", "devModCon", "estiloMegafone",
        "rodadaCombate", "slotTurnoAtivo", "modeloBestiarioSel",
        "c1_nome", "c1_tipo", "c1_ini", "c1_pvAtual", "c1_pvMax", "c1_def", "c1_atk", "c1_dano", "c1_cond",
        "c2_nome", "c2_tipo", "c2_ini", "c2_pvAtual", "c2_pvMax", "c2_def", "c2_atk", "c2_dano", "c2_cond",
        "pnjCulturaSel", "pnjPapelSel", "pnjRegistroSel", "pnjPatamarSel",
        "mundoRegiaoSel",
        "rel1_nome", "rel1_atual", "rel1_max",
        "rel2_nome", "rel2_atual", "rel2_max",
        "rel3_nome", "rel3_atual", "rel3_max",
        "rel4_nome", "rel4_atual", "rel4_max",
        "xpExploracao", "xpMisterios", "xpSocial", "xpCombate", "xpContratos", "xpNumJogadores",
        "tabelaRefSel", "statusAtualizacao", "pluginVersaoAtual",
    ]
    def_values = [
        "12", "1", "Outono", "418", "Reino de Aurora",
        "false", "Escudo do Mestre pronto — use as abas abaixo para conduzir a sessao no Firecast.",
        "Teste de Pericia / PNJ", "5", "15", "1", "2d6+2",
        "24", "18", "2", "cena",
        "1", "1", "salteador",
        "Sor Valen (PJ Exemplo)", "PJ", "16", "28", "28", "17", "6", "1d8+3", "Normal",
        "Salteador de Estrada", "PNJ", "13", "18", "18", "14", "4", "1d6+2", "Normal",
        "ALL", "ALL", "auto", "2",
        "aurora",
        default_clock_names[0], "2", "6",
        default_clock_names[1], "3", "6",
        default_clock_names[2], "0", "4",
        default_clock_names[3], "1", "8",
        "120", "80", "100", "150", "150", "4",
        "cds", "Clique acima para verificar novas versoes no GitHub.", "v1.0",
    ]

    for i in range(3, 9):
        p = f"c{i}_"
        def_fields.extend([f"{p}nome", f"{p}tipo", f"{p}ini", f"{p}pvAtual", f"{p}pvMax", f"{p}def", f"{p}atk", f"{p}dano", f"{p}cond"])
        def_values.extend(["", "PNJ", "10", "20", "20", "14", "4", "1d6+2", "Normal"])

    recalc_fields = [
        "modTesteD20", "devPvMax", "devDanoUnico",
        "rodadaCombate", "slotTurnoAtivo",
        "xpExploracao", "xpMisterios", "xpSocial", "xpCombate", "xpContratos", "xpNumJogadores",
        "tabelaRefSel",
    ]
    for i in range(1, 9):
        recalc_fields.extend([f"c{i}_nome", f"c{i}_pvAtual", f"c{i}_pvMax"])

    lua_code = build_lua_script()

    lfm = f'''<?xml version="1.0" encoding="UTF-8"?>
<form name="frmAleniaEscudoMestre" formType="sheetTemplate" dataType="br.com.alenia.escudo_mestre.ficha" title="Alenia RPG — Escudo do Mestre &amp; Controle de Sessao" align="client" theme="dark">
    <script><![CDATA[{lua_code}]]></script>

    <rectangle align="client" color="{BG_MAIN}">
        <!-- BARRA SUPERIOR FIXA DE COMANDO DO MESTRE -->
        <rectangle align="top" height="78" color="{BG_CARD}" strokeColor="{BORDER_GOLD}" strokeSize="1" margins="{{left=6, right=6, top=6, bottom=4}}" xradius="6" yradius="6">
            <label left="14" top="6" width="460" height="22" text="ALENIA RPG — ESCUDO DO MESTRE &amp; CONTROLE DE JOGO (v1.0)" fontColor="{TEXT_GOLD}" fontSize="14" fontStyle="bold"/>

            <checkBox left="486" top="5" width="268" height="24" field="modoOcultoMestre" text="Modo Oculto (Rolar So p/ o Mestre)" fontColor="{TEXT_CRIMSON}" fontSize="12"/>

            <label left="762" top="7" width="48" height="20" text="Regiao:" fontColor="{TEXT_MUTED}" fontSize="11"/>
            <comboBox left="810" top="4" width="230" height="26" field="regiaoGrupo" items="{xml_attr(regioes_top)}" values="{xml_attr(regioes_top)}" fontSize="11"/>

            <!-- LINHA 2 DO TOPO: CALENDARIO + MONITOR AO VIVO -->
            <label left="14" top="40" width="30" height="24" text="Dia:" fontColor="{TEXT_MUTED}" fontSize="11"/>
            <edit left="42" top="36" width="44" height="28" field="diaCampanha" type="number" horzTextAlign="center" fontSize="13"/>
            <comboBox left="92" top="36" width="104" height="28" field="estacaoCampanha" items="{estacoes}" values="{estacoes}" fontSize="11"/>
            <edit left="202" top="36" width="54" height="28" field="anoCampanha" type="number" horzTextAlign="center" fontSize="12"/>
            <label left="258" top="40" width="24" height="24" text="EF" fontColor="{TEXT_GOLD}" fontSize="11" fontStyle="bold"/>

            <button left="286" top="36" width="84" height="28" text="+1 Vigia" fontSize="11">
                <event name="onClick"><![CDATA[avancarTempo("vigia");]]></event>
            </button>
            <button left="374" top="36" width="80" height="28" text="+1 Dia" fontSize="11">
                <event name="onClick"><![CDATA[avancarTempo("dia");]]></event>
            </button>

            <rectangle left="464" top="34" width="576" height="34" color="{BG_INPUT}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="4" yradius="4">
                <label left="8" top="2" width="560" height="30" field="ultimoResultadoTop" fontColor="{TEXT_GREEN}" fontSize="11" vertTextAlign="center" wordWrap="true"/>
            </rectangle>
        </rectangle>

        <tabControl align="client" margins="{{left=6, right=6, bottom=6}}">
            <!-- ABA 1: MESA DE DADOS D20, GOLPE DEVASTADOR & MEGAFONE -->
            <tab title="1. Dados, Testes &amp; Narracao">
                <scrollBox align="client">
                    <layout left="0" top="0" width="1056" height="630">
                        <!-- ROLADOR D20 OFICIAL -->
                        <rectangle left="6" top="6" width="1036" height="196" color="{BG_CARD}" strokeColor="{BORDER_GOLD}" strokeSize="1" xradius="6" yradius="6">
                            <label left="14" top="10" width="680" height="22" text="MESA DE DADOS d20 • PERICIAS, ATAQUES &amp; MULTIPLAS ACOES (TOMO I)" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold"/>
                            <label left="520" top="10" width="504" height="22" field="resumoMultAcoesTxt" fontColor="{TEXT_TEAL}" fontSize="11" fontStyle="bold" horzTextAlign="trailing"/>

                            <label left="14" top="40" width="240" height="20" text="DESCRICAO DO TESTE / AGENTE" fontColor="{TEXT_MUTED}" fontSize="11"/>
                            <edit left="14" top="60" width="320" height="32" field="nomeTesteD20" fontSize="13"/>

                            <label left="348" top="40" width="110" height="20" text="BONUS TOTAL" fontColor="{TEXT_MUTED}" fontSize="11"/>
                            <edit left="348" top="60" width="96" height="32" field="modTesteD20" type="number" horzTextAlign="center" fontSize="15"/>

                            <label left="458" top="40" width="170" height="20" text="DIFICULDADE (CD ALVO)" fontColor="{TEXT_MUTED}" fontSize="11"/>
                            <comboBox left="458" top="60" width="186" height="32" field="cdAlvoD20" items="{cds_items}" values="{cds_vals}" fontSize="12"/>

                            <label left="658" top="40" width="170" height="20" text="MULTIPLAS ACOES" fontColor="{TEXT_MUTED}" fontSize="11"/>
                            <comboBox left="658" top="60" width="176" height="32" field="numAcoesD20" items="{mult_items}" values="{mult_vals}" fontSize="12"/>

                            <button left="848" top="58" width="174" height="36" text="Rolar Teste d20" fontSize="13">
                                <event name="onClick"><![CDATA[rolarTesteEscudoD20();]]></event>
                            </button>

                            <!-- DADOS RAPIDOS & EXPRESSAO LIVRE -->
                            <label left="14" top="112" width="120" height="24" text="Dados Rapidos:" fontColor="{TEXT_GOLD}" fontSize="12" fontStyle="bold"/>
                            <button left="128" top="108" width="56" height="30" text="1d4" fontSize="12"><event name="onClick"><![CDATA[rolarDadoRapido("1d4");]]></event></button>
                            <button left="190" top="108" width="56" height="30" text="1d6" fontSize="12"><event name="onClick"><![CDATA[rolarDadoRapido("1d6");]]></event></button>
                            <button left="252" top="108" width="56" height="30" text="1d8" fontSize="12"><event name="onClick"><![CDATA[rolarDadoRapido("1d8");]]></event></button>
                            <button left="314" top="108" width="60" height="30" text="1d10" fontSize="12"><event name="onClick"><![CDATA[rolarDadoRapido("1d10");]]></event></button>
                            <button left="380" top="108" width="60" height="30" text="1d12" fontSize="12"><event name="onClick"><![CDATA[rolarDadoRapido("1d12");]]></event></button>
                            <button left="446" top="108" width="60" height="30" text="1d20" fontSize="12"><event name="onClick"><![CDATA[rolarDadoRapido("1d20");]]></event></button>
                            <button left="512" top="108" width="56" height="30" text="2d6" fontSize="12"><event name="onClick"><![CDATA[rolarDadoRapido("2d6");]]></event></button>
                            <button left="574" top="108" width="56" height="30" text="2d8" fontSize="12"><event name="onClick"><![CDATA[rolarDadoRapido("2d8");]]></event></button>
                            <button left="636" top="108" width="56" height="30" text="3d8" fontSize="12"><event name="onClick"><![CDATA[rolarDadoRapido("3d8");]]></event></button>
                            <button left="698" top="108" width="64" height="30" text="1d100" fontSize="12"><event name="onClick"><![CDATA[rolarDadoRapido("1d100");]]></event></button>

                            <edit left="774" top="108" width="122" height="30" field="exprLivreDados" textPrompt="Ex: 3d6+4" horzTextAlign="center" fontSize="13"/>
                            <button left="902" top="108" width="120" height="30" text="Rolar Livre" fontSize="12">
                                <event name="onClick"><![CDATA[rolarDadoRapido(sheet.exprLivreDados);]]></event>
                            </button>

                            <label left="14" top="154" width="1008" height="28" text="Dica: Marque 'Modo Oculto' no topo quando quiser rolar Furtividade inimiga, Percepcao passiva, Intimidacao ou emboscadas sem revelar os dados aos jogadores!" fontColor="{TEXT_MUTED}" fontSize="12"/>
                        </rectangle>

                        <!-- CALCULADORA E ROLADOR DE GOLPE DEVASTADOR & MORIBUNDO -->
                        <rectangle left="6" top="212" width="1036" height="148" color="{BG_CARD}" strokeColor="{BORDER_CRIMSON}" strokeSize="1" xradius="6" yradius="6">
                            <label left="14" top="10" width="996" height="22" text="VERIFICADOR DE GOLPE DEVASTADOR (&gt; 2/3 PV MAXIMO) &amp; TESTE DE MORIBUNDO (0 PV)" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold"/>

                            <label left="14" top="46" width="110" height="24" text="PV Max do Alvo:" fontColor="{TEXT_MAIN}" fontSize="12"/>
                            <edit left="120" top="42" width="68" height="32" field="devPvMax" type="number" horzTextAlign="center" fontSize="14"/>

                            <label left="206" top="46" width="136" height="24" text="Dano Unico Sofrido:" fontColor="{TEXT_MAIN}" fontSize="12"/>
                            <edit left="338" top="42" width="68" height="32" field="devDanoUnico" type="number" horzTextAlign="center" fontSize="14"/>

                            <label left="424" top="46" width="118" height="24" text="Mod. CON Alvo:" fontColor="{TEXT_MAIN}" fontSize="12"/>
                            <edit left="534" top="42" width="60" height="32" field="devModCon" type="number" horzTextAlign="center" fontSize="14"/>

                            <button left="612" top="40" width="218" height="36" text="Rolar CON vs Devastador" fontSize="12">
                                <event name="onClick"><![CDATA[rolarResistenciaDevastador();]]></event>
                            </button>
                            <button left="840" top="40" width="182" height="36" text="Rolar Moribundo (CD 12)" fontSize="12">
                                <event name="onClick"><![CDATA[rolarTesteMoribundo();]]></event>
                            </button>

                            <rectangle left="14" top="90" width="1008" height="42" color="{BG_INPUT}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="4" yradius="4">
                                <label left="10" top="4" width="988" height="34" field="resumoDevastadorTxt" fontColor="{TEXT_CRIMSON}" fontSize="13" fontStyle="bold" vertTextAlign="center"/>
                            </rectangle>
                        </rectangle>

                        <!-- MEGAFONE NARRATIVO DO MESTRE -->
                        <rectangle left="6" top="370" width="1036" height="238" color="{BG_CARD}" strokeColor="{BORDER_TEAL}" strokeSize="1" xradius="6" yradius="6">
                            <label left="14" top="10" width="540" height="22" text="MEGAFONE NARRATIVO — ENVIAR CENA, DECRETO OU PRESSAGIO AO CHAT" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold"/>

                            <comboBox left="568" top="8" width="238" height="30" field="estiloMegafone" items="{{'Cena / Narracao', 'Pressagio / Perigo', 'Arauto / Decreto Real', 'Sussurro / Rumor'}}" values="{{'cena', 'perigo', 'arauto', 'rumor'}}" fontSize="12"/>

                            <button left="816" top="6" width="206" height="34" text="Publicar no Chat da Mesa" fontSize="12">
                                <event name="onClick"><![CDATA[enviarMegafoneChat();]]></event>
                            </button>

                            <textEditor left="14" top="48" width="1008" height="174" field="textoMegafone" fontSize="14"/>
                        </rectangle>
                    </layout>
                </scrollBox>
            </tab>

            <!-- ABA 2: RASTREADOR DE COMBATE & 18 MODELOS DO BESTIARIO -->
            <tab title="2. Combate &amp; Iniciativa (8 Slots)">
                <scrollBox align="client">
                    <layout left="0" top="0" width="1056" height="630">
                        <rectangle left="6" top="6" width="1036" height="106" color="{BG_CARD}" strokeColor="{BORDER_GOLD}" strokeSize="1" xradius="6" yradius="6">
                            <label left="14" top="10" width="560" height="24" field="resumoTurnoTxt" fontColor="{TEXT_GOLD}" fontSize="14" fontStyle="bold"/>

                            <button left="582" top="8" width="142" height="30" text="Rolar Inic. PNJs" fontSize="11">
                                <event name="onClick"><![CDATA[rolarIniciativaTodosPnjs();]]></event>
                            </button>
                            <button left="730" top="8" width="118" height="30" text="Ordenar Inic." fontSize="11">
                                <event name="onClick"><![CDATA[ordenarSlotsIniciativa();]]></event>
                            </button>
                            <button left="854" top="8" width="168" height="30" text="Proximo Turno &gt;" fontSize="12">
                                <event name="onClick"><![CDATA[proximoTurnoCombate();]]></event>
                            </button>

                            <label left="14" top="52" width="184" height="24" text="Inserir do Bestiario/Tomo XVIII:" fontColor="{TEXT_MUTED}" fontSize="11"/>
                            <comboBox left="198" top="48" width="444" height="30" field="modeloBestiarioSel" items="{xml_attr(mob_items)}" values="{xml_attr(mob_vals)}" fontSize="12"/>
                            <button left="650" top="48" width="144" height="30" text="+ Inserir no Combate" fontSize="11">
                                <event name="onClick"><![CDATA[inserirModeloBestiario();]]></event>
                            </button>
                            <button left="802" top="48" width="112" height="30" text="Limpar Mortos" fontSize="11">
                                <event name="onClick"><![CDATA[limparSlotsCombate(true);]]></event>
                            </button>
                            <button left="920" top="48" width="102" height="30" text="Zerar Lista" fontSize="11">
                                <event name="onClick"><![CDATA[limparSlotsCombate(false);]]></event>
                            </button>

                            <label left="14" top="84" width="1008" height="18" text="Digite o dano num unico golpe no campo 'Dano' e clique em 'Golpe' para descontar PV e checar Golpe Devastador automaticamente! 'Atacar' rola 1d20+Atk e Dano!" fontColor="{TEXT_TEAL}" fontSize="11"/>
                        </rectangle>

                        <!-- CABECALHO DAS COLUNAS -->
                        <label left="36" top="122" width="44" height="20" text="INIC" fontColor="{TEXT_GOLD}" fontSize="10" fontStyle="bold" horzTextAlign="center"/>
                        <label left="84" top="122" width="64" height="20" text="TIPO" fontColor="{TEXT_GOLD}" fontSize="10" fontStyle="bold" horzTextAlign="center"/>
                        <label left="152" top="122" width="210" height="20" text="NOME DO COMBATENTE" fontColor="{TEXT_GOLD}" fontSize="10" fontStyle="bold"/>
                        <label left="372" top="122" width="154" height="20" text="PV ATUAL / MAX (LIMIAR)" fontColor="{TEXT_GOLD}" fontSize="10" fontStyle="bold" horzTextAlign="center"/>
                        <label left="538" top="122" width="44" height="20" text="DEF" fontColor="{TEXT_GOLD}" fontSize="10" fontStyle="bold" horzTextAlign="center"/>
                        <label left="586" top="122" width="44" height="20" text="ATK" fontColor="{TEXT_GOLD}" fontSize="10" fontStyle="bold" horzTextAlign="center"/>
                        <label left="634" top="122" width="76" height="20" text="DANO" fontColor="{TEXT_GOLD}" fontSize="10" fontStyle="bold" horzTextAlign="center"/>
                        <label left="714" top="122" width="132" height="20" text="CONDICAO" fontColor="{TEXT_GOLD}" fontSize="10" fontStyle="bold" horzTextAlign="center"/>
                        <label left="850" top="122" width="180" height="20" text="DANO UNICO &amp; ACOES" fontColor="{TEXT_GOLD}" fontSize="10" fontStyle="bold" horzTextAlign="center"/>
{"".join(comb_rows_xml)}
                    </layout>
                </scrollBox>
            </tab>

            <!-- ABA 3: FORJA ONOMASTICA DE PNJS & CLIMA/ENCONTROS/INTRIGAS -->
            <tab title="3. Forja de PNJs, Clima &amp; Intrigas">
                <scrollBox align="client">
                    <layout left="0" top="0" width="1056" height="640">
                        <!-- FORJA DE PNJS -->
                        <rectangle left="6" top="6" width="1036" height="318" color="{BG_CARD}" strokeColor="{BORDER_GOLD}" strokeSize="1" xradius="6" yradius="6">
                            <label left="14" top="10" width="520" height="22" text="FORJA INSTANTANEA DE PNJs (ONOMASTICA DO TOMO V &amp; KITS DO TOMO III)" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold"/>

                            <button left="544" top="8" width="144" height="30" text="Gerar Novo PNJ" fontSize="12">
                                <event name="onClick"><![CDATA[gerarNovoPnj();]]></event>
                            </button>
                            <button left="694" top="8" width="164" height="30" text="+ Enviar p/ Combate" fontSize="11">
                                <event name="onClick"><![CDATA[enviarPnjParaCombate();]]></event>
                            </button>
                            <button left="864" top="8" width="158" height="30" text="Salvar no Caderno" fontSize="11">
                                <event name="onClick"><![CDATA[salvarPnjNoCaderno();]]></event>
                            </button>

                            <comboBox left="14" top="46" width="248" height="30" field="pnjCulturaSel" items="{{'Qualquer Regiao', 'Aurora (Imperial)', 'Cidade Suspensa (Silvana)', 'Corallis (Liga)', 'Gaddra (Oasis)', 'Kalis (Setentrional)', 'Enclave de Yoketsu'}}" values="{{'ALL', 'aurora', 'silvana', 'corallis', 'gaddra', 'kalis', 'yoketsu'}}" fontSize="11"/>
                            <comboBox left="270" top="46" width="248" height="30" field="pnjPapelSel" items="{{'Qualquer Papel', 'Soldado / Mercenario', 'Nobre / Corte', 'Marujo / Mercador', 'Fisico / Herbalista / Clero', 'Batedor / Submundo', 'Artesao / Plebe'}}" values="{{'ALL', 'marcial', 'corte', 'mar', 'erudito', 'sombra', 'plebe'}}" fontSize="11"/>
                            <comboBox left="526" top="46" width="256" height="30" field="pnjRegistroSel" items="{{'Registro Automatico', 'Cidadao Livre / Patronimico', 'Casa Nobre / Cla', 'Bastardo Regional'}}" values="{{'auto', 'comum', 'nobre', 'bastardo'}}" fontSize="11"/>
                            <comboBox left="790" top="46" width="232" height="30" field="pnjPatamarSel" items="{{'Recruta (Niv 1-3)', 'Veterano (Niv 4-7)', 'Elite (Niv 8-11)'}}" values="{{'1', '2', '3'}}" fontSize="11"/>

                            <rectangle left="14" top="86" width="1008" height="184" color="{BG_INPUT}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="4" yradius="4">
                                <label left="12" top="8" width="984" height="26" field="pnjGeradoNome" fontColor="{TEXT_GOLD}" fontSize="17" fontStyle="bold"/>
                                <label left="12" top="34" width="984" height="22" field="pnjGeradoSub" fontColor="{TEXT_TEAL}" fontSize="13"/>
                                <label left="12" top="60" width="984" height="24" field="pnjGeradoStats" fontColor="{TEXT_GREEN}" fontSize="13" fontStyle="bold"/>
                                <label left="12" top="88" width="984" height="24" field="pnjGeradoTraco" fontColor="{TEXT_MAIN}" fontSize="13"/>
                                <label left="12" top="116" width="984" height="24" field="pnjGeradoMeta" fontColor="{TEXT_MUTED}" fontSize="12"/>
                                <label left="12" top="144" width="984" height="28" field="pnjGeradoSegredo" fontColor="{TEXT_CRIMSON}" fontSize="12" fontStyle="bold"/>
                            </rectangle>

                            <button left="14" top="278" width="1008" height="32" text="Apresentar PNJ no Chat da Mesa (Mostra Nome e Aparencia — Esconde Estatisticas e Segredo!)" fontSize="12">
                                <event name="onClick"><![CDATA[apresentarPnjSemSpoilersChat();]]></event>
                            </button>
                        </rectangle>

                        <!-- GERADOR DE CLIMA, VIAGEM, ENCONTROS & INTRIGAS -->
                        <rectangle left="6" top="334" width="1036" height="288" color="{BG_CARD}" strokeColor="{BORDER_TEAL}" strokeSize="1" xradius="6" yradius="6">
                            <label left="14" top="10" width="460" height="22" text="GERADOR DE CLIMA, VIAGEM, ENCONTROS &amp; INTRIGAS (ANO 418 EF)" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold"/>

                            <comboBox left="14" top="42" width="356" height="32" field="mundoRegiaoSel" items="{{'Estradas &amp; Rios de Aurora', 'Pantano de Voernock &amp; Ferraur', 'Mar dos Corais &amp; Liga de Corallis', 'Desertos &amp; Rota do Sal de Gaddra', 'Salares &amp; Floresta Negra de Kalis', 'Mar das Cinzas &amp; Incognito'}}" values="{{'aurora', 'voernock', 'corallis', 'gaddra', 'kalis', 'incognito'}}" fontSize="12"/>

                            <button left="380" top="40" width="198" height="34" text="Sortear Clima &amp; Encontro" fontSize="12">
                                <event name="onClick"><![CDATA[sortearCenaMundo();]]></event>
                            </button>
                            <button left="586" top="40" width="214" height="34" text="Anunciar Clima/Cena no Chat" fontSize="12">
                                <event name="onClick"><![CDATA[anunciarCenaMundoChat();]]></event>
                            </button>
                            <button left="808" top="40" width="214" height="34" text="Intriga Feudal (1d12)" fontSize="12">
                                <event name="onClick"><![CDATA[sortearIntrigaEscudo();]]></event>
                            </button>

                            <rectangle left="14" top="86" width="1008" height="186" color="{BG_INPUT}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="4" yradius="4">
                                <label left="12" top="10" width="984" height="48" field="cenaClimaTxt" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold" wordWrap="true"/>
                                <label left="12" top="66" width="984" height="54" field="cenaEncontroTxt" fontColor="{TEXT_MAIN}" fontSize="13" wordWrap="true"/>
                                <label left="12" top="128" width="984" height="48" field="cenaRumorTxt" fontColor="{TEXT_TEAL}" fontSize="13" wordWrap="true"/>
                            </rectangle>
                        </rectangle>
                    </layout>
                </scrollBox>
            </tab>

            <!-- ABA 4: RELOGIOS DE CAMPANHA, XP (5 PILARES) & DIARIO -->
            <tab title="4. Relogios, XP &amp; Cronica">
                <scrollBox align="client">
                    <layout left="0" top="0" width="1056" height="720">
                        <!-- 4 RELOGIOS -->
                        <rectangle left="6" top="6" width="1036" height="212" color="{BG_CARD}" strokeColor="{BORDER_GOLD}" strokeSize="1" xradius="6" yradius="6">
                            <label left="14" top="10" width="996" height="22" text="RELOGIOS DE TENSAO, CERCO, POLITICA &amp; FRENTES ATIVAS DE CAMPANHA" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold"/>
{"".join(clocks_xml)}
                        </rectangle>

                        <!-- CALCULADORA DE XP NOS 5 PILARES -->
                        <rectangle left="6" top="226" width="1036" height="122" color="{BG_CARD}" strokeColor="{BORDER_TEAL}" strokeSize="1" xradius="6" yradius="6">
                            <label left="14" top="10" width="680" height="22" text="CALCULADORA DE XP DA SESSAO — OS 5 PILARES DE ALENIA (TOMO I)" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold"/>
                            <button left="722" top="8" width="300" height="28" text="Anunciar Recompensa de XP no Chat" fontSize="12">
                                <event name="onClick"><![CDATA[anunciarXpSessaoChat();]]></event>
                            </button>

                            <label left="14" top="46" width="90" height="22" text="1. Exploracao:" fontColor="{TEXT_MUTED}" fontSize="11"/>
                            <edit left="98" top="42" width="60" height="28" field="xpExploracao" type="number" horzTextAlign="center" fontSize="12"/>

                            <label left="170" top="46" width="90" height="22" text="2. Misterios:" fontColor="{TEXT_MUTED}" fontSize="11"/>
                            <edit left="248" top="42" width="60" height="28" field="xpMisterios" type="number" horzTextAlign="center" fontSize="12"/>

                            <label left="320" top="46" width="80" height="22" text="3. Social:" fontColor="{TEXT_MUTED}" fontSize="11"/>
                            <edit left="380" top="42" width="60" height="28" field="xpSocial" type="number" horzTextAlign="center" fontSize="12"/>

                            <label left="452" top="46" width="84" height="22" text="4. Combate:" fontColor="{TEXT_MUTED}" fontSize="11"/>
                            <edit left="526" top="42" width="60" height="28" field="xpCombate" type="number" horzTextAlign="center" fontSize="12"/>

                            <label left="598" top="46" width="96" height="22" text="5. Contratos:" fontColor="{TEXT_MUTED}" fontSize="11"/>
                            <edit left="682" top="42" width="60" height="28" field="xpContratos" type="number" horzTextAlign="center" fontSize="12"/>

                            <label left="762" top="46" width="76" height="22" text="No de PJs:" fontColor="{TEXT_GOLD}" fontSize="11" fontStyle="bold"/>
                            <edit left="834" top="42" width="52" height="28" field="xpNumJogadores" type="number" horzTextAlign="center" fontSize="13"/>

                            <label left="14" top="84" width="1008" height="26" field="resumoXpTxt" fontColor="{TEXT_GREEN}" fontSize="13" fontStyle="bold"/>
                        </rectangle>

                        <!-- CADERNOS PERSISTENTES -->
                        <rectangle left="6" top="358" width="512" height="346" color="{BG_CARD}" strokeColor="{BORDER_GOLD}" strokeSize="1" xradius="6" yradius="6">
                            <label left="12" top="10" width="488" height="22" text="PNJs SALVOS, PISTAS ATIVAS &amp; SEGREDOS DO MESTRE" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold"/>
                            <textEditor left="12" top="38" width="488" height="296" field="cadernoPnjsPistas" fontSize="13"/>
                        </rectangle>

                        <rectangle left="530" top="358" width="512" height="346" color="{BG_CARD}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="6" yradius="6">
                            <label left="12" top="10" width="488" height="22" text="DIARIO DE SESSOES, DIVIDAS EM PRATA &amp; CONSEQUENCIAS" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold"/>
                            <textEditor left="12" top="38" width="488" height="296" field="diarioCampanhaNotas" fontSize="13"/>
                        </rectangle>
                    </layout>
                </scrollBox>
            </tab>

            <!-- ABA 5: TABELAS RAPIDAS DO ESCUDO & ATUALIZADOR -->
            <tab title="5. Tabelas do Escudo &amp; Atualizacao">
                <scrollBox align="client">
                    <layout left="0" top="0" width="1056" height="620">
                        <rectangle left="6" top="6" width="1036" height="346" color="{BG_CARD}" strokeColor="{BORDER_GOLD}" strokeSize="1" xradius="6" yradius="6">
                            <label left="14" top="10" width="430" height="24" text="CONSULTA RAPIDA DE REGRAS OFICIAIS (EDICAO v2.0)" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold"/>

                            <comboBox left="450" top="8" width="346" height="30" field="tabelaRefSel" items="{{'1. CDs &amp; Graus de Pericia', '2. Defesas, Manobras &amp; Multiplas Acoes', '3. Golpe Devastador, Moribundo &amp; Exaustao', '4. Padrao Prata &amp; Precos Rapidos', '5. Combate Naval &amp; 5 Postos de Conves', '6. Feitos 1-5 (Status, Fe &amp; Submundo)'}}" values="{{'cds', 'combate', 'devastador', 'prata', 'naval', 'feitos'}}" fontSize="12"/>

                            <button left="806" top="8" width="216" height="30" text="Enviar Regra ao Chat" fontSize="12">
                                <event name="onClick"><![CDATA[enviarTabelaRefChat();]]></event>
                            </button>

                            <rectangle left="14" top="48" width="1008" height="284" color="{BG_INPUT}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="4" yradius="4">
                                <label left="14" top="10" width="980" height="26" field="tituloTabelaRef" fontColor="{TEXT_GOLD}" fontSize="14" fontStyle="bold"/>
                                <label left="14" top="42" width="980" height="230" field="corpoTabelaRef" fontColor="{TEXT_MAIN}" fontSize="13" vertTextAlign="leading" wordWrap="true"/>
                            </rectangle>
                        </rectangle>

                        <!-- AUTORIA E ATUALIZACAO -->
                        <rectangle left="6" top="362" width="1036" height="242" color="{BG_CARD}" strokeColor="{BORDER_GOLD}" strokeSize="2" xradius="6" yradius="6">
                            <label left="20" top="14" width="996" height="26" text="ALENIA RPG — ESCUDO DO MESTRE &amp; CONTROLE DE SESSAO (SDK 3.7b)" fontColor="{TEXT_GOLD}" fontSize="17" fontStyle="bold" horzTextAlign="center"/>
                            <label left="20" top="44" width="996" height="28" text="Desenvolvido por Carlos Leandro Santos (Mestre Carlos)" fontColor="{TEXT_MAIN}" fontSize="18" fontStyle="bold" horzTextAlign="center"/>

                            <button left="248" top="84" width="540" height="44" text="Verificar e Instalar Atualizacao do Escudo (.rpk)" fontSize="14">
                                <event name="onClick"><![CDATA[verificarEAtualizarPlugin(false);]]></event>
                            </button>

                            <rectangle left="48" top="138" width="940" height="36" color="{BG_INPUT}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="4" yradius="4">
                                <label align="client" field="statusAtualizacao" fontColor="{TEXT_GOLD}" fontSize="13" horzTextAlign="center" vertTextAlign="center"/>
                            </rectangle>

                            <button left="168" top="186" width="330" height="36" text="Abrir Biblioteca Oficial de Alenia" fontSize="13">
                                <event name="onClick"><![CDATA[abrirLinkExterno(BIBLIOTECA_URL);]]></event>
                            </button>
                            <button left="538" top="186" width="330" height="36" text="Abrir Escudo do Mestre na Web" fontSize="13">
                                <event name="onClick"><![CDATA[abrirLinkExterno(ESCUDO_WEB_URL);]]></event>
                            </button>
                        </rectangle>
                    </layout>
                </scrollBox>
            </tab>
        </tabControl>
    </rectangle>

    <!-- DATALINKS NA RAIZ DO FORM (REGRA 2 DO SDK 3.7b) -->
    <dataLink fields="{xml_attr(lua_items_str(def_fields))}" defaultValues="{xml_attr(lua_items_str(def_values))}"/>
    <dataLink fields="{xml_attr(lua_items_str(recalc_fields))}">
        <event name="onChange"><![CDATA[recalcularEscudo();]]></event>
    </dataLink>
    <dataLink fields="{{'pnjGeradoNome'}}">
        <event name="onChange"><![CDATA[if tostring(sheet.pnjGeradoNome or '') == '' then gerarNovoPnj(); end;]]></event>
    </dataLink>
</form>
'''
    with open(LFM_PATH, "w", encoding="utf-8") as f:
        f.write(lfm)
    print(f"[OK] AleniaEscudoMestre.lfm gerado ({len(lfm)} bytes).")


if __name__ == "__main__":
    build_lfm()

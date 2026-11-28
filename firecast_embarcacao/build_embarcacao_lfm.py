#!/usr/bin/env python3
"""
Gera a ficha oficial AleniaEmbarcacao.lfm (RRPG Firecast SDK 3.7b) — v1.0
Tomo XIV — Mares, Frotas e Navegação de Alenia:
- 12 Classes de Embarcação (E01–E12), Estaleiros de 418 EF e 8 Melhorias de Casco (Madeira Negra, Bronze, Alineus, Yõketsu...)
- 6 Engenhos de Artilharia Sem Pólvora (M13–M18) + Paiol de Arpões e Redes (M01–M12) com disparos automatizados no chat
- Combate Naval (Rodadas de 1 Minuto): Iniciativa, Faixas Navais, Impacto vs Limiar Estrutural (LE), Avarias Críticas (1d6) e os 5 Postos de Convés
- Gestão de Tripulação (Mín/Ideal/Máx), Soldos no Padrão Prata, Água/Biscoito Naval, Eventos Marítimos (1d12) e Partilha de Corso (Lei dos Recifes)
"""
import os
import shutil
import xml.sax.saxutils as sax

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(OUT_DIR)
LFM_PATH = os.path.join(OUT_DIR, "AleniaEmbarcacao.lfm")

BG_MAIN = "#10161B"
BG_CARD = "#172028"
BG_CARD_ALT = "#1D2832"
BG_INPUT = "#11181F"
BORDER_GOLD = "#9A7E42"
BORDER_TEAL = "#2E6F77"
BORDER_DIM = "#2E3D4B"
BORDER_CRIMSON = "#8A2B28"
TEXT_MAIN = "#EAE4D6"
TEXT_GOLD = "#D9B96A"
TEXT_TEAL = "#84C7D0"
TEXT_MUTED = "#A3B2C0"
TEXT_CRIMSON = "#E5736E"
TEXT_GREEN = "#7FC48C"

UPGRADES_UI = [
    ("upgMadeiraNegra", "Casco em Madeira Negra de Kalis (x2 preco | +25% PV, +2 LE, -15% manut., imune acido)"),
    ("upgQuilhaBronze", "Quilha & Proa Chapeadas em Bronze/Ferro (+15% casco, min 60 PP | 1/2 dano recife/gelo)"),
    ("upgVelameDuplo", "Velame de Linho Duplo de Alineus (+12% casco, min 40 PP | +15 km/dia, +1 perseguicao)"),
    ("upgAnteparas", "Anteparas Estanques de Yoketsu (+20% casco | ignora o 1o Rombo na Linha d'Agua)"),
    ("upgPoraoFalso", "Porao Falso de Contrabando (+150 PP | oculta 10% da carga util, CD 20 alfandega)"),
    ("upgAlcatraoH19", "Banho de Alcatrao Amargo & Cal H19 (+45 PP | repele cracas/Verme-de-Mare, -2 Polvo)"),
    ("upgGaveaBlindada", "Gavea Blindada de Arqueiros (+140 PP | E05+, cobertura superior +4 Defesa no topo)"),
    ("upgCamaraCirurgica", "Camara Cirurgica & Laboratorio em Cardas (+220 PP | E05+, zera penalidade mar em Medicina)"),
]

ENGINES_UI = [
    ("M13", "M13 - Escorpiao Giratorio (Slot Leve | 180 PP)", "Guarn. 1 | 2d8 perf. (19-20/x2) | Media 90m | Ignora 4 LE em velas/leme"),
    ("M14", "M14 - Lanca-Arpao de Catraca (Slot Medio | 320 PP)", "Guarn. 2 | 3d8 perf. (20/x3) | Curta 45m | FISGADA NAVAL (trava navio/monstro)"),
    ("M15", "M15 - Balista Pesada de Torcao (Slot Pesado | 550 PP)", "Guarn. 2-3 | 4d8 estrut. (ignora 4 LE) / Corta-Velame / Incendiario | Longa 180m"),
    ("M16", "M16 - Ponte Corvo de Ferro (Slot Medio/Abord. | 220 PP)", "Guarn. 2 | 2d6 (ignora LE) + Trava navios em Costado (4 PJs/turno sem teste)"),
    ("M17", "M17 - Esporao de Proa em Bronze (Proa | 450 PP)", "Timao | 4d8 linha d'agua (6d8 Gale E10), ignora metade do LE, zero recuo"),
    ("M18", "M18 - Sifao de Alcatrao & Cal Virgem (Slot Leve | 140 PP)", "Guarn. 1-2 | Alcatrao: 2d6 fogo + Incendio | Cal Virgem: CON CD 15 Ofuscado (-3)"),
]

ARMORY_UI = [
    ("armM02", "M02 Arpao Farpado Abordagem (1d8, Fisgada)"),
    ("armM03", "M03 Lanca-Arpao Pesada Recife (1d10, Corrente)"),
    ("armM04", "M04 Croque / Vara de Abordagem (+2 manobras)"),
    ("armM06", "M06 Rede de Captura Chumbada (CD 15, 8 PV)"),
    ("armM07", "M07 Rede Naval c/ Farpas Ferro (CD 17, 15 PV)"),
    ("armM08", "M08 Rede Pesada de Verga 3x3m (CD 15 area)"),
    ("armM12", "M12 Besta Naval Coronha Selada (1d8, 24m)"),
    ("armBotes", "Botes Salva-Vidas E02 nos Turcos (ate 6 pess.)"),
]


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
local PLUGIN_MODULE_ID = "br.com.alenia.embarcacao_naval";
local PLUGIN_VERSION = "1.0";
local PLUGIN_RPK_URL = "https://raw.githubusercontent.com/krleandro/alenia/main/plugins/Alenia_Embarcacao_Naval.rpk";
local BIBLIOTECA_URL = "https://alenia-rpg.onrender.com/14_Mares_Frotas_e_Navegacao.html";
local ESCUDO_URL = "https://alenia-rpg.onrender.com/escudo_mestre.html";

local DialogsMod = nil;
local InternetMod = nil;
local PluginsMod = nil;
pcall(function() DialogsMod = require("dialogs.lua"); end);
pcall(function() InternetMod = require("internet.lua"); end);
pcall(function() PluginsMod = require("plugins.lua"); end);

local recalcularNavio = nil;

local SHIPS_DB = {
    E01 = { id="E01", nome="E01 - Piroga e Canoa Silvana de Vergod", porte="Fluvial/Costeira", preco=35, manut=2, tMin=1, tIdeal=2, tMax=4, carga=0.4, vel=45, manobra=3, def=14, pv=25, le=2, slots=0, slotsDesc="Nenhum", prop="+2 Furtividade aquatica; carregavel por 2 PJs (38 kg); -4 Navegacao em mar aberto." },
    E02 = { id="E02", nome="E02 - Bote Costeiro e Barco a Remo", porte="Fluvial/Costeira", preco=80, manut=5, tMin=1, tIdeal=2, tMax=6, carga=0.8, vel=55, manobra=2, def=13, pv=35, le=3, slots=1, slotsDesc="1 Leve opcional", prop="Icado em turcos de E05+; aceita 1 suporte leve na proa; risco de virar em mar grosso (CD 15)." },
    E03 = { id="E03", nome="E03 - Barcaca Fluvial do Rio Aurelio", porte="Fluvial/Costeira", preco=420, manut=35, tMin=3, tIdeal=5, tMax=10, carga=18, vel=60, manobra=-1, def=10, pv=85, le=5, slots=1, slotsDesc="1 Leve", prop="Fundo chato estavel (zera penalidade de conves instavel em rios); mastro rebativel; -4 em mar aberto." },
    E04 = { id="E04", nome="E04 - Cuter e Falua de Pratico", porte="Costeira Rapida", preco=850, manut=65, tMin=4, tIdeal=7, tMax=12, carga=8, vel=135, manobra=3, def=15, pv=95, le=5, slots=1, slotsDesc="1 Leve", prop="+2 Navegacao em recifes, bancos de areia e canais estreitos; +1 em perseguicao costeira." },
    E05 = { id="E05", nome="E05 - Escuna Costeira Rapida", porte="Media Oceanica", preco=1500, manut=120, tMin=6, tIdeal=12, tMax=18, carga=25, vel=150, manobra=2, def=14, pv=140, le=6, slots=2, slotsDesc="2 (1 Medio + 1 Leve)", prop="+2 Navegacao p/ abrir/fechar distancia com vento lateral; camarote de mapas/cirurgia." },
    E06 = { id="E06", nome="E06 - Corta-Vagas de Yoketsu", porte="Media Oceanica", preco=2200, manut=160, tMin=8, tIdeal=15, tMax=24, carga=30, vel=145, manobra=3, def=15, pv=155, le=6, slots=2, slotsDesc="2 Medios", prop="Anteparas estanques nativas (ignora 1o Rombo na Linha d'Agua); -2 na CD sob tempestade." },
    E07 = { id="E07", nome="E07 - Baleeira Quebra-Gelo Boreal", porte="Media Oceanica", preco=2800, manut=210, tMin=10, tIdeal=18, tMax=26, carga=35, vel=110, manobra=0, def=12, pv=210, le=8, slots=2, slotsDesc="2 Medios (Proa Reforc.)", prop="Proa chapeada nativa (LE 10 vs gelo/rocha); +2 contra frio extremo; +1 acerto em Lanca-Arpao M14." },
    E08 = { id="E08", nome="E08 - Bergantim Corsario de Ravena", porte="Media Oceanica", preco=3400, manut=260, tMin=14, tIdeal=24, tMax=36, carga=40, vel=140, manobra=2, def=14, pv=190, le=7, slots=3, slotsDesc="3 (2 Medios + 1 Abord.)", prop="Mantem 70 km/dia a remo em Calmaria; +2 nos testes de aproximacao para Abordagem." },
    E09 = { id="E09", nome="E09 - Caravela Mercante Oceanica", porte="Pesada/Capitania", preco=4500, manut=310, tMin=12, tIdeal=20, tMax=32, carga=90, vel=120, manobra=0, def=12, pv=240, le=8, slots=3, slotsDesc="3 Medios", prop="Autonomia p/ ate 45 dias; castelo de popa elevado concede meia cobertura (+2 Defesa)." },
    E10 = { id="E10", nome="E10 - Gale de Recife de Corallis", porte="Pesada/Guerra", preco=4500, manut=380, tMin=24, tIdeal=38, tMax=55, carga=35, vel=130, manobra=2, def=14, pv=230, le=8, slots=3, slotsDesc="Esporao M17 + 2 Pesados", prop="Esporao de Bronze M17 integrado (+2 Abalroamento, 6d8 em arrancada); independe do vento; -2 em tempestade." },
    E11 = { id="E11", nome="E11 - Drakkar de Madeira Negra de Kalis", porte="Pesada/Guerra", preco=6800, manut=340, tMin=20, tIdeal=34, tMax=50, carga=45, vel=135, manobra=2, def=14, pv=275, le=10, slots=3, slotsDesc="3 Medios", prop="Madeira Negra nativa (imune a podridão/Verme-de-Mare, LE 10); paveses dão +2 Defesa aos remadores." },
    E12 = { id="E12", nome="E12 - Grande Nau e Galeao Real", porte="Capitania Real", preco=12000, manut=850, tMin=40, tIdeal=65, tMax=110, carga=180, vel=110, manobra=-2, def=10, pv=420, le=12, slots=6, slotsDesc="6 (4 Pesados + 2 Medios)", prop="Castelos ameados impoem -3 a abordantes menores e dao +2 no tiro dos defensores." }
};

local ESTALEIROS_DB = {
    alineus = { nome="Alineus (Corallis)", mult=1.0, nota="Aceita Letras em Cera Azul sem agio; padrao ouro da Liga." },
    merlinport = { nome="Merlinport (Aurora)", mult=1.05, nota="Carvalho do Aurelio; greve em Aeraneas encarece ferragens em +5%." },
    kragstad = { nome="Kragstad & Dobalbek (Kalis)", mult=1.0, nota="Acesso oficial a Madeira Negra naval e calafetagem artica." },
    yoketsu = { nome="Enseada de Yoketsu (Aurora Leste)", mult=1.0, nota="Encaixes flexiveis sem cravos expostos e lemes compensados." },
    syleth = { nome="Syleth & Aeraneas (Norte)", mult=1.0, nota="Especialistas em cascos duplos quebra-gelo e baleeiras." },
    ferrovelho = { nome="O Ferro Velho (Recifes Sul)", mult=0.75, nota="-25% no preco base (casco reformado com pecas de naufragios)." }
};

local AVARIAS_1D6 = {
    [1] = { campo="avVelame", tit="1-2: Velame ou Bancada Atingida", ef="Velocidade reduzida em -25% e -2 em perseguicao ate 1h de reparo." },
    [2] = { campo="avVelame", tit="1-2: Velame ou Bancada Atingida", ef="Velocidade reduzida em -25% e -2 em perseguicao ate 1h de reparo." },
    [3] = { campo="avLeme", tit="3: Leme Travado ou Partido", ef="-4 na Defesa de Manobra e nao muda de faixa voluntariamente ate conserto no Posto 5 (Engenharia CD 16)." },
    [4] = { campo="avIncendio", tit="4: Incendio no Conves", ef="2d6 de dano direto por rodada naval (ignora LE) e -2 nos ataques ate apagar no Posto 5 (CD 14)." },
    [5] = { campo="avRombo", tit="5: Rombo na Linha d'Agua", ef="-2 em Manobra e perde 1d8 PV/minuto ate calafetagem (CD 15; Anteparas de Yoketsu anulam o 1o rombo!)." },
    [6] = { campo="avMastro", tit="6: Queda de Verga ou Mastro", ef="Estilhacos (2d6 no conves, Esquiva CD 14) e velocidade cai pela METADE!" }
};

local EVENTOS_MAR_1D12 = {
    "1 - Calmaria de Chumbo: vento morre por 1d3 dias (navios so a vela caem a 1/4 vel; consumo de agua sobe +50%).",
    "2 - Banco de Coral / Baixio Traicoeiro: exige Olhos na Bruma (Percepcao CD 14) + Navegacao CD 15 ou rasga 3d8 no casco.",
    "3 - Borrasca de Través: ondas varrem o conves (-2 tiro/Acrobacia sem Lobo do Mar; Navegacao CD 15 p/ manter rota).",
    "4 - Cardume de Verme-de-Mare: cascos sem Madeira Negra nem Banho H19 perdem 1 de LE ate limpeza em seco.",
    "5 - Vela Suspeita no Horizonte: batedor corsario de Ravena ou patrulha fiscal aproxima-se na faixa Longa.",
    "6 - Neblina Cerrada de Estuario: visibilidade cai a 15m; encontros comecam direto na faixa Curta!",
    "7 - Mar Limpo e Vento de Feicao: +20 km/dia hoje e moral revigorada na equipagem.",
    "8 - Destrocos a Deriva: barris lacrados ou bote abandonado (direito de 50% de salvamento na Lei dos Recifes).",
    "9 - Bando de Peixes-Voadores / Pesca Farta: Sobrevivencia CD 12 rende +1d4 dias extras de racao fresca p/ a tripulacao.",
    "10 - Tentaculo no Leme (Polvo-de-Quilha): trava o leme a noite ate ser repelido com arpoes ou Cesta de Cal Virgem (M18).",
    "11 - Sinal de Farol Falso na Costa: saqueadores de recife acenderam fogueira em rochedo p/ atrair mercantes!",
    "12 - Avistamento da Manta-Fantasma (X10): pressagio sagrado no Mar dos Corais (+4 Navegacao hoje; proibido arpoar!)."
};

local function num(v, fallback)
    local n = tonumber(v);
    if n == nil then return fallback or 0; end;
    return n;
end;

local function fmtInt(n)
    local i = math.floor((tonumber(n) or 0) + 0.5);
    local sign = "";
    if i < 0 then sign = "-"; i = math.abs(i); end;
    local s = tostring(i);
    local out = s:reverse():gsub("(%d%d%d)", "%1."):reverse():gsub("^%.", "");
    return sign .. out;
end;

local function fmtPP(n)
    local v = math.floor((tonumber(n) or 0) + 0.5);
    local po = v / 10.0;
    if math.abs(po - math.floor(po)) < 0.001 then
        return fmtInt(v) .. " PP (" .. fmtInt(po) .. " PO)";
    end;
    return fmtInt(v) .. " PP (" .. string.format("%.1f", po):gsub("%.", ",") .. " PO)";
end;

local function enviarChatOuMsg(texto)
    if sheet == nil then return; end;
    local mesa = Firecast.getMesaDe(sheet);
    if mesa ~= nil and mesa.activeChat ~= nil then
        mesa.activeChat:enviarMensagem(texto);
    else
        showMessage(texto);
    end;
end;

local function rolarExpressaoChat(expr, titulo, cdAlvo, msgSucesso, msgFalha)
    if sheet == nil then return; end;
    local rolagem = Firecast.interpretarRolagem(expr);
    local mesa = Firecast.getMesaDe(sheet);
    if mesa ~= nil and mesa.activeChat ~= nil then
        mesa.activeChat:rolarDados(rolagem, titulo,
            function(rolado)
                if rolado == nil or cdAlvo == nil or cdAlvo <= 0 then return; end;
                if rolado.resultado >= cdAlvo then
                    if msgSucesso ~= nil and msgSucesso ~= "" then
                        mesa.activeChat:enviarMensagem(msgSucesso .. " (Total " .. tostring(rolado.resultado) .. " vs CD " .. tostring(cdAlvo) .. ")");
                    end;
                else
                    if msgFalha ~= nil and msgFalha ~= "" then
                        mesa.activeChat:enviarMensagem(msgFalha .. " (Total " .. tostring(rolado.resultado) .. " vs CD " .. tostring(cdAlvo) .. ")");
                    end;
                end;
            end);
    else
        rolagem:rolarLocalmente();
        local extra = "";
        if cdAlvo ~= nil and cdAlvo > 0 then
            extra = (rolagem.resultado >= cdAlvo) and ("\n\n" .. (msgSucesso or "SUCESSO!")) or ("\n\n" .. (msgFalha or "FALHA!"));
        end;
        showMessage(titulo .. "\nRolagem (" .. expr .. "): " .. tostring(rolagem.resultado) .. extra);
    end;
end;

local function calcularDadosNavio()
    local cid = tostring(sheet.classeId or "E05");
    local ship = SHIPS_DB[cid] or SHIPS_DB.E05;
    local estKey = tostring(sheet.estaleiroId or "alineus");
    local est = ESTALEIROS_DB[estKey] or ESTALEIROS_DB.alineus;

    local baseHull = math.floor(ship.preco * est.mult + 0.5);
    local hasMadNegra = (cid == "E11") or (sheet.upgMadeiraNegra == true);
    local hullAfterWood = (cid ~= "E11" and sheet.upgMadeiraNegra == true) and (baseHull * 2) or baseHull;

    local upgCost = 0;
    if cid ~= "E07" and sheet.upgQuilhaBronze == true then
        upgCost = upgCost + math.max(60, math.floor(baseHull * 0.15 + 0.5));
    end;
    if sheet.upgVelameDuplo == true then
        upgCost = upgCost + math.max(40, math.floor(baseHull * 0.12 + 0.5));
    end;
    if cid ~= "E06" and sheet.upgAnteparas == true then
        upgCost = upgCost + math.floor(baseHull * 0.20 + 0.5);
    end;
    if sheet.upgPoraoFalso == true then upgCost = upgCost + 150; end;
    if sheet.upgAlcatraoH19 == true then upgCost = upgCost + 45; end;
    if sheet.upgGaveaBlindada == true then upgCost = upgCost + 140; end;
    if sheet.upgCamaraCirurgica == true then upgCost = upgCost + 220; end;

    local qM13 = math.max(0, math.floor(num(sheet.qtd_M13, 0)));
    local qM14 = math.max(0, math.floor(num(sheet.qtd_M14, 0)));
    local qM15 = math.max(0, math.floor(num(sheet.qtd_M15, 0)));
    local qM16 = math.max(0, math.floor(num(sheet.qtd_M16, 0)));
    local qM17 = (cid == "E10") and math.max(1, math.floor(num(sheet.qtd_M17, 1))) or math.max(0, math.floor(num(sheet.qtd_M17, 0)));
    local qM18 = math.max(0, math.floor(num(sheet.qtd_M18, 0)));

    local engCost = qM13 * 180 + qM14 * 320 + qM15 * 550 + qM16 * 220 + ((cid == "E10") and 0 or (qM17 * 450)) + qM18 * 140;
    local slotsUsed = qM13 + qM14 + qM15 + qM16 + ((cid == "E10") and 1 or qM17) + qM18;

    local pvMax = ship.pv;
    local leEff = ship.le;
    if cid ~= "E11" and sheet.upgMadeiraNegra == true then
        pvMax = math.floor(pvMax * 1.25 + 0.5);
        leEff = leEff + 2;
    end;

    local grauPiloto = math.floor(num(sheet.grauPilotoBonus, 0));
    local evasivaBonus = (sheet.manobraEvasivaAtiva == true) and 3 or 0;
    local avLemePen = (sheet.avLeme == true) and 4 or 0;
    local avRomboPen = (sheet.avRombo == true) and 2 or 0;
    local defEff = ship.def + grauPiloto + evasivaBonus - avLemePen - avRomboPen;
    local manobraEff = ship.manobra - avRomboPen;

    local velEff = ship.vel + ((sheet.upgVelameDuplo == true) and 15 or 0);
    if sheet.avVelame == true then velEff = math.floor(velEff * 0.75 + 0.5); end;
    if sheet.avMastro == true then velEff = math.floor(velEff * 0.50 + 0.5); end;

    local cMarinheiros = math.max(0, math.floor(num(sheet.tripMarinheiros, 0)));
    local cArtilheiros = math.max(0, math.floor(num(sheet.tripArtilheiros, 0)));
    local cCarpinteiro = math.max(0, math.floor(num(sheet.tripCarpinteiro, 0)));
    local cPiloto = math.max(0, math.floor(num(sheet.tripPiloto, 0)));
    local cCirurgiao = math.max(0, math.floor(num(sheet.tripCirurgiao, 0)));
    local cPassag = math.max(0, math.floor(num(sheet.tripPassageiros, 0)));

    local tripOperacional = cMarinheiros + cArtilheiros + cCarpinteiro + cPiloto + cCirurgiao;
    local tripTotal = tripOperacional + cPassag;
    if tripOperacional < ship.tMin then
        velEff = math.floor(velEff * 0.50 + 0.5);
    end;

    local manutBase = hasMadNegra and math.floor(ship.manut * 0.85 + 0.5) or ship.manut;
    local folhaAvulsa = (sheet.usarSoldoAvulso == true) and (cMarinheiros * 4 + cArtilheiros * 10 + cCarpinteiro * 15 + cPiloto * 25 + cCirurgiao * 30) or 0;
    local custoMensalTotal = manutBase + folhaAvulsa;

    local totalInvest = hullAfterWood + upgCost + engCost;
    local entradaCeraAzul = math.floor(totalInvest * 0.30 + 0.5);

    local avisos = {};
    if slotsUsed > ship.slots then
        table.insert(avisos, "EXCESSO DE ENGENHOS (" .. tostring(slotsUsed) .. "/" .. tostring(ship.slots) .. " slots)!");
    end;
    if tripOperacional < ship.tMin then
        table.insert(avisos, "ABAIXO DA TRIP. MINIMA (-4 Navegacao e 1/2 velocidade)!");
    elseif tripTotal > ship.tMax then
        table.insert(avisos, "SUPERLOTACAO A BORDO (Exaustao e consumo dobrado)!");
    end;
    if sheet.avIncendio == true then table.insert(avisos, "INCENDIO ATIVO (2d6/min sem LE)!"); end;
    if sheet.avRombo == true then table.insert(avisos, "ROMBO NA LINHA D'AGUA (1d8/min)!"); end;
    if math.floor(num(sheet.diasAguaBiscoito, 15)) <= 2 then table.insert(avisos, "PROVISOES CRITICAS (<= 2 dias)!"); end;

    return {
        ship = ship,
        est = est,
        pvMax = pvMax,
        leEff = leEff,
        defEff = defEff,
        manobraEff = manobraEff,
        velEff = velEff,
        slotsUsed = slotsUsed,
        tripOperacional = tripOperacional,
        tripTotal = tripTotal,
        manutBase = manutBase,
        folhaAvulsa = folhaAvulsa,
        custoMensalTotal = custoMensalTotal,
        totalInvest = totalInvest,
        entradaCeraAzul = entradaCeraAzul,
        hasAnteparas = (cid == "E06") or (sheet.upgAnteparas == true),
        avisos = avisos
    };
end;

recalcularNavio = function()
    if sheet == nil or sheet._calcLock then return; end;
    sheet._calcLock = true;

    local d = calcularDadosNavio();
    local pvAt = math.floor(num(sheet.pvCascoAtual, d.pvMax));
    if pvAt > d.pvMax then pvAt = d.pvMax; sheet.pvCascoAtual = tostring(pvAt); end;

    sheet.pluginVersaoAtual = "v" .. PLUGIN_VERSION;
    sheet.resumoCascoTop = tostring(pvAt) .. " / " .. tostring(d.pvMax) .. " PV (LE " .. tostring(d.leEff) .. ")";
    sheet.resumoDefVelTop = "Def " .. tostring(d.defEff) .. "  |  " .. tostring(d.velEff) .. " km/dia";
    sheet.resumoTripTop = tostring(d.tripTotal) .. " a bordo (Min " .. tostring(d.ship.tMin) .. " / Ideal " .. tostring(d.ship.tIdeal) .. " / Max " .. tostring(d.ship.tMax) .. ")";
    sheet.resumoCustoTop = fmtInt(d.custoMensalTotal) .. " PP/mes";

    sheet.precoTotalTxt = fmtPP(d.totalInvest);
    sheet.hipotecaTxt = "Entrada 30% Cera Azul: " .. fmtPP(d.entradaCeraAzul);
    sheet.cargaUtilTxt = tostring(d.ship.carga):gsub("%.", ",") .. " t  |  Slots: " .. tostring(d.slotsUsed) .. " / " .. tostring(d.ship.slots) .. " (" .. d.ship.slotsDesc .. ")";
    sheet.classePropTxt = "[" .. d.ship.porte .. "] " .. d.ship.prop .. "  |  Estaleiro: " .. d.est.nota;
    sheet.slotsStatusTxt = "Slots Ocupados: " .. tostring(d.slotsUsed) .. " de " .. tostring(d.ship.slots) .. " (" .. d.ship.slotsDesc .. ")";

    if #d.avisos > 0 then
        sheet.alertaNavalTxt = "ALERTA: " .. table.concat(d.avisos, "  •  ");
    else
        sheet.alertaNavalTxt = "Quilha integra, estiva em ordem e tripulacao pronta para zarpar.";
    end;

    -- Calculo ao vivo da Lei dos Recifes (Partilha de Corso)
    local brutoPresa = math.max(0, math.floor(num(sheet.presaBrutaPP, 0)));
    local temCarta = (sheet.temCartaCorso ~= false);
    local quinto = temCarta and math.floor(brutoPresa * 0.20 + 0.5) or 0;
    local liqPresa = brutoPresa - quinto;
    local parteArmador = math.floor(liqPresa * 0.40 + 0.5);
    local monteTrip = liqPresa - parteArmador;
    local nMar = math.max(1, d.tripOperacional);
    local cotaUnit = math.floor(monteTrip / math.max(1, nMar + 4));
    sheet.resumoPartilhaTxt = "Quinto (20%): " .. fmtInt(quinto) .. " PP  |  Casco/Armador (40%): " .. fmtInt(parteArmador) .. " PP  |  Tripulacao (60%): " .. fmtInt(monteTrip) .. " PP (~" .. fmtInt(cotaUnit) .. " PP/cota; PJ Oficial 2x = " .. fmtInt(cotaUnit * 2) .. " PP; Capitao 4x = " .. fmtInt(cotaUnit * 4) .. " PP)";

    sheet._calcLock = false;
end;

local function atualizarVisibilidadeBandeira()
    if sheet == nil then return; end;
    local temImg = (sheet.bandeiraUrl ~= nil) and (tostring(sheet.bandeiraUrl) ~= "");
    if self.lblBandeiraHint ~= nil then
        self.lblBandeiraHint:setVisible(not temImg);
    end;
end;

local function aplicarModeloNavio(tipo)
    if sheet == nil then return; end;
    sheet._calcLock = true;
    local camposZero = {
        "upgMadeiraNegra", "upgQuilhaBronze", "upgVelameDuplo", "upgAnteparas",
        "upgPoraoFalso", "upgAlcatraoH19", "upgGaveaBlindada", "upgCamaraCirurgica",
        "avVelame", "avLeme", "avIncendio", "avRombo", "avMastro", "manobraEvasivaAtiva"
    };
    for i = 1, #camposZero do sheet[camposZero[i]] = false; end;
    sheet.qtd_M13 = "0"; sheet.qtd_M14 = "0"; sheet.qtd_M15 = "0"; sheet.qtd_M16 = "0"; sheet.qtd_M17 = "0"; sheet.qtd_M18 = "0";

    if tipo == "escuna" then
        sheet.nomeNavio = "Vento de Litore";
        sheet.classeId = "E05";
        sheet.estaleiroId = "alineus";
        sheet.capitaoNome = "Capita Benetta Coral";
        sheet.portoRegistro = "Alineus (L09 - Corallis)";
        sheet.grauPilotoBonus = "2";
        sheet.upgVelameDuplo = true;
        sheet.upgAlcatraoH19 = true;
        sheet.qtd_M13 = "1"; sheet.qtd_M14 = "1";
        sheet.mun_M13 = "20"; sheet.mun_M14 = "6";
        sheet.armM02 = "6"; sheet.armM06 = "4"; sheet.armM12 = "6"; sheet.armBotes = "1";
        sheet.tripMarinheiros = "9"; sheet.tripArtilheiros = "2"; sheet.tripCarpinteiro = "1"; sheet.tripPiloto = "1"; sheet.tripCirurgiao = "0"; sheet.tripPassageiros = "4";
        sheet.pvCascoAtual = "140";
        sheet.diasAguaBiscoito = "21";
        sheet.cofreBordoPP = "350";
    elseif tipo == "bergantim" then
        sheet.nomeNavio = "Garra de Ravena";
        sheet.classeId = "E08";
        sheet.estaleiroId = "ferrovelho";
        sheet.capitaoNome = "Capitao Sandro dei Coralli";
        sheet.portoRegistro = "O Ferro Velho / Ravena";
        sheet.grauPilotoBonus = "2";
        sheet.upgPoraoFalso = true;
        sheet.qtd_M14 = "1"; sheet.qtd_M16 = "1"; sheet.qtd_M18 = "1";
        sheet.mun_M14 = "8"; sheet.mun_M18 = "10";
        sheet.armM02 = "12"; sheet.armM07 = "6"; sheet.armM08 = "2"; sheet.armM12 = "10"; sheet.armBotes = "2";
        sheet.tripMarinheiros = "18"; sheet.tripArtilheiros = "4"; sheet.tripCarpinteiro = "1"; sheet.tripPiloto = "1"; sheet.tripCirurgiao = "1"; sheet.tripPassageiros = "5";
        sheet.pvCascoAtual = "190";
        sheet.diasAguaBiscoito = "28";
        sheet.cofreBordoPP = "620";
    elseif tipo == "caravela" then
        sheet.nomeNavio = "Estrela de Biemont";
        sheet.classeId = "E09";
        sheet.estaleiroId = "alineus";
        sheet.capitaoNome = "Mestre-Piloto Loreo Falcenzo";
        sheet.portoRegistro = "Biemont (L12 - Corallis)";
        sheet.grauPilotoBonus = "2";
        sheet.upgAnteparas = true;
        sheet.upgCamaraCirurgica = true;
        sheet.qtd_M13 = "2"; sheet.qtd_M15 = "1";
        sheet.mun_M13 = "30"; sheet.mun_M15 = "15";
        sheet.armM02 = "8"; sheet.armM04 = "6"; sheet.armM12 = "8"; sheet.armBotes = "2";
        sheet.tripMarinheiros = "15"; sheet.tripArtilheiros = "3"; sheet.tripCarpinteiro = "1"; sheet.tripPiloto = "1"; sheet.tripCirurgiao = "1"; sheet.tripPassageiros = "6";
        sheet.pvCascoAtual = "240";
        sheet.diasAguaBiscoito = "45";
        sheet.cofreBordoPP = "1200";
    elseif tipo == "drakkar" then
        sheet.nomeNavio = "Corvo de Kragstad";
        sheet.classeId = "E11";
        sheet.estaleiroId = "kragstad";
        sheet.capitaoNome = "Jarl Haksten von Kragstad";
        sheet.portoRegistro = "Kragstad (L19 - Kalis)";
        sheet.grauPilotoBonus = "2";
        sheet.upgQuilhaBronze = true;
        sheet.qtd_M14 = "2"; sheet.qtd_M17 = "1";
        sheet.mun_M14 = "10";
        sheet.armM02 = "16"; sheet.armM03 = "6"; sheet.armM07 = "6"; sheet.armM12 = "12"; sheet.armBotes = "1";
        sheet.tripMarinheiros = "28"; sheet.tripArtilheiros = "4"; sheet.tripCarpinteiro = "1"; sheet.tripPiloto = "1"; sheet.tripCirurgiao = "0"; sheet.tripPassageiros = "6";
        sheet.pvCascoAtual = "275";
        sheet.diasAguaBiscoito = "20";
        sheet.cofreBordoPP = "800";
    elseif tipo == "zerar" then
        sheet.classeId = "E05";
        sheet.tripMarinheiros = "6"; sheet.tripArtilheiros = "0"; sheet.tripCarpinteiro = "0"; sheet.tripPiloto = "0"; sheet.tripCirurgiao = "0"; sheet.tripPassageiros = "0";
        sheet.pvCascoAtual = "140";
    end;
    sheet._calcLock = false;
    recalcularNavio();
end;

local function anunciarCartaQuilha()
    if sheet == nil then return; end;
    local d = calcularDadosNavio();
    local nome = tostring(sheet.nomeNavio or "Embarcacao Sem Nome");
    local cap = tostring(sheet.capitaoNome or "Sem Capitao");
    local pvAt = tostring(sheet.pvCascoAtual or d.pvMax);
    enviarChatOuMsg(
        "⚓ [CARTA DE QUILHA — " .. nome .. "] Classe: " .. d.ship.nome ..
        " | Capitao: " .. cap .. " | Casco: " .. pvAt .. "/" .. tostring(d.pvMax) .. " PV (LE " .. tostring(d.leEff) .. ")" ..
        " | Defesa de Manobra: " .. tostring(d.defEff) .. " | Velocidade: " .. tostring(d.velEff) .. " km/dia" ..
        " |Carga: " .. tostring(d.ship.carga) .. " t | Tripulacao: " .. tostring(d.tripTotal) .. " | Manutencao: " .. fmtInt(d.custoMensalTotal) .. " PP/mes."
    );
end;

local function dispararEngenho(cod)
    if sheet == nil then return; end;
    local nome = tostring(sheet.nomeNavio or "Navio");
    local d = calcularDadosNavio();
    local modArt = math.floor(num(sheet.modArtilheiroNaval, 5));
    local penInc = (sheet.avIncendio == true) and -2 or 0;
    local totMod = modArt + penInc;
    local sign = (totMod >= 0) and (" + " .. tostring(totMod)) or (" - " .. tostring(math.abs(totMod)));

    if cod == "M17" then
        local modTimao = math.floor(num(sheet.modPostoTimao, 6)) + d.manobraEff + ((d.ship.id == "E10") and 2 or 0);
        local sTim = (modTimao >= 0) and (" + " .. tostring(modTimao)) or (" - " .. tostring(math.abs(modTimao)));
        local danoEsp = (d.ship.id == "E10") and "6d8" or "4d8";
        rolarExpressaoChat("1d20" .. sTim, "⚓ [" .. nome .. "] Abalroamento c/ Esporao de Bronze (M17 — Teste Oposto de Navegacao)", 0, "", "");
        rolarExpressaoChat(danoEsp, "💥 [" .. nome .. "] Dano Estrutural do Esporao na Linha d'Agua (Ignora METADE do LE do alvo!)", 0, "", "");
        return;
    elseif cod == "M16" then
        rolarExpressaoChat("1d20" .. sign, "🪝 [" .. nome .. "] Cravar Ponte Corvo de Ferro (M16 — CD 13 em Costado)", 13,
            "✅ CORVO DE FERRO CRAVADO! Causa 2d6 estrutural (ignora LE) e trava os dois navios (4 PJs/rodada atravessam sem teste)!",
            "⚠️ O aguilhao resvalou na amurada inimiga!");
        return;
    elseif cod == "M18" then
        local tipoM18 = tostring(sheet.tipoCargaM18 or "alcatrao");
        local qm = math.max(0, math.floor(num(sheet.mun_M18, 0)));
        if qm > 0 then sheet.mun_M18 = tostring(qm - 1); end;
        if tipoM18 == "cal" then
            enviarChatOuMsg("☁️ [" .. nome .. " • M18 Cesta de Cal Virgem] Nuvem caustica de 4,5m na faixa Curta/Costado! Alvos testam CON CD 15 ou ficam Ofuscados/Sufocados (-3 ataques, Percepcao e Navegacao por 2 rodadas; obriga Polvo-de-Quilha/Verme a largar o casco)!");
        else
            rolarExpressaoChat("2d6", "🔥 [" .. nome .. " • M18 Jato/Pote de Alcatrao Ardente] Secao 3x3m (Esquiva CD 14 reduz a metade) + Inicia INCENDIO NO CONVES (2d6/rodada naval ignorando LE)!", 0, "", "");
        end;
        return;
    end;

    local campoMun = "mun_" .. cod;
    local munAtual = math.max(0, math.floor(num(sheet[campoMun], 0)));
    if munAtual > 0 then sheet[campoMun] = tostring(munAtual - 1); end;

    local danoExpr = "2d8";
    local descExtra = "";
    if cod == "M13" then
        danoExpr = "2d8";
        descExtra = "Escorpiao Giratorio (19-20/x2, ate 90m; ignora 4 LE em velame/leme)";
    elseif cod == "M14" then
        danoExpr = "3d8";
        descExtra = "Lanca-Arpao de Catraca (20/x3, ate 45m; aplica FISGADA NAVAL travando navio/monstro!)";
    elseif cod == "M15" then
        local munTipo = tostring(sheet.tipoMunicaoM15 or "perfurante");
        if munTipo == "velame" then
            danoExpr = "3d8";
            descExtra = "Balista Pesada — Dardo Corta-Velame (-25% velocidade no alvo!)";
        elseif munTipo == "fogo" then
            danoExpr = "2d8";
            descExtra = "Balista Pesada — Dardo Incendiario (inicia Incendio 2d6/min ignorando LE!)";
        else
            danoExpr = "4d8";
            descExtra = "Balista Pesada — Dardo Perfurante (ate 180m; ignora 4 pontos do LE do alvo!)";
        end;
    end;

    local mesa = Firecast.getMesaDe(sheet);
    local rolAtk = Firecast.interpretarRolagem("1d20" .. sign);
    local rolDano = Firecast.interpretarRolagem(danoExpr);
    if mesa ~= nil and mesa.activeChat ~= nil then
        mesa.activeChat:rolarDados(rolAtk, "🎯 [" .. nome .. "] Ataque: " .. descExtra,
            function(r1)
                mesa.activeChat:rolarDados(rolDano, "💥 [" .. nome .. "] Dano de " .. cod .. " (" .. danoExpr .. ")");
            end);
    else
        rolAtk:rolarLocalmente();
        rolDano:rolarLocalmente();
        showMessage("[" .. nome .. "] " .. descExtra .. "\nAtaque: " .. tostring(rolAtk.resultado) .. "\nDano (" .. danoExpr .. "): " .. tostring(rolDano.resultado));
    end;
end;

local function rolarIniciativaNaval()
    if sheet == nil then return; end;
    local d = calcularDadosNavio();
    local nome = tostring(sheet.nomeNavio or "Navio");
    local modNav = math.floor(num(sheet.modPostoTimao, 5)) + d.manobraEff;
    local sign = (modNav >= 0) and (" + " .. tostring(modNav)) or (" - " .. tostring(math.abs(modNav)));
    rolarExpressaoChat("1d20" .. sign, "⛵ [" .. nome .. "] Iniciativa Naval (Navegacao + Manobra " .. tostring(d.manobraEff) .. ")", 0, "", "");
end;

local function rolarAvariaCritica()
    if sheet == nil then return; end;
    local d = calcularDadosNavio();
    local nome = tostring(sheet.nomeNavio or "Navio");
    local rol = Firecast.interpretarRolagem("1d6");
    local titulo = "💥 [" .. nome .. "] Tabela de Avaria Critica no Casco (1d6 — Tomo XIV)";
    local function aplicarAv(v)
        local k = math.max(1, math.min(6, v));
        local av = AVARIAS_1D6[k];
        if k == 5 and d.hasAnteparas and sheet.anteparasUsada ~= true then
            sheet.anteparasUsada = true;
            return av.tit .. " -> ANULADO pelas Anteparas Estanques de Yoketsu (1o rombo isolado)!";
        end;
        sheet[av.campo] = true;
        recalcularNavio();
        return av.tit .. " — " .. av.ef;
    end;
    local mesa = Firecast.getMesaDe(sheet);
    if mesa ~= nil and mesa.activeChat ~= nil then
        mesa.activeChat:rolarDados(rol, titulo,
            function(rolado)
                if rolado == nil then return; end;
                local msg = aplicarAv(rolado.resultado);
                mesa.activeChat:enviarMensagem("🚨 [" .. nome .. " • AVARIA CRITICA] " .. msg);
            end);
    else
        rol:rolarLocalmente();
        local msg = aplicarAv(rol.resultado);
        showMessage(titulo .. "\n\n" .. msg);
    end;
end;

local function aplicarImpactoCasco()
    if sheet == nil then return; end;
    local d = calcularDadosNavio();
    local nome = tostring(sheet.nomeNavio or "Navio");
    local bruto = math.max(0, math.floor(num(sheet.danoBrutoRecebido, 0)));
    if bruto <= 0 then return; end;

    local modoLE = tostring(sheet.modoDescontoLE or "normal");
    local leAplicado = d.leEff;
    if modoLE == "ignora_tudo" then
        leAplicado = 0;
    elseif modoLE == "ignora_4" then
        leAplicado = math.max(0, d.leEff - 4);
    elseif modoLE == "ignora_metade" then
        leAplicado = math.floor(d.leEff / 2);
    end;

    local pvAntes = math.floor(num(sheet.pvCascoAtual, d.pvMax));
    if bruto <= leAplicado then
        enviarChatOuMsg("🛡️ [" .. nome .. "] Impacto de " .. tostring(bruto) .. " absorvido pelo Limiar Estrutural (LE " .. tostring(leAplicado) .. ") — apenas farpas na amurada!");
        return;
    end;

    local danoReal = bruto - leAplicado;
    local pvDepois = math.max(0, pvAntes - danoReal);
    sheet.pvCascoAtual = tostring(pvDepois);
    recalcularNavio();

    local gatilhos = {};
    if danoReal >= 25 then table.insert(gatilhos, "25+ dano real num unico impacto"); end;
    if pvAntes >= (d.pvMax / 2) and pvDepois < (d.pvMax / 2) then table.insert(gatilhos, "Casco caiu abaixo de 50%"); end;
    if pvDepois == 0 then table.insert(gatilhos, "0 PV — CASCO CONDENADO (afunda em 1d6+1 min)"); end;

    local alertaCrit = (#gatilhos > 0) and (" | 🚨 GATILHO DE AVARIA CRITICA (" .. table.concat(gatilhos, "; ") .. ") — Role 1d6!") or "";
    enviarChatOuMsg(
        "💥 [" .. nome .. "] Sofreu " .. tostring(bruto) .. " bruto (-" .. tostring(leAplicado) .. " LE) = -" .. tostring(danoReal) ..
        " PV reais! Casco: " .. tostring(pvAntes) .. " -> " .. tostring(pvDepois) .. " / " .. tostring(d.pvMax) .. " PV" .. alertaCrit
    );
end;

local function rolarPostoConves(posto)
    if sheet == nil then return; end;
    local nome = tostring(sheet.nomeNavio or "Navio");
    local d = calcularDadosNavio();
    local penInc = (sheet.avIncendio == true) and -2 or 0;

    if posto == 1 then
        local m = math.floor(num(sheet.modPostoComando, 5)) + penInc;
        local s = (m >= 0) and (" + " .. tostring(m)) or (" - " .. tostring(math.abs(m)));
        rolarExpressaoChat("1d20" .. s, "📣 [" .. nome .. " • Posto 1 Comando] Ordem de Conves (Persuasao/Tatica CD 14)", 14,
            "✅ ORDEM DE CONVES! Concede +2 aos testes de ate 2 outros postos nesta rodada naval!",
            "⚠️ A voz se perdeu no estrondo das vagas.");
    elseif posto == 2 then
        local m = math.floor(num(sheet.modPostoTimao, 6)) + d.manobraEff + penInc;
        local s = (m >= 0) and (" + " .. tostring(m)) or (" - " .. tostring(math.abs(m)));
        local acaoTimao = tostring(sheet.acaoTimaoSel or "barlavento");
        if acaoTimao == "evasiva" then
            rolarExpressaoChat("1d20" .. s, "☸️ [" .. nome .. " • Posto 2 Timao] Manobra Evasiva (Navegacao CD 15)", 15,
                "✅ MANOBRA EVASIVA! Ative +3 na Defesa de Manobra ate a proxima rodada!",
                "⚠️ A embarcacao nao respondeu a tempo.");
        else
            rolarExpressaoChat("1d20" .. s, "☸️ [" .. nome .. " • Posto 2 Timao] Ganhar Barlavento / Mudar Faixa (Teste Oposto)", 0, "", "");
        end;
    elseif posto == 3 then
        local m = math.floor(num(sheet.modArtilheiroNaval, 5)) + penInc;
        local s = (m >= 0) and (" + " .. tostring(m)) or (" - " .. tostring(math.abs(m)));
        rolarExpressaoChat("1d20" .. s, "⛓️ [" .. nome .. " • Posto 3 Guincho M14] Tracionar Alvo Fisgado p/ Costado (Teste Oposto)", 0, "", "");
    elseif posto == 4 then
        local m = math.floor(num(sheet.modPostoGavea, 5)) + penInc;
        local s = (m >= 0) and (" + " .. tostring(m)) or (" - " .. tostring(math.abs(m)));
        rolarExpressaoChat("1d20" .. s, "🔭 [" .. nome .. " • Posto 4 Gavea] Olhos na Bruma & Vigia de Recifes (Percepcao CD 14)", 14,
            "✅ VIGIA ALERTA! Evita surpresa/recifes submersos e concede +2 ao Timao nesta rodada!",
            "⚠️ Bruma e espuma encobrem os baixios.");
    elseif posto == 5 then
        local m = math.floor(num(sheet.modPostoReparo, 5)) + penInc;
        local s = (m >= 0) and (" + " .. tostring(m)) or (" - " .. tostring(math.abs(m)));
        local modInt = math.floor(num(sheet.modIntCarpinteiro, 2));
        local sInt = (modInt >= 0) and (" + " .. tostring(modInt)) or (" - " .. tostring(math.abs(modInt)));
        local mesa = Firecast.getMesaDe(sheet);
        local rolTeste = Firecast.interpretarRolagem("1d20" .. s);
        local rolCura = Firecast.interpretarRolagem("2d6" .. sInt);
        if mesa ~= nil and mesa.activeChat ~= nil then
            mesa.activeChat:rolarDados(rolTeste, "🔨 [" .. nome .. " • Posto 5 Controle de Avarias] Calafetagem / Combate a Incendio (CD 14)",
                function(r1)
                    if r1 ~= nil and r1.resultado >= 14 then
                        if sheet.avIncendio == true then
                            sheet.avIncendio = false;
                            recalcularNavio();
                            mesa.activeChat:enviarMensagem("🧯 [" .. nome .. "] Incendio no conves debelado pela equipagem!");
                        else
                            mesa.activeChat:rolarDados(rolCura, "🪵 [" .. nome .. "] Reparo de Emergencia no Casco (2d6" .. sInt .. ")",
                                function(r2)
                                    if r2 == nil then return; end;
                                    local pvAt = math.floor(num(sheet.pvCascoAtual, d.pvMax));
                                    local novo = math.min(d.pvMax, pvAt + math.max(1, r2.resultado));
                                    sheet.pvCascoAtual = tostring(novo);
                                    recalcularNavio();
                                    mesa.activeChat:enviarMensagem("✅ [" .. nome .. "] Casco calafetado: " .. tostring(pvAt) .. " -> " .. tostring(novo) .. " PV!");
                                end);
                        end;
                    else
                        mesa.activeChat:enviarMensagem("⚠️ [" .. nome .. "] A agua salgada impediu a vedacao nesta rodada!");
                    end;
                end);
        else
            rolTeste:rolarLocalmente();
            if rolTeste.resultado >= 14 then
                if sheet.avIncendio == true then
                    sheet.avIncendio = false;
                    recalcularNavio();
                    showMessage("Incendio apagado com sucesso (rolou " .. tostring(rolTeste.resultado) .. ")!");
                else
                    rolCura:rolarLocalmente();
                    local pvAt = math.floor(num(sheet.pvCascoAtual, d.pvMax));
                    local novo = math.min(d.pvMax, pvAt + math.max(1, rolCura.resultado));
                    sheet.pvCascoAtual = tostring(novo);
                    recalcularNavio();
                    showMessage("Reparo concluido: +" .. tostring(rolCura.resultado) .. " PV (" .. tostring(pvAt) .. " -> " .. tostring(novo) .. " PV)!");
                end;
            else
                showMessage("Falha no Controle de Avarias (" .. tostring(rolTeste.resultado) .. " vs CD 14).");
            end;
        end;
    end;
end;

local function avancarDiaTravessia()
    if sheet == nil then return; end;
    local d = calcularDadosNavio();
    local nome = tostring(sheet.nomeNavio or "Navio");
    local dias = math.max(0, math.floor(num(sheet.diasAguaBiscoito, 0)));
    local consumo = (d.tripTotal > d.ship.tMax) and 2 or 1;
    local rest = math.max(0, dias - consumo);
    sheet.diasAguaBiscoito = tostring(rest);
    recalcularNavio();
    local alerta = (rest == 0) and " 🚨 AGUA E BISCOITO ESGOTADOS (Exaustao diaria a bordo)!" or "";
    enviarChatOuMsg("🧭 [DIARIO DE SINGRADURA — " .. nome .. "] Avancou ~" .. tostring(d.velEff) .. " km no dia | Provisoes restantes: " .. tostring(rest) .. " dias." .. alerta);
end;

local function rolarEventoMaritimo()
    if sheet == nil then return; end;
    local nome = tostring(sheet.nomeNavio or "Navio");
    local rol = Firecast.interpretarRolagem("1d12");
    local titulo = "🌊 [" .. nome .. "] Evento de Travessia Maritima (1d12 — Tomo XIV)";
    local mesa = Firecast.getMesaDe(sheet);
    if mesa ~= nil and mesa.activeChat ~= nil then
        mesa.activeChat:rolarDados(rol, titulo,
            function(rolado)
                if rolado == nil then return; end;
                local k = math.max(1, math.min(12, rolado.resultado));
                local txt = EVENTOS_MAR_1D12[k];
                sheet.ultimoEventoNaval = txt;
                mesa.activeChat:enviarMensagem("🌊 [" .. nome .. "] " .. txt);
            end);
    else
        rol:rolarLocalmente();
        local k = math.max(1, math.min(12, rol.resultado));
        sheet.ultimoEventoNaval = EVENTOS_MAR_1D12[k];
        showMessage(titulo .. "\n\n" .. EVENTOS_MAR_1D12[k]);
    end;
end;

local function virarMesNaval()
    if sheet == nil then return; end;
    local d = calcularDadosNavio();
    local nome = tostring(sheet.nomeNavio or "Navio");
    local cofreAnt = math.floor(num(sheet.cofreBordoPP, 0));
    local novo = cofreAnt - d.custoMensalTotal;
    local aviso = "";
    if novo < 0 then
        novo = 0;
        aviso = " ⚠️ COFRE DE BORDO INSUFICIENTE (risco de motim ou penhora portuaria)!";
    end;
    sheet.cofreBordoPP = tostring(novo);
    recalcularNavio();
    enviarChatOuMsg("📅 [DESPESA MENSAL NAVAL — " .. nome .. "] Calafetagem & Soldos: -" .. fmtPP(d.custoMensalTotal) .. " | Cofre de Bordo: " .. fmtPP(cofreAnt) .. " -> " .. fmtPP(novo) .. "." .. aviso);
end;

local function anunciarPartilhaCorso()
    if sheet == nil then return; end;
    recalcularNavio();
    local nome = tostring(sheet.nomeNavio or "Navio");
    local bruto = math.max(0, math.floor(num(sheet.presaBrutaPP, 0)));
    enviarChatOuMsg("⚖️ [LEI DOS RECIFES — PARTILHA DE PRESA DE " .. nome .. "] Presa Bruta: " .. fmtPP(bruto) .. " => " .. tostring(sheet.resumoPartilhaTxt or ""));
end;

local function abrirLinkExterno(url)
    local guiOk = false;
    pcall(function() GUI.openInBrowser(url); guiOk = true; end);
    if not guiOk then showMessage("Acesse no navegador:\n" .. url); end;
end;

local function verificarEAtualizarPlugin(forcar)
    if sheet == nil then return; end;
    if InternetMod == nil or PluginsMod == nil then
        sheet.statusAtualizacao = "Disponivel dentro do aplicativo Firecast conectado.";
        showMessage("Abra a ficha dentro do Firecast para usar o atualizador automatico.\nLink direto: " .. PLUGIN_RPK_URL);
        return;
    end;
    sheet.statusAtualizacao = "Baixando pacote oficial Alenia_Embarcacao_Naval.rpk...";
    InternetMod.download(PLUGIN_RPK_URL,
        function(stream, contentType)
            if stream ~= nil then
                local ok = PluginsMod.installPlugin(stream, true);
                sheet.statusAtualizacao = ok and "Plugin naval atualizado com sucesso!" or "Pacote baixado; confirme a instalacao no Firecast.";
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

    ship_pairs = [
        ("E01", "E01 - Piroga Silvana de Vergod (35 PP | 25 PV, LE 2, Def 14 | 0,4 t)"),
        ("E02", "E02 - Bote Costeiro e a Remo (80 PP | 35 PV, LE 3, Def 13 | 0,8 t)"),
        ("E03", "E03 - Barcaca Fluvial do Aurelio (420 PP | 85 PV, LE 5, Def 10 | 18 t)"),
        ("E04", "E04 - Cuter e Falua de Pratico (850 PP | 95 PV, LE 5, Def 15 | 8 t)"),
        ("E05", "E05 - Escuna Costeira Rapida (1.500 PP | 140 PV, LE 6, Def 14 | 25 t)"),
        ("E06", "E06 - Corta-Vagas de Yoketsu (2.200 PP | 155 PV, LE 6, Def 15 | 30 t)"),
        ("E07", "E07 - Baleeira Quebra-Gelo Boreal (2.800 PP | 210 PV, LE 8, Def 12 | 35 t)"),
        ("E08", "E08 - Bergantim Corsario de Ravena (3.400 PP | 190 PV, LE 7, Def 14 | 40 t)"),
        ("E09", "E09 - Caravela Mercante Oceanica (4.500 PP | 240 PV, LE 8, Def 12 | 90 t)"),
        ("E10", "E10 - Gale de Recife de Corallis (4.500 PP | 230 PV, LE 8, Def 14 | 35 t)"),
        ("E11", "E11 - Drakkar de Madeira Negra Kalis (6.800 PP | 275 PV, LE 10, Def 14 | 45 t)"),
        ("E12", "E12 - Grande Nau e Galeao Real (12.000 PP | 420 PV, LE 12, Def 10 | 180 t)"),
    ]
    ship_vals = lua_items_str([p[0] for p in ship_pairs])
    ship_items = lua_items_str([p[1] for p in ship_pairs])

    est_pairs = [
        ("alineus", "Alineus (Corallis — Padrao Liga / Cera Azul)"),
        ("merlinport", "Merlinport (Aurora — Carvalho do Aurelio, +5% ferro)"),
        ("kragstad", "Kragstad & Dobalbek (Kalis — Madeira Negra)"),
        ("yoketsu", "Enseada de Yoketsu (Encaixes Flexiveis)"),
        ("syleth", "Syleth & Aeraneas (Quebra-Gelo Boreal)"),
        ("ferrovelho", "O Ferro Velho (-25% Casco Reformado de Naufragios)"),
    ]
    est_vals = lua_items_str([p[0] for p in est_pairs])
    est_items = lua_items_str([p[1] for p in est_pairs])

    piloto_vals = "{'0', '2', '4'}"
    piloto_items = "{'Timoneiro Destreinado/Treinado (+0 Def)', 'Piloto Especialista (+2 Defesa Manobra)', 'Piloto Mestre (+4 Defesa Manobra)'}"

    faixa_vals = "{'Longa (90-180m)', 'Media (30-90m)', 'Curta (9-30m)', 'Costado / Abordagem (0-9m)'}"
    le_modo_vals = "{'normal', 'ignora_4', 'ignora_metade', 'ignora_tudo'}"
    le_modo_items = "{'Descontar LE Total do Casco', 'Ignorar 4 pts de LE (Balista M15 / Escorpiao)', 'Ignorar Metade do LE (Esporao M17)', 'Ignorar Todo o LE (Fogo / Corvo M16)'}"

    # Build Upgrades checkboxes XML (Tab 1)
    upg_xml = []
    for idx, (ufield, ulbl) in enumerate(UPGRADES_UI):
        col = idx % 2
        row = idx // 2
        x = 14 if col == 0 else 522
        y = 38 + row * 32
        upg_xml.append(
            f'                            <checkBox left="{x}" top="{y}" width="500" height="28" field="{ufield}" text="{xml_attr(ulbl)}" fontColor="{TEXT_MAIN}" fontSize="11"/>'
        )

    # Build Deck Engines rows XML (Tab 2)
    eng_xml = []
    for idx, (ecod, etit, edesc) in enumerate(ENGINES_UI):
        y = 66 + idx * 66
        extra_ctrl = ""
        if ecod == "M15":
            extra_ctrl = (
                f'<comboBox left="536" top="{y + 16}" width="172" height="28" field="tipoMunicaoM15" '
                f'items="{xml_attr(lua_items_str(["Dardo Perfurante (4d8)", "Corta-Velame (-25%)", "Alcatrao Fogo (2d8)"]))}" '
                f'values="{xml_attr(lua_items_str(["perfurante", "velame", "fogo"]))}" fontSize="11"/>'
            )
        elif ecod == "M18":
            extra_ctrl = (
                f'<comboBox left="536" top="{y + 16}" width="172" height="28" field="tipoCargaM18" '
                f'items="{xml_attr(lua_items_str(["Alcatrao Ardente (2d6)", "Cal Virgem (CD 15)"]))}" '
                f'values="{xml_attr(lua_items_str(["alcatrao", "cal"]))}" fontSize="11"/>'
            )
        mun_ctrl = ""
        if ecod in ("M13", "M14", "M15", "M18"):
            mun_ctrl = (
                f'<label left="716" top="{y + 18}" width="38" height="24" text="Mun:" fontColor="{TEXT_MUTED}" fontSize="11"/>'
                f'<edit left="752" top="{y + 16}" width="48" height="28" field="mun_{ecod}" type="number" horzTextAlign="center" fontSize="12"/>'
            )
        eng_xml.append(f"""
                        <rectangle left="6" top="{y}" width="1036" height="60" color="{BG_CARD}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="5" yradius="5">
                            <label left="12" top="7" width="430" height="20" text="{xml_attr(etit)}" fontColor="{TEXT_GOLD}" fontSize="12" fontStyle="bold"/>
                            <label left="12" top="29" width="516" height="22" text="{xml_attr(edesc)}" fontColor="{TEXT_MUTED}" fontSize="11"/>
                            <label left="446" top="18" width="34" height="24" text="Qtd:" fontColor="{TEXT_MUTED}" fontSize="11"/>
                            <edit left="480" top="16" width="46" height="28" field="qtd_{ecod}" type="number" horzTextAlign="center" fontSize="13"/>
                            {extra_ctrl}
                            {mun_ctrl}
                            <button left="812" top="12" width="212" height="36" text="Disparar {ecod} no Chat" fontSize="12">
                                <event name="onClick"><![CDATA[dispararEngenho("{ecod}");]]></event>
                            </button>
                        </rectangle>""")

    # Build Armory items XML (Tab 2 bottom)
    arm_xml = []
    for idx, (afield, albl) in enumerate(ARMORY_UI):
        col = idx % 2
        row = idx // 2
        x = 14 if col == 0 else 524
        y = 40 + row * 36
        arm_xml.append(
            f'                            <label left="{x}" top="{y + 4}" width="390" height="24" text="{xml_attr(albl)}" fontColor="{TEXT_MAIN}" fontSize="12"/>'
            f'                            <edit left="{x + 400}" top="{y}" width="64" height="28" field="{afield}" type="number" horzTextAlign="center" fontSize="13"/>'
        )

    def_fields = [
        "nomeNavio", "classeId", "estaleiroId", "capitaoNome", "portoRegistro", "grauPilotoBonus",
        "pvCascoAtual", "cofreBordoPP", "diasAguaBiscoito", "usarSoldoAvulso",
        "upgMadeiraNegra", "upgQuilhaBronze", "upgVelameDuplo", "upgAnteparas",
        "upgPoraoFalso", "upgAlcatraoH19", "upgGaveaBlindada", "upgCamaraCirurgica",
        "qtd_M13", "qtd_M14", "qtd_M15", "qtd_M16", "qtd_M17", "qtd_M18",
        "mun_M13", "mun_M14", "mun_M15", "mun_M18", "tipoMunicaoM15", "tipoCargaM18",
        "modArtilheiroNaval", "faixaNavalAtual", "danoBrutoRecebido", "modoDescontoLE",
        "manobraEvasivaAtiva", "avVelame", "avLeme", "avIncendio", "avRombo", "avMastro",
        "modPostoComando", "modPostoTimao", "acaoTimaoSel", "modPostoGavea", "modPostoReparo", "modIntCarpinteiro",
        "tripMarinheiros", "tripArtilheiros", "tripCarpinteiro", "tripPiloto", "tripCirurgiao", "tripPassageiros",
        "presaBrutaPP", "temCartaCorso", "statusAtualizacao", "pluginVersaoAtual",
        "armM02", "armM03", "armM04", "armM06", "armM07", "armM08", "armM12", "armBotes",
    ]
    def_values = [
        "Vento de Litore", "E05", "alineus", "Capita Benetta Coral", "Alineus (Corallis)", "2",
        "140", "350", "21", "false",
        "false", "false", "true", "false",
        "false", "true", "false", "false",
        "1", "1", "0", "0", "0", "0",
        "20", "6", "10", "6", "perfurante", "alcatrao",
        "5", "Media (30-90m)", "18", "normal",
        "false", "false", "false", "false", "false", "false",
        "5", "6", "barlavento", "5", "5", "2",
        "9", "2", "1", "1", "0", "2",
        "1000", "true", "Clique no botao acima para consultar o repositorio oficial.", "v1.0",
        "6", "2", "4", "4", "0", "1", "6", "1",
    ]

    recalc_fields = [
        "classeId", "estaleiroId", "grauPilotoBonus", "pvCascoAtual", "diasAguaBiscoito", "usarSoldoAvulso",
        "upgMadeiraNegra", "upgQuilhaBronze", "upgVelameDuplo", "upgAnteparas",
        "upgPoraoFalso", "upgAlcatraoH19", "upgGaveaBlindada", "upgCamaraCirurgica",
        "qtd_M13", "qtd_M14", "qtd_M15", "qtd_M16", "qtd_M17", "qtd_M18",
        "manobraEvasivaAtiva", "avVelame", "avLeme", "avIncendio", "avRombo", "avMastro",
        "tripMarinheiros", "tripArtilheiros", "tripCarpinteiro", "tripPiloto", "tripCirurgiao", "tripPassageiros",
        "presaBrutaPP", "temCartaCorso",
    ]

    lua_code = build_lua_script()

    lfm = f'''<?xml version="1.0" encoding="UTF-8"?>
<form name="frmAleniaEmbarcacao" formType="sheetTemplate" dataType="br.com.alenia.embarcacao_naval.ficha" title="Alenia RPG — Embarcacao &amp; Tripulacao Naval" align="client" theme="dark">
    <script><![CDATA[{lua_code}]]></script>

    <rectangle align="client" color="{BG_MAIN}">
        <!-- BARRA SUPERIOR FIXA DE COMANDO NAVAL -->
        <rectangle align="top" height="74" color="{BG_CARD}" strokeColor="{BORDER_GOLD}" strokeSize="1" margins="{{left=6, right=6, top=6, bottom=4}}" xradius="6" yradius="6">
            <label left="14" top="6" width="520" height="22" text="ALENIA RPG — EMBARCACAO, FROTA &amp; COMBATE NAVAL (TOMO XIV)" fontColor="{TEXT_GOLD}" fontSize="14" fontStyle="bold"/>
            <label left="540" top="6" width="500" height="22" field="alertaNavalTxt" fontColor="{TEXT_TEAL}" fontSize="11" horzTextAlign="trailing"/>

            <rectangle left="14" top="32" width="250" height="34" color="{BG_INPUT}" strokeColor="{BORDER_TEAL}" strokeSize="1" xradius="4" yradius="4">
                <label left="8" top="0" width="54" height="34" text="Casco:" fontColor="{TEXT_MUTED}" fontSize="11" vertTextAlign="center"/>
                <label left="62" top="0" width="182" height="34" field="resumoCascoTop" fontColor="{TEXT_GREEN}" fontSize="13" fontStyle="bold" horzTextAlign="trailing" vertTextAlign="center"/>
            </rectangle>

            <rectangle left="272" top="32" width="236" height="34" color="{BG_INPUT}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="4" yradius="4">
                <label left="8" top="0" width="66" height="34" text="Manobra:" fontColor="{TEXT_MUTED}" fontSize="11" vertTextAlign="center"/>
                <label left="74" top="0" width="156" height="34" field="resumoDefVelTop" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold" horzTextAlign="trailing" vertTextAlign="center"/>
            </rectangle>

            <rectangle left="516" top="32" width="308" height="34" color="{BG_INPUT}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="4" yradius="4">
                <label left="8" top="0" width="44" height="34" text="Trip.:" fontColor="{TEXT_MUTED}" fontSize="11" vertTextAlign="center"/>
                <label left="52" top="0" width="248" height="34" field="resumoTripTop" fontColor="{TEXT_MAIN}" fontSize="11" horzTextAlign="trailing" vertTextAlign="center"/>
            </rectangle>

            <rectangle left="832" top="32" width="208" height="34" color="{BG_INPUT}" strokeColor="{BORDER_GOLD}" strokeSize="1" xradius="4" yradius="4">
                <label left="8" top="0" width="58" height="34" text="Custo:" fontColor="{TEXT_MUTED}" fontSize="11" vertTextAlign="center"/>
                <label left="66" top="0" width="136" height="34" field="resumoCustoTop" fontColor="{TEXT_CRIMSON}" fontSize="13" fontStyle="bold" horzTextAlign="trailing" vertTextAlign="center"/>
            </rectangle>
        </rectangle>

        <tabControl align="client" margins="{{left=6, right=6, bottom=6}}">
            <!-- ABA 1: CASCO, CLASSE (E01-E12) & MELHORIAS -->
            <tab title="1. Casco, Classe &amp; Estaleiro">
                <scrollBox align="client">
                    <layout left="0" top="0" width="1056" height="650">
                        <rectangle left="6" top="6" width="1036" height="50" color="{BG_CARD}" strokeColor="{BORDER_GOLD}" strokeSize="1" xradius="6" yradius="6">
                            <label left="14" top="13" width="166" height="24" text="MODELOS PRONTOS:" fontColor="{TEXT_GOLD}" fontSize="12" fontStyle="bold"/>
                            <button left="184" top="9" width="206" height="32" text="Escuna Rapida (E05)" fontSize="12">
                                <event name="onClick"><![CDATA[aplicarModeloNavio("escuna");]]></event>
                            </button>
                            <button left="398" top="9" width="212" height="32" text="Bergantim Corsario (E08)" fontSize="12">
                                <event name="onClick"><![CDATA[aplicarModeloNavio("bergantim");]]></event>
                            </button>
                            <button left="618" top="9" width="204" height="32" text="Caravela Mercante (E09)" fontSize="12">
                                <event name="onClick"><![CDATA[aplicarModeloNavio("caravela");]]></event>
                            </button>
                            <button left="830" top="9" width="196" height="32" text="Drakkar de Kalis (E11)" fontSize="12">
                                <event name="onClick"><![CDATA[aplicarModeloNavio("drakkar");]]></event>
                            </button>
                        </rectangle>

                        <!-- IDENTIFICACAO & PAVILHAO -->
                        <rectangle left="6" top="64" width="1036" height="224" color="{BG_CARD}" strokeColor="{BORDER_GOLD}" strokeSize="1" xradius="6" yradius="6">
                            <rectangle left="14" top="14" width="166" height="196" color="{BG_INPUT}" strokeColor="{BORDER_GOLD}" strokeSize="1" xradius="4" yradius="4">
                                <label name="lblBandeiraHint" align="client" text="Clique p/ inserir Pavilhao ou Gravura do Navio" fontColor="{TEXT_MUTED}" fontSize="11" horzTextAlign="center" vertTextAlign="center" wordWrap="true"/>
                                <image align="client" field="bandeiraUrl" editable="true" style="proportional" center="true"/>
                            </rectangle>

                            <label left="194" top="12" width="140" height="20" text="NOME DA EMBARCACAO" fontColor="{TEXT_GOLD}" fontSize="11" fontStyle="bold"/>
                            <edit left="194" top="32" width="290" height="30" field="nomeNavio" fontSize="14"/>

                            <label left="496" top="12" width="160" height="20" text="CAPITAO / COMANDANTE" fontColor="{TEXT_GOLD}" fontSize="11" fontStyle="bold"/>
                            <edit left="496" top="32" width="256" height="30" field="capitaoNome" fontSize="13"/>

                            <label left="764" top="12" width="258" height="20" text="PORTO DE REGISTRO / PAVILHAO" fontColor="{TEXT_GOLD}" fontSize="11" fontStyle="bold"/>
                            <edit left="764" top="32" width="258" height="30" field="portoRegistro" fontSize="13"/>

                            <label left="194" top="70" width="380" height="20" text="CLASSE OFICIAL DO CASCO (TOMO XIV — E01 A E12)" fontColor="{TEXT_GOLD}" fontSize="11" fontStyle="bold"/>
                            <comboBox left="194" top="90" width="558" height="30" field="classeId" items="{xml_attr(ship_items)}" values="{xml_attr(ship_vals)}" fontSize="12"/>

                            <label left="764" top="70" width="258" height="20" text="ESTALEIRO DE ORIGEM (ANO 418)" fontColor="{TEXT_GOLD}" fontSize="11" fontStyle="bold"/>
                            <comboBox left="764" top="90" width="258" height="30" field="estaleiroId" items="{xml_attr(est_items)}" values="{xml_attr(est_vals)}" fontSize="11"/>

                            <label left="194" top="128" width="280" height="20" text="GRAU DO PILOTO NO TIMAO" fontColor="{TEXT_GOLD}" fontSize="11" fontStyle="bold"/>
                            <comboBox left="194" top="148" width="300" height="30" field="grauPilotoBonus" items="{piloto_items}" values="{piloto_vals}" fontSize="12"/>

                            <rectangle left="504" top="132" width="288" height="46" color="{BG_INPUT}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="4" yradius="4">
                                <label left="8" top="2" width="272" height="20" field="precoTotalTxt" fontColor="{TEXT_GOLD}" fontSize="12" fontStyle="bold"/>
                                <label left="8" top="22" width="272" height="20" field="hipotecaTxt" fontColor="{TEXT_MUTED}" fontSize="11"/>
                            </rectangle>

                            <button left="802" top="134" width="220" height="42" text="Anunciar Carta de Quilha" fontSize="12">
                                <event name="onClick"><![CDATA[anunciarCartaQuilha();]]></event>
                            </button>

                            <label left="194" top="184" width="828" height="28" field="classePropTxt" fontColor="{TEXT_TEAL}" fontSize="11" vertTextAlign="center" wordWrap="true"/>
                        </rectangle>

                        <!-- 8 MELHORIAS ESTRUTURAIS DE ESTALEIRO -->
                        <rectangle left="6" top="298" width="1036" height="178" color="{BG_CARD}" strokeColor="{BORDER_TEAL}" strokeSize="1" xradius="6" yradius="6">
                            <label left="14" top="10" width="600" height="22" text="MELHORIAS ESTRUTURAIS DE ESTALEIRO &amp; MODIFICACOES DE CASCO (ATE 3 RECOMENDADAS)" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold"/>
                            <label left="620" top="10" width="402" height="22" field="cargaUtilTxt" fontColor="{TEXT_TEAL}" fontSize="12" fontStyle="bold" horzTextAlign="trailing"/>
{chr(10).join(upg_xml)}
                        </rectangle>

                        <!-- INTEGRIDADE RAPIDA -->
                        <rectangle left="6" top="486" width="1036" height="144" color="{BG_CARD}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="6" yradius="6">
                            <label left="14" top="10" width="420" height="22" text="CONTROLE RAPIDO DE CASCO, COFRE &amp; PROVISOES" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold"/>

                            <label left="14" top="44" width="130" height="24" text="PV Casco Atual:" fontColor="{TEXT_MAIN}" fontSize="12"/>
                            <edit left="138" top="40" width="84" height="32" field="pvCascoAtual" type="number" horzTextAlign="center" fontSize="15"/>

                            <label left="248" top="44" width="150" height="24" text="Cofre de Bordo (PP):" fontColor="{TEXT_MAIN}" fontSize="12"/>
                            <edit left="394" top="40" width="96" height="32" field="cofreBordoPP" type="number" horzTextAlign="center" fontSize="15"/>

                            <label left="516" top="44" width="186" height="24" text="Agua &amp; Biscoito (Dias):" fontColor="{TEXT_MAIN}" fontSize="12"/>
                            <edit left="692" top="40" width="76" height="32" field="diasAguaBiscoito" type="number" horzTextAlign="center" fontSize="15"/>

                            <button left="790" top="38" width="232" height="36" text="Zerar Melhorias e Engenhos" fontSize="12">
                                <event name="onClick"><![CDATA[aplicarModeloNavio("zerar");]]></event>
                            </button>

                            <label left="14" top="90" width="1008" height="40" text="Regra Aurea do Tomo XIV: Cascos navais possuem Limiar Estrutural (LE) contra disparos comuns — qualquer impacto menor ou igual ao LE apenas farpa a madeira sem reduzir os PV de Casco! Fogo continuo, Corvo de Ferro (M16) e recifes seguem regras proprias na Aba 3." fontColor="{TEXT_MUTED}" fontSize="12" wordWrap="true"/>
                        </rectangle>
                    </layout>
                </scrollBox>
            </tab>

            <!-- ABA 2: ARTILHARIA SEM POLVORA (M13-M18) & ARSENAL -->
            <tab title="2. Artilharia &amp; Arsenal Naval">
                <scrollBox align="client">
                    <layout left="0" top="0" width="1056" height="680">
                        <rectangle left="6" top="6" width="1036" height="52" color="{BG_CARD}" strokeColor="{BORDER_GOLD}" strokeSize="1" xradius="6" yradius="6">
                            <label left="14" top="14" width="470" height="24" text="ENGENHOS DE CONVES SEM POLVORA (STONEFORGE — M13 A M18)" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold"/>
                            <label left="494" top="14" width="230" height="24" text="Bonus do Artilheiro (DES/INT + Grau):" fontColor="{TEXT_MAIN}" fontSize="12"/>
                            <edit left="726" top="11" width="60" height="30" field="modArtilheiroNaval" type="number" horzTextAlign="center" fontSize="14"/>
                            <label left="796" top="14" width="232" height="24" field="slotsStatusTxt" fontColor="{TEXT_TEAL}" fontSize="11" fontStyle="bold" horzTextAlign="trailing"/>
                        </rectangle>
{"".join(eng_xml)}

                        <rectangle left="6" top="468" width="1036" height="196" color="{BG_CARD}" strokeColor="{BORDER_TEAL}" strokeSize="1" xradius="6" yradius="6">
                            <label left="14" top="10" width="990" height="22" text="PAIOL DE CONVES: ARPOES (FISGADA), REDES (ENREDAR), BESTAS SELADAS &amp; BOTES (M01-M12)" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold"/>
{chr(10).join(arm_xml)}
                        </rectangle>
                    </layout>
                </scrollBox>
            </tab>

            <!-- ABA 3: COMBATE NAVAL (1 MIN), 5 POSTOS DE CONVES & AVARIAS -->
            <tab title="3. Combate Naval &amp; 5 Postos">
                <scrollBox align="client">
                    <layout left="0" top="0" width="1056" height="690">
                        <!-- PAINEL DE FAIXA, INICIATIVA & IMPACTO NO CASCO -->
                        <rectangle left="6" top="6" width="1036" height="148" color="{BG_CARD}" strokeColor="{BORDER_CRIMSON}" strokeSize="1" xradius="6" yradius="6">
                            <label left="14" top="10" width="460" height="22" text="RODADA NAVAL (1 MINUTO) • FAIXA DE DISTANCIA &amp; IMPACTO VS LE" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold"/>

                            <label left="14" top="42" width="110" height="24" text="Faixa Atual:" fontColor="{TEXT_MUTED}" fontSize="12"/>
                            <comboBox left="102" top="38" width="234" height="30" field="faixaNavalAtual" items="{faixa_vals}" values="{faixa_vals}" fontSize="12"/>

                            <checkBox left="350" top="38" width="256" height="30" field="manobraEvasivaAtiva" text="Manobra Evasiva Ativa (+3 Def)" fontColor="{TEXT_GREEN}" fontSize="12"/>

                            <button left="618" top="36" width="198" height="34" text="Rolar Iniciativa Naval" fontSize="12">
                                <event name="onClick"><![CDATA[rolarIniciativaNaval();]]></event>
                            </button>
                            <button left="824" top="36" width="198" height="34" text="Rolar Avaria Critica (1d6)" fontSize="12">
                                <event name="onClick"><![CDATA[rolarAvariaCritica();]]></event>
                            </button>

                            <label left="14" top="92" width="142" height="24" text="Dano Bruto Sofrido:" fontColor="{TEXT_MAIN}" fontSize="12"/>
                            <edit left="154" top="88" width="68" height="32" field="danoBrutoRecebido" type="number" horzTextAlign="center" fontSize="14"/>

                            <comboBox left="234" top="88" width="368" height="32" field="modoDescontoLE" items="{le_modo_items}" values="{le_modo_vals}" fontSize="12"/>

                            <button left="618" top="86" width="404" height="36" text="Aplicar Impacto no Casco (Descontar LE Automatico)" fontSize="12">
                                <event name="onClick"><![CDATA[aplicarImpactoCasco();]]></event>
                            </button>
                        </rectangle>

                        <!-- AVARIAS CRITICAS ATIVAS -->
                        <rectangle left="6" top="162" width="1036" height="96" color="{BG_CARD}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="6" yradius="6">
                            <label left="14" top="8" width="990" height="20" text="AVARIAS CRITICAS ATIVAS (GATILHOS: 25+ DANO REAL NUM GOLPE, CASCO &lt; 50% OU 0 PV)" fontColor="{TEXT_CRIMSON}" fontSize="12" fontStyle="bold"/>
                            <checkBox left="14" top="34" width="320" height="24" field="avVelame" text="1-2: Velame/Bancada (-25% Velocidade)" fontColor="{TEXT_MAIN}" fontSize="11"/>
                            <checkBox left="348" top="34" width="330" height="24" field="avLeme" text="3: Leme Partido (-4 Defesa Manobra, trava faixa)" fontColor="{TEXT_MAIN}" fontSize="11"/>
                            <checkBox left="690" top="34" width="334" height="24" field="avIncendio" text="4: Incendio no Conves (2d6/min sem LE, -2 tiro)" fontColor="{TEXT_CRIMSON}" fontSize="11"/>
                            <checkBox left="14" top="62" width="460" height="24" field="avRombo" text="5: Rombo na Linha d'Agua (-2 Manobra, perde 1d8 PV/min)" fontColor="{TEXT_MAIN}" fontSize="11"/>
                            <checkBox left="490" top="62" width="520" height="24" field="avMastro" text="6: Queda de Verga ou Mastro (Velocidade cai pela METADE!)" fontColor="{TEXT_MAIN}" fontSize="11"/>
                        </rectangle>

                        <!-- OS 5 POSTOS DE CONVES -->
                        <rectangle left="6" top="266" width="1036" height="404" color="{BG_CARD}" strokeColor="{BORDER_GOLD}" strokeSize="1" xradius="6" yradius="6">
                            <label left="14" top="10" width="996" height="22" text="OS 5 POSTOS DE CONVES DOS PERSONAGENS JOGADORES (1 ACAO POR RODADA DE 1 MINUTO)" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold"/>

                            <rectangle left="14" top="40" width="498" height="106" color="{BG_CARD_ALT}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="4" yradius="4">
                                <label left="10" top="8" width="476" height="20" text="1. COMANDO — CASTELO DE POPA (Persuasao / Tatica CD 14)" fontColor="{TEXT_GOLD}" fontSize="12" fontStyle="bold"/>
                                <label left="10" top="28" width="476" height="32" text="Ordem de Conves concede +2 a ate 2 outros postos nesta rodada; ou Ler Manobra (CD 15)." fontColor="{TEXT_MUTED}" fontSize="11" wordWrap="true"/>
                                <label left="10" top="68" width="70" height="24" text="Mod. PJ:" fontColor="{TEXT_MAIN}" fontSize="12"/>
                                <edit left="76" top="64" width="56" height="28" field="modPostoComando" type="number" horzTextAlign="center" fontSize="13"/>
                                <button left="316" top="62" width="170" height="32" text="Rolar Ordem (CD 14)" fontSize="12">
                                    <event name="onClick"><![CDATA[rolarPostoConves(1);]]></event>
                                </button>
                            </rectangle>

                            <rectangle left="524" top="40" width="498" height="106" color="{BG_CARD_ALT}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="4" yradius="4">
                                <label left="10" top="8" width="476" height="20" text="2. TIMAO — PILOTO (Navegacao &amp; Nautica + Manobra)" fontColor="{TEXT_GOLD}" fontSize="12" fontStyle="bold"/>
                                <label left="10" top="28" width="476" height="32" text="Ganhar Barlavento (muda 1-2 faixas em teste oposto) ou Manobra Evasiva (CD 15 -> +3 Def)." fontColor="{TEXT_MUTED}" fontSize="11" wordWrap="true"/>
                                <label left="10" top="68" width="66" height="24" text="Mod. PJ:" fontColor="{TEXT_MAIN}" fontSize="12"/>
                                <edit left="72" top="64" width="52" height="28" field="modPostoTimao" type="number" horzTextAlign="center" fontSize="13"/>
                                <comboBox left="132" top="64" width="194" height="28" field="acaoTimaoSel" items="{{'Ganhar Barlavento', 'Manobra Evasiva (CD 15)'}}" values="{{'barlavento', 'evasiva'}}" fontSize="11"/>
                                <button left="334" top="62" width="152" height="32" text="Rolar Timao" fontSize="12">
                                    <event name="onClick"><![CDATA[rolarPostoConves(2);]]></event>
                                </button>
                            </rectangle>

                            <rectangle left="14" top="156" width="498" height="106" color="{BG_CARD_ALT}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="4" yradius="4">
                                <label left="10" top="8" width="476" height="20" text="3. ARTILHARIA &amp; GUINCHO DE FISGADA (Engenharia / Dist.)" fontColor="{TEXT_GOLD}" fontSize="12" fontStyle="bold"/>
                                <label left="10" top="28" width="476" height="32" text="Dispare M13-M18 na Aba 2 ou acione o guincho do Lanca-Arpao M14 p/ puxar navio a Costado." fontColor="{TEXT_MUTED}" fontSize="11" wordWrap="true"/>
                                <button left="10" top="62" width="234" height="32" text="Disparar Balista M15" fontSize="12">
                                    <event name="onClick"><![CDATA[dispararEngenho("M15");]]></event>
                                </button>
                                <button left="254" top="62" width="232" height="32" text="Tracionar Guincho M14" fontSize="12">
                                    <event name="onClick"><![CDATA[rolarPostoConves(3);]]></event>
                                </button>
                            </rectangle>

                            <rectangle left="524" top="156" width="498" height="106" color="{BG_CARD_ALT}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="4" yradius="4">
                                <label left="10" top="8" width="476" height="20" text="4. GAVEA &amp; VIGIA DE TOPO (Percepcao CD 14 / Tiro +2)" fontColor="{TEXT_GOLD}" fontSize="12" fontStyle="bold"/>
                                <label left="10" top="28" width="476" height="32" text="Olhos na Bruma revela recifes/botes furtivos e concede +2 ao Timao nesta rodada." fontColor="{TEXT_MUTED}" fontSize="11" wordWrap="true"/>
                                <label left="10" top="68" width="70" height="24" text="Mod. PJ:" fontColor="{TEXT_MAIN}" fontSize="12"/>
                                <edit left="76" top="64" width="56" height="28" field="modPostoGavea" type="number" horzTextAlign="center" fontSize="13"/>
                                <button left="316" top="62" width="170" height="32" text="Olhos na Bruma (CD 14)" fontSize="12">
                                    <event name="onClick"><![CDATA[rolarPostoConves(4);]]></event>
                                </button>
                            </rectangle>

                            <rectangle left="14" top="272" width="1008" height="118" color="{BG_CARD_ALT}" strokeColor="{BORDER_TEAL}" strokeSize="1" xradius="4" yradius="4">
                                <label left="12" top="8" width="980" height="20" text="5. CONVES, CONTROLE DE AVARIAS &amp; ABORDAGEM (Engenharia / Navegacao CD 14 + Kit de Calafetagem)" fontColor="{TEXT_GOLD}" fontSize="12" fontStyle="bold"/>
                                <label left="12" top="30" width="980" height="24" text="Em sucesso (CD 14): apaga automaticamente Incendio ativo OU restaura 2d6 + Mod(INT) PV diretamente no Casco (max. 3x por rombo)!" fontColor="{TEXT_MUTED}" fontSize="11"/>
                                <label left="12" top="68" width="120" height="24" text="Mod. Engenharia:" fontColor="{TEXT_MAIN}" fontSize="12"/>
                                <edit left="132" top="64" width="56" height="30" field="modPostoReparo" type="number" horzTextAlign="center" fontSize="13"/>
                                <label left="208" top="68" width="84" height="24" text="Mod. INT:" fontColor="{TEXT_MAIN}" fontSize="12"/>
                                <edit left="282" top="64" width="56" height="30" field="modIntCarpinteiro" type="number" horzTextAlign="center" fontSize="13"/>
                                <button left="510" top="62" width="256" height="36" text="Executar Controle de Avarias (CD 14)" fontSize="12">
                                    <event name="onClick"><![CDATA[rolarPostoConves(5);]]></event>
                                </button>
                                <button left="776" top="62" width="218" height="36" text="Baixar Corvo M16 (CD 13)" fontSize="12">
                                    <event name="onClick"><![CDATA[dispararEngenho("M16");]]></event>
                                </button>
                            </rectangle>
                        </rectangle>
                    </layout>
                </scrollBox>
            </tab>

            <!-- ABA 4: TRIPULACAO, PROVISOES, PORAO & PARTILHA DE CORSO -->
            <tab title="4. Tripulacao, Carga &amp; Corso">
                <scrollBox align="client">
                    <layout left="0" top="0" width="1056" height="720">
                        <!-- QUADRO DE TRIPULACAO -->
                        <rectangle left="6" top="6" width="1036" height="164" color="{BG_CARD}" strokeColor="{BORDER_GOLD}" strokeSize="1" xradius="6" yradius="6">
                            <label left="14" top="10" width="540" height="22" text="ROL DE EQUIPAGEM, OFICIAIS DE BORDO &amp; SOLDOS (PADRAO PRATA)" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold"/>
                            <checkBox left="564" top="8" width="458" height="24" field="usarSoldoAvulso" text="Somar Soldos Avulsos Extraordinarios alem da Manutencao Base" fontColor="{TEXT_TEAL}" fontSize="11"/>

                            <label left="14" top="46" width="230" height="24" text="Marinheiros / Remadores (4 PP):" fontColor="{TEXT_MAIN}" fontSize="12"/>
                            <edit left="244" top="42" width="64" height="28" field="tripMarinheiros" type="number" horzTextAlign="center" fontSize="13"/>

                            <label left="348" top="46" width="236" height="24" text="Artilheiros / Arpoadores (10 PP):" fontColor="{TEXT_MAIN}" fontSize="12"/>
                            <edit left="584" top="42" width="64" height="28" field="tripArtilheiros" type="number" horzTextAlign="center" fontSize="13"/>

                            <label left="688" top="46" width="246" height="24" text="Carpinteiro / Calafate (15 PP):" fontColor="{TEXT_MAIN}" fontSize="12"/>
                            <edit left="938" top="42" width="64" height="28" field="tripCarpinteiro" type="number" horzTextAlign="center" fontSize="13"/>

                            <label left="14" top="86" width="230" height="24" text="Piloto Certificado (25 PP):" fontColor="{TEXT_MAIN}" fontSize="12"/>
                            <edit left="244" top="82" width="64" height="28" field="tripPiloto" type="number" horzTextAlign="center" fontSize="13"/>

                            <label left="348" top="86" width="236" height="24" text="Cirurgiao de Baldbella (30 PP):" fontColor="{TEXT_MAIN}" fontSize="12"/>
                            <edit left="584" top="82" width="64" height="28" field="tripCirurgiao" type="number" horzTextAlign="center" fontSize="13"/>

                            <label left="688" top="86" width="246" height="24" text="PJs / Passageiros / Escolta:" fontColor="{TEXT_MAIN}" fontSize="12"/>
                            <edit left="938" top="82" width="64" height="28" field="tripPassageiros" type="number" horzTextAlign="center" fontSize="13"/>

                            <button left="14" top="120" width="320" height="34" text="Avancar 1 Dia de Travessia (-1 Dia Agua)" fontSize="12">
                                <event name="onClick"><![CDATA[avancarDiaTravessia();]]></event>
                            </button>
                            <button left="346" top="120" width="320" height="34" text="Rolar Evento Maritimo (1d12 no Chat)" fontSize="12">
                                <event name="onClick"><![CDATA[rolarEventoMaritimo();]]></event>
                            </button>
                            <button left="678" top="120" width="344" height="34" text="Virar Mes Naval (Descontar Manut. do Cofre)" fontSize="12">
                                <event name="onClick"><![CDATA[virarMesNaval();]]></event>
                            </button>
                        </rectangle>

                        <!-- PARTILHA DE CORSO & SALVAMENTO -->
                        <rectangle left="6" top="178" width="1036" height="128" color="{BG_CARD}" strokeColor="{BORDER_TEAL}" strokeSize="1" xradius="6" yradius="6">
                            <label left="14" top="10" width="996" height="22" text="CALCULADORA DA LEI DOS RECIFES — PARTILHA DE CORSO, PRESAS &amp; SALVAMENTO (TOMO XIV)" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold"/>

                            <label left="14" top="42" width="170" height="24" text="Valor da Presa / Carga (PP):" fontColor="{TEXT_MAIN}" fontSize="12"/>
                            <edit left="186" top="38" width="98" height="30" field="presaBrutaPP" type="number" horzTextAlign="center" fontSize="14"/>

                            <checkBox left="302" top="38" width="380" height="30" field="temCartaCorso" text="Sob Carta de Corso Legal (20% Quinto da Coroa/Liga)" fontColor="{TEXT_GREEN}" fontSize="12"/>

                            <button left="700" top="36" width="322" height="34" text="Anunciar Partilha de Cotas no Chat" fontSize="12">
                                <event name="onClick"><![CDATA[anunciarPartilhaCorso();]]></event>
                            </button>

                            <rectangle left="14" top="78" width="1008" height="38" color="{BG_INPUT}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="4" yradius="4">
                                <label left="8" top="2" width="992" height="34" field="resumoPartilhaTxt" fontColor="{TEXT_GOLD}" fontSize="11" vertTextAlign="center" wordWrap="true"/>
                            </rectangle>
                        </rectangle>

                        <!-- MANIFESTO DO PORAO & DIARIO DE BORDO -->
                        <rectangle left="6" top="314" width="512" height="384" color="{BG_CARD}" strokeColor="{BORDER_GOLD}" strokeSize="1" xradius="6" yradius="6">
                            <label left="12" top="10" width="488" height="22" text="MANIFESTO DE CARGA DO PORAO, FRETES &amp; CONTRABANDO" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold"/>
                            <textEditor left="12" top="38" width="488" height="334" field="manifestoPoraoNotas" fontSize="13"/>
                        </rectangle>

                        <rectangle left="530" top="314" width="512" height="384" color="{BG_CARD}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="6" yradius="6">
                            <label left="12" top="10" width="488" height="22" text="DIARIO DE SINGRADURA, ROTAS, CARTAS NAUTICAS &amp; DIVIDAS" fontColor="{TEXT_GOLD}" fontSize="13" fontStyle="bold"/>
                            <textEditor left="12" top="38" width="488" height="334" field="diarioBordoNotas" fontSize="13"/>
                        </rectangle>
                    </layout>
                </scrollBox>
            </tab>

            <!-- ABA 5: AUTORIA & ATUALIZACAO -->
            <tab title="5. Autoria &amp; Atualizacao">
                <scrollBox align="client">
                    <layout left="0" top="0" width="1056" height="520">
                        <rectangle left="6" top="6" width="1036" height="170" color="{BG_CARD}" strokeColor="{BORDER_GOLD}" strokeSize="2" xradius="6" yradius="6">
                            <label left="20" top="18" width="996" height="28" text="ALENIA RPG — FICHA DE EMBARCACAO &amp; TRIPULACAO NAVAL (TOMO XIV)" fontColor="{TEXT_GOLD}" fontSize="18" fontStyle="bold" horzTextAlign="center"/>
                            <label left="20" top="54" width="996" height="32" text="Desenvolvido por Carlos Leandro Santos (Mestre Carlos)" fontColor="{TEXT_MAIN}" fontSize="20" fontStyle="bold" horzTextAlign="center"/>
                            <label left="20" top="92" width="996" height="24" text="12 Classes Navais (E01-E12) • Artilharia Sem Polvora (M13-M18) • 5 Postos de Conves • Lei dos Recifes" fontColor="{TEXT_MUTED}" fontSize="13" horzTextAlign="center"/>

                            <rectangle left="168" top="124" width="220" height="34" color="{BG_INPUT}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="4" yradius="4">
                                <label left="8" top="0" width="110" height="34" text="Versao Atual:" fontColor="{TEXT_MUTED}" fontSize="13" vertTextAlign="center"/>
                                <label left="118" top="0" width="94" height="34" field="pluginVersaoAtual" fontColor="{TEXT_GOLD}" fontSize="15" fontStyle="bold" horzTextAlign="center" vertTextAlign="center"/>
                            </rectangle>

                            <rectangle left="404" top="124" width="268" height="34" color="{BG_INPUT}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="4" yradius="4">
                                <label align="client" text="ID: br.com.alenia.embarcacao_naval" fontColor="{TEXT_MUTED}" fontSize="12" horzTextAlign="center" vertTextAlign="center"/>
                            </rectangle>

                            <rectangle left="688" top="124" width="182" height="34" color="{BG_INPUT}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="4" yradius="4">
                                <label align="client" text="Firecast SDK 3.7b" fontColor="{TEXT_GREEN}" fontSize="13" fontStyle="bold" horzTextAlign="center" vertTextAlign="center"/>
                            </rectangle>
                        </rectangle>

                        <rectangle left="6" top="188" width="1036" height="236" color="{BG_CARD}" strokeColor="{BORDER_GOLD}" strokeSize="1" xradius="6" yradius="6">
                            <label left="20" top="14" width="996" height="28" text="ATUALIZACAO AUTOMATICA VIA GITHUB" fontColor="{TEXT_GOLD}" fontSize="16" fontStyle="bold" horzTextAlign="center"/>
                            <button left="248" top="56" width="540" height="48" text="Verificar e Instalar Atualizacao da Ficha Naval" fontSize="15">
                                <event name="onClick"><![CDATA[verificarEAtualizarPlugin(false);]]></event>
                            </button>
                            <rectangle left="48" top="116" width="940" height="38" color="{BG_INPUT}" strokeColor="{BORDER_DIM}" strokeSize="1" xradius="4" yradius="4">
                                <label align="client" field="statusAtualizacao" fontColor="{TEXT_GOLD}" fontSize="13" horzTextAlign="center" vertTextAlign="center"/>
                            </rectangle>
                            <button left="168" top="168" width="330" height="36" text="Abrir Manual Naval (Tomo XIV)" fontSize="13">
                                <event name="onClick"><![CDATA[abrirLinkExterno(BIBLIOTECA_URL);]]></event>
                            </button>
                            <button left="538" top="168" width="330" height="36" text="Abrir Escudo do Mestre Web" fontSize="13">
                                <event name="onClick"><![CDATA[abrirLinkExterno(ESCUDO_URL);]]></event>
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
        <event name="onChange"><![CDATA[recalcularNavio();]]></event>
    </dataLink>
    <dataLink fields="{{'bandeiraUrl'}}">
        <event name="onChange"><![CDATA[atualizarVisibilidadeBandeira();]]></event>
    </dataLink>
</form>
'''
    with open(LFM_PATH, "w", encoding="utf-8") as f:
        f.write(lfm)
    print(f"[OK] AleniaEmbarcacao.lfm gerado ({len(lfm)} bytes).")


if __name__ == "__main__":
    build_lfm()

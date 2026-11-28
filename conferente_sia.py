from __future__ import annotations

import csv
import datetime as _dt
import os
import queue
import shutil
import sys
import threading
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

APP_NOME = "Conferente SIA"
APP_VERSAO = "1.00.0"
APP_ID = "SMSPOA.ConferenteSIA"
COR_AZUL = "#0066af"
COR_LARANJA = "#af4900"
SPLASH_MINIMO_MS = 900
LINKS_SOBRE = {
    "Eve-El": "https://github.com/Eve-El",
    "thiagusr": "https://github.com/thiagusr",
    "repo": "https://github.com/thiagusr/Conferente_SIA",
    "gpl": "https://www.gnu.org/licenses/gpl-3.0.html",
}

MODULO = 1111
PASTA_BACKUP = "backup_conferente_sia"
MAX_AVISOS = 300

APAC_POR_APAC = "por_apac"
APAC_POR_PROCEDIMENTO = "por_proced"
APAC_METODOS = {
    APAC_POR_APAC: "Uma vez por APAC (linha 14)",
    APAC_POR_PROCEDIMENTO: "Uma vez por procedimento (linha 13)",
}

TEXTO_ISENCAO = (
    "AVISO DE ISENÇÃO DE RESPONSABILIDADE\n\n"
    "1. O uso do Conferente SIA é de inteira e exclusiva responsabilidade do "
    "usuário.\n\n"
    "2. As equipes de processamento do SIA/SUS, bem como o autor deste "
    "programa, NÃO podem ser responsabilizados por equívocos de leiaute, "
    "pelas informações registradas nos arquivos, nem por qualquer "
    "consequência do uso deste programa ou do envio dos arquivos ajustados.\n\n"
    "3. O ajuste será feito apenas e unicamente no cálculo do campo de "
    "controle do cabeçalho.\n\n"
    "4. Um campo de controle correto não significa que o arquivo será aceito "
    "pelo SIA/SUS. A crítica oficial continua sendo a do sistema do Ministério "
    "da Saúde.\n\n"
    "5. Recomenda-se manter a cópia de segurança do arquivo original."
)


@dataclass
class Leiaute:
    tipo: str
    nome: str
    assinatura: bytes
    pos_controle: Tuple[int, int]
    pos_competencia: Tuple[int, int]
    pos_qtd_cabecalho: Tuple[int, int]
    desc_qtd_cabecalho: str


LEIAUTES: Dict[str, Leiaute] = {
    "BPA": Leiaute("BPA", "BPA - Boletim de Produção Ambulatorial", b"01#BPA#",
                   (26, 29), (8, 13), (14, 19), "linhas de produção (linhas 02 e 03)"),
    "APAC": Leiaute("APAC", "APAC - Autorização de Procedimentos de Alta Complexidade",
                    b"01#APAC", (20, 23), (8, 13), (14, 19), "APACs (linhas 14, uma por APAC)"),
    "RAAS": Leiaute("RAAS", "RAAS - Registro das Ações Ambulatoriais em Saúde",
                    b"01#RAS#", (20, 23), (8, 13), (14, 19), "folhas (linhas 15, uma por folha)"),
}

OK = "OK"
OK_ALT = "OK_ALT"
DIVERGENTE = "DIVERGENTE"
ERRO = "ERRO"
CORRIGIDO = "CORRIGIDO"

SITUACAO_TEXTO = {
    OK: "Correto",
    OK_ALT: "Verificar (nº da APAC por procedimento)",
    DIVERGENTE: "Divergente",
    ERRO: "Não analisado",
    CORRIGIDO: "Corrigido",
}

RAAS_FILLER_POS = {"15": 402, "16": 106}
RAAS_DESLOC = (168, 167, 182, 173)


def raas_ctrl_linha(texto: str) -> int:
    p = RAAS_FILLER_POS[texto[:2]]
    try:
        return sum(texto[:p].encode("latin-1")) % MODULO + MODULO
    except UnicodeEncodeError:
        return sum(map(ord, texto[:p])) % MODULO + MODULO


def raas_codificar(valor: int) -> str:
    return "".join(chr(int(d) + o) for d, o in zip(f"{valor:04d}", RAAS_DESLOC))


def raas_decodificar(filler: str) -> Optional[int]:
    if len(filler) != 4:
        return None
    valor = 0
    for ch, o in zip(filler, RAAS_DESLOC):
        d = ord(ch) - o
        if d < 0 or d > 9:
            return None
        valor = valor * 10 + d
    return valor


def _decodificar_texto(dados: bytes) -> Tuple[str, str]:
    try:
        return dados.decode("utf-8"), "utf-8"
    except UnicodeDecodeError:
        return dados.decode("latin-1"), "latin-1"


@dataclass
class Resultado:
    caminho: str
    tipo: str = ""
    competencia: str = ""
    controle_arquivo: str = ""
    controle_calculado: Optional[int] = None
    controle_alternativo: Optional[int] = None
    situacao: str = ERRO
    mensagem: str = ""
    detalhes: str = ""
    avisos: List[str] = field(default_factory=list)
    avisos_total: int = 0
    offset_controle: int = -1
    tamanho: int = 0
    mtime: float = 0.0
    raas_por_linha: bool = False
    raas_linhas_conferidas: int = 0
    raas_linhas_erradas: List[Tuple[int, str, int]] = field(default_factory=list)
    raas_linhas_sem_controle: int = 0

    @property
    def nome(self) -> str:
        return os.path.basename(self.caminho)

    @property
    def corrigivel(self) -> bool:
        return self.situacao in (DIVERGENTE, OK_ALT) and self.offset_controle >= 0

    @property
    def resumo_correcao(self) -> str:
        calc = "" if self.controle_calculado is None else f"{self.controle_calculado:04d}"
        partes = []
        if self.controle_arquivo != calc:
            partes.append(f"cabeçalho {self.controle_arquivo} -> {calc}")
        if self.raas_linhas_erradas:
            partes.append(f"{len(self.raas_linhas_erradas)} linha(s) com controle de linha divergente")
        return "; ".join(partes)


def _campo(linha: bytes, ini: int, fim: int) -> bytes:
    return linha[ini - 1:fim]


def _vazia(lin: bytes) -> bool:
    return not lin.strip(b" \t\x1a\x00")


def _txt(b: bytes) -> str:
    return b.decode("latin-1")


class _Coletor:

    def __init__(self) -> None:
        self.lista: List[str] = []
        self.total = 0

    def add(self, msg: str) -> None:
        self.total += 1
        if len(self.lista) < MAX_AVISOS:
            self.lista.append(msg)


def _num(linha: bytes, ini: int, fim: int, nome: str, nlin: int,
         av: _Coletor, branco_ok: bool = False) -> int:
    raw = _campo(linha, ini, fim)
    if len(raw) < (fim - ini + 1):
        av.add(f"Linha {nlin}: linha curta, campo {nome} (pos. {ini}-{fim}) "
               f"incompleto: '{_txt(raw)}'")
    s = raw.strip()
    if not s:
        if not branco_ok:
            av.add(f"Linha {nlin}: campo {nome} (pos. {ini}-{fim}) em branco, "
                   f"considerado 0")
        return 0
    if s.isdigit():
        return int(s)
    av.add(f"Linha {nlin}: campo {nome} (pos. {ini}-{fim}) não numérico "
           f"('{_txt(raw)}'), considerado 0")
    return 0


def controle(soma: int) -> int:
    return soma % MODULO + MODULO


def identificar_tipo(primeira_linha: bytes) -> Optional[str]:
    for tipo, lt in LEIAUTES.items():
        if primeira_linha[:7].upper() == lt.assinatura.upper():
            return tipo
    return None


def _linhas(dados: bytes):
    for i, lin in enumerate(dados.split(b"\n"), start=1):
        if lin.endswith(b"\r"):
            lin = lin[:-1]
        yield i, lin


def analisar_arquivo(caminho: str, metodo_apac: str = APAC_POR_APAC) -> Resultado:
    r = Resultado(caminho=caminho)
    try:
        st = os.stat(caminho)
        r.tamanho, r.mtime = st.st_size, st.st_mtime
        with open(caminho, "rb") as f:
            dados = f.read()
    except OSError as e:
        r.mensagem = f"Não foi possível ler o arquivo: {e}"
        r.detalhes = r.mensagem
        return r

    bom = 3 if dados.startswith(b"\xef\xbb\xbf") else 0
    corpo = dados[bom:]
    fim_l1 = corpo.find(b"\n")
    cab = corpo if fim_l1 < 0 else corpo[:fim_l1]
    cab = cab.rstrip(b"\r")

    tipo = identificar_tipo(cab)
    if not tipo:
        r.mensagem = "Cabeçalho não reconhecido (esperado 01#BPA#, 01#APAC ou 01#RAS#)"
        r.detalhes = (f"Arquivo: {caminho}\n\n{r.mensagem}.\n"
                      f"Início da 1ª linha: '{_txt(cab[:40])}'")
        return r

    lt = LEIAUTES[tipo]
    r.tipo = tipo
    r.competencia = _txt(_campo(cab, *lt.pos_competencia)).strip()
    ini_c, fim_c = lt.pos_controle
    r.controle_arquivo = _txt(_campo(cab, ini_c, fim_c))
    if len(cab) < fim_c:
        r.mensagem = "Cabeçalho mais curto que a posição do campo de controle"
        r.detalhes = f"Arquivo: {caminho}\n\n{r.mensagem} (pos. {ini_c}-{fim_c})."
        return r
    r.offset_controle = bom + ini_c - 1

    av = _Coletor()
    contagem: Dict[str, int] = {}
    linhas_desconhecidas: Dict[str, int] = {}
    cabecalhos_extras = 0

    if tipo == "BPA":
        soma_proc = soma_qtd = 0
        for n, lin in _linhas(corpo):
            if n == 1 or _vazia(lin):
                continue
            ident = _txt(lin[:2])
            contagem[ident] = contagem.get(ident, 0) + 1
            if ident == "02":
                soma_proc += _num(lin, 27, 36, "prd-pa", n, av)
                soma_qtd += _num(lin, 40, 45, "prd-qt", n, av)
            elif ident == "03":
                soma_proc += _num(lin, 50, 59, "prd-pa", n, av)
                soma_qtd += _num(lin, 89, 94, "prd-qt", n, av)
            elif ident == "01":
                cabecalhos_extras += 1
            else:
                linhas_desconhecidas[ident] = linhas_desconhecidas.get(ident, 0) + 1
        soma = soma_proc + soma_qtd
        r.controle_calculado = controle(soma)
        qtd_lidas = contagem.get("02", 0) + contagem.get("03", 0)
        calc = [
            f"Linhas 02 (BPA-C): {contagem.get('02', 0)}",
            f"Linhas 03 (BPA-I): {contagem.get('03', 0)}",
            f"Soma dos códigos de procedimento: {soma_proc}",
            f"Soma das quantidades:             {soma_qtd}",
            f"Total:                            {soma}",
        ]

    elif tipo == "APAC":
        soma_proc = soma_qtd = soma_num_proc = soma_num_apac = 0
        for n, lin in _linhas(corpo):
            if n == 1 or _vazia(lin):
                continue
            ident = _txt(lin[:2])
            contagem[ident] = contagem.get(ident, 0) + 1
            if ident == "13":
                soma_num_proc += _num(lin, 9, 21, "pap_num", n, av)
                soma_proc += _num(lin, 22, 31, "pap_codproc", n, av)
                soma_qtd += _num(lin, 38, 44, "pap_qtdprod", n, av)
            elif ident == "14":
                soma_num_apac += _num(lin, 9, 21, "apa_num", n, av)
            elif ident in ("06", "07", "08", "09", "10", "11", "12",
                           "17", "18", "19", "20"):
                pass
            elif ident == "01":
                cabecalhos_extras += 1
            else:
                linhas_desconhecidas[ident] = linhas_desconhecidas.get(ident, 0) + 1
        total_por_apac = soma_proc + soma_qtd + soma_num_apac
        total_por_proc = soma_proc + soma_qtd + soma_num_proc
        c_apac, c_proc = controle(total_por_apac), controle(total_por_proc)
        if metodo_apac == APAC_POR_PROCEDIMENTO:
            r.controle_calculado, r.controle_alternativo = c_proc, c_apac
            soma = total_por_proc
        else:
            r.controle_calculado, r.controle_alternativo = c_apac, c_proc
            soma = total_por_apac
        qtd_lidas = contagem.get("14", 0)
        calc = [
            f"Linhas 14 (corpo da APAC): {contagem.get('14', 0)}",
            f"Linhas 13 (procedimentos): {contagem.get('13', 0)}",
            f"Soma dos códigos de procedimento:      {soma_proc}",
            f"Soma das quantidades:                  {soma_qtd}",
            f"Soma dos nºs da APAC (linhas 14):      {soma_num_apac}",
            f"Total:                                 {soma}",
        ]

    else:
        soma_acao = soma_qtd = soma_cnes = soma_cns = 0
        lit_cnes = lit_cns = 0
        pacientes = set()
        repetidos = 0
        for n, lin in _linhas(corpo):
            if n == 1 or _vazia(lin):
                continue
            ident = _txt(lin[:2])
            contagem[ident] = contagem.get(ident, 0) + 1
            if ident == "15":
                v_cnes = _num(lin, 11, 17, "ras_codcnes", n, av)
                v_cns = _num(lin, 18, 32, "ras_cnspct", n, av, branco_ok=True)
                lit_cnes += v_cnes
                lit_cns += v_cns
                chave = (_campo(lin, 11, 17), _campo(lin, 18, 32))
                if chave in pacientes:
                    repetidos += 1
                else:
                    pacientes.add(chave)
                    soma_cnes += v_cnes
                    soma_cns += v_cns
            elif ident == "16":
                soma_acao += _num(lin, 41, 50, "ras_acao", n, av)
                soma_qtd += _num(lin, 86, 91, "ras_qtd", n, av)
            elif ident == "01":
                cabecalhos_extras += 1
            else:
                linhas_desconhecidas[ident] = linhas_desconhecidas.get(ident, 0) + 1
        sub16 = soma_acao + soma_qtd
        sub15 = soma_cnes + soma_cns
        soma = sub16 + sub15
        r.controle_calculado = controle(soma)
        literal = controle(sub16 + lit_cnes + lit_cns)
        qtd_lidas = contagem.get("15", 0)
        calc = [
            f"Linhas 15 (corpo/paciente): {contagem.get('15', 0)}   "
            f"pacientes distintos (CNES+CNS): {len(pacientes)}   "
            f"repetidos: {repetidos}",
            f"Linhas 16 (ações):          {contagem.get('16', 0)}",
            f"Soma dos códigos das ações (todas as 16):    {soma_acao}",
            f"Soma das quantidades (todas as 16):          {soma_qtd}",
            f"  Subtotal linhas 16:                        {sub16}",
            f"Soma dos CNES (uma vez por paciente):        {soma_cnes}",
            f"Soma dos CNS  (uma vez por paciente):        {soma_cns}",
            f"  Subtotal linhas 15:                        {sub15}",
            f"Total:                                       {soma}",
        ]
        if literal != r.controle_calculado:
            calc.append(f"(Somando o CNES+CNS de cada folha, sem agrupar por paciente, "
                        f"daria {literal:04d} - forma que o SIA não usa.)")
        if len(cab) != 144:
            av.add(f"Cabeçalho com {len(cab)} caracteres (o leiaute prevê 144); "
                   f"o cabeçalho parece ter sido editado - NÃO é corrigido")

        texto, _codif = _decodificar_texto(dados)
        for n, lin in enumerate(texto.split("\n"), start=1):
            lin = lin.rstrip("\r")
            if n == 1:
                lin = lin.lstrip("﻿")
            ident = lin[:2]
            if ident not in RAAS_FILLER_POS:
                continue
            p = RAAS_FILLER_POS[ident]
            filler = lin[p:p + 4]
            if not filler.strip():
                r.raas_linhas_sem_controle += 1
                continue
            r.raas_por_linha = True
            r.raas_linhas_conferidas += 1
            esperado = raas_ctrl_linha(lin)
            achado = raas_decodificar(filler)
            if achado != esperado:
                r.raas_linhas_erradas.append(
                    (n, "ilegível" if achado is None else f"{achado:04d}", esperado))

    if cabecalhos_extras:
        av.add(f"{cabecalhos_extras} linha(s) 01 (cabeçalho) além da primeira; "
               f"foram ignoradas no cálculo")
    for ident, q in sorted(linhas_desconhecidas.items()):
        extra = ""
        if tipo == "RAAS" and ident in ("04", "05"):
            extra = (" (Atenção Domiciliar: não consta no leiaute RAAS "
                     "Psicossocial usado pelo programa)")
        mostra = ident if ident.isprintable() and ident.strip() else repr(ident)
        av.add(f"{q} linha(s) com identificação {mostra} (2 primeiras posições) "
               f"que não existe no leiaute de {tipo}{extra}; não entraram no cálculo")

    r.avisos, r.avisos_total = av.lista, av.total

    calc_str = f"{r.controle_calculado:04d}"
    if tipo == "RAAS":
        erradas = r.raas_linhas_erradas
        if r.raas_por_linha and r.raas_linhas_sem_controle:
            av.add(f"{r.raas_linhas_sem_controle} linha(s) 15/16 com o filler em "
                   f"branco (sem controle de linha)")
        r.avisos, r.avisos_total = av.lista, av.total
        problemas = []
        if r.controle_arquivo != calc_str:
            problemas.append(f"cabeçalho tem '{r.controle_arquivo}', o cálculo dá '{calc_str}'")
        if erradas:
            problemas.append(f"{len(erradas)} de {r.raas_linhas_conferidas} linha(s) "
                             f"com controle de linha divergente")
        if problemas:
            r.situacao = DIVERGENTE
            r.mensagem = "; ".join(problemas)
        else:
            r.situacao = OK
            r.mensagem = "Controle do cabeçalho correto" + (
                f" e das {r.raas_linhas_conferidas} linhas correto"
                if r.raas_por_linha else "")
    elif r.controle_arquivo == calc_str:
        r.situacao = OK
        r.mensagem = "Campo de controle correto"
    elif (r.controle_alternativo is not None
          and r.controle_arquivo == f"{r.controle_alternativo:04d}"):
        r.situacao = OK_ALT
        r.mensagem = ("Só confere somando o nº da APAC em cada procedimento (linha 13); "
                      "verifique antes de corrigir")
    else:
        r.situacao = DIVERGENTE
        r.mensagem = (f"Arquivo tem '{r.controle_arquivo}', "
                      f"o cálculo dá '{calc_str}'")

    qtd_cab_raw = _txt(_campo(cab, *lt.pos_qtd_cabecalho)).strip()
    p_ini, p_fim = lt.pos_qtd_cabecalho
    info_cab = [f"Quantidade declarada no cabeçalho (posições {p_ini:03d} a {p_fim:03d}): "
                f"{qtd_cab_raw or '(em branco)'} {lt.desc_qtd_cabecalho}.",
                f"Quantidade encontrada no arquivo: {qtd_lidas}."]
    if qtd_cab_raw.isdigit() and int(qtd_cab_raw) != qtd_lidas:
        dif = int(qtd_cab_raw) - qtd_lidas
        info_cab += [f"DIFERENTE: o cabeçalho declara {abs(dif)} a "
                     f"{'mais' if dif > 0 else 'menos'} do que existe no arquivo.",
                     "Isso costuma indicar registros excluídos/incluídos depois da geração "
                     "ou cabeçalho editado.",
                     "Não afeta o campo de controle e NÃO é corrigido por este programa; "
                     "confira com a unidade que gerou o arquivo."]
    else:
        info_cab.append("Confere.")

    resto = soma % MODULO
    linhas_det = [
        f"Arquivo: {caminho}",
        f"Tipo: {lt.nome}",
        f"Competência (cabeçalho): {r.competencia}",
        f"Tamanho: {r.tamanho:,} bytes".replace(",", "."),
        "",
    ]
    if r.raas_por_linha:
        linhas_det += [
            f"Campo de controle do cabeçalho (pos. {ini_c}-{fim_c}): "
            f"'{r.controle_arquivo}'   calculado: {calc_str}",
            f"Controle por linha (filler das linhas 15 e 16): "
            f"{r.raas_linhas_conferidas} conferidas, "
            f"{len(r.raas_linhas_erradas)} divergentes",
            f"Situação: {SITUACAO_TEXTO[r.situacao]} - {r.mensagem}",
        ]
        if r.raas_linhas_erradas:
            linhas_det.append("  Linha   no arquivo   calculado")
            for nl, ach, esp in r.raas_linhas_erradas[:MAX_AVISOS]:
                linhas_det.append(f"  {nl:>5}   {ach:>10}   {esp:>9}")
            if len(r.raas_linhas_erradas) > MAX_AVISOS:
                linhas_det.append(f"  ... e mais {len(r.raas_linhas_erradas) - MAX_AVISOS}")
        linhas_det += ["", "Cálculo do cabeçalho:"]
    else:
        linhas_det += [
            f"Campo de controle no arquivo (pos. {ini_c}-{fim_c}): '{r.controle_arquivo}'",
            f"Campo de controle calculado: {calc_str}",
            f"Situação: {SITUACAO_TEXTO[r.situacao]} - {r.mensagem}",
            "",
            "Cálculo:",
        ]
    linhas_det += [
        *["  " + c for c in calc],
        f"  {soma} mod {MODULO} = {resto};  {resto} + {MODULO} = {resto + MODULO}",
        "",
        "Informativo - quantidade do cabeçalho:",
        *["  " + x for x in info_cab],
    ]
    if r.avisos_total:
        linhas_det += ["", f"Avisos ({r.avisos_total}):"]
        linhas_det += ["  " + a for a in r.avisos]
        if r.avisos_total > len(r.avisos):
            linhas_det.append(f"  ... e mais {r.avisos_total - len(r.avisos)} aviso(s)")
    r.detalhes = "\n".join(linhas_det)
    return r


def corrigir_arquivo(caminho: str, metodo_apac: str, fazer_backup: bool = True
                     ) -> Tuple[bool, str, Resultado]:
    r = analisar_arquivo(caminho, metodo_apac)
    if r.situacao == OK:
        return True, "Já estava correto; nada foi alterado.", r
    if not r.corrigivel or r.controle_calculado is None:
        return False, f"Não é possível corrigir: {r.mensagem}", r

    novo = f"{r.controle_calculado:04d}".encode("ascii")
    tamanho_antes = os.path.getsize(caminho)
    backup = ""
    try:
        if fazer_backup:
            pasta = os.path.join(os.path.dirname(os.path.abspath(caminho)), PASTA_BACKUP)
            os.makedirs(pasta, exist_ok=True)
            carimbo = _dt.datetime.now().strftime("%Y%m%d_%H%M%S")
            backup = os.path.join(pasta, f"{os.path.basename(caminho)}.{carimbo}.bak")
            shutil.copy2(caminho, backup)
        if r.tipo == "RAAS":
            return _corrigir_raas_linhas(caminho, r, metodo_apac, backup)
        with open(caminho, "r+b") as f:
            f.seek(r.offset_controle)
            atual = f.read(4)
            if atual.decode("latin-1") != r.controle_arquivo:
                return False, "O arquivo mudou durante a correção; nada foi gravado.", r
            f.seek(r.offset_controle)
            f.write(novo)
            f.flush()
            os.fsync(f.fileno())
    except OSError as e:
        return False, f"Erro ao gravar: {e}", r

    if os.path.getsize(caminho) != tamanho_antes:
        return False, "ATENÇÃO: o tamanho do arquivo mudou após a gravação! " \
                      "Restaure a cópia de segurança.", r

    depois = analisar_arquivo(caminho, metodo_apac)
    if depois.situacao != OK:
        return False, "Gravado, mas a reconferência não confirmou o valor.", depois
    msg = f"Controle alterado de '{r.controle_arquivo}' para '{novo.decode()}'."
    if backup:
        msg += f" Cópia de segurança: {backup}"
    depois.situacao = CORRIGIDO
    depois.mensagem = msg
    return True, msg, depois


def _corrigir_raas_linhas(caminho: str, r: Resultado, metodo_apac: str,
                          backup: str) -> Tuple[bool, str, Resultado]:
    with open(caminho, "rb") as f:
        dados = f.read()
    texto, codif = _decodificar_texto(dados)
    linhas = texto.split("\n")
    partes = []
    calc = f"{r.controle_calculado:04d}"
    if r.controle_arquivo != calc:
        b = 1 if linhas[0].startswith("\ufeff") else 0
        cab = linhas[0]
        if cab[b + 19:b + 23] != r.controle_arquivo:
            return False, "O arquivo mudou durante a correção; nada foi gravado.", r
        linhas[0] = cab[:b + 19] + calc + cab[b + 23:]
        partes.append(f"cabeçalho '{r.controle_arquivo}' -> '{calc}'")
    erradas = {nl for nl, _, _ in r.raas_linhas_erradas}
    alteradas = 0
    for i, lin in enumerate(linhas):
        if (i + 1) not in erradas:
            continue
        p = RAAS_FILLER_POS[lin[:2]]
        linhas[i] = lin[:p] + raas_codificar(raas_ctrl_linha(lin)) + lin[p + 4:]
        alteradas += 1
    if alteradas:
        partes.append(f"controle de linha em {alteradas} linha(s)")
    novo = "\n".join(linhas).encode(codif)
    aviso_tam = ""
    if len(novo) != len(dados):
        aviso_tam = (f" O tamanho do arquivo passou de {len(dados)} para {len(novo)} "
                     f"bytes porque o filler estava corrompido (caracteres inválidos).")
    temp = caminho + ".conferente_tmp"
    try:
        with open(temp, "wb") as f:
            f.write(novo)
            f.flush()
            os.fsync(f.fileno())
        shutil.copymode(caminho, temp)
        os.replace(temp, caminho)
    except OSError as e:
        try:
            os.remove(temp)
        except OSError:
            pass
        return False, f"Erro ao gravar: {e}", r

    depois = analisar_arquivo(caminho, metodo_apac)
    if depois.situacao != OK:
        return False, "Gravado, mas a reconferência não confirmou os valores.", depois
    msg = "Corrigido: " + "; ".join(partes) + "." + aviso_tam
    if backup:
        msg += f" Cópia de segurança: {backup}"
    depois.situacao = CORRIGIDO
    depois.mensagem = msg
    return True, msg, depois


def _recurso(nome: str) -> Optional[str]:
    bases = []
    if getattr(sys, "frozen", False):
        bases.append(os.path.dirname(sys.executable))
        bases.append(getattr(sys, "_MEIPASS", ""))
    else:
        bases.append(os.path.dirname(os.path.abspath(__file__)))
    bases.append(os.getcwd())
    for b in bases:
        if b:
            c = os.path.join(b, "img", nome)
            if os.path.isfile(c):
                return c
    return None


def _iniciar_interface() -> None:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    import tkinter.font as tkfont

    if sys.platform.startswith("win"):
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
        except Exception:
            pass

    class Splash(tk.Toplevel):

        def __init__(self, mestre, imagem):
            super().__init__(mestre)
            self.overrideredirect(True)
            try:
                self.attributes("-topmost", True)
                self.attributes("-alpha", 0.0)
            except tk.TclError:
                pass
            frm = tk.Frame(self, bg="white", highlightthickness=1,
                           highlightbackground=COR_AZUL)
            frm.pack()
            if imagem is not None:
                tk.Label(frm, image=imagem, bg="white").pack(padx=30, pady=(28, 10))
            else:
                tk.Label(frm, text=APP_NOME, bg="white", fg=COR_AZUL,
                         font=(None, 30, "bold")).pack(padx=60, pady=(40, 16))
            tk.Label(frm, text="Carregando...", bg="white", fg="#555555").pack()
            self.barra = ttk.Progressbar(frm, mode="indeterminate", length=340)
            self.barra.pack(pady=(6, 6))
            tk.Label(frm, text="O uso deste programa é de inteira responsabilidade do "
                              "usuário.", bg="white", fg=COR_LARANJA,
                     font=(None, 9, "bold"), wraplength=420).pack(padx=20, pady=(4, 2))
            tk.Label(frm, text=f"versão {APP_VERSAO}", bg="white", fg="#999999",
                     font=(None, 8)).pack(pady=(0, 12))
            self.update_idletasks()
            w, h = self.winfo_reqwidth(), self.winfo_reqheight()
            x = (self.winfo_screenwidth() - w) // 2
            y = (self.winfo_screenheight() - h) // 2
            self.geometry(f"{w}x{h}+{x}+{y}")
            self.barra.start(12)
            self._alfa = 0.0
            self._surgir()

        def _surgir(self):
            self._alfa = min(1.0, self._alfa + 0.12)
            try:
                self.attributes("-alpha", self._alfa)
            except tk.TclError:
                return
            if self._alfa < 1.0:
                self.after(16, self._surgir)

        def fechar(self):
            try:
                self.barra.stop()
            finally:
                self.destroy()

    class DialogoSobre(tk.Toplevel):

        def __init__(self, mestre, imagem):
            super().__init__(mestre)
            self.title(f"Sobre o {APP_NOME}")
            self.transient(mestre)
            self.resizable(False, False)
            self.configure(bg="white")
            if imagem is not None:
                tk.Label(self, image=imagem, bg="white").pack(padx=24, pady=(18, 0))

            familia = tkfont.nametofont("TkDefaultFont").actual("family")
            txt = tk.Text(self, wrap="word", width=66, height=21, bd=0,
                          highlightthickness=0, bg="white", padx=24, pady=10,
                          cursor="arrow", font=(familia, 10))
            txt.tag_configure("titulo", font=(familia, 18, "bold"), foreground=COR_AZUL,
                              justify="center")
            txt.tag_configure("versao", foreground="#888888", justify="center",
                              font=(familia, 9))
            txt.tag_configure("centro", justify="center")
            txt.tag_configure("secao", font=(familia, 11, "bold"), foreground=COR_LARANJA,
                              spacing1=10, spacing3=2)
            txt.tag_configure("negrito", font=(familia, 10, "bold"))
            txt.tag_configure("link", foreground=COR_AZUL, underline=True)
            txt.tag_configure("aviso", foreground="#555555", font=(familia, 9))
            txt.tag_bind("link", "<Enter>", lambda e: txt.configure(cursor="hand2"))
            txt.tag_bind("link", "<Leave>", lambda e: txt.configure(cursor="arrow"))

            def link(rotulo, chave):
                tag = f"url_{chave}"
                txt.insert("end", rotulo, ("link", tag))
                txt.tag_bind(tag, "<Button-1>",
                             lambda e, u=LINKS_SOBRE[chave]: self._abrir(u))

            txt.insert("end", f"{APP_NOME}\n", "titulo")
            txt.insert("end", f"versão {APP_VERSAO}\n\n", "versao")
            txt.insert("end", "Aplicativo idealizado para auxiliar nos ajustes do campo "
                              "controle dos arquivos de produção BPA, RAAS e APAC. "
                              "Desenvolvido durante atuação na Equipe de Processamento - "
                              "Secretaria Municipal de Saúde de Porto Alegre/RS.\n")
            txt.insert("end", "Desenvolvedores\n", "secao")
            txt.insert("end", "  •  ")
            txt.insert("end", "Everton Alexsandro Paula da Silva", "negrito")
            txt.insert("end", " — ")
            link("github.com/Eve-El", "Eve-El")
            txt.insert("end", "\n  •  ")
            txt.insert("end", "Thiago Rodrigues", "negrito")
            txt.insert("end", " — ")
            link("github.com/thiagusr", "thiagusr")
            txt.insert("end", "\n")
            txt.insert("end", "Repositório do projeto\n", "secao")
            txt.insert("end", "  •  ")
            link("github.com/thiagusr/Conferente_SIA", "repo")
            txt.insert("end", "\n")
            txt.insert("end", "Licença\n", "secao")
            txt.insert("end", "Este programa está licenciado sob a ")
            link("GNU GPL v3", "gpl")
            txt.insert("end", ".\n")
            txt.insert("end", "Aviso\n", "secao")
            txt.insert("end", "Este é um projeto independente e não oficial. Não possui "
                              "vínculo, representação ou endosso do Ministério da Saúde "
                              "ou do DATASUS. O uso do programa é de inteira "
                              "responsabilidade do usuário.", "aviso")
            txt.configure(state="disabled")
            txt.pack(fill="both", expand=True)

            ttk.Button(self, text="Fechar", command=self.destroy).pack(pady=(4, 14))
            self.bind("<Escape>", lambda e: self.destroy())
            self.update_idletasks()
            x = mestre.winfo_rootx() + (mestre.winfo_width() - self.winfo_width()) // 2
            y = mestre.winfo_rooty() + (mestre.winfo_height() - self.winfo_height()) // 3
            self.geometry(f"+{max(x, 0)}+{max(y, 0)}")
            self.grab_set()
            self.focus_set()

        @staticmethod
        def _abrir(url):
            import webbrowser
            webbrowser.open(url)

    class DialogoIsencao(tk.Toplevel):

        def __init__(self, mestre, arquivos: List[Resultado]):
            super().__init__(mestre)
            self.aceito = False
            self.backup = True
            self.title(f"{APP_NOME} - Aviso de isenção de responsabilidade")
            self.transient(mestre)
            self.resizable(True, True)
            self.minsize(560, 480)

            frm = ttk.Frame(self, padding=12)
            frm.pack(fill="both", expand=True)

            ttk.Label(frm, text="Leia com atenção antes de continuar",
                      font=("TkDefaultFont", 11, "bold")).pack(anchor="w")

            txt = tk.Text(frm, wrap="word", height=16, relief="solid", bd=1,
                          padx=8, pady=8)
            txt.insert("1.0", TEXTO_ISENCAO)
            txt.configure(state="disabled")
            txt.pack(fill="both", expand=True, pady=(8, 8))

            ttk.Label(frm, text=f"Arquivos que terão SOMENTE o campo de controle "
                                f"alterado ({len(arquivos)}):").pack(anchor="w")
            lst = tk.Listbox(frm, height=min(6, max(2, len(arquivos))))
            for r in arquivos:
                lst.insert("end", f"{r.nome}   [{r.resumo_correcao}]")
            lst.pack(fill="x", pady=(2, 8))

            self.var_bkp = tk.BooleanVar(value=True)
            ttk.Checkbutton(frm, variable=self.var_bkp,
                            text=f"Criar cópia de segurança dos arquivos originais "
                                 f"(subpasta '{PASTA_BACKUP}')").pack(anchor="w", pady=(0, 4))

            self.var = tk.BooleanVar(value=False)
            ttk.Checkbutton(frm, variable=self.var, command=self._alterna,
                            text="Li, compreendi e aceito os termos acima; "
                                 "assumo a responsabilidade pelo ajuste."
                            ).pack(anchor="w")

            bts = ttk.Frame(frm)
            bts.pack(fill="x", pady=(10, 0))
            self.bt_ok = ttk.Button(bts, text="Corrigir campo de controle",
                                    command=self._ok, state="disabled")
            self.bt_ok.pack(side="right")
            ttk.Button(bts, text="Cancelar", command=self.destroy
                       ).pack(side="right", padx=6)

            self.protocol("WM_DELETE_WINDOW", self.destroy)
            self.bind("<Escape>", lambda e: self.destroy())
            self.update_idletasks()
            x = mestre.winfo_rootx() + (mestre.winfo_width() - self.winfo_width()) // 2
            y = mestre.winfo_rooty() + (mestre.winfo_height() - self.winfo_height()) // 2
            self.geometry(f"+{max(x, 0)}+{max(y, 0)}")
            self.grab_set()
            self.focus_set()
            self.wait_window(self)

        def _alterna(self):
            self.bt_ok.configure(state="normal" if self.var.get() else "disabled")

        def _ok(self):
            self.aceito = bool(self.var.get())
            self.backup = bool(self.var_bkp.get())
            self.destroy()

    class App(tk.Tk):
        COLUNAS = (
            ("arquivo", "Arquivo", 230, "w"),
            ("tipo", "Tipo", 60, "center"),
            ("cmp", "Competência", 105, "center"),
            ("ctrl_arq", "Controle no arquivo", 150, "center"),
            ("situacao", "Situação", 260, "w"),
            ("pasta", "Pasta", 260, "w"),
        )

        def __init__(self):
            import time
            super().__init__()
            t0 = time.perf_counter()
            self.withdraw()
            self._carregar_imagens()
            self._aplicar_icone()
            st = ttk.Style(self)
            if "vista" in st.theme_names():
                st.theme_use("vista")
            elif "clam" in st.theme_names():
                st.theme_use("clam")
            splash = Splash(self, self.img_splash)
            splash.update()

            self.title(f"{APP_NOME} {APP_VERSAO}")
            larg = min(1150, self.winfo_screenwidth() - 40)
            alt = min(680, self.winfo_screenheight() - 80)
            px = max(0, (self.winfo_screenwidth() - larg) // 2)
            py = max(0, (self.winfo_screenheight() - alt) // 2 - 20)
            self.geometry(f"{larg}x{alt}+{px}+{py}")
            self.minsize(860, 500)
            self.resultados: Dict[str, Resultado] = {}
            self.fila: "queue.Queue" = queue.Queue()
            self.ocupado = False

            self.var_status = tk.StringVar(value="Adicione arquivos ou abra uma pasta com arquivos de BPA, APAC ou RAAS.")

            self._montar()
            self.after(100, self._processar_fila)
            decorrido = int((time.perf_counter() - t0) * 1000)
            self.after(max(0, SPLASH_MINIMO_MS - decorrido),
                       lambda: self._fim_splash(splash))

        def _fim_splash(self, splash):
            splash.fechar()
            self.deiconify()
            self.lift()
            self.focus_force()

        def _carregar_imagens(self):
            self.img_splash = self.img_sobre = self.img_topo = None
            prontas = {}
            for nome in ("logo_carregamento", "logo_sobre", "logo_topo", "icone_64"):
                c = _recurso(f"{nome}.png")
                if c:
                    try:
                        prontas[nome] = tk.PhotoImage(file=c)
                    except tk.TclError:
                        pass
            logo = None
            if len(prontas) < 4:
                caminho = _recurso("logo.png")
                if caminho:
                    try:
                        logo = tk.PhotoImage(file=caminho)
                    except tk.TclError:
                        logo = None
            def obter(nome, largura):
                if nome in prontas:
                    return prontas[nome]
                if logo is None:
                    return None
                fator = max(1, round(logo.width() / largura))
                return logo.subsample(fator, fator)
            self.img_splash = obter("logo_carregamento", 440)
            self.img_sobre = obter("logo_sobre", 300)
            self.img_topo = obter("logo_topo", 84)
            self._icone_png = obter("icone_64", 64)

        def _aplicar_icone(self):
            ico = _recurso("icone.ico")
            aplicado = False
            if ico and sys.platform.startswith("win"):
                try:
                    self.iconbitmap(default=ico)
                    aplicado = True
                except tk.TclError:
                    pass
            if not aplicado and getattr(self, "_icone_png", None) is not None:
                try:
                    self.iconphoto(True, self._icone_png)
                except tk.TclError:
                    pass

        def _montar(self):

            topo = ttk.Frame(self, padding=(8, 8, 8, 4))
            topo.pack(fill="x")
            ttk.Button(topo, text="Adicionar arquivos...", command=self.abrir_arquivos
                       ).pack(side="left")
            ttk.Button(topo, text="Abrir pasta...", command=self.abrir_pasta
                       ).pack(side="left", padx=4)
            ttk.Button(topo, text="Reanalisar", command=self.reanalisar
                       ).pack(side="left")
            ttk.Button(topo, text="Limpar lista", command=self.limpar
                       ).pack(side="left", padx=4)

            ttk.Button(topo, text="Sobre", command=self.sobre).pack(side="right")
            if self.img_topo is not None:
                lg = tk.Label(topo, image=self.img_topo, cursor="hand2")
                lg.pack(side="right", padx=(0, 10))
                lg.bind("<Button-1>", lambda e: self.sobre())


            painel = ttk.PanedWindow(self, orient="vertical")
            painel.pack(fill="both", expand=True, padx=8, pady=4)

            frm_tab = ttk.Frame(painel)
            self.tree = ttk.Treeview(frm_tab, columns=[c[0] for c in self.COLUNAS],
                                     show="headings", selectmode="extended")
            for cid, tit, larg, anc in self.COLUNAS:
                self.tree.heading(cid, text=tit, command=lambda c=cid: self._ordenar(c, False))
                self.tree.column(cid, width=larg, anchor=anc, stretch=(cid in ("arquivo", "pasta")))
            sy = ttk.Scrollbar(frm_tab, orient="vertical", command=self.tree.yview)
            sx = ttk.Scrollbar(frm_tab, orient="horizontal", command=self.tree.xview)
            self.tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
            self.tree.grid(row=0, column=0, sticky="nsew")
            sy.grid(row=0, column=1, sticky="ns")
            sx.grid(row=1, column=0, sticky="ew")
            frm_tab.rowconfigure(0, weight=1)
            frm_tab.columnconfigure(0, weight=1)
            self.tree.tag_configure(OK, background="#e3f4e1")
            self.tree.tag_configure(CORRIGIDO, background="#d4ecfa")
            self.tree.tag_configure(OK_ALT, background="#fff3cd")
            self.tree.tag_configure(DIVERGENTE, background="#f8d7da")
            self.tree.tag_configure(ERRO, background="#e9e9e9")
            self.tree.bind("<<TreeviewSelect>>", self._mostrar_detalhes)
            self.tree.bind("<Delete>", lambda e: self.remover_selecionados())
            painel.add(frm_tab, weight=3)

            frm_det = ttk.LabelFrame(painel, text="Detalhes do arquivo selecionado", padding=4)
            self.txt = tk.Text(frm_det, wrap="none", height=12, font=("Consolas", 9)
                               if sys.platform.startswith("win") else ("Courier", 10))
            sdy = ttk.Scrollbar(frm_det, orient="vertical", command=self.txt.yview)
            sdx = ttk.Scrollbar(frm_det, orient="horizontal", command=self.txt.xview)
            self.txt.configure(yscrollcommand=sdy.set, xscrollcommand=sdx.set, state="disabled")
            self.txt.grid(row=0, column=0, sticky="nsew")
            sdy.grid(row=0, column=1, sticky="ns")
            sdx.grid(row=1, column=0, sticky="ew")
            frm_det.rowconfigure(0, weight=1)
            frm_det.columnconfigure(0, weight=1)
            painel.add(frm_det, weight=2)

            base = ttk.Frame(self, padding=(8, 4, 8, 4))
            base.pack(fill="x")
            ttk.Button(base, text="Corrigir selecionados", command=self.corrigir_selecionados
                       ).pack(side="left")
            ttk.Button(base, text="Corrigir todos os divergentes",
                       command=self.corrigir_divergentes).pack(side="left", padx=4)
            ttk.Button(base, text="Exportar relatório (CSV)...", command=self.exportar_csv
                       ).pack(side="left", padx=12)
            self.lbl_resumo = ttk.Label(base, text="")
            self.lbl_resumo.pack(side="right")

            rod = ttk.Frame(self, padding=(8, 0, 8, 6))
            rod.pack(fill="x")
            self.prog = ttk.Progressbar(rod, mode="determinate", length=200)
            self.prog.pack(side="right")
            ttk.Label(rod, textvariable=self.var_status).pack(side="left", fill="x", expand=True)

        def metodo(self) -> str:
            return APAC_POR_APAC

        def _valores(self, r: Resultado):
            situacao = SITUACAO_TEXTO[r.situacao]
            if r.situacao == ERRO:
                situacao += f": {r.mensagem}"
            if r.tipo == "RAAS" and r.controle_calculado is not None:
                cab_ok = r.controle_arquivo == f"{r.controle_calculado:04d}"
                n_err = len(r.raas_linhas_erradas)
                partes = []
                if not cab_ok:
                    partes.append("cabeçalho")
                if n_err:
                    partes.append(f"{n_err} linha(s)")
                if partes and r.situacao == DIVERGENTE:
                    situacao += " - " + " e ".join(partes)
            return (r.nome, r.tipo or "-", r.competencia, r.controle_arquivo,
                    situacao, os.path.dirname(os.path.abspath(r.caminho)))

        def _atualizar_linha(self, iid: str, r: Resultado):
            self.resultados[iid] = r
            if self.tree.exists(iid):
                self.tree.item(iid, values=self._valores(r), tags=(r.situacao,))
            else:
                self.tree.insert("", "end", iid=iid, values=self._valores(r),
                                 tags=(r.situacao,))
            self._resumo()

        def _resumo(self):
            cont: Dict[str, int] = {}
            for r in self.resultados.values():
                cont[r.situacao] = cont.get(r.situacao, 0) + 1
            partes = [f"{len(self.resultados)} arquivo(s)"]
            for s in (OK, CORRIGIDO, DIVERGENTE, OK_ALT, ERRO):
                if cont.get(s):
                    partes.append(f"{SITUACAO_TEXTO[s]}: {cont[s]}")
            self.lbl_resumo.configure(text="   |   ".join(partes))

        def _mostrar_detalhes(self, _evt=None):
            sel = self.tree.selection()
            texto = ""
            if sel:
                r = self.resultados.get(sel[0])
                if r:
                    texto = r.detalhes
                    if r.situacao == CORRIGIDO:
                        texto = f">>> {r.mensagem}\n\n" + texto
                if len(sel) > 1:
                    texto = f"({len(sel)} arquivos selecionados; exibindo o primeiro)\n\n" + texto
            self.txt.configure(state="normal")
            self.txt.delete("1.0", "end")
            self.txt.insert("1.0", texto)
            self.txt.configure(state="disabled")

        def _ordenar(self, col: str, desc: bool):
            itens = [(self.tree.set(k, col), k) for k in self.tree.get_children("")]
            itens.sort(key=lambda t: t[0].lower(), reverse=desc)
            for i, (_, k) in enumerate(itens):
                self.tree.move(k, "", i)
            self.tree.heading(col, command=lambda: self._ordenar(col, not desc))

        def abrir_arquivos(self):
            arqs = filedialog.askopenfilenames(
                parent=self, title="Selecione arquivos de BPA, APAC ou RAAS",
                filetypes=[("Todos os arquivos", "*.*"), ("Texto", "*.txt")])
            if arqs:
                self._analisar(list(arqs), ignorar_desconhecidos=False)

        def abrir_pasta(self):
            pasta = filedialog.askdirectory(parent=self, title="Selecione a pasta")
            if not pasta:
                return
            arqs = []
            for nome in sorted(os.listdir(pasta)):
                c = os.path.join(pasta, nome)
                if os.path.isfile(c):
                    arqs.append(c)
            if not arqs:
                messagebox.showinfo(APP_NOME, "A pasta não tem arquivos.", parent=self)
                return
            if self.ocupado:
                messagebox.showinfo(APP_NOME, "Aguarde a análise em andamento.", parent=self)
                return
            self.limpar()
            self._analisar(arqs, ignorar_desconhecidos=True)

        def reanalisar(self):
            if self.resultados:
                self._analisar([r.caminho for r in self.resultados.values()],
                               ignorar_desconhecidos=False)

        def limpar(self):
            if self.ocupado:
                return
            self.tree.delete(*self.tree.get_children(""))
            self.resultados.clear()
            self._mostrar_detalhes()
            self._resumo()
            self.var_status.set("Lista limpa.")

        def remover_selecionados(self):
            for iid in self.tree.selection():
                self.tree.delete(iid)
                self.resultados.pop(iid, None)
            self._mostrar_detalhes()
            self._resumo()

        def _analisar(self, caminhos: List[str], ignorar_desconhecidos: bool):
            if self.ocupado:
                messagebox.showinfo(APP_NOME, "Aguarde a análise em andamento.", parent=self)
                return
            self.ocupado = True
            self.prog.configure(maximum=len(caminhos), value=0)
            metodo = self.metodo()

            def trabalho():
                ignorados = 0
                for i, c in enumerate(caminhos, 1):
                    r = analisar_arquivo(c, metodo)
                    if ignorar_desconhecidos and not r.tipo:
                        ignorados += 1
                    else:
                        self.fila.put(("res", r))
                    self.fila.put(("prog", i, len(caminhos), os.path.basename(c)))
                self.fila.put(("fim", len(caminhos), ignorados))

            threading.Thread(target=trabalho, daemon=True).start()

        def _iid(self, caminho: str) -> str:
            return os.path.normcase(os.path.abspath(caminho))

        def _processar_fila(self):
            try:
                while True:
                    msg = self.fila.get_nowait()
                    if msg[0] == "res":
                        r = msg[1]
                        self._atualizar_linha(self._iid(r.caminho), r)
                    elif msg[0] == "prog":
                        _, i, tot, nome = msg
                        self.prog.configure(value=i)
                        self.var_status.set(f"Analisando {i}/{tot}: {nome}")
                    elif msg[0] == "fim":
                        _, tot, ign = msg
                        self.ocupado = False
                        txt = f"Análise concluída: {tot - ign} arquivo(s)."
                        if ign:
                            txt += f" {ign} arquivo(s) da pasta ignorado(s) (não são BPA/APAC/RAAS)."
                        self.var_status.set(txt)
                        self._mostrar_detalhes()
            except queue.Empty:
                pass
            self.after(80, self._processar_fila)

        def corrigir_selecionados(self):
            sel = [self.resultados[i] for i in self.tree.selection() if i in self.resultados]
            if not sel:
                messagebox.showinfo(APP_NOME, "Selecione na lista os arquivos a corrigir.",
                                    parent=self)
                return
            self._corrigir([r for r in sel if r.corrigivel],
                           len([r for r in sel if not r.corrigivel]))

        def corrigir_divergentes(self):
            alvo = [r for r in self.resultados.values() if r.situacao == DIVERGENTE]
            if not alvo:
                messagebox.showinfo(APP_NOME, "Não há arquivos com campo de controle divergente.",
                                    parent=self)
                return
            self._corrigir(alvo, 0)

        def _corrigir(self, alvo: List[Resultado], nao_corrigiveis: int):
            if self.ocupado:
                messagebox.showinfo(APP_NOME, "Aguarde a análise em andamento.", parent=self)
                return
            if not alvo:
                messagebox.showinfo(APP_NOME, "Nenhum dos arquivos selecionados precisa "
                                              "ou pode ser corrigido.", parent=self)
                return
            alt = [r for r in alvo if r.situacao == OK_ALT]
            if alt and not messagebox.askyesno(
                    APP_NOME,
                    f"{len(alt)} arquivo(s) de APAC conferem pelo OUTRO método de contagem "
                    f"do nº da APAC. Corrigir mesmo assim pelo método escolhido "
                    f"(nº da APAC uma vez por APAC)?", parent=self, icon="warning"):
                alvo = [r for r in alvo if r.situacao != OK_ALT]
                if not alvo:
                    return

            dlg = DialogoIsencao(self, alvo)
            if not dlg.aceito:
                self.var_status.set("Correção cancelada pelo usuário.")
                return

            metodo, backup = self.metodo(), dlg.backup
            ok = falha = 0
            erros: List[str] = []
            for r in alvo:
                sucesso, msg, novo = corrigir_arquivo(r.caminho, metodo, backup)
                if not sucesso:
                    novo.mensagem = msg
                self._atualizar_linha(self._iid(r.caminho), novo)
                if sucesso:
                    ok += 1
                else:
                    falha += 1
                    erros.append(f"{r.nome}: {msg}")
            self._mostrar_detalhes()
            texto = f"Arquivos corrigidos: {ok}"
            if falha:
                texto += f"\nFalhas: {falha}\n\n" + "\n".join(erros[:15])
            if nao_corrigiveis:
                texto += f"\n\n{nao_corrigiveis} selecionado(s) já estavam corretos " \
                         f"ou não puderam ser analisados."
            if ok and backup:
                texto += f"\n\nCópias de segurança na subpasta '{PASTA_BACKUP}' " \
                         f"de cada arquivo."
            self.var_status.set(f"Correção concluída: {ok} corrigido(s), {falha} falha(s).")
            (messagebox.showwarning if falha else messagebox.showinfo)(APP_NOME, texto,
                                                                        parent=self)

        def exportar_csv(self):
            if not self.resultados:
                messagebox.showinfo(APP_NOME, "Não há resultados para exportar.", parent=self)
                return
            nome = f"conferente_sia_{_dt.datetime.now():%Y%m%d_%H%M%S}.csv"
            destino = filedialog.asksaveasfilename(
                parent=self, title="Salvar relatório", defaultextension=".csv",
                initialfile=nome, filetypes=[("CSV", "*.csv")])
            if not destino:
                return
            try:
                with open(destino, "w", newline="", encoding="utf-8-sig") as f:
                    w = csv.writer(f, delimiter=";")
                    w.writerow(["arquivo", "pasta", "tipo", "competencia",
                                "controle_arquivo", "controle_calculado",
                                "controle_outro_metodo_apac", "situacao", "mensagem",
                                "avisos"])
                    for iid in self.tree.get_children(""):
                        r = self.resultados[iid]
                        w.writerow([
                            r.nome, os.path.dirname(os.path.abspath(r.caminho)), r.tipo,
                            r.competencia, r.controle_arquivo,
                            "" if r.controle_calculado is None else f"{r.controle_calculado:04d}",
                            "" if r.controle_alternativo is None else f"{r.controle_alternativo:04d}",
                            SITUACAO_TEXTO[r.situacao], r.mensagem, r.avisos_total])
            except OSError as e:
                messagebox.showerror(APP_NOME, f"Não foi possível salvar: {e}", parent=self)
                return
            self.var_status.set(f"Relatório salvo em {destino}")

        def sobre(self):
            DialogoSobre(self, self.img_sobre)

    app = App()
    iniciais: List[str] = []
    for a in sys.argv[1:]:
        if os.path.isdir(a):
            iniciais += [os.path.join(a, n) for n in sorted(os.listdir(a))
                         if os.path.isfile(os.path.join(a, n))]
        elif os.path.isfile(a):
            iniciais.append(a)
    if iniciais:
        app.after(200, lambda: app._analisar(iniciais, ignorar_desconhecidos=False))
    app.mainloop()


if __name__ == "__main__":
    _iniciar_interface()

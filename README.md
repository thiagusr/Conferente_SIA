<p align="center">
  <picture><img src="img/logo.png" alt="Conferente SIA" width="420"></picture>
</p>

<h3 align="center">Conferência e ajuste do campo controle dos arquivos de produção do SIA/SUS</h3>

<p align="center">
  <picture><img alt="Plataforma" src="https://img.shields.io/badge/Windows-8.1%20%7C%2010%20%7C%2011-0066af"></picture>
  <picture><img alt="Python" src="https://img.shields.io/badge/Python-3.8%2B-af4900"></picture>
  <picture><img alt="Licença" src="https://img.shields.io/badge/licen%C3%A7a-GPL%20v3-af4900"></picture>
  <a href="https://github.com/thiagusr/Conferente_SIA/releases"><img alt="Baixar programa" src="https://img.shields.io/badge/baixar-programa%20%E2%87%93-0066af"></a>
</p>

<p align="center">
  <a href="#-sobre">Sobre</a> •
  <a href="#-telas-do-sistema">Telas</a> •
  <a href="#-download-e-uso-rápido">Download</a> •
  <a href="#-como-usar">Como usar</a> •
  <a href="#-como-o-campo-controle-é-calculado">Cálculos</a> •
  <a href="#-requisitos-mínimos">Requisitos</a> •
  <a href="#-como-compilar">Compilar</a> •
  <a href="#-perguntas-frequentes">FAQ</a>
</p>

---

> [!WARNING]
> **Projeto independente e não oficial.** Não possui vínculo, representação ou endosso do Ministério da Saúde ou do DATASUS. O uso do programa é de inteira responsabilidade do usuário. Um campo de controle correto **não** garante que o arquivo será aceito: a crítica oficial continua sendo a do sistema do Ministério da Saúde.

## 📋 Sobre

O **Conferente SIA** é um aplicativo idealizado para auxiliar nos ajustes do campo controle dos arquivos de produção **BPA**, **RAAS** e **APAC**. Foi desenvolvido durante atuação na Equipe de Processamento da Secretaria Municipal de Saúde de Porto Alegre/RS.

O campo controle é um número de verificação gravado no cabeçalho de cada arquivo de exportação. Quando ele não confere com o conteúdo do arquivo, o arquivo é recusado no processamento. O Conferente SIA recalcula esse número a partir do próprio arquivo, mostra onde está a diferença e, se o usuário quiser, corrige **somente** o campo controle.

### Principais recursos

| Recurso | Descrição |
|---|---|
| 📂 **Vários arquivos de uma vez** | Adicione arquivos avulsos ou abra uma pasta inteira. O tipo é reconhecido pelo cabeçalho, sem depender do nome ou da extensão. |
| 🔎 **Conferência detalhada** | Para cada arquivo, mostra o controle gravado, o calculado e todas as somas usadas no cálculo. |
| 🧾 **RAAS por linha** | Confere também o controle gravado em cada linha 15 e 16 do RAAS (regra usada pelas versões 02.33 a 02.35 do gerador, não descrita no manual). |
| 🎨 **Situação por cores** | Verde = correto · Vermelho = divergente · Amarelo = verificar · Azul = corrigido · Cinza = não analisado. |
| 🛠️ **Correção segura** | Grava somente os caracteres do campo controle, cria cópia de segurança (opcional) e confere o arquivo de novo depois de gravar. |
| ⚠️ **Aviso de isenção** | Antes de qualquer correção, exibe o aviso de isenção de responsabilidade, que precisa ser aceito. |
| 📊 **Relatório** | Exporta o resultado da conferência em CSV (abre no Excel). |
| 💼 **Sem instalação** | Executável único para Windows, que roda sem Python e sem permissão de administrador. |

---

## 📸 Telas do sistema

<table>
  <tr>
    <td align="center" width="50%">
      <picture><img src="prints/print1.png" alt="Tela principal com o resultado da conferência"></picture>
      <br><sub><b>1. Conferência:</b> cada arquivo com a sua situação. Verde = correto, vermelho = divergente.</sub>
    </td>
    <td align="center" width="50%">
      <picture><img src="prints/print2.png" alt="Detalhes do cálculo do arquivo selecionado"></picture>
      <br><sub><b>2. Detalhes:</b> ao clicar em um arquivo, o painel inferior mostra todas as somas do cálculo.</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <picture><img src="prints/print4.png" alt="Aviso de isenção de responsabilidade antes da correção"></picture>
      <br><sub><b>3. Aviso de isenção:</b> antes de corrigir, é preciso aceitar os termos e escolher se cria a cópia de segurança.</sub>
    </td>
    <td align="center" width="50%">
      <picture><img src="prints/print5.png" alt="Arquivo corrigido e conferido novamente"></picture>
      <br><sub><b>4. Corrigido:</b> o campo controle é gravado e o arquivo é conferido de novo.</sub>
    </td>
  </tr>
</table>

---

## 📥 Download e uso rápido

1. Baixe o arquivo **`Conferente SIA.exe`** na página de [**Releases**](https://github.com/thiagusr/Conferente_SIA/releases).
2. Salve-o em qualquer pasta (por exemplo, na Área de Trabalho ou em Documentos).
3. Dê dois cliques. **Não precisa instalar**, não precisa de Python e não precisa de administrador.

> [!TIP]
> Também é possível **arrastar arquivos ou pastas** sobre o `Conferente SIA.exe`: o programa já abre conferindo esses arquivos.

---

## 🧭 Como usar

1. **Carregue os arquivos**
   - **Adicionar arquivos...**: escolhe um ou mais arquivos e os acrescenta à lista.
   - **Abrir pasta...**: limpa a lista e carrega todos os arquivos de BPA, APAC e RAAS da pasta escolhida (os demais arquivos da pasta são ignorados).
2. **Confira o resultado** na coluna *Situação*. Clique em um arquivo para ver os detalhes do cálculo no painel inferior.
3. **Corrija, se necessário**
   - **Corrigir selecionados**: corrige os arquivos marcados na lista.
   - **Corrigir todos os divergentes**: corrige todos os arquivos em vermelho.
4. **Leia e aceite o aviso de isenção.** Na mesma janela, escolha se quer criar a cópia de segurança (recomendado).
5. Se quiser, use **Exportar relatório (CSV)...** para guardar o resultado.

### Outros comandos

| Comando | O que faz |
|---|---|
| **Reanalisar** | Confere de novo todos os arquivos da lista (útil se algum foi alterado por fora). |
| **Limpar lista** | Remove todos os arquivos da lista (não apaga nada do disco). |
| **Tecla Delete** | Remove da lista os arquivos selecionados. |
| **Clique no cabeçalho da coluna** | Ordena a lista por aquela coluna. |
| **Sobre** (ou clique no logo) | Mostra informações do programa, desenvolvedores e licença. |

### O que significa cada situação

| Cor | Situação | Significado |
|---|---|---|
| 🟩 | **Correto** | O campo controle gravado é igual ao calculado (no RAAS, também o de cada linha). |
| 🟥 | **Divergente** | O controle gravado é diferente do calculado. No RAAS, a coluna informa se a diferença está no *cabeçalho*, nas *linhas* ou em ambos. |
| 🟨 | **Verificar** | Só no APAC: o arquivo só confere se o nº da APAC for somado em cada procedimento. A correção pede confirmação extra. |
| 🟦 | **Corrigido** | O campo controle foi gravado e conferido novamente. |
| ⬜ | **Não analisado** | Arquivo não reconhecido como BPA, APAC ou RAAS, ou que não pôde ser lido. |

### O painel de detalhes

Ao clicar em um arquivo, o painel inferior mostra:

- **Cálculo**: cada soma usada, o total, o resto da divisão por 1111 e o resultado.
- **Informativo – quantidade do cabeçalho**: o cabeçalho tem um campo (posições 014 a 019) que declara quantos registros o arquivo deveria ter: linhas de produção no BPA, APACs no APAC e folhas no RAAS. O programa conta os registros que realmente existem e compara. Se forem diferentes, normalmente houve registros excluídos ou incluídos depois da geração, ou o cabeçalho foi editado. Esse campo **não** entra no cálculo do controle e **não** é corrigido pelo programa.
- **Avisos**: campos numéricos em branco ou com letras, linhas com identificação que não existe no leiaute, cabeçalho com tamanho fora do padrão etc.

---

## 🧮 Como o campo controle é calculado

Todos os tipos de arquivo seguem a mesma ideia final:

```
controle = (soma mod 1111) + 1111        →  resultado sempre entre 1111 e 2221
```

O que muda de um tipo para outro é **o que entra na soma**. As posições abaixo seguem a numeração dos leiautes oficiais (a 1ª posição da linha é a posição 1).

### BPA – Boletim de Produção Ambulatorial

**Cabeçalho reconhecido por:** `01#BPA#` · **Campo controle:** posições **026 a 029**

| Linha | Campo | Posições |
|---|---|---|
| 02 (BPA consolidado) | código do procedimento (`prd-pa`) | 027 a 036 |
| 02 (BPA consolidado) | quantidade (`prd-qt`) | 040 a 045 |
| 03 (BPA individualizado) | código do procedimento (`prd-pa`) | 050 a 059 |
| 03 (BPA individualizado) | quantidade (`prd-qt`) | 089 a 094 |

```
soma = Σ (código do procedimento + quantidade) de todas as linhas 02 e 03
```

### APAC – Autorização de Procedimentos Ambulatoriais

**Cabeçalho reconhecido por:** `01#APAC` · **Campo controle:** posições **020 a 023**

| Linha | Campo | Posições |
|---|---|---|
| 13 (procedimentos) | código do procedimento (`pap_codproc`) | 022 a 031 |
| 13 (procedimentos) | quantidade (`pap_qtdprod`) | 038 a 044 |
| 14 (corpo da APAC) | número da APAC (`apa_num`) | 009 a 021 |

```
soma = Σ (código do procedimento + quantidade) de todas as linhas 13
     + Σ número da APAC de todas as linhas 14   (uma vez por APAC)
```

> O leiaute não deixa claro se o número da APAC entra uma vez por APAC ou uma vez por procedimento. O programa usa **uma vez por APAC**. Se um arquivo só conferir somando o número em cada procedimento, ele aparece como **Verificar** (amarelo).

### RAAS – Registro das Ações Ambulatoriais de Saúde

**Cabeçalho reconhecido por:** `01#RAS#` · **Campo controle:** posições **020 a 023**

O RAAS tem **dois** tipos de campo controle: o do cabeçalho e o de cada linha.

#### 1) Controle do cabeçalho

| Linha | Campo | Posições |
|---|---|---|
| 16 (ações) | código da ação (`ras_acao`) | 041 a 050 |
| 16 (ações) | quantidade (`ras_qtd`) | 086 a 091 |
| 15 (paciente) | CNES (`ras_codcnes`) | 011 a 017 |
| 15 (paciente) | CNS do paciente (`ras_cnspct`) | 018 a 032 |

```
soma = Σ (código da ação + quantidade) de TODAS as linhas 16
     + Σ (CNES + CNS)  contando CADA PACIENTE UMA ÚNICA VEZ
```

> [!IMPORTANT]
> **Diferença em relação ao manual.** O manual diz apenas "somar CNES + CNS do paciente das linhas 15". Na prática, o gerador conta **cada paciente uma única vez**, mesmo que ele tenha várias folhas no arquivo (o par CNES + CNS é usado como chave). Pacientes identificados por CPF têm o CNS zerado (`000000000000000`), então todos eles formam um único par: o CNES deles entra **uma vez só** e o CPF **não** entra na soma.
>
> Por isso, arquivos sem pacientes repetidos conferem pela leitura literal do manual, mas arquivos com pacientes repetidos não. Regra confirmada em 17 arquivos reais (versões 02.33 a 02.35).

**Exemplo** (dados fictícios): um paciente com CNES `1234567` e CNS `700000000000000`, com duas folhas no arquivo e uma ação em cada uma:

| Parcela | Valor |
|---|---|
| Ação `0301080208`, quantidade 1 | 301.080.209 |
| Ação `0301080216`, quantidade 2 | 301.080.218 |
| CNES + CNS (**uma vez**, apesar das duas folhas) | 700.000.001.234.567 |
| **Soma** | **700.000.603.394.994** |
| 700.000.603.394.994 mod 1111 | 484 |
| 484 + 1111 | **1595** ← campo controle |

Se o CNES + CNS fosse somado nas duas folhas (leitura literal do manual), o resultado seria 1430, que o SIA não aceita.

#### 2) Controle de cada linha (linhas 15 e 16)

Nas versões 02.33 a 02.35 do gerador, o campo **reservado (filler)** de cada linha 15 e 16, que o manual descreve como "em branco", traz o controle da própria linha:

| Linha | Soma das posições | Controle gravado nas posições |
|---|---|---|
| 15 | 001 a 402 | 403 a 406 |
| 16 | 001 a 106 | 107 a 110 |

1. Somar o **código ASCII de cada caractere** da linha (todos, inclusive letras e brancos), da posição 001 até a anterior ao controle.
   Exemplos: `"0"` = 48, `"9"` = 57, branco = 32, `"A"` = 65.
2. Obter o resto da divisão da soma por 1111.
3. Somar 1111.
4. Somar a cada dígito do resultado, na ordem, os deslocamentos **168, 167, 182 e 173**.
5. Gravar os 4 caracteres correspondentes a esses códigos (tabela ISO-8859-1 / Latin-1).

**Exemplo** (linha 16 fictícia):

| Passo | Resultado |
|---|---|
| 1. Soma dos códigos das posições 001 a 106 | 5362 |
| 2. 5362 ÷ 1111 = 4, resto | 918 |
| 3. 918 + 1111 | **2029** |
| 4. 2+168 · 0+167 · 2+182 · 9+173 | 170 · 167 · 184 · 182 |
| 5. Caracteres gravados | `ª§¸¶` |

> [!NOTE]
> Os arquivos são gravados em UTF-8, onde cada um desses caracteres ocupa 2 bytes. Por isso as linhas 15 e 16 têm 4 bytes a mais do que o leiaute indica. Se alguém abrir o arquivo num editor com a codificação errada e salvar, esses caracteres viram `    ` e o controle de todas as linhas se perde. O Conferente SIA detecta e recalcula.

---

## 🛡️ O que a correção altera (e o que não altera)

| Tipo | O que é regravado |
|---|---|
| BPA | Somente as 4 posições do campo controle do cabeçalho. |
| APAC | Somente as 4 posições do campo controle do cabeçalho. |
| RAAS | As 4 posições do campo controle do cabeçalho e, nas linhas com controle de linha divergente, os 4 caracteres do campo reservado. |

- Nenhum outro dado é alterado, conferido ou validado: procedimentos, quantidades, CNES, CNS, competência, quantidade de folhas/linhas etc. continuam exatamente como estão.
- Antes de gravar, o programa lê o arquivo de novo para garantir que ele não mudou desde a análise.
- Depois de gravar, confere o arquivo outra vez. Se o resultado não bater, avisa.
- Com a **cópia de segurança** marcada, o original é copiado antes para a subpasta `backup_conferente_sia`, ao lado do arquivo, com data e hora no nome (por exemplo, `ARQUIVO.SET.20261128_101500.bak`).
- O tamanho do arquivo não muda, com uma exceção: arquivos RAAS cujo campo reservado foi corrompido por um editor (`    `) ficam alguns bytes menores, porque os caracteres corrompidos ocupavam mais espaço.

---

## 💻 Requisitos mínimos

### Para usar o executável (`Conferente SIA.exe`)

| Item | Requisito |
|---|---|
| Sistema operacional | Windows 8.1, 10 ou 11, 64 bits |
| Python | **Não precisa** (já vem dentro do executável) |
| Permissão | **Não precisa** de administrador |
| Processador | Qualquer processador x64 compatível com o Windows acima |
| Memória | ~100 MB livres |
| Disco | ~15 MB para o executável e ~40 MB temporários na pasta `%TEMP%` do usuário, enquanto o programa está aberto |
| Tela | Resolução mínima de 1024 × 768 |
| Arquivos | Permissão de leitura nos arquivos conferidos; para corrigir, permissão de escrita na pasta deles (onde também fica a cópia de segurança) |

> O executável segue a arquitetura do Python usado para compilá-lo: compilado com Python 64 bits, roda apenas em Windows 64 bits. Versões recentes do Python não funcionam no Windows 7.

### Para rodar pelo código-fonte

- Python **3.7 ou mais novo** com **tkinter** (no Windows, já vem no instalador do python.org).
- Funciona em Windows, Linux e macOS. No Linux, pode ser preciso instalar o tkinter à parte (ex.: `sudo apt install python3-tk`).
- Nenhuma biblioteca externa.

```bash
python conferente_sia.py
python conferente_sia.py ARQUIVO1.SET ARQUIVO2.OUT
python conferente_sia.py C:\pasta\com\arquivos
```

### Para compilar

- Windows 8.1, 10 ou 11.
- Python **3.8 ou mais novo** (recomendado 3.12 ou 3.13, 64 bits), instalado "para o usuário atual" (não precisa de administrador). O instalador da versão usada no projeto fica na pasta `dependencias`.
- Internet **não** é necessária: o PyInstaller é instalado a partir da pasta `dependencias`. Sem essa pasta (ou se a instalação por ela falhar), o `compilar.bat` baixa a versão mais recente pela internet.

---

## 📚 Bibliotecas utilizadas

### Em execução (somente biblioteca padrão do Python)

| Módulo | Uso no programa |
|---|---|
| `tkinter`, `tkinter.ttk` | Janelas, botões, lista, barra de progresso. |
| `tkinter.filedialog` | Janelas de escolha de arquivos e pastas. |
| `tkinter.messagebox` | Mensagens e confirmações. |
| `tkinter.font` | Fontes da janela Sobre. |
| `os` | Caminhos, listagem de pastas, tamanho e substituição de arquivos. |
| `sys` | Argumentos da linha de comando e detecção do executável compilado. |
| `shutil` | Cópia de segurança e permissões do arquivo corrigido. |
| `csv` | Exportação do relatório. |
| `datetime` | Data e hora no nome das cópias de segurança e dos relatórios. |
| `threading`, `queue` | Análise em segundo plano, sem travar a janela. |
| `dataclasses`, `typing`, `__future__` | Estrutura dos resultados e anotações de tipo. |
| `time` | Tempo mínimo da tela de carregamento. |
| `ctypes` | Só no Windows: nitidez em telas de alta resolução e ícone próprio na barra de tarefas. |
| `webbrowser` | Abrir os links da janela Sobre no navegador. |

### Para compilar (instaladas automaticamente pelo `compilar.bat`)

| Pacote | Uso |
|---|---|
| [PyInstaller](https://pyinstaller.org) | Gera o executável único com o Python e as imagens embutidos. |
| `pyinstaller-hooks-contrib`, `altgraph`, `pefile`, `pywin32-ctypes`, `packaging`, `setuptools` | Dependências do próprio PyInstaller, instaladas junto com ele. |

Nenhum desses pacotes vai para dentro do executável: eles só são usados para compilar. A versão exata usada no projeto está em `dependencias/requirements.txt`.

---

## 🔨 Como compilar

1. **Baixe o projeto**:
   - Pelo GitHub: botão **Code → Download ZIP** e extraia; ou
   - Pelo Git: `git clone https://github.com/thiagusr/Conferente_SIA.git`
2. **Instale o Python** (se ainda não tiver). Use o instalador da pasta `dependencias` (`python-<versão>-amd64.exe`), que é a versão usada no projeto, ou baixe em [python.org](https://www.python.org/downloads/windows/). No instalador:
   - marque **"Add python.exe to PATH"**;
   - **desmarque** "Use admin privileges when installing py.exe" (se aparecer), para não pedir administrador;
   - clique em **"Install Now"** (instala só para o usuário atual).
3. **Dê dois cliques em `compilar.bat`.** Ele faz tudo sozinho:
   1. encontra o Python;
   2. confere se o código e as imagens necessárias existem;
   3. instala o PyInstaller da pasta `dependencias`, sem internet (se a pasta não existir ou a instalação por ela falhar, baixa pela internet; se faltar permissão, instala só para o usuário atual);
   4. compila o executável único, embutindo somente as imagens que o programa usa (os arquivos `.xcf` e `.svg` ficam de fora).
4. **Pronto:** o programa fica em **`Compilado\Conferente SIA.exe`**. Basta distribuir esse único arquivo.

> [!TIP]
> Uma pasta `img` colocada ao lado do `.exe` tem prioridade sobre as imagens embutidas. Assim dá para testar um logo novo **sem recompilar**.

### Atualizando as dependências

A pasta `dependencias` guarda uma versão do PyInstaller que **sabidamente funciona** com o projeto, para que ele possa ser compilado no futuro mesmo que versões novas mudem algo ou que não haja internet. Para trocar de versão:

1. Instale a nova versão do PyInstaller e compile e teste o programa:
   ```bat
   python -m pip install --upgrade pyinstaller
   ```
2. Se tudo estiver certo, apague os arquivos `.whl` e o `requirements.txt` da pasta `dependencias` e baixe a versão instalada (troque `X.Y.Z` pela versão mostrada no primeiro comando):
   ```bat
   python -m PyInstaller --version
   python -m pip download pyinstaller==X.Y.Z --dest dependencias --only-binary=:all:
   echo pyinstaller==X.Y.Z> dependencias\requirements.txt
   ```
3. Se também trocar de versão do Python, substitua o instalador `python-*.exe` da pasta pelo da nova versão, baixado em [python.org](https://www.python.org/downloads/windows/).

### Editando as imagens

As imagens ficam na pasta `img`. Os arquivos-fonte podem ser editados no GIMP (`.xcf`) ou em qualquer editor de SVG (`.svg`); depois, exporte os PNG e o ICO nos tamanhos abaixo:

| Arquivo | Onde aparece | Tamanho |
|---|---|---|
| `logo.svg`, `logo.xcf` | Arquivos-fonte do logo | — |
| `icone.xcf` | Arquivo-fonte do ícone | — |
| `logo.png` | Logo grande, usado neste README | 1920 × 1080 |
| `logo_carregamento.png` | Tela de carregamento | 440 px de largura |
| `logo_sobre.png` | Janela Sobre | 300 px de largura |
| `logo_topo.png` | Canto da janela principal | 84 px de largura |
| `icone.ico` | Barra de título, barra de tarefas, diálogos e ícone do `.exe` | vários tamanhos, de 16 a 256 px |
| `icone_64.png` | Ícone da janela em Linux e macOS (rodando pelo código-fonte) | 64 × 64 |

> Exporte os PNG com fundo transparente. Ao reduzir no GIMP, use a interpolação **Cúbica** ou **NoHalo** para o logo não ficar serrilhado. No `.ico`, inclua pelo menos os tamanhos 16, 24, 32, 48 e 256 px.

### Publicando uma versão (Release)

1. Compile com o `compilar.bat`.
2. (Recomendado) Gere o hash SHA-256 do executável, para quem baixar poder conferir:
   ```bat
   certutil -hashfile "Compilado\Conferente SIA.exe" SHA256
   ```
3. No GitHub, vá em **Releases → Draft a new release**.
4. Crie a tag **`v1.00.0`** e dê um título (ex.: *Conferente SIA 1.00.0*).
5. Anexe o **`Conferente SIA.exe`** e cole o hash SHA-256 na descrição.
6. Clique em **Publish release**.

---

## 🗂️ Estrutura do repositório

```
Conferente_SIA/
├── conferente_sia.py          Programa (código-fonte completo)
├── compilar.bat               Compila o executável único no Windows
├── dependencias/
│   ├── requirements.txt       Versão do PyInstaller usada no projeto
│   ├── *.whl                  PyInstaller e suas dependências (instalação sem internet)
│   └── python-*.exe           Instalador do Python usado no projeto
├── img/
│   ├── logo.svg, logo.xcf     Arquivos-fonte do logo
│   ├── icone.xcf              Arquivo-fonte do ícone
│   ├── logo.png               Logo grande (README)
│   ├── logo_carregamento.png  Tela de carregamento
│   ├── logo_sobre.png         Janela Sobre
│   ├── logo_topo.png          Canto da janela principal
│   ├── icone.ico              Ícone do programa (16 a 256 px)
│   └── icone_64.png           Ícone da janela fora do Windows
├── prints/                    Telas do sistema usadas neste README
├── DICIONARIO_FUNCOES.md      O que faz cada função e classe do código
├── README.md
├── LICENSE                    GNU GPL v3
└── .gitignore
```

O que cada função do código faz está em [**DICIONARIO_FUNCOES.md**](DICIONARIO_FUNCOES.md).

---

## ❓ Perguntas frequentes

<details>
<summary><b>O antivírus bloqueou o executável. É vírus?</b></summary>

Não. Executáveis de arquivo único gerados pelo PyInstaller às vezes são confundidos com ameaças por antivírus, porque se descompactam na pasta temporária ao abrir. Confira o hash SHA-256 publicado na Release e, se preciso, peça à equipe de TI para liberar o arquivo. Você também pode compilar o seu próprio executável a partir do código-fonte.
</details>

<details>
<summary><b>O programa demora um pouco para abrir. Por quê?</b></summary>

Por ser um arquivo único, a cada abertura ele descompacta o Python e as bibliotecas na pasta temporária do usuário. Isso leva cerca de 1 a 2 segundos, durante os quais aparece a tela de carregamento.
</details>

<details>
<summary><b>Um RAAS aparece como "Divergente" em todas as linhas. O que houve?</b></summary>

Quase sempre o arquivo foi aberto e salvo num editor de texto com a codificação errada, e os caracteres do controle de linha viraram `    `. Use **Corrigir** para recalcular os controles de linha (o programa avisa que o tamanho do arquivo vai mudar).
</details>

<details>
<summary><b>O cabeçalho informa uma quantidade de folhas diferente da encontrada. Preciso corrigir?</b></summary>

Essa quantidade não entra no cálculo do campo controle e o programa não a altera. A diferença costuma indicar folhas excluídas depois da geração. Confira com a unidade que gerou o arquivo.
</details>

<details>
<summary><b>O programa valida procedimentos, CNES, CNS ou competência?</b></summary>

Não. Ele confere e corrige **somente** o campo controle. A crítica completa continua sendo a do SIA/SUS.
</details>

<details>
<summary><b>Os arquivos conferidos são enviados para algum lugar?</b></summary>

Não. Tudo é feito localmente, no próprio computador. O programa não acessa a internet (a única exceção são os links da janela Sobre, que abrem no navegador quando clicados).
</details>

---

## 👥 Desenvolvedores

- **Everton Alexsandro Paula da Silva** — [github.com/Eve-El](https://github.com/Eve-El)
- **Thiago Rodrigues** — [github.com/thiagusr](https://github.com/thiagusr)

Desenvolvido durante atuação na Equipe de Processamento – Secretaria Municipal de Saúde de Porto Alegre/RS.

## 📄 Licença

Este programa está licenciado sob a **GNU General Public License v3.0** – veja o arquivo [LICENSE](LICENSE). Você pode usar, estudar, modificar e redistribuir o programa, desde que as versões modificadas também sejam distribuídas sob a GPL v3, com o código-fonte disponível e mantendo a menção aos autores originais.

## ⚖️ Aviso

Este é um projeto independente e não oficial. Não possui vínculo, representação ou endosso do Ministério da Saúde ou do DATASUS. O uso do programa é de inteira responsabilidade do usuário.

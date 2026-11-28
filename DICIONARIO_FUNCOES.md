<p align="center">
  <img src="img/logo_sobre.png" alt="Conferente SIA" width="260">
</p>

# 📖 Dicionário de funções — Conferente SIA 1.00.0

Referência do código-fonte do `conferente_sia.py`: o que faz cada constante, classe, função e método.

O programa tem duas camadas:

1. **Núcleo** (sem interface): lê os arquivos, calcula e corrige o campo controle. Pode ser usado em outros scripts, importando `conferente_sia`.
2. **Interface** (tkinter): janelas, lista de arquivos, aviso de isenção e tela de carregamento. Tudo fica dentro de `_iniciar_interface()`, para o tkinter só ser carregado quando a janela for aberta.

---

## 1. Constantes

| Nome | Valor / tipo | Para que serve |
|---|---|---|
| `APP_NOME` | `"Conferente SIA"` | Nome exibido nas janelas. |
| `APP_VERSAO` | `"1.00.0"` | Versão do programa. |
| `APP_ID` | `"SMSPOA.ConferenteSIA"` | Identificador do app no Windows, para a barra de tarefas usar o ícone do programa. |
| `COR_AZUL`, `COR_LARANJA` | `#0066af`, `#af4900` | Cores do logo, usadas nos títulos, links e avisos. |
| `SPLASH_MINIMO_MS` | `900` | Tempo mínimo (ms) da tela de carregamento. |
| `LINKS_SOBRE` | `dict` | Endereços dos links da janela Sobre. |
| `MODULO` | `1111` | Divisor do cálculo: `controle = soma mod 1111 + 1111`. |
| `PASTA_BACKUP` | `"backup_conferente_sia"` | Subpasta onde ficam as cópias de segurança. |
| `MAX_AVISOS` | `300` | Quantidade máxima de avisos guardados por arquivo (os demais são só contados). |
| `APAC_POR_APAC`, `APAC_POR_PROCEDIMENTO` | `str` | As duas formas de somar o nº da APAC. O programa usa `APAC_POR_APAC`; a outra serve só para detectar a situação "Verificar". |
| `APAC_METODOS` | `dict` | Descrição das duas formas acima. |
| `TEXTO_ISENCAO` | `str` | Texto do aviso de isenção de responsabilidade exibido antes de corrigir. |
| `LEIAUTES` | `dict[str, Leiaute]` | Posições do cabeçalho de cada tipo (BPA, APAC, RAAS): assinatura, campo controle, competência e quantidade declarada. |
| `OK`, `OK_ALT`, `DIVERGENTE`, `ERRO`, `CORRIGIDO` | `str` | Códigos de situação de um arquivo. |
| `SITUACAO_TEXTO` | `dict` | Texto exibido para cada situação ("Correto", "Divergente", "Verificar…" etc.). |
| `RAAS_FILLER_POS` | `{"15": 402, "16": 106}` | Índice (a partir de 0) onde começa o controle de linha nas linhas 15 e 16 do RAAS. |
| `RAAS_DESLOC` | `(168, 167, 182, 173)` | Deslocamento somado a cada dígito do controle de linha do RAAS para formar o caractere gravado. |

---

## 2. Classes de dados

### `Leiaute` (dataclass)

Descreve o cabeçalho de um tipo de arquivo.

| Campo | Significado |
|---|---|
| `tipo` | `"BPA"`, `"APAC"` ou `"RAAS"`. |
| `nome` | Nome por extenso. |
| `assinatura` | Primeiros 7 bytes do cabeçalho (`01#BPA#`, `01#APAC`, `01#RAS#`). |
| `pos_controle` | Posições (início, fim) do campo controle. |
| `pos_competencia` | Posições da competência. |
| `pos_qtd_cabecalho` | Posições da quantidade de registros declarada. |
| `desc_qtd_cabecalho` | O que essa quantidade representa (linhas, APACs ou folhas). |

### `Resultado` (dataclass)

Tudo o que a análise descobriu sobre um arquivo.

| Campo / propriedade | Significado |
|---|---|
| `caminho` | Caminho completo do arquivo. |
| `tipo`, `competencia` | Tipo reconhecido e competência do cabeçalho. |
| `controle_arquivo` | Campo controle gravado no cabeçalho (texto de 4 caracteres). |
| `controle_calculado` | Campo controle calculado pelo programa. |
| `controle_alternativo` | Só APAC: controle somando o nº da APAC em cada procedimento. |
| `situacao`, `mensagem` | Código da situação e explicação curta. |
| `detalhes` | Texto completo exibido no painel de detalhes. |
| `avisos`, `avisos_total` | Avisos guardados e quantidade total de avisos. |
| `offset_controle` | Posição (em bytes) do campo controle dentro do arquivo. |
| `tamanho`, `mtime` | Tamanho e data de modificação do arquivo na análise. |
| `raas_por_linha` | `True` se o RAAS tem controle por linha. |
| `raas_linhas_conferidas` | Quantas linhas 15/16 tiveram o controle conferido. |
| `raas_linhas_erradas` | Lista de `(nº da linha, controle encontrado, controle calculado)`. |
| `raas_linhas_sem_controle` | Linhas 15/16 com o campo reservado em branco. |
| `nome` *(propriedade)* | Só o nome do arquivo, sem a pasta. |
| `corrigivel` *(propriedade)* | `True` se o arquivo está divergente (ou em "Verificar") e pode ser corrigido. |
| `resumo_correcao` *(propriedade)* | Texto curto do que será corrigido, exibido no aviso de isenção. |

### `_Coletor`

Guarda os avisos de um arquivo com limite de quantidade.

| Método | O que faz |
|---|---|
| `__init__()` | Cria a lista vazia e zera o contador. |
| `add(msg)` | Soma 1 ao contador e guarda a mensagem, se ainda não atingiu `MAX_AVISOS`. |

---

## 3. Funções do núcleo

### Controle por linha do RAAS

| Função | Entrada → saída | O que faz |
|---|---|---|
| `raas_ctrl_linha(texto)` | linha (`str`) → `int` | Calcula o controle de uma linha 15 ou 16: soma dos códigos dos caracteres até o campo reservado, `mod 1111 + 1111`. Usa uma soma feita em C (via Latin-1) e, se a linha tiver caractere fora do Latin-1, faz a soma caractere a caractere. |
| `raas_codificar(valor)` | `int` → `str` de 4 caracteres | Converte o controle (ex.: 2029) nos caracteres gravados no arquivo (ex.: `ª§¸¶`), somando os deslocamentos de `RAAS_DESLOC`. |
| `raas_decodificar(filler)` | `str` → `int` ou `None` | Faz o caminho inverso: lê os 4 caracteres do campo reservado e devolve o número. Devolve `None` se algum caractere não for um dígito codificado (ex.: `����`). |

### Leitura e apoio

| Função | O que faz |
|---|---|
| `_decodificar_texto(dados)` | Decodifica o arquivo como UTF-8 e, se não for UTF-8 válido, como Latin-1. Devolve o texto e a codificação usada, para regravar na mesma codificação. |
| `_campo(linha, ini, fim)` | Recorta um campo pelas posições do leiaute (contadas a partir de 1, inclusive). |
| `_vazia(lin)` | Diz se a linha está em branco ou só tem o marcador de fim de arquivo do DOS (Ctrl+Z). |
| `_txt(b)` | Converte bytes em texto (Latin-1), para exibir. |
| `_num(linha, ini, fim, nome, nlin, av, branco_ok=False)` | Lê um campo numérico. Campo em branco vale 0 (com aviso, salvo `branco_ok`); campo com letras vale 0 e gera aviso; linha curta também gera aviso. |
| `controle(soma)` | Aplica a fórmula final: `soma mod 1111 + 1111`. |
| `identificar_tipo(primeira_linha)` | Reconhece BPA, APAC ou RAAS pelos 7 primeiros caracteres do cabeçalho. Devolve `None` se não reconhecer. |
| `_linhas(dados)` | Percorre o arquivo linha a linha, devolvendo `(número da linha, conteúdo sem \r\n)`. |

### Análise

#### `analisar_arquivo(caminho, metodo_apac=APAC_POR_APAC) → Resultado`

Função principal da conferência. Passo a passo:

1. Lê o arquivo inteiro em bytes (ignora um eventual BOM UTF-8).
2. Reconhece o tipo pelo cabeçalho e lê a competência e o campo controle gravado.
3. Percorre as linhas e soma os campos do tipo:
   - **BPA**: procedimento + quantidade das linhas 02 e 03.
   - **APAC**: procedimento + quantidade das linhas 13, mais o nº da APAC das linhas 14. Também calcula a forma alternativa (nº da APAC em cada linha 13).
   - **RAAS**: ação + quantidade de todas as linhas 16, mais CNES + CNS de cada paciente uma única vez (par CNES+CNS distinto). Em seguida, confere o controle de cada linha 15 e 16.
4. Registra avisos: campos inválidos, linhas com identificação desconhecida, cabeçalhos extras, cabeçalho RAAS com tamanho diferente de 144.
5. Define a situação (`OK`, `OK_ALT`, `DIVERGENTE`) e monta o texto de detalhes, com todas as somas e o informativo da quantidade de registros do cabeçalho.

### Correção

#### `corrigir_arquivo(caminho, metodo_apac, fazer_backup=True) → (sucesso, mensagem, Resultado)`

1. Analisa o arquivo de novo (para não corrigir com base numa análise antiga).
2. Se já estiver correto, não faz nada. Se não puder ser corrigido, devolve o motivo.
3. Se `fazer_backup`, copia o original para `backup_conferente_sia/NOME.AAAAMMDD_HHMMSS.bak`.
4. **RAAS**: chama `_corrigir_raas_linhas`.
5. **BPA e APAC**: confere se os 4 bytes no arquivo ainda são os da análise e grava só esses 4 bytes no lugar.
6. Confere se o tamanho do arquivo não mudou e analisa de novo para confirmar.

#### `_corrigir_raas_linhas(caminho, r, metodo_apac, backup)`

Correção específica do RAAS: regrava o controle do cabeçalho (se divergente) e os 4 caracteres do campo reservado das linhas com controle de linha divergente. Grava num arquivo temporário (`.conferente_tmp`) e substitui o original numa única operação, mantendo as permissões. Avisa se o tamanho mudou (caso de campo reservado corrompido por editor). No fim, confere o arquivo de novo.

### Recursos

| Função | O que faz |
|---|---|
| `_recurso(nome)` | Encontra `img/<nome>`. Procura primeiro ao lado do programa ou do `.exe` (permite trocar imagens sem recompilar), depois dentro do executável compilado (`sys._MEIPASS`) e por fim na pasta atual. Devolve `None` se não encontrar. |

---

## 4. Interface (`_iniciar_interface`)

`_iniciar_interface()` importa o tkinter, ativa a nitidez em telas de alta resolução e o ícone próprio na barra de tarefas (Windows), define as classes abaixo, cria a janela principal, agenda a análise dos arquivos recebidos pela linha de comando (ou arrastados sobre o `.exe`) e inicia o laço da interface.

### `Splash` — tela de carregamento

| Método | O que faz |
|---|---|
| `__init__(mestre, imagem)` | Cria a janela sem bordas, centralizada na tela, com o logo, "Carregando...", barra animada, aviso de responsabilidade e versão. |
| `_surgir()` | Aumenta a opacidade aos poucos (efeito de surgimento). |
| `fechar()` | Para a barra animada e fecha a tela. |

### `DialogoSobre` — janela Sobre

| Método | O que faz |
|---|---|
| `__init__(mestre, imagem)` | Monta o texto formatado (título, seções, marcadores) com links clicáveis. A função interna `link(rótulo, chave)` insere um link e associa o clique ao endereço de `LINKS_SOBRE`. |
| `_abrir(url)` | Abre o endereço no navegador padrão. |

### `DialogoIsencao` — aviso antes de corrigir

| Método | O que faz |
|---|---|
| `__init__(mestre, arquivos)` | Mostra o aviso de isenção, a lista do que será corrigido em cada arquivo, a opção de cópia de segurança e a caixa "Li, compreendi e aceito". Espera o usuário responder. |
| `_alterna()` | Habilita o botão de corrigir só depois de marcado o aceite. |
| `_ok()` | Registra o aceite (`aceito`) e a escolha da cópia de segurança (`backup`) e fecha. |

### `App` — janela principal

| Método | O que faz |
|---|---|
| `__init__()` | Esconde a janela, carrega imagens e ícone, aplica o tema, mostra a tela de carregamento, monta a interface centralizada na tela e agenda o fim da tela de carregamento. |
| `_fim_splash(splash)` | Fecha a tela de carregamento e mostra a janela principal em primeiro plano. |
| `_carregar_imagens()` | Carrega as imagens já reduzidas (`logo_carregamento.png`, `logo_sobre.png`, `logo_topo.png`, `icone_64.png`). Se faltar alguma, reduz o `logo.png` como alternativa (com qualidade inferior). A função interna `obter(nome, largura)` escolhe entre as duas. |
| `_aplicar_icone()` | No Windows, aplica o `icone.ico` a todas as janelas e diálogos. Nos demais sistemas, usa o `icone_64.png`. |
| `_montar()` | Cria a barra de botões, o logo, a lista de arquivos (com cores por situação), o painel de detalhes, os botões de correção, o resumo e a barra de status. |
| `metodo()` | Devolve a forma de somar o nº da APAC usada no programa (`APAC_POR_APAC`). |
| `_valores(r)` | Monta os valores de uma linha da lista (arquivo, tipo, competência, controle, situação, pasta). No RAAS, indica se a divergência é no cabeçalho, nas linhas ou em ambos. |
| `_atualizar_linha(iid, r)` | Insere ou atualiza um arquivo na lista e atualiza o resumo. |
| `_resumo()` | Atualiza a contagem de arquivos por situação. |
| `_mostrar_detalhes(_evt=None)` | Mostra no painel os detalhes do arquivo selecionado. |
| `_ordenar(col, desc)` | Ordena a lista pela coluna clicada, alternando crescente e decrescente. |
| `abrir_arquivos()` | Abre a janela de escolha e **adiciona** os arquivos escolhidos à lista. |
| `abrir_pasta()` | Escolhe uma pasta, **limpa a lista** e analisa os arquivos dela (os não reconhecidos são ignorados). |
| `reanalisar()` | Analisa de novo todos os arquivos da lista. |
| `limpar()` | Esvazia a lista. |
| `remover_selecionados()` | Remove da lista os arquivos selecionados (tecla Delete). |
| `_analisar(caminhos, ignorar_desconhecidos)` | Analisa os arquivos numa thread separada (a janela não trava), enviando resultados e progresso por uma fila. A função interna `trabalho()` é a que roda na thread. |
| `_iid(caminho)` | Gera o identificador único do arquivo na lista (caminho normalizado). |
| `_processar_fila()` | A cada 80 ms, lê a fila da thread de análise e atualiza a lista, a barra de progresso e o status. |
| `corrigir_selecionados()` | Corrige os arquivos selecionados que podem ser corrigidos. |
| `corrigir_divergentes()` | Corrige todos os arquivos divergentes da lista. |
| `_corrigir(alvo, nao_corrigiveis)` | Pede confirmação extra para APAC em "Verificar", mostra o aviso de isenção, corrige arquivo por arquivo (com ou sem cópia de segurança) e exibe o resumo. |
| `exportar_csv()` | Salva o relatório em CSV (separador `;`, UTF-8 com BOM, para abrir direto no Excel). |
| `sobre()` | Abre a janela Sobre. |

---

## 5. Fluxo resumido

```
Abrir o programa
 └─ App.__init__ → Splash → _montar → janela principal centralizada

Adicionar arquivos / Abrir pasta
 └─ _analisar (thread) → analisar_arquivo (cada arquivo) → fila → _processar_fila → lista colorida

Corrigir
 └─ _corrigir → DialogoIsencao (aceite + cópia de segurança)
      └─ corrigir_arquivo → [BPA/APAC: grava 4 bytes] / [RAAS: _corrigir_raas_linhas]
           └─ analisar_arquivo (reconferência) → "Corrigido"
```

# Guia de Identidade Visual — Imagens do Manual Aloca ABC

Este documento define o padrão visual utilizado em todas as imagens e diagramas didáticos do manual **Aloca ABC** (`docs/Tutorial_Uso_Ferramenta.pdf` / Google Docs), garantindo consistência entre todas as seções mesmo quando editadas por pessoas diferentes ou geradas por novos scripts.

Todas as constantes e componentes descritos abaixo estão centralizados em [`theme.py`](theme.py).

---

## 1. Paleta de Cores Oficial

| Papel Semântico | Constante (`theme.py`) | HEX | RGB | Quando usar |
| :--- | :--- | :--- | :--- | :--- |
| **Azul Petróleo (Primário)** | `TEAL` | `#005C8A` | `(0, 92, 138)` | Títulos principais, linha divisória superior, pill primária, destaque/badge **`1`** (cabeçalhos obrigatórios e elementos principais). |
| **Azul Secundário** | `CYAN` | `#0E76BC` | `(14, 118, 188)` | Pill secundária (ex.: segunda aba em comparações lado a lado), subtítulos de destaque e gráficos masculinos. |
| **Âmbar (Atenção / Parâmetros)** | `AMBER` | `#D97706` | `(217, 119, 6)` | Destaque/badge **`2`** (nomes exatos de parâmetros, alertas `[ALERTA]`, homônimos, setas explicativas de atenção). |
| **Verde Excel (Sucesso / Válido)** | `GREEN` | `#107C41` | `(16, 124, 65)` | Destaque/badge **`3`** e **`✓`** (valores numéricos válidos, aba ativa, padronizações `[TRATADA]`, confirmações). |
| **Vermelho (Erro Impeditivo)** | `RED` | `#DC2626` | `(220, 38, 38)` | Erros bloqueantes `[IMPEDITIVA]`, cabeçalhos inválidos, células vazias ou alertas críticos. |
| **Texto Principal** | `DARK` | `#0F172A` | `(15, 23, 42)` | Títulos de cards, termos em negrito e texto corrido das legendas. |
| **Texto Secundário** | `MUTED` | `#475569` | `(71, 85, 105)` | Subtítulos, cabeçalhos auxiliares em caixa alta e observações/dicas. |
| **Texto Discreto** | `SUBTLE_TEXT` | `#94A3B8` | `(148, 163, 184)` | Notas suaves em áreas vazias (ex.: `... demais alunos cadastrados`). |
| **Fundo de Card** | `BG_CARD` | `#F8FAFC` | `(248, 250, 252)` | Contêiner externo dos cards que agrupam print + banner + legenda. |
| **Fundo Destaque Azul** | `BG_TEAL_SOFT` | `#F0F9FF` | `(240, 249, 255)` | Fundo dos banners de callout informativos (com borda `#BAE6FD`). |
| **Borda Destaque Azul** | `BORDER_TEAL_SOFT` | `#BAE6FD` | `(186, 230, 253)` | Contorno de `1px` dos banners de callout azul. |
| **Fundo Alerta Âmbar** | `BG_AMBER_SOFT` | `#FFFBEB` | `(255, 251, 235)` | Fundo de callouts de alerta/atenção (com borda `#FDE68A`). |
| **Fundo Sucesso Verde** | `BG_GREEN_SOFT` | `#F0FDF4` | `(240, 253, 244)` | Fundo de callouts de confirmação (com borda `#BBF7D0`). |
| **Fundo Erro Vermelho** | `BG_RED_SOFT` | `#FEF2F2` | `(254, 242, 242)` | Fundo de callouts de erro impeditivo (com borda `#FECACA`). |
| **Borda Principal** | `BORDER` | `#CBD5E1` | `(203, 213, 225)` | Contorno externo dos cards e dos prints recortados (`1px`). |
| **Borda Suave** | `LIGHT_BORDER` | `#E2E8F0` | `(226, 232, 240)` | Caixas internas de legenda, divisórias sutis e pills de explicação. |
| **Fundo da Figura** | `WHITE` | `#FFFFFF` | `(255, 255, 255)` | Canvas externo branco para integração limpa em páginas do Google Docs / PDF. |

---

## 2. Tipografia

* **Família principal:** **Noto Sans** (Linux), com fallback automático em [`theme.py`](theme.py) para **Segoe UI** / **Arial** (Windows), **Liberation Sans** e **DejaVu Sans**.
* **Regra de alinhamento:** utilizar a mesma família tipográfica em segmentos mistos (`Regular` + `Bold`) para manter a linha de base perfeitamente alinhada (evitar misturar fonte monoespaçada sem ajuste de baseline).

| Elemento | Peso | Tamanho | Cor |
| :--- | :--- | :--- | :--- |
| Título da figura | Bold | `21 px` | `#005C8A` (`TEAL`) |
| Subtítulo da figura | Regular | `13 px` | `#475569` (`MUTED`) |
| Título do card | Bold | `15 px` | `#0F172A` (`DARK`) |
| Pill de identificação (ex.: `ABA: ALUNOS`) | Bold (CAIXA ALTA) | `11 px` | `#FFFFFF` sobre `#005C8A` / `#0E76BC` |
| Texto de banner e legenda | Regular / Bold | `12 px` | `#0F172A` / cor semântica no rótulo |
| Badge circular (`1`, `2`, `3`) | Bold | `12 px` | `#FFFFFF` sobre cor semântica |
| Notas discretas / rótulo auxiliar | Regular / Bold | `11 px` | `#94A3B8` / `#475569` |

---

## 3. Layout, Dimensões e Espaçamento

* **Canvas externo:** fundo branco (`#FFFFFF`), largura padrão **`~1364 px`** para composições lado a lado (equivale a ~190 DPI em folha A4 com `18,2 cm` de largura útil — excelente nitidez no Google Docs e no PDF exportado). Para figuras de painel único, usar entre `900 px` e `1200 px`.
* **Margens e espaçamentos padrão:**
  * Padding horizontal externo da figura: `26 px`
  * Linha divisória abaixo do cabeçalho: `2 px` em `#005C8A` (`y = 70 px`)
  * Espaço entre cards lado a lado: `22 px`
  * Padding interno dos cards: `20 px`
* **Raios de borda (`radius`):**
  * Cards externos: `10 px`
  * Caixas de legenda internas: `7 px`
  * Banners de callout e pills de aba: `6 px`
  * Pills de explicação de linha: `5 px`
  * Retângulos de destaque sobre prints: `4 px`

---

## 4. Componentes Visuais Padrão

1. **Cabeçalho da Figura (`draw_figure_header`):** título em `TEAL` + subtítulo explicativo em `MUTED` + linha horizontal `2 px` em `TEAL`.
2. **Card com Pill (`draw_pill`):** contêiner `#F8FAFC` com borda `#CBD5E1`, pill colorida (`TEAL` para o 1º card, `CYAN` para o 2º) e título curto ao lado.
3. **Banner de Callout (`draw_callout_banner`):** faixa superior com fundo suave (`BG_TEAL_SOFT`), borda `1 px` (`BORDER_TEAL_SOFT`), barra lateral esquerda de `4 px` na cor forte (`TEAL`), badge numerado e frase direta.
4. **Retângulo de Destaque (`draw_highlighted_rect`):** contorno `3 px` na cor semântica (`TEAL`, `AMBER`, `GREEN` ou `RED`) com preenchimento translúcido (`alpha` entre `18` e `26`) para destacar células/regiões sem perder legibilidade.
5. **Badges Circulares (`draw_badge`):** círculos de raio `10 px` com borda branca de `2 px`, contendo número (`1`, `2`, `3`) ou checkmark vetorial (`CHECK`).
   * **Regra de posicionamento:** sempre ancorar badges em cantos com espaço livre dentro/fora do destaque — **nunca** sobrepor textos ou números de linha da planilha.
6. **Setas (`draw_arrow_down`, `draw_arrow_right`):** haste de `2 px` com ponta triangular preenchida na mesma cor do elemento referenciado.
   * **Regra de limpeza:** evitar setas cruzando linhas de texto, divisórias de colunas ou a barra de abas inferior.
7. **Caixa de Legenda Inferior:** retângulo branco (`#FFFFFF`) com borda `#E2E8F0` contendo cada item alinhado ao seu badge correspondente (`1`, `2`, `3`, `✓`).

---

## 5. Boas Práticas para Prints da Ferramenta

* **Preservar nitidez:** manter os prints reais do **Aloca ABC** em escala `1:1` (sem redimensionamento borrado).
* **Recorte inteligente:** remover grandes espaços em branco vazios no meio da grade, mantendo a barra inferior de abas (`Alunos | Turmas | Ensalamento | Inconsistências`) acoplada logo abaixo das linhas relevantes, com uma nota discreta quando houver continuação.
* **Limpeza de distrações:** evitar células selecionadas com contorno azul aleatório ou textos cortados irrelevantes fora do foco da explicação.
* **Simetria:** ao comparar duas telas lado a lado, manter a mesma largura e altura dos recortes para equilíbrio visual.

---

## 6. Como Gerar e Editar as Imagens

### Pré-requisitos
Python 3.10+ com **Pillow** instalado (`pip install pillow`, já incluso no ambiente virtual do projeto).

### Estrutura da pasta
```text
docs/
├── assets/
│   ├── aba-alunos.png                # Print base da aba Alunos
│   ├── aba-turmas.png                # Print base da aba Turmas
│   └── organizacao_planilhas.png     # Imagem final anotada (Seção 2)
└── tutorial_images/
    ├── IDENTIDADE_VISUAL.md          # Este guia de identidade visual
    ├── theme.py                      # Cores, fontes e helpers reutilizáveis
    └── gerar_organizacao_planilhas.py # Script gerador de organizacao_planilhas.png
```

### Regerar a imagem da Seção 2 (`organizacao_planilhas.png`)

**Linux / macOS:**
```bash
python3 docs/tutorial_images/gerar_organizacao_planilhas.py
```

**Windows (PowerShell):**
```powershell
python docs\tutorial_images\gerar_organizacao_planilhas.py
```

Para criar uma nova imagem para outra seção do manual, crie um novo script em `docs/tutorial_images/gerar_<nome_secao>.py` importando cores, fontes e componentes diretamente de `theme.py`.

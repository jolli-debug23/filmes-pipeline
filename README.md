# Pipeline de Dados de Filmes — TMDB & OMDb (Da Coleta ao Cliente)

Pipeline ponta a ponta em Python, DuckDB e Quarto, desenvolvido na disciplina **Introdução à Ciência de Dados** (Bacharelado em Sistemas de Informação — IFMA). Coleta, valida, modela e disponibiliza métricas de retorno bruto, orçamento, duração e sinais condicionais de recepção e premiação.

**Equipe**
- João Victor Oliveira Silva — matrícula `20231SI0005`
- Akilan Henderson Ribeiro Gomes — matrícula `20222SI0024`

**Quem decide:** a Diretoria de Curadoria e Aquisições de Catálogo de uma plataforma de streaming ou distribuidora.  
**Snapshot adotado para a entrega:** Opção A, coleta local de 19/12/2026. A trusted e a Gold (`fato_filme`) contêm 723 filmes: 617 na exploração e 106 na parte guardada; 2 dos 725 filmes do universo ficaram em quarentena. A coleta cobre 71 de 300 meses configurados, portanto os resultados temporais são parciais. Os dados locais não são versionados no Git.

---

## Arquitetura do fluxo

```text
APIs (TMDB + OMDb)
   │
   ▼
data/raw/            Ingestão incremental com controle de estado e cota (src/ingest.py)
   ├──► data/quarentena/   Registros reprovados no contrato de qualidade
   ▼
data/trusted/        Base limpa, deduplicada e tipada (src/transform.py)
   ├──► Exploração (< 2023-01-01)       Hipóteses e diagnósticos (analises/)
   ├──► Parte guardada (>= 2023-01-01)  Confirmação estatística (src/analise.py)
   ▼
data/gold/           Modelo estrela + fato agregada (src/model.py)
   ▼
src/catalogo.py      Camada semântica única: fatos, métricas e conferências
   ├──► src/painel.py ──► painel/visoes.js
   ├──► painel/gerar_painel.py ──► painel/painel.html (autônomo)
   ├──► src/graficos.py ──► docs/figures/ (gráficos da apresentação)
   └──► analises/relatorio.qmd ──► PDF executivo (analises/relatorio.pdf)
```

A parte guardada **nunca** entra nas métricas de exploração do catálogo: as consultas usuais de `src/catalogo.py` filtram `NOT parte_guardada`. Ela é analisada em separado por `src/analise.py` e aparece no painel apenas como recorte de validação explicitamente identificado.

---

## Estrutura do repositório

```text
├── analises/
│   ├── diagnostico.qmd       # Diagnóstico da fonte (Etapa 1)
│   ├── eda.qmd               # Análise exploratória complementar
│   ├── exploracao.qmd        # Exploração e hipóteses (Etapa 2)
│   ├── relatorio.qmd         # Relatório executivo da Etapa 3
│   └── relatorio.pdf         # PDF final renderizado
├── data/
│   └── raw/ trusted/ quarentena/ gold/   # gerados pelo pipeline, fora do Git
├── docs/                     # Materiais e gráficos de apresentação
├── painel/
│   ├── gerar_painel.py       # Gera painel/painel.html autônomo a partir de painel_modelo.html
│   ├── painel_modelo.html    # Template HTML base do painel autônomo
│   ├── painel.html           # Interface do painel (só desenha; não calcula)
│   └── visoes.js             # Números do painel, gerados por src/painel.py
├── src/
│   ├── parametros.py         # Universo (2000–2024, >= 100 votos) e DATA_CORTE = 2023-01-01
│   ├── ingest.py             # Coleta TMDB + OMDb com retomada de pendentes
│   ├── transform.py          # Deduplicação, zeros → nulos, contrato de qualidade
│   ├── model.py              # Camada Gold e testes de integridade
│   ├── analise.py            # Bootstrap das 4 hipóteses na parte guardada
│   ├── catalogo.py           # Catálogo de métricas + consulta() + conferir()
│   ├── checar_agregada.py    # Diagnóstico de consistência da fato agregada
│   ├── painel.py             # Gera painel/visoes.js a partir do catálogo
│   ├── graficos.py           # Gráficos padronizados, lidos do catálogo
│   └── renomear_indicacao.py # Utilitário de renomeação de colunas/métricas
├── status.py                 # Verificação rápida de status do pipeline/arquivos
├── _quarto.yml               # Configuração global do projeto Quarto
├── pyproject.toml / uv.lock  # Dependências (uv)
├── .python-version           # Versão do Python do ambiente
├── .env.example              # Modelo de variáveis de ambiente (sem chaves reais)
└── .gitignore
```

---

## Pré-requisitos

- **Python** `>= 3.14` (conforme `pyproject.toml`)
- **uv** para ambiente e execução
- **Quarto CLI** e uma distribuição LaTeX (`lualatex`) para o PDF
- Chaves de API do **TMDB** e do **OMDb**

### Variáveis de ambiente

```bash
cp .env.example .env
```

```env
TMDB_API_KEY=sua_chave_tmdb_aqui
OMDB_API_KEY=sua_chave_omdb_aqui
```

> **Segurança.** `.env` está no `.gitignore` e **nunca** deve ser commitado. Se uma chave vazar (em commit, print ou chat), gere uma nova no painel do TMDB/OMDb e reescreva o histórico do Git antes de compartilhar o repositório.

---

## Do clone ao painel e ao relatório

Execute da raiz do projeto, nesta ordem:

```bash
uv sync
cp .env.example .env                                   # preencher localmente apenas se for coletar
uv run python src/ingest.py                            # coleta/retoma; pode exigir credenciais locais
uv run quarto render analises/diagnostico.qmd          # diagnóstico da origem
uv run python src/transform.py                         # trusted + quarentena
uv run quarto render analises/exploracao.qmd           # exploração anterior a 2023-01-01
uv run python src/model.py                             # Gold + testes de integridade
uv run python src/analise.py                           # hipóteses na parte guardada
uv run python src/catalogo.py                          # catálogo e conferências
uv run python src/painel.py                            # gera painel/visoes.js
uv run python painel/gerar_painel.py                   # valida dados e gera painel/painel.html
uv run quarto render analises/relatorio.qmd             # PDF definido no QMD
```

Para reproduzir exatamente o snapshot adotado, é necessário ter os arquivos locais de dados da execução de 19/12/2026; `data/` não é incluída no Git. Uma nova coleta pode produzir outro snapshot e outras contagens. A coleta local registrou 71/300 meses, 725 filmes no universo, 2 em quarentena e 723 na trusted/Gold (617 na exploração e 106 na parte guardada). Resultados bootstrap repetíveis usam a semente fixa e 10.000 reamostragens em `src/analise.py`.

---

## Como abrir o painel

O projeto possui dois scripts ligados à geração do painel:

- **`src/painel.py`:** consulta no catálogo as métricas exibidas, documenta suas definições no JSON e preserva os valores anuais de compatibilidade consumidos pelo relatório. A interface principal não inclui a parte guardada na exploração.
- **`painel/gerar_painel.py`:** executa o gerador baseado no catálogo e copia o template para `painel/painel.html`. Os dados ficam em `painel/visoes.js`, carregado pela página.

Para servir o painel localmente:

```bash
uv run python -m http.server 8000 --directory painel
```

Abra **http://localhost:8000/painel.html** (ou dê duplo clique em `painel/painel.html`; o `visoes.js` é carregado por `<script src>` e funciona também sem servidor). Encerre o servidor com `Ctrl + C`. Se a página mostrar "visoes.js não encontrado", rode `uv run python src/painel.py`.

O painel segue a árvore de problemas recalibrada:

| Seção | Papel e conteúdo |
|---|---|
| Visão geral | Cinco cartões anuais de 2022 vs. 2021, com variação em `%`/`p.p.`, e cinco indicadores agregados do núcleo em bloco secundário |
| ROI por gênero | Mediana e IQR do ROI bruto; grupos multigênero não são aditivos |
| Orçamento | Quartis, retorno marginal e validação descritiva separada do Q4 guardado |
| Duração | Mediana, IQR e faixas amplas por gênero |
| Janela de lançamento | Indicador condicional, com ressalva explícita de 71/300 meses cobertos |
| Crítica versus público | Correlação apenas entre pares de avaliações válidas |
| Backlog/anexo | Elenco/duplas, licenciamento, franquias/P2, país e idioma fora da matriz principal |

O JSON fornece os cinco cartões anuais de 2022 vs. 2021 exibidos na Visão geral, com seus deltas em `%`/`p.p.`, e mantém separadamente os cinco indicadores agregados do núcleo. Ambos os blocos são conferidos contra consultas diretas ao catálogo em `analises/relatorio.qmd`.

---

## Catálogo de métricas (`src/catalogo.py`)

Toda métrica é definida **uma vez**, com fórmula e filtro, e calculada por `consulta(metricas, agrupamento, recorte)`. O `painel/visoes.js` recebe os valores e definições do catálogo; o relatório também consulta o catálogo para validar os valores e calcular sua apresentação anual.

| Fato | Granularidade |
|---|---|
| `filmes` | um filme (exploração) |
| `filme_genero` | um filme em um gênero (um filme multigênero aparece N vezes) |
| `filmes_guardados` | um filme (somente consultas explicitamente identificadas) |
| `oscar_genero_decada` | um gênero em uma década (fato agregada) |

| Métrica | Fórmula | Filtro | KPI |
|---|---|---|---|
| `num_filmes` | `COUNT(*)` | — | não |
| `n_base_oscar` | `COUNT(*)` | `tem_dado_omdb = 1` | não |
| `n_oscar_indicacao` | `SUM(teve_oscar_indicacao)` | `tem_dado_omdb = 1` | não |
| `taxa_oscar_indicacao` | `SUM(teve_oscar_indicacao) / COUNT(*)` | `tem_dado_omdb = 1` | não |
| `orcamento_mediano` | `MEDIAN(orcamento)` | orçamento conhecido | não |
| `roi_mediano_genero` | `MEDIAN(roi_bruto)` por gênero | `roi_bruto IS NOT NULL` | **sim** |
| `nota_imdb_media`, `metascore_medio` | `AVG(...)` | — | não |
| `n_base_oscar_genero`, `taxa_oscar_indicacao_genero` | por par filme-gênero | `tem_dado_omdb = 1` | não |
| `taxa_oscar_indicacao_agregada`, `nota_imdb_media_agregada` | razão das somas na fato agregada | — | não |

O catálogo distingue medidas de KPIs e documenta fórmula, filtro, unidade, nulos/zeros e restrições de agregação. A Visão geral atual do painel contém cinco medidas agregadas calculadas a partir de `filmes`:

| Indicador do núcleo | Fórmula resumida | Regra principal |
|---|---|---|
| ROI bruto mediano | `MEDIAN(roi_bruto)` | apenas ROI calculável |
| Dispersão do ROI (IQR) | `Q3(ROI) - Q1(ROI)` | apenas ROI calculável |
| Filmes com ROI bruto calculável | `COUNT(*)` | receita conhecida e orçamento positivo |
| Retorno bruto ponderado | `SUM(receita) / SUM(orcamento) - 1` | razão de somas nos casos válidos |
| Orçamento mediano | `MEDIAN(orcamento)` | orçamento não nulo e não marcado como desconhecido |

Além desses agregados, a Visão geral exibe cinco cartões anuais de 2022 contra 2021: taxa e número de indicações, total de filmes, orçamento mediano e Metascore médio. A seção “Para o professor” do relatório confere cada conjunto separadamente contra consultas diretas ao catálogo. Indicadores estratificados por gênero não podem ser somados, pois títulos multigênero aparecem em mais de um grupo.

`conferir()` compara o catálogo com a Gold lida direto (contagens, razões, junções e fato agregada × atômica) e interrompe a execução se algo divergir.

---

## Camada Gold e modelo dimensional

| Tabela (`data/gold/*.parquet`) | Papel | Granularidade |
|---|---|---|
| `dim_data` | Calendário | 1 linha por dia |
| `dim_origem` | País de produção e idioma original | 1 por combinação |
| `dim_perfil` | Status, franquia e origem da coleta | 1 por combinação |
| `dim_genero` | Gênero e macrogrupo | 1 por gênero |
| `ponte_filme_genero` | Ponte muitos-para-muitos | 1 par por filme-gênero |
| `fato_filme` | Medidas financeiras, notas e premiações | 1 por `tmdb_id` |
| `fato_oscar_genero_decada` | Indicações por gênero e década | 1 por `decada × genero_sk` |

### Regras de uso
- **Não aditividade entre gêneros.** Em `fato_oscar_genero_decada` e `ponte_filme_genero`, um filme multigênero aparece uma vez por gênero. Nunca some orçamento ou receita entre gêneros; totais financeiros saem só de `fato_filme`.
- **Nulos, zeros e desconhecidos são distintos.** As flags `orcamento_desconhecido` e `receita_desconhecida` preservam a informação de ausência. Receita zero conhecida pode representar ROI de -100%; orçamento precisa ser positivo para calcular ROI. Não se deve inferir desconhecimento apenas pelo valor numérico zero.
- **Alvos de premiação.** `teve_oscar_indicacao` inclui indicados e vencedores; `teve_oscar_vitoria` identifica só os vencedores. Filmes sem dado no OMDb não entram no denominador das taxas (`tem_dado_omdb = 1`).
- **Origem da coleta.** Nunca misture `legado_popularidade` e `universo_por_mes` sem estratificar: a primeira concentra filmes populares e inflaciona a taxa.

### Testes de integridade
Antes de gravar a Gold, `src/model.py` valida chaves primárias, integridade referencial, continuidade das datas e reconciliação com a trusted. Para testar o bloqueio com uma chave ausente:

```bash
uv run python src/model.py --teste-falha   # aborta com EXIT_CODE=1 e não grava
uv run python src/model.py                 # restaura a Gold válida
```

---

## Análise na parte guardada (`src/analise.py`)

Cada hipótese tem o **mínimo relevante escrito no código antes do cálculo**, e o veredito segue o critério da aula: *confirmada* (limite inferior do IC de 95% acima do mínimo), *não confirmada* (limite superior abaixo) ou *os dados não decidem* (o IC cruza o mínimo).

| Hipótese | Mínimo relevante |
|---|---|
| P1 — Drama menos Comédia | +20,0 p.p. |
| P2a — Orçamento Q4 menos Q2 | +12,0 p.p. |
| P2b — Franquia menos fora de franquia | +10,0 p.p. |
| P3 — Amplitude do Metascore menos a do IMDb | +3,0 p.p. |

No snapshot de 19/12/2026, a parte guardada contém 106 filmes. Com a semente fixa e 10.000 reamostragens, as quatro hipóteses ficaram em **os dados não decidem**.

---

## Relatório

`analises/relatorio.qmd` segue começo, meio, fim e anexo, e termina com **Para o professor**, que apresenta conferências separadas contra o catálogo para os cinco cartões anuais exibidos na Visão geral (2022 vs. 2021) e para os cinco indicadores agregados do núcleo. Gera o PDF `analises/relatorio.pdf`.

Para forçar a renderização em PDF (ignorando eventuais padrões de `_quarto.yml`):

```bash
uv run quarto render analises/relatorio.qmd --to pdf --execute
```

---

## Arquivos fora do Git

Definidos no `.gitignore` e recriados pela execução do pipeline: `.env`, `.venv/`, `data/raw/*` (exceto `.gitkeep`), `data/trusted/*`, `data/quarentena/*`, `data/gold/*`, `state/`, `logs/`, `.quarto/`, `__pycache__/`.
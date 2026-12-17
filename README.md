# Pipeline de Dados de Filmes — TMDB & OMDb (Da Coleta ao Cliente)

Pipeline ponta a ponta em Python, DuckDB e Quarto, desenvolvido na disciplina **Introdução à Ciência de Dados** (Bacharelado em Sistemas de Informação — IFMA). Coleta, valida, modela e disponibiliza indicadores sobre fatores estruturais e de recepção associados à indicação ao Oscar.

**Equipe**
- João Victor Oliveira Silva — matrícula `20231SI0005`
- Akilan Henderson Ribeiro Gomes — matrícula `20222SI0024`

**Quem decide:** a Diretoria de Curadoria e Aquisições de Catálogo de uma plataforma de streaming ou distribuidora.  
**Ideia principal:** a origem da coleta infla a taxa de indicação em mais de 9 vezes (36,6% em `legado_popularidade` contra 4,0% em `universo_por_mes`); a recepção crítica é a pista mais forte, mas nenhuma das quatro hipóteses foi decidida na parte guardada.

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

A parte guardada **nunca** entra no catálogo: as views de `src/catalogo.py` filtram `NOT parte_guardada`. Ela só é lida por `src/analise.py`, pelo relatório na validação final e pelo marcador `parte_guardada` do painel autônomo (`painel/gerar_painel.py`).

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

## Do clone ao relatório

Execute da raiz do projeto, nesta ordem:

```bash
cp .env.example .env                                   # só se a fonte exigir chave; preencha as chaves
uv sync                                                # 1. ambiente
uv run python src/ingest.py                            # 2. coleta (retoma de data/raw/ se já existir)
uv run quarto render analises/diagnostico.qmd
uv run python src/transform.py                         # 3. trusted + quarentena
uv run quarto render analises/exploracao.qmd           # 4. exploração (só antes de 2023-01-01)
uv run python src/model.py                             # 5. Gold + testes de integridade
uv run python src/analise.py                           # 6. hipóteses na parte guardada (semente fixa)
uv run python src/catalogo.py                          # 7. imprime o catálogo e roda as conferências
uv run python src/painel.py                            # 8. grava painel/visoes.js
uv run python src/graficos.py                          # 9. (opcional) gráficos da apresentação
uv run python painel/gerar_painel.py                   # 10. gera painel/painel.html autônomo
uv run quarto render analises/relatorio.qmd --to pdf --execute  # 11. PDF do relatório
```

Resultados repetíveis: `src/analise.py` usa `SEED = 20261210` e 10.000 reamostragens.

---

## Como abrir o painel

O projeto possui dois scripts ligados à geração do painel:

- **`src/painel.py`:** grava `painel/visoes.js` exclusivamente com `catalogo.consulta()`, sem fórmulas próprias e sem incluir a parte guardada (2023+). É a fonte conferida pelo relatório (`analises/relatorio.qmd`).
- **`painel/gerar_painel.py`:** lê `data/gold/*.parquet`, `data/trusted/filmes.parquet` e `painel/painel_modelo.html` para gerar um `painel/painel.html` autônomo com os dados embutidos (incluindo o marcador `parte_guardada`).

Para servir o painel localmente:

```bash
uv run python -m http.server 8000 --directory painel
```

Abra **http://localhost:8000/painel.html** (ou dê duplo clique em `painel/painel.html`; o `visoes.js` é carregado por `<script src>` e funciona também sem servidor). Encerre o servidor com `Ctrl + C`. Se a página mostrar "visoes.js não encontrado", rode `uv run python src/painel.py`.

Seis abas geradas por `src/painel.py`, cada uma com o achado no título:

| Aba | O que mostra |
|---|---|
| Visão geral | 5 métricas de 2022 contra 2021 (taxa de indicação em p.p.; demais em %) |
| Evolução | Taxa anual de indicação, 2000–2022, com o pico e o piso destacados |
| Origem da coleta | Taxa por origem (36,6% contra 4,0%) |
| Crítica | Taxa por faixa de Metascore e de nota IMDb |
| Gênero | Taxa por gênero e Drama × Comédia dentro de cada coleta |
| Orçamento | Taxa por quartil de orçamento, separada por franquia |

As visões de `src/painel.py` só têm anos da exploração (até 2022). Para mudar o ano de comparação, edite `ANO` e `ANTERIOR` em `src/painel.py`.

---

## Catálogo de métricas (`src/catalogo.py`)

Toda métrica é definida **uma vez**, com fórmula e filtro, e calculada por `consulta(metricas, agrupamento, recorte)`. O `painel/visoes.js`, os gráficos e o relatório não têm fórmula própria.

| Fato | Granularidade |
|---|---|
| `filmes` | um filme (exploração) |
| `filme_genero` | um filme em um gênero (um filme multigênero aparece N vezes) |
| `oscar_genero_decada` | um gênero em uma década (fato agregada) |

| Métrica | Fórmula | Filtro | KPI |
|---|---|---|---|
| `num_filmes` | `COUNT(*)` | — | não |
| `n_base_oscar` | `COUNT(*)` | `tem_dado_omdb = 1` | não |
| `n_oscar_indicacao` | `SUM(teve_oscar_indicacao)` | `tem_dado_omdb = 1` | não |
| `taxa_oscar_indicacao` | `SUM(teve_oscar_indicacao) / COUNT(*)` | `tem_dado_omdb = 1` | **sim** |
| `orcamento_mediano` | `MEDIAN(orcamento)` | `orcamento IS NOT NULL` | não |
| `nota_imdb_media`, `metascore_medio` | `AVG(...)` | — | não |
| `n_base_oscar_genero`, `taxa_oscar_indicacao_genero` | por par filme-gênero | `tem_dado_omdb = 1` | não |
| `taxa_oscar_indicacao_agregada`, `nota_imdb_media_agregada` | razão das somas na fato agregada | — | não |

O único KPI é a `taxa_oscar_indicacao`, ligada ao objetivo de priorizar títulos com maior potencial de indicação. `num_filmes` conta todos os filmes do ano, enquanto a taxa usa só os que têm dado no OMDb; por isso um ano pode ter um filme a mais que o denominador da taxa (ocorre em 2020: 4 indicados em 47 filmes com OMDb, 48 no total).

`conferir()` compara o catálogo com a Gold lida direto (contagens, razões, junções e fato agregada × atômica) e interrompe a execução se algo divergir.

---

## Camada Gold e modelo dimensional

| Tabela (`data/gold/*.parquet`) | Papel | Granularidade | Linhas |
|---|---|---|---:|
| `dim_data` | Calendário contínuo | 1 linha por dia (2000-01-01 a 2024-12-26) | 9.127 |
| `dim_origem` | País de produção e idioma original | 1 por combinação | 81 |
| `dim_perfil` | Status, franquia e origem da coleta | 1 por combinação | 4 |
| `dim_genero` | Gênero e macrogrupo | 1 por gênero | 19 |
| `ponte_filme_genero` | Filme × gênero (muitos-para-muitos) | 1 par por filme-gênero | 3.377 |
| `fato_filme` | Medidas financeiras, notas e premiações | 1 por `tmdb_id` | 1.246 |
| `fato_oscar_genero_decada` | Indicações por gênero e década | 1 por `decada × genero_sk` | 57 |

### Regras de uso
- **Não aditividade entre gêneros.** Em `fato_oscar_genero_decada` e `ponte_filme_genero`, um filme multigênero aparece uma vez por gênero. Nunca some orçamento ou receita entre gêneros; totais financeiros saem só de `fato_filme`.
- **Zero é informação ausente.** `orcamento = 0` e `receita = 0` do TMDB viram `NULL`, e o motivo fica em `orcamento_desconhecido` e `receita_desconhecida`.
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

Resultado desta execução (119 filmes, 27 indicados): as quatro hipóteses ficaram em **os dados não decidem**.

---

## Relatório

`analises/relatorio.qmd` segue começo, meio, fim e anexo, e termina com **Para o professor**, que confere cada número da Visão geral de `painel/visoes.js` contra uma consulta direta ao catálogo. Gera o PDF `analises/relatorio.pdf`.

Para forçar a renderização em PDF (ignorando eventuais padrões de `_quarto.yml`):

```bash
uv run quarto render analises/relatorio.qmd --to pdf --execute
```

---

## Arquivos fora do Git

Definidos no `.gitignore` e recriados pela execução do pipeline: `.env`, `.venv/`, `data/raw/*` (exceto `.gitkeep`), `data/trusted/*`, `data/quarentena/*`, `data/gold/*`, `state/`, `logs/`, `.quarto/`, `__pycache__/`.
# Pipeline de Dados de Filmes — TMDB & OMDb (Da Coleta ao Cliente)

Pipeline ponta a ponta em Python, DuckDB e Quarto desenvolvido na disciplina **Introdução à Ciência de Dados** (Bacharelado em Sistemas de Informação — IFMA) para coletar, validar, modelar e disponibilizar indicadores sobre fatores estruturais e de recepção associados à indicação ao Oscar.

**Equipe:**
- João Victor Oliveira Silva — Matrícula `20231SI0005`
- Akilan Henderson Ribeiro Gomes — Matrícula `20222SI0024`

---

## Arquitetura do Fluxo

```text
APIs (TMDB + OMDb)
   │
   ▼
data/raw/         ──► Ingestão incremental com controle de estado e cota diária (src/ingest.py)
   │
   ├──► data/quarentena/ ──► Registros reprovados no contrato de qualidade
   ▼
data/trusted/     ──► Base limpa, deduplicada e tipada (src/transform.py)
   │
   ├──► Exploração (< 2023-01-01)    ──► Hipóteses e diagnósticos (analises/)
   ├──► Parte guardada (>= 2023-01-01) ──► Confirmação estatística (src/analise.py)
   ▼
data/gold/        ──► Modelo estrela + fato agregada (src/model.py)
   │
   ▼
src/catalogo.py   ──► Camada semântica única de métricas, fatos e dimensões
   │
   ├──► painel/   ──► Painel executivo interativo (src/painel.py + painel/painel.html)
   └──► relatorio.qmd ──► Relatório executivo final com vereditos e conferência
```

---

## Estrutura do Repositório

```text
├── analises/                 # Notebooks Quarto de diagnóstico e exploração
├── data/
│   ├── raw/                  # JSONs brutos coletados das APIs (ignorado no Git)
│   ├── trusted/              # Filmes validados em Parquet (ignorado no Git)
│   ├── quarentena/           # Falhas de contrato em CSV (ignorado no Git)
│   └── gold/                 # 7 tabelas Parquet do modelo estrela (ignorado no Git)
├── painel/
│   ├── painel.html           # Interface web interativa do painel executivo
│   └── visoes.js             # Dados gerados exclusivamente via src/catalogo.py
├── src/
│   ├── parametros.py         # Constantes de universo (2000–2024, >=100 votos) e DATA_CORTE
│   ├── ingest.py             # Coleta nas APIs TMDB e OMDb com retomada de pendentes
│   ├── transform.py          # Deduplicação, tratamento de zeros/ausências e validação
│   ├── model.py              # Construção e testes de integridade da camada Gold
│   ├── catalogo.py           # Catálogo semântico e motor de consulta SQL/DuckDB
│   ├── analise.py            # Testes confirmatórios na parte guardada (2023+)
│   ├── painel.py             # Gerador de painel/visoes.js a partir do catálogo
│   └── graficos.py           # Visualizações analíticas padronizadas
├── relatorio.qmd             # Relatório executivo final da Etapa 3
├── pyproject.toml            # Dependências gerenciadas via uv
└── .env.example              # Modelo de variáveis de ambiente (sem chaves reais)
```

---

## Pré-requisitos e Configuração

- **Python** `>= 3.14`
- **`uv`** instalado para gerenciamento de ambiente e execução
- **Quarto CLI** (`quarto-cli`) e distribuição LaTeX (`lualatex`) para renderização do PDF
- Chaves de API válidas do **TMDB** e do **OMDb**

### 1. Instalar dependências
```bash
uv sync
```

### 2. Configurar variáveis de ambiente
Crie o arquivo `.env` local a partir do modelo versionado e preencha suas chaves:
```bash
cp .env.example .env
```

```env
TMDB_API_KEY=sua_chave_tmdb_aqui
OMDB_API_KEY=sua_chave_omdb_aqui
```

> **Segurança:** O arquivo `.env` está listado no `.gitignore` e nunca deve ser versionado. Nunca insira chaves reais em código, commits ou documentação.

---

## Sequência Completa de Execução (Do Clone ao Relatório Final)

Execute os comandos a partir da raiz do projeto, na ordem indicada:

```bash
# 1. Sincronizar ambiente
uv sync

# 2. Coletar dados brutos (lê o estado existente se já houver arquivos em data/raw/)
uv run python src/ingest.py

# 3. Diagnóstico inicial e transformação para Trusted/Quarentena
uv run quarto render analises/diagnostico.qmd
uv run python src/transform.py

# 4. Análise exploratória (somente antes de DATA_CORTE = 2023-01-01)
uv run quarto render analises/exploracao.qmd

# 5. Modelagem e validação de integridade da camada Gold
uv run python src/model.py

# 6. Avaliação estatística das hipóteses na parte guardada (2023+)
uv run python src/analise.py

# 7. Geração dos dados do painel executivo a partir do catálogo
uv run python src/painel.py

# 8. Renderização do relatório executivo final em PDF
uv run quarto render relatorio.qmd
```

---

## Como Abrir o Painel Executivo

O painel lê os dados consolidados em `painel/visoes.js` (produzidos exclusivamente por `src/catalogo.py` via `src/painel.py`). Para visualizá-lo no navegador:

```bash
uv run python -m http.server 8000 --directory painel
```

Acesse **`http://localhost:8000/painel.html`** no navegador. Para encerrar o servidor local, pressione `Ctrl + C` no terminal.

---

## Camada Gold e Modelo Dimensional

O script `src/model.py` constrói um esquema estrela com uma tabela fato principal no grão de filme, quatro dimensões, uma tabela ponte para gêneros e uma fato agregada:

| Tabela (`data/gold/*.parquet`) | Papel | Granularidade | Linhas (execução atual) |
|---|---|---|---:|
| `dim_data.parquet` | Dimensão de calendário contínua | 1 linha por dia (`2000-01-01` a `2024-10-12`) | 9.051 |
| `dim_origem.parquet` | País de produção e idioma original | 1 linha por combinação única | 38 |
| `dim_perfil.parquet` | Status, franquia e origem da coleta | 1 linha por combinação única | 2 |
| `dim_genero.parquet` | Gênero e macrogrupo de gênero | 1 linha por gênero | 18 |
| `ponte_filme_genero.parquet` | Associação muitos-para-muitos filme × gênero | 1 par por filme-gênero | 1.835 |
| `fato_filme.parquet` | Medidas financeiras, notas e premiações | 1 linha por `tmdb_id` | 625 |
| `fato_oscar_genero_decada.parquet` | Fato agregada de indicações por gênero/década | 1 linha por `decada × genero_sk` | 51 |

### Regras de Integridade e Uso Analítico
- **Não-aditividade entre gêneros:** em `fato_oscar_genero_decada` e `ponte_filme_genero`, filmes multigênero aparecem uma vez por gênero. Nunca some orçamentos ou receitas entre gêneros; use `fato_filme` para totais por filme.
- **Zeros tratados como nulos:** `orcamento = 0` e `receita = 0` do TMDB representam ausência de informação e são convertidos em `NULL`, preservando o motivo nas colunas `orcamento_desconhecido` e `receita_desconhecida`.
- **Alvos de premiação:** `teve_oscar_indicacao` inclui indicados e vencedores ao Oscar; `teve_oscar_vitoria` identifica exclusivamente os vencedores.

---

## Testes de Integridade do Pipeline

Antes de gravar os arquivos Parquet da camada Gold, `src/model.py` valida unicidade de chaves primárias, integridade referencial de todas as chaves estrangeiras, continuidade da série de datas e reconciliação de contagens e somas entre `trusted` e `gold`.

Para testar o bloqueio automático diante de uma chave estrangeira ausente:

```bash
uv run python src/model.py --teste-falha
```

O teste força uma lacuna em `dim_data`, exibe a inconsistência encontrada, aborta a gravação em `data/gold/` e retorna código de saída diferente de zero (`EXIT_CODE=1`). Para restaurar a camada Gold válida em seguida, execute:

```bash
uv run python src/model.py
```

---

## Arquivos Ignorados no Versionamento

Conforme definido no `.gitignore`, os seguintes artefatos locais são recriados pela execução do pipeline e não são enviados ao Git:
- Credenciais e ambiente: `.env`, `.venv/`
- Camadas de dados: `data/raw/*` (exceto `.gitkeep`), `data/trusted/*`, `data/quarentena/*`, `data/gold/*`
- Controle de execução e caches: `state/`, `logs/`, `.quarto/`, `__pycache__/`
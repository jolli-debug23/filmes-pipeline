window.DADOS_PAINEL = {
  "projeto": "Filmes TMDB + OMDB — Fatores associados à indicação ao Oscar",
  "nota_rodape": "Base: camada gold (parte guardada 2023+ excluída conforme desenho do catálogo).",
  "visao_geral": {
    "periodo_atual": 2022,
    "periodo_anterior": 2021,
    "cards": [
      {
        "id": "taxa_oscar_indicacao",
        "kpi": true,
        "titulo": "Taxa de indicação ao Oscar (2022)",
        "valor": "23,6%",
        "comparacao": {
          "delta": 4.4,
          "texto": "+4,4 p,p,",
          "direcao": "positivo"
        },
        "referencia": "2021: 19,2% | Total base (2000–2022): 19,4%"
      },
      {
        "id": "n_oscar_indicacao",
        "kpi": false,
        "titulo": "Filmes indicados ao Oscar (2022)",
        "valor": "13",
        "comparacao": {
          "delta": 30.0,
          "texto": "+30,0%",
          "direcao": "positivo"
        },
        "referencia": "2021: 10 filmes indicados"
      },
      {
        "id": "num_filmes",
        "kpi": false,
        "titulo": "Filmes analisados no ano (2022)",
        "valor": "55",
        "comparacao": {
          "delta": 5.8,
          "texto": "+5,8%",
          "direcao": "positivo"
        },
        "referencia": "2021: 52 filmes na base"
      },
      {
        "id": "orcamento_mediano",
        "kpi": false,
        "titulo": "Orçamento mediano (2022)",
        "valor": "US$ 74,5 mi",
        "comparacao": {
          "delta": -5.1,
          "texto": "-5,1%",
          "direcao": "negativo"
        },
        "referencia": "2021: US$ 78,5 mi"
      },
      {
        "id": "metascore_medio",
        "kpi": false,
        "titulo": "Metascore médio da crítica (2022)",
        "valor": "62,8",
        "comparacao": {
          "delta": 5.9,
          "texto": "+5,9%",
          "direcao": "positivo"
        },
        "referencia": "2021: 59,4 | IMDb 2022: 6,4"
      }
    ],
    "serie_anual": [
      {
        "ano": 2000,
        "n_base": 48,
        "n_indicados": 10,
        "taxa_pct": 20.8
      },
      {
        "ano": 2001,
        "n_base": 48,
        "n_indicados": 8,
        "taxa_pct": 16.7
      },
      {
        "ano": 2002,
        "n_base": 48,
        "n_indicados": 11,
        "taxa_pct": 22.9
      },
      {
        "ano": 2003,
        "n_base": 48,
        "n_indicados": 6,
        "taxa_pct": 12.5
      },
      {
        "ano": 2004,
        "n_base": 49,
        "n_indicados": 11,
        "taxa_pct": 22.4
      },
      {
        "ano": 2005,
        "n_base": 48,
        "n_indicados": 7,
        "taxa_pct": 14.6
      },
      {
        "ano": 2006,
        "n_base": 48,
        "n_indicados": 9,
        "taxa_pct": 18.8
      },
      {
        "ano": 2007,
        "n_base": 48,
        "n_indicados": 7,
        "taxa_pct": 14.6
      },
      {
        "ano": 2008,
        "n_base": 47,
        "n_indicados": 6,
        "taxa_pct": 12.8
      },
      {
        "ano": 2009,
        "n_base": 48,
        "n_indicados": 9,
        "taxa_pct": 18.8
      },
      {
        "ano": 2010,
        "n_base": 48,
        "n_indicados": 7,
        "taxa_pct": 14.6
      },
      {
        "ano": 2011,
        "n_base": 48,
        "n_indicados": 12,
        "taxa_pct": 25.0
      },
      {
        "ano": 2012,
        "n_base": 49,
        "n_indicados": 10,
        "taxa_pct": 20.4
      },
      {
        "ano": 2013,
        "n_base": 48,
        "n_indicados": 10,
        "taxa_pct": 20.8
      },
      {
        "ano": 2014,
        "n_base": 50,
        "n_indicados": 13,
        "taxa_pct": 26.0
      },
      {
        "ano": 2015,
        "n_base": 49,
        "n_indicados": 11,
        "taxa_pct": 22.4
      },
      {
        "ano": 2016,
        "n_base": 48,
        "n_indicados": 10,
        "taxa_pct": 20.8
      },
      {
        "ano": 2017,
        "n_base": 50,
        "n_indicados": 11,
        "taxa_pct": 22.0
      },
      {
        "ano": 2018,
        "n_base": 49,
        "n_indicados": 9,
        "taxa_pct": 18.4
      },
      {
        "ano": 2019,
        "n_base": 52,
        "n_indicados": 14,
        "taxa_pct": 26.9
      },
      {
        "ano": 2020,
        "n_base": 47,
        "n_indicados": 4,
        "taxa_pct": 8.5
      },
      {
        "ano": 2021,
        "n_base": 52,
        "n_indicados": 10,
        "taxa_pct": 19.2
      },
      {
        "ano": 2022,
        "n_base": 55,
        "n_indicados": 13,
        "taxa_pct": 23.6
      }
    ]
  },
  "abas": {
    "coleta": {
      "titulo_aba": "Viés de coleta: populares têm 36,6% de Oscar contra 4,0% no universo mensal",
      "subtitulo": "Sem separar a origem da coleta, qualquer análise superestima a chance de indicação.",
      "geral": [
        {
          "origem": "legado_popularidade",
          "n": 530,
          "indicados": 194,
          "taxa_pct": 36.6
        },
        {
          "origem": "universo_por_mes",
          "n": 595,
          "indicados": 24,
          "taxa_pct": 4.0
        }
      ],
      "por_decada": [
        {
          "decada": "2000s",
          "origem": "legado_popularidade",
          "n": 157,
          "taxa_pct": 43.3
        },
        {
          "decada": "2000s",
          "origem": "universo_por_mes",
          "n": 323,
          "taxa_pct": 5.0
        },
        {
          "decada": "2010s",
          "origem": "legado_popularidade",
          "n": 283,
          "taxa_pct": 35.3
        },
        {
          "decada": "2010s",
          "origem": "universo_por_mes",
          "n": 208,
          "taxa_pct": 3.4
        },
        {
          "decada": "2020s",
          "origem": "legado_popularidade",
          "n": 90,
          "taxa_pct": 28.9
        },
        {
          "decada": "2020s",
          "origem": "universo_por_mes",
          "n": 64,
          "taxa_pct": 1.6
        }
      ]
    },
    "notas": {
      "titulo_aba": "Crítica e público: filmes nota 80+ no Metascore chegam a 68,0% de indicação",
      "subtitulo": "Tanto Metascore (+66,0 p.p.) quanto IMDb (+62,9 p.p.) separam fortemente os extremos.",
      "metascore": [
        {
          "faixa": "1. menos de 40",
          "n": 102,
          "indicados": 2,
          "taxa_pct": 2.0
        },
        {
          "faixa": "2. 40 a 59",
          "n": 278,
          "indicados": 26,
          "taxa_pct": 9.4
        },
        {
          "faixa": "3. 60 a 79",
          "n": 288,
          "indicados": 116,
          "taxa_pct": 40.3
        },
        {
          "faixa": "4. 80 ou mais",
          "n": 103,
          "indicados": 70,
          "taxa_pct": 68.0
        }
      ],
      "imdb": [
        {
          "faixa": "1. menos de 6",
          "n": 291,
          "indicados": 4,
          "taxa_pct": 1.4
        },
        {
          "faixa": "2. 6 a 6,9",
          "n": 390,
          "indicados": 27,
          "taxa_pct": 6.9
        },
        {
          "faixa": "3. 7 a 7,9",
          "n": 341,
          "indicados": 124,
          "taxa_pct": 36.4
        },
        {
          "faixa": "4. 8 ou mais",
          "n": 98,
          "indicados": 63,
          "taxa_pct": 64.3
        }
      ]
    },
    "genero": {
      "titulo_aba": "Gênero: Drama (27,5%) supera Comédia (13,5%), mas cai para +3,9 p.p. na coleta mensal",
      "subtitulo": "A vantagem histórica do Drama diminui quando removemos o viés dos filmes mais populares.",
      "por_grupo": [
        {
          "grupo": "Fantasia e ficção",
          "taxa_pct": 25.9,
          "imdb_medio": 6.6
        },
        {
          "grupo": "Ação e aventura",
          "taxa_pct": 25.9,
          "imdb_medio": 6.67
        },
        {
          "grupo": "Drama e romance",
          "taxa_pct": 25.3,
          "imdb_medio": 6.82
        },
        {
          "grupo": "Comédia e família",
          "taxa_pct": 20.4,
          "imdb_medio": 6.5
        },
        {
          "grupo": "Suspense e crime",
          "taxa_pct": 10.7,
          "imdb_medio": 6.41
        },
        {
          "grupo": "Outros",
          "taxa_pct": 4.2,
          "imdb_medio": 6.83
        }
      ],
      "comparacao_coleta": [
        {
          "genero": "Comédia",
          "origem": "legado_popularidade",
          "n": 144,
          "taxa_pct": 31.2
        },
        {
          "genero": "Comédia",
          "origem": "universo_por_mes",
          "n": 241,
          "taxa_pct": 2.9
        },
        {
          "genero": "Drama",
          "origem": "legado_popularidade",
          "n": 151,
          "taxa_pct": 57.6
        },
        {
          "genero": "Drama",
          "origem": "universo_por_mes",
          "n": 220,
          "taxa_pct": 6.8
        },
        {
          "genero": "História",
          "origem": "legado_popularidade",
          "n": 19,
          "taxa_pct": 73.7
        },
        {
          "genero": "História",
          "origem": "universo_por_mes",
          "n": 22,
          "taxa_pct": 9.1
        },
        {
          "genero": "Terror",
          "origem": "legado_popularidade",
          "n": 54,
          "taxa_pct": 9.3
        },
        {
          "genero": "Terror",
          "origem": "universo_por_mes",
          "n": 87,
          "taxa_pct": 0.0
        }
      ]
    },
    "orcamento": {
      "titulo_aba": "Orçamento e franquia: maior orçamento eleva indicações; franquias não lideram",
      "subtitulo": "Do 1º ao 4º quartil de orçamento a taxa sobe de 7,9% para 45,8%, sem vantagem consistente de franquias.",
      "faixas": [
        {
          "faixa": "Q1",
          "franquia": "Fora de franquia",
          "n": 131,
          "indicados": 14,
          "taxa_pct": 10.7
        },
        {
          "faixa": "Q1",
          "franquia": "Franquia",
          "n": 60,
          "indicados": 1,
          "taxa_pct": 1.7
        },
        {
          "faixa": "Q2",
          "franquia": "Fora de franquia",
          "n": 121,
          "indicados": 36,
          "taxa_pct": 29.8
        },
        {
          "faixa": "Q2",
          "franquia": "Franquia",
          "n": 70,
          "indicados": 10,
          "taxa_pct": 14.3
        },
        {
          "faixa": "Q3",
          "franquia": "Fora de franquia",
          "n": 89,
          "indicados": 33,
          "taxa_pct": 37.1
        },
        {
          "faixa": "Q3",
          "franquia": "Franquia",
          "n": 101,
          "indicados": 26,
          "taxa_pct": 25.7
        },
        {
          "faixa": "Q4",
          "franquia": "Fora de franquia",
          "n": 55,
          "indicados": 22,
          "taxa_pct": 40.0
        },
        {
          "faixa": "Q4",
          "franquia": "Franquia",
          "n": 135,
          "indicados": 65,
          "taxa_pct": 48.1
        }
      ]
    }
  }
};

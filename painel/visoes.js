window.DADOS_PAINEL = {
 "gerado_em": "2026-12-20 11:43",
 "snapshot": {
  "data": "2026-12-19",
  "raw_distintos": 1209,
  "universo": 725,
  "trusted": 723,
  "exploracao": 617,
  "quarentena": 2,
  "parte_guardada": 106,
  "meses_completos": 71,
  "meses_total": 300
 },
 "visao_geral": {
  "titulo": "Em 2022, 26,5% dos filmes analisados foram indicados ao Oscar, +2,7 p.p. sobre 2021",
  "ano": 2022,
  "ano_anterior": 2021,
  "cards": [
   {
    "id": "taxa_oscar_indicacao",
    "titulo": "Taxa de indicação ao Oscar (2022)",
    "valor": "26,5%",
    "anterior": "23,8%",
    "variacao": "+2,7 p.p.",
    "sobe": true
   },
   {
    "id": "n_oscar_indicacao",
    "titulo": "Filmes indicados ao Oscar (2022)",
    "valor": "13",
    "anterior": "10",
    "variacao": "+30,0%",
    "sobe": true
   },
   {
    "id": "num_filmes",
    "titulo": "Filmes analisados no ano (2022)",
    "valor": "49",
    "anterior": "42",
    "variacao": "+16,7%",
    "sobe": true
   },
   {
    "id": "orcamento_mediano",
    "titulo": "Orçamento mediano (2022)",
    "valor": "US$ 75,0 mi",
    "anterior": "US$ 83,5 mi",
    "variacao": "-10,2%",
    "sobe": false
   },
   {
    "id": "metascore_medio",
    "titulo": "Metascore médio da crítica (2022)",
    "valor": "62,8",
    "anterior": "59,1",
    "variacao": "+6,3%",
    "sobe": true
   }
  ]
 },
 "indicadores_nucleo": [
  {
   "id": "roi_mediano",
   "titulo": "ROI bruto mediano",
   "valor": 2.753902438888889,
   "definicao": {
    "rotulo": "ROI bruto mediano",
    "fato": "filmes",
    "formula": "MEDIAN(roi_bruto)",
    "filtro": "roi_bruto IS NOT NULL",
    "unidade": "proporção (0–1; pode ser negativa)",
    "kpi": false,
    "tipo": "medida",
    "ramo_arvore": "nucleo",
    "tratamento_nulos": "ignora retorno não calculável por ausência ou flags de desconhecido",
    "tratamento_zeros": "receita zero conhecida equivale a ROI de -100%",
    "restricao_soma": "mediana não aditiva; não somar nem tirar média de medianas",
    "objetivo": null,
    "observacao": "proxy de retorno bruto de bilheteria sobre orçamento de produção; não é lucro nem retorno sobre custo de aquisição/licenciamento"
   }
  },
  {
   "id": "roi_iqr",
   "titulo": "Dispersão do ROI bruto (IQR)",
   "valor": 3.772411924144796,
   "definicao": {
    "rotulo": "Dispersão do ROI bruto (IQR)",
    "fato": "filmes",
    "formula": "quantile_cont(roi_bruto, 0.75) - quantile_cont(roi_bruto, 0.25)",
    "filtro": "roi_bruto IS NOT NULL",
    "unidade": "amplitude interquartil (proporção)",
    "kpi": false,
    "tipo": "medida",
    "ramo_arvore": "nucleo",
    "tratamento_nulos": "usa somente ROI calculável",
    "tratamento_zeros": "receita zero conhecida permanece válida",
    "restricao_soma": "IQR não aditivo; não combinar por soma ou média simples",
    "objetivo": null,
    "observacao": "proxy de retorno bruto, não de lucro ou licenciamento"
   }
  },
  {
   "id": "n_roi_validos",
   "titulo": "Filmes com ROI bruto calculável",
   "valor": 536,
   "definicao": {
    "rotulo": "Filmes com ROI bruto calculável",
    "fato": "filmes",
    "formula": "COUNT(*)",
    "filtro": "roi_bruto IS NOT NULL",
    "unidade": "filmes",
    "kpi": false,
    "tipo": "medida",
    "ramo_arvore": "nucleo",
    "tratamento_nulos": "exige receita conhecida e orçamento conhecido maior que zero",
    "tratamento_zeros": "receita zero conhecida conta como ROI de -100%; orçamento zero não divide",
    "restricao_soma": "contagem aditiva em partições disjuntas; não somar entre gêneros",
    "objetivo": null,
    "observacao": null
   }
  },
  {
   "id": "retorno_bruto_por_orcamento",
   "titulo": "Retorno bruto ponderado",
   "valor": 3.044330565161048,
   "definicao": {
    "rotulo": "Retorno bruto ponderado por orçamento",
    "fato": "filmes",
    "formula": "SUM(receita) / NULLIF(SUM(orcamento), 0) - 1",
    "filtro": "roi_bruto IS NOT NULL",
    "unidade": "proporção (pode ser negativa)",
    "kpi": false,
    "tipo": "medida",
    "ramo_arvore": "nucleo",
    "tratamento_nulos": "só soma receita e orçamento conhecidos",
    "tratamento_zeros": "receita zero conhecida é incluída; orçamento precisa ser positivo",
    "restricao_soma": "razão de somas; não somar taxas ou agregar médias sem ponderação",
    "objetivo": null,
    "observacao": "quando agrupado por gênero, filmes multigênero se repetem; proxy bruto, sem custos de distribuição ou licenciamento"
   }
  },
  {
   "id": "orcamento_mediano",
   "titulo": "Orçamento mediano",
   "valor": 80000000.0,
   "definicao": {
    "rotulo": "Orçamento mediano",
    "fato": "filmes",
    "formula": "MEDIAN(orcamento)",
    "filtro": "orcamento IS NOT NULL AND NOT orcamento_desconhecido",
    "unidade": "US$",
    "kpi": false,
    "tipo": "medida",
    "ramo_arvore": "nucleo",
    "tratamento_nulos": "ignora orçamento nulo/desconhecido",
    "tratamento_zeros": "zero conhecido não é convertido em nulo",
    "restricao_soma": "mediana não aditiva; não somar nem tirar média de medianas",
    "objetivo": null,
    "observacao": null
   }
  }
 ],
 "roi_por_genero": [
  {
   "genero_nome": "Terror",
   "roi_mediano_genero": 5.780896074074074,
   "roi_iqr_genero": 10.77681851923077
  },
  {
   "genero_nome": "Mistério",
   "roi_mediano_genero": 4.341075525641026,
   "roi_iqr_genero": 6.823846875555556
  },
  {
   "genero_nome": "Romance",
   "roi_mediano_genero": 4.126718011904762,
   "roi_iqr_genero": 6.387364920380434
  },
  {
   "genero_nome": "Música",
   "roi_mediano_genero": 3.6550924114285714,
   "roi_iqr_genero": 8.392749764425288
  },
  {
   "genero_nome": "Animação",
   "roi_mediano_genero": 3.2426590015837107,
   "roi_iqr_genero": 4.001677006442307
  },
  {
   "genero_nome": "Família",
   "roi_mediano_genero": 3.193273728482835,
   "roi_iqr_genero": 3.3963623134446688
  },
  {
   "genero_nome": "Thriller",
   "roi_mediano_genero": 3.1615802061166427,
   "roi_iqr_genero": 3.3496441124545453
  },
  {
   "genero_nome": "Drama",
   "roi_mediano_genero": 2.9477815037037036,
   "roi_iqr_genero": 4.941429076923077
  },
  {
   "genero_nome": "Comédia",
   "roi_mediano_genero": 2.8649488035,
   "roi_iqr_genero": 3.6897908284513186
  },
  {
   "genero_nome": "Aventura",
   "roi_mediano_genero": 2.8122870659999997,
   "roi_iqr_genero": 3.062858980595238
  },
  {
   "genero_nome": "Fantasia",
   "roi_mediano_genero": 2.7268170565,
   "roi_iqr_genero": 3.8661376988854457
  },
  {
   "genero_nome": "Faroeste",
   "roi_mediano_genero": 2.5400026590909093,
   "roi_iqr_genero": 2.1275992592592594
  },
  {
   "genero_nome": "Crime",
   "roi_mediano_genero": 2.5116435840909093,
   "roi_iqr_genero": 2.8592664314972707
  },
  {
   "genero_nome": "Ação",
   "roi_mediano_genero": 2.398656682352941,
   "roi_iqr_genero": 2.3948034696969698
  },
  {
   "genero_nome": "Guerra",
   "roi_mediano_genero": 2.2357890892857144,
   "roi_iqr_genero": 2.5142287877797203
  },
  {
   "genero_nome": "Ficção científica",
   "roi_mediano_genero": 2.141132228021978,
   "roi_iqr_genero": 2.448436373703662
  },
  {
   "genero_nome": "História",
   "roi_mediano_genero": 1.663446681762295,
   "roi_iqr_genero": 3.689480783996168
  },
  {
   "genero_nome": "Documentário",
   "roi_mediano_genero": -0.9956666666666667,
   "roi_iqr_genero": 0.0
  }
 ],
 "quartis_orcamento": [
  {
   "faixa_orcamento": "Q1",
   "n_roi_validos": 127,
   "roi_mediano": 5.186397384615384,
   "retorno_bruto_por_orcamento": 7.965333518355054
  },
  {
   "faixa_orcamento": "Q2",
   "n_roi_validos": 134,
   "roi_mediano": 2.442614523776224,
   "retorno_bruto_por_orcamento": 3.660748499170003
  },
  {
   "faixa_orcamento": "Q3",
   "n_roi_validos": 137,
   "roi_mediano": 2.486649672727273,
   "retorno_bruto_por_orcamento": 2.9187960728904896
  },
  {
   "faixa_orcamento": "Q4",
   "n_roi_validos": 138,
   "roi_mediano": 2.2762899245833337,
   "retorno_bruto_por_orcamento": 2.6482439019731974
  }
 ],
 "retorno_marginal": [
  {
   "faixa_orcamento": "Q1",
   "n_filmes_com_orcamento": 138,
   "n_roi_validos": 127,
   "delta_orcamento": null,
   "delta_receita": null,
   "retorno_marginal": null
  },
  {
   "faixa_orcamento": "Q2",
   "n_filmes_com_orcamento": 138,
   "n_roi_validos": 134,
   "delta_orcamento": 5409713737.0,
   "delta_receita": 17641609264.0,
   "retorno_marginal": 3.261098483518519
  },
  {
   "faixa_orcamento": "Q3",
   "n_filmes_com_orcamento": 138,
   "n_roi_validos": 137,
   "delta_orcamento": 8270900000.0,
   "delta_receita": 27093136081.0,
   "retorno_marginal": 3.275718009043756
  },
  {
   "faixa_orcamento": "Q4",
   "n_filmes_com_orcamento": 138,
   "n_roi_validos": 138,
   "delta_orcamento": 12677200000.0,
   "delta_receita": 42072300296.0,
   "retorno_marginal": 3.3187375994699146
  }
 ],
 "q4_guardada": {
  "faixa_orcamento": "Q4",
  "n_filmes_com_orcamento": 22,
  "n_roi_validos": 22,
  "delta_orcamento": 2161500000.0,
  "delta_receita": 557569240.0,
  "retorno_marginal": 0.2579547721489706,
  "roi_mediano": 1.2053593950594121,
  "roi_iqr": 1.317198291510145
 },
 "duracao_por_genero": [
  {
   "genero_nome": "História",
   "duracao_mediana_genero": 131.0,
   "duracao_iqr_genero": 28.5,
   "n_duracao_genero": 23
  },
  {
   "genero_nome": "Faroeste",
   "duracao_mediana_genero": 130.5,
   "duracao_iqr_genero": 41.75,
   "n_duracao_genero": 6
  },
  {
   "genero_nome": "Ficção científica",
   "duracao_mediana_genero": 124.0,
   "duracao_iqr_genero": 26.0,
   "n_duracao_genero": 140
  },
  {
   "genero_nome": "Ação",
   "duracao_mediana_genero": 122.0,
   "duracao_iqr_genero": 29.0,
   "n_duracao_genero": 252
  },
  {
   "genero_nome": "Drama",
   "duracao_mediana_genero": 120.5,
   "duracao_iqr_genero": 28.5,
   "n_duracao_genero": 184
  },
  {
   "genero_nome": "Guerra",
   "duracao_mediana_genero": 120.0,
   "duracao_iqr_genero": 36.75,
   "n_duracao_genero": 18
  },
  {
   "genero_nome": "Aventura",
   "duracao_mediana_genero": 120.0,
   "duracao_iqr_genero": 35.0,
   "n_duracao_genero": 229
  },
  {
   "genero_nome": "Crime",
   "duracao_mediana_genero": 118.0,
   "duracao_iqr_genero": 25.0,
   "n_duracao_genero": 81
  },
  {
   "genero_nome": "Thriller",
   "duracao_mediana_genero": 118.0,
   "duracao_iqr_genero": 25.0,
   "n_duracao_genero": 141
  },
  {
   "genero_nome": "Mistério",
   "duracao_mediana_genero": 115.5,
   "duracao_iqr_genero": 32.75,
   "n_duracao_genero": 38
  },
  {
   "genero_nome": "Fantasia",
   "duracao_mediana_genero": 114.5,
   "duracao_iqr_genero": 29.25,
   "n_duracao_genero": 116
  },
  {
   "genero_nome": "Romance",
   "duracao_mediana_genero": 112.0,
   "duracao_iqr_genero": 26.0,
   "n_duracao_genero": 58
  },
  {
   "genero_nome": "Música",
   "duracao_mediana_genero": 107.5,
   "duracao_iqr_genero": 18.25,
   "n_duracao_genero": 14
  },
  {
   "genero_nome": "Terror",
   "duracao_mediana_genero": 104.0,
   "duracao_iqr_genero": 18.0,
   "n_duracao_genero": 65
  },
  {
   "genero_nome": "Comédia",
   "duracao_mediana_genero": 102.0,
   "duracao_iqr_genero": 21.25,
   "n_duracao_genero": 176
  },
  {
   "genero_nome": "Família",
   "duracao_mediana_genero": 96.0,
   "duracao_iqr_genero": 13.0,
   "n_duracao_genero": 111
  },
  {
   "genero_nome": "Animação",
   "duracao_mediana_genero": 95.0,
   "duracao_iqr_genero": 12.5,
   "n_duracao_genero": 111
  },
  {
   "genero_nome": "Cinema TV",
   "duracao_mediana_genero": 91.0,
   "duracao_iqr_genero": 25.25,
   "n_duracao_genero": 6
  },
  {
   "genero_nome": "Documentário",
   "duracao_mediana_genero": 74.0,
   "duracao_iqr_genero": 40.5,
   "n_duracao_genero": 6
  }
 ],
 "faixas_duracao": [
  {
   "genero_nome": "Animação",
   "faixa_duracao": "1. até 90 min",
   "n_duracao_genero": 32
  },
  {
   "genero_nome": "Animação",
   "faixa_duracao": "2. mais de 90 a 120 min",
   "n_duracao_genero": 77
  },
  {
   "genero_nome": "Animação",
   "faixa_duracao": "3. mais de 120 min",
   "n_duracao_genero": 2
  },
  {
   "genero_nome": "Aventura",
   "faixa_duracao": "1. até 90 min",
   "n_duracao_genero": 17
  },
  {
   "genero_nome": "Aventura",
   "faixa_duracao": "2. mais de 90 a 120 min",
   "n_duracao_genero": 98
  },
  {
   "genero_nome": "Aventura",
   "faixa_duracao": "3. mais de 120 min",
   "n_duracao_genero": 114
  },
  {
   "genero_nome": "Ação",
   "faixa_duracao": "1. até 90 min",
   "n_duracao_genero": 12
  },
  {
   "genero_nome": "Ação",
   "faixa_duracao": "2. mais de 90 a 120 min",
   "n_duracao_genero": 105
  },
  {
   "genero_nome": "Ação",
   "faixa_duracao": "3. mais de 120 min",
   "n_duracao_genero": 135
  },
  {
   "genero_nome": "Cinema TV",
   "faixa_duracao": "1. até 90 min",
   "n_duracao_genero": 3
  },
  {
   "genero_nome": "Cinema TV",
   "faixa_duracao": "2. mais de 90 a 120 min",
   "n_duracao_genero": 3
  },
  {
   "genero_nome": "Comédia",
   "faixa_duracao": "1. até 90 min",
   "n_duracao_genero": 34
  },
  {
   "genero_nome": "Comédia",
   "faixa_duracao": "2. mais de 90 a 120 min",
   "n_duracao_genero": 116
  },
  {
   "genero_nome": "Comédia",
   "faixa_duracao": "3. mais de 120 min",
   "n_duracao_genero": 26
  },
  {
   "genero_nome": "Crime",
   "faixa_duracao": "1. até 90 min",
   "n_duracao_genero": 6
  },
  {
   "genero_nome": "Crime",
   "faixa_duracao": "2. mais de 90 a 120 min",
   "n_duracao_genero": 37
  },
  {
   "genero_nome": "Crime",
   "faixa_duracao": "3. mais de 120 min",
   "n_duracao_genero": 38
  },
  {
   "genero_nome": "Documentário",
   "faixa_duracao": "1. até 90 min",
   "n_duracao_genero": 4
  },
  {
   "genero_nome": "Documentário",
   "faixa_duracao": "2. mais de 90 a 120 min",
   "n_duracao_genero": 2
  },
  {
   "genero_nome": "Drama",
   "faixa_duracao": "1. até 90 min",
   "n_duracao_genero": 12
  },
  {
   "genero_nome": "Drama",
   "faixa_duracao": "2. mais de 90 a 120 min",
   "n_duracao_genero": 80
  },
  {
   "genero_nome": "Drama",
   "faixa_duracao": "3. mais de 120 min",
   "n_duracao_genero": 92
  },
  {
   "genero_nome": "Família",
   "faixa_duracao": "1. até 90 min",
   "n_duracao_genero": 29
  },
  {
   "genero_nome": "Família",
   "faixa_duracao": "2. mais de 90 a 120 min",
   "n_duracao_genero": 77
  },
  {
   "genero_nome": "Família",
   "faixa_duracao": "3. mais de 120 min",
   "n_duracao_genero": 5
  },
  {
   "genero_nome": "Fantasia",
   "faixa_duracao": "1. até 90 min",
   "n_duracao_genero": 6
  },
  {
   "genero_nome": "Fantasia",
   "faixa_duracao": "2. mais de 90 a 120 min",
   "n_duracao_genero": 66
  },
  {
   "genero_nome": "Fantasia",
   "faixa_duracao": "3. mais de 120 min",
   "n_duracao_genero": 44
  },
  {
   "genero_nome": "Faroeste",
   "faixa_duracao": "1. até 90 min",
   "n_duracao_genero": 1
  },
  {
   "genero_nome": "Faroeste",
   "faixa_duracao": "2. mais de 90 a 120 min",
   "n_duracao_genero": 1
  },
  {
   "genero_nome": "Faroeste",
   "faixa_duracao": "3. mais de 120 min",
   "n_duracao_genero": 4
  },
  {
   "genero_nome": "Ficção científica",
   "faixa_duracao": "1. até 90 min",
   "n_duracao_genero": 11
  },
  {
   "genero_nome": "Ficção científica",
   "faixa_duracao": "2. mais de 90 a 120 min",
   "n_duracao_genero": 50
  },
  {
   "genero_nome": "Ficção científica",
   "faixa_duracao": "3. mais de 120 min",
   "n_duracao_genero": 79
  },
  {
   "genero_nome": "Guerra",
   "faixa_duracao": "1. até 90 min",
   "n_duracao_genero": 1
  },
  {
   "genero_nome": "Guerra",
   "faixa_duracao": "2. mais de 90 a 120 min",
   "n_duracao_genero": 8
  },
  {
   "genero_nome": "Guerra",
   "faixa_duracao": "3. mais de 120 min",
   "n_duracao_genero": 9
  },
  {
   "genero_nome": "História",
   "faixa_duracao": "2. mais de 90 a 120 min",
   "n_duracao_genero": 10
  },
  {
   "genero_nome": "História",
   "faixa_duracao": "3. mais de 120 min",
   "n_duracao_genero": 13
  },
  {
   "genero_nome": "Mistério",
   "faixa_duracao": "1. até 90 min",
   "n_duracao_genero": 2
  },
  {
   "genero_nome": "Mistério",
   "faixa_duracao": "2. mais de 90 a 120 min",
   "n_duracao_genero": 22
  },
  {
   "genero_nome": "Mistério",
   "faixa_duracao": "3. mais de 120 min",
   "n_duracao_genero": 14
  },
  {
   "genero_nome": "Música",
   "faixa_duracao": "1. até 90 min",
   "n_duracao_genero": 3
  },
  {
   "genero_nome": "Música",
   "faixa_duracao": "2. mais de 90 a 120 min",
   "n_duracao_genero": 9
  },
  {
   "genero_nome": "Música",
   "faixa_duracao": "3. mais de 120 min",
   "n_duracao_genero": 2
  },
  {
   "genero_nome": "Romance",
   "faixa_duracao": "1. até 90 min",
   "n_duracao_genero": 4
  },
  {
   "genero_nome": "Romance",
   "faixa_duracao": "2. mais de 90 a 120 min",
   "n_duracao_genero": 33
  },
  {
   "genero_nome": "Romance",
   "faixa_duracao": "3. mais de 120 min",
   "n_duracao_genero": 21
  },
  {
   "genero_nome": "Terror",
   "faixa_duracao": "1. até 90 min",
   "n_duracao_genero": 6
  },
  {
   "genero_nome": "Terror",
   "faixa_duracao": "2. mais de 90 a 120 min",
   "n_duracao_genero": 46
  },
  {
   "genero_nome": "Terror",
   "faixa_duracao": "3. mais de 120 min",
   "n_duracao_genero": 13
  },
  {
   "genero_nome": "Thriller",
   "faixa_duracao": "1. até 90 min",
   "n_duracao_genero": 5
  },
  {
   "genero_nome": "Thriller",
   "faixa_duracao": "2. mais de 90 a 120 min",
   "n_duracao_genero": 75
  },
  {
   "genero_nome": "Thriller",
   "faixa_duracao": "3. mais de 120 min",
   "n_duracao_genero": 61
  }
 ],
 "janelas_lancamento": [
  {
   "janela_lancamento": "1. Jan-Mar",
   "n_filmes_janela_lancamento": 116,
   "n_base_oscar": 116,
   "taxa_oscar_indicacao_janela": 0.1896551724137931
  },
  {
   "janela_lancamento": "2. Abr-Jun",
   "n_filmes_janela_lancamento": 173,
   "n_base_oscar": 173,
   "taxa_oscar_indicacao_janela": 0.30057803468208094
  },
  {
   "janela_lancamento": "3. Jul-Set",
   "n_filmes_janela_lancamento": 152,
   "n_base_oscar": 152,
   "taxa_oscar_indicacao_janela": 0.24342105263157895
  },
  {
   "janela_lancamento": "4. Out-Dez",
   "n_filmes_janela_lancamento": 176,
   "n_base_oscar": 176,
   "taxa_oscar_indicacao_janela": 0.4943181818181818
  }
 ],
 "critica_publico": {
  "n_validos": 560.0,
  "correlacao": 0.7642793459413743
 },
 "definicoes": {
  "roi_mediano": {
   "rotulo": "ROI bruto mediano",
   "fato": "filmes",
   "formula": "MEDIAN(roi_bruto)",
   "filtro": "roi_bruto IS NOT NULL",
   "unidade": "proporção (0–1; pode ser negativa)",
   "kpi": false,
   "tipo": "medida",
   "ramo_arvore": "nucleo",
   "tratamento_nulos": "ignora retorno não calculável por ausência ou flags de desconhecido",
   "tratamento_zeros": "receita zero conhecida equivale a ROI de -100%",
   "restricao_soma": "mediana não aditiva; não somar nem tirar média de medianas",
   "objetivo": null,
   "observacao": "proxy de retorno bruto de bilheteria sobre orçamento de produção; não é lucro nem retorno sobre custo de aquisição/licenciamento"
  },
  "roi_iqr": {
   "rotulo": "Dispersão do ROI bruto (IQR)",
   "fato": "filmes",
   "formula": "quantile_cont(roi_bruto, 0.75) - quantile_cont(roi_bruto, 0.25)",
   "filtro": "roi_bruto IS NOT NULL",
   "unidade": "amplitude interquartil (proporção)",
   "kpi": false,
   "tipo": "medida",
   "ramo_arvore": "nucleo",
   "tratamento_nulos": "usa somente ROI calculável",
   "tratamento_zeros": "receita zero conhecida permanece válida",
   "restricao_soma": "IQR não aditivo; não combinar por soma ou média simples",
   "objetivo": null,
   "observacao": "proxy de retorno bruto, não de lucro ou licenciamento"
  },
  "n_roi_validos": {
   "rotulo": "Filmes com ROI bruto calculável",
   "fato": "filmes",
   "formula": "COUNT(*)",
   "filtro": "roi_bruto IS NOT NULL",
   "unidade": "filmes",
   "kpi": false,
   "tipo": "medida",
   "ramo_arvore": "nucleo",
   "tratamento_nulos": "exige receita conhecida e orçamento conhecido maior que zero",
   "tratamento_zeros": "receita zero conhecida conta como ROI de -100%; orçamento zero não divide",
   "restricao_soma": "contagem aditiva em partições disjuntas; não somar entre gêneros",
   "objetivo": null,
   "observacao": null
  },
  "retorno_bruto_por_orcamento": {
   "rotulo": "Retorno bruto ponderado por orçamento",
   "fato": "filmes",
   "formula": "SUM(receita) / NULLIF(SUM(orcamento), 0) - 1",
   "filtro": "roi_bruto IS NOT NULL",
   "unidade": "proporção (pode ser negativa)",
   "kpi": false,
   "tipo": "medida",
   "ramo_arvore": "nucleo",
   "tratamento_nulos": "só soma receita e orçamento conhecidos",
   "tratamento_zeros": "receita zero conhecida é incluída; orçamento precisa ser positivo",
   "restricao_soma": "razão de somas; não somar taxas ou agregar médias sem ponderação",
   "objetivo": null,
   "observacao": "quando agrupado por gênero, filmes multigênero se repetem; proxy bruto, sem custos de distribuição ou licenciamento"
  },
  "orcamento_mediano": {
   "rotulo": "Orçamento mediano",
   "fato": "filmes",
   "formula": "MEDIAN(orcamento)",
   "filtro": "orcamento IS NOT NULL AND NOT orcamento_desconhecido",
   "unidade": "US$",
   "kpi": false,
   "tipo": "medida",
   "ramo_arvore": "nucleo",
   "tratamento_nulos": "ignora orçamento nulo/desconhecido",
   "tratamento_zeros": "zero conhecido não é convertido em nulo",
   "restricao_soma": "mediana não aditiva; não somar nem tirar média de medianas",
   "objetivo": null,
   "observacao": null
  },
  "roi_mediano_genero": {
   "rotulo": "ROI bruto mediano por gênero",
   "fato": "filme_genero",
   "formula": "MEDIAN(roi_bruto)",
   "filtro": "roi_bruto IS NOT NULL",
   "unidade": "proporção (0–1; pode ser negativa)",
   "kpi": true,
   "tipo": "KPI exploratório",
   "ramo_arvore": "nucleo",
   "tratamento_nulos": "ignora ROI não calculável",
   "tratamento_zeros": "receita zero conhecida equivale a ROI de -100%",
   "restricao_soma": "filme multigênero aparece em cada gênero; não somar entre gêneros",
   "objetivo": "triagem comparativa de retorno bruto por gênero; não representa retorno de licenciamento da plataforma",
   "observacao": null
  },
  "roi_iqr_genero": {
   "rotulo": "Dispersão do ROI bruto por gênero (IQR)",
   "fato": "filme_genero",
   "formula": "quantile_cont(roi_bruto, 0.75) - quantile_cont(roi_bruto, 0.25)",
   "filtro": "roi_bruto IS NOT NULL",
   "unidade": "amplitude interquartil (proporção)",
   "kpi": false,
   "tipo": "medida",
   "ramo_arvore": "nucleo",
   "tratamento_nulos": "usa somente ROI calculável",
   "tratamento_zeros": "receita zero conhecida permanece válida",
   "restricao_soma": "não aditivo; filmes multigênero entram em cada grupo",
   "objetivo": null,
   "observacao": null
  },
  "duracao_mediana_genero": {
   "rotulo": "Duração mediana por gênero",
   "fato": "filme_genero",
   "formula": "MEDIAN(duracao_min)",
   "filtro": "duracao_min > 0",
   "unidade": "minutos",
   "kpi": false,
   "tipo": "medida",
   "ramo_arvore": "nucleo",
   "tratamento_nulos": "ignora duração nula ou não positiva",
   "tratamento_zeros": "zero/não positiva não é duração válida",
   "restricao_soma": "mediana não aditiva; não combinar medianas",
   "objetivo": null,
   "observacao": null
  },
  "duracao_iqr_genero": {
   "rotulo": "Dispersão da duração por gênero (IQR)",
   "fato": "filme_genero",
   "formula": "quantile_cont(duracao_min, 0.75) - quantile_cont(duracao_min, 0.25)",
   "filtro": "duracao_min > 0",
   "unidade": "minutos",
   "kpi": false,
   "tipo": "medida",
   "ramo_arvore": "nucleo",
   "tratamento_nulos": "usa apenas duração positiva",
   "tratamento_zeros": "zero/não positiva fica fora",
   "restricao_soma": "IQR não aditivo",
   "objetivo": null,
   "observacao": null
  },
  "n_duracao_genero": {
   "rotulo": "Filmes com duração válida por gênero",
   "fato": "filme_genero",
   "formula": "COUNT(*)",
   "filtro": "duracao_min > 0",
   "unidade": "pares filme-gênero",
   "kpi": false,
   "tipo": "medida",
   "ramo_arvore": "nucleo",
   "tratamento_nulos": "duração nula ou não positiva fica fora",
   "tratamento_zeros": "zero não é duração válida",
   "restricao_soma": "filmes multigênero se repetem entre gêneros",
   "objetivo": null,
   "observacao": null
  },
  "n_filmes_janela_lancamento": {
   "rotulo": "Filmes por janela de lançamento",
   "fato": "filmes",
   "formula": "COUNT(*)",
   "filtro": "TRUE",
   "unidade": "filmes",
   "kpi": false,
   "tipo": "medida",
   "ramo_arvore": "condicional",
   "tratamento_nulos": "data de lançamento nula fica fora pela junção com dim_data",
   "tratamento_zeros": "zero é uma contagem válida",
   "restricao_soma": "contagem aditiva em janelas disjuntas",
   "objetivo": null,
   "observacao": "coleta cobre 71/300 meses configurados; não inferir sazonalidade completa"
  },
  "n_base_oscar": {
   "rotulo": "Filmes com registro OMDB",
   "fato": "filmes",
   "formula": "COUNT(*)",
   "filtro": "tem_dado_omdb = 1",
   "unidade": "filmes",
   "kpi": false,
   "tipo": "medida",
   "ramo_arvore": "backlog_anexo",
   "tratamento_nulos": "sem OMDB fica fora do denominador",
   "tratamento_zeros": "contagem zero é válida",
   "restricao_soma": "não somar entre gêneros; filmes multigênero se repetem",
   "objetivo": null,
   "observacao": null
  },
  "taxa_oscar_indicacao_janela": {
   "rotulo": "Taxa de indicação por janela de lançamento",
   "fato": "filmes",
   "formula": "SUM(CAST(teve_oscar_indicacao AS DOUBLE)) / NULLIF(COUNT(*), 0)",
   "filtro": "tem_dado_omdb = 1",
   "unidade": "proporção (0–1)",
   "kpi": false,
   "tipo": "medida",
   "ramo_arvore": "condicional",
   "tratamento_nulos": "sem OMDB fica fora; mês deriva da data de lançamento",
   "tratamento_zeros": "zero é válido; denominador vazio retorna nulo",
   "restricao_soma": "não somar taxas; usar razão de somas",
   "objetivo": null,
   "observacao": "cobertura de coleta 71/300 meses; análise sazonal é limitada"
  },
  "n_critica_publico_validos": {
   "rotulo": "Filmes com crítica e nota IMDb válidas",
   "fato": "filmes",
   "formula": "COUNT(*)",
   "filtro": "tem_dado_omdb = 1 AND metascore BETWEEN 0 AND 100 AND nota_imdb BETWEEN 0 AND 10",
   "unidade": "filmes",
   "kpi": false,
   "tipo": "medida",
   "ramo_arvore": "condicional",
   "tratamento_nulos": "exige ambas as avaliações válidas",
   "tratamento_zeros": "nota zero não é tratada como ausente pelo catálogo",
   "restricao_soma": "contagem aditiva em grupos disjuntos",
   "objetivo": null,
   "observacao": null
  },
  "correlacao_critica_publico": {
   "rotulo": "Correlação Metascore–IMDb",
   "fato": "filmes",
   "formula": "corr(metascore, nota_imdb)",
   "filtro": "tem_dado_omdb = 1 AND metascore BETWEEN 0 AND 100 AND nota_imdb BETWEEN 0 AND 10",
   "unidade": "correlação (-1–1)",
   "kpi": false,
   "tipo": "medida",
   "ramo_arvore": "condicional",
   "tratamento_nulos": "usa somente pares de notas válidas",
   "tratamento_zeros": "valores numéricos zero, se presentes, são mantidos",
   "restricao_soma": "correlação não aditiva; recalcular no grupo completo",
   "objetivo": null,
   "observacao": null
  },
  "roi_mediano_guardada_q4": {
   "rotulo": "ROI bruto mediano no Q4 guardado",
   "fato": "filmes_guardados",
   "formula": "MEDIAN(roi_bruto)",
   "filtro": "faixa_orcamento = 'Q4' AND roi_bruto IS NOT NULL",
   "unidade": "proporção (0–1; pode ser negativa)",
   "kpi": false,
   "tipo": "medida",
   "ramo_arvore": "nucleo",
   "tratamento_nulos": "somente ROI calculável",
   "tratamento_zeros": "receita zero conhecida equivale a ROI de -100%",
   "restricao_soma": "mediana não aditiva; população pequena e isolada",
   "objetivo": null,
   "observacao": "validação descritiva; cautela especial pelo tamanho do Q4 guardado"
  },
  "roi_iqr_guardada_q4": {
   "rotulo": "Dispersão do ROI bruto no Q4 guardado (IQR)",
   "fato": "filmes_guardados",
   "formula": "quantile_cont(roi_bruto, 0.75) - quantile_cont(roi_bruto, 0.25)",
   "filtro": "faixa_orcamento = 'Q4' AND roi_bruto IS NOT NULL",
   "unidade": "amplitude interquartil (proporção)",
   "kpi": false,
   "tipo": "medida",
   "ramo_arvore": "nucleo",
   "tratamento_nulos": "somente ROI calculável",
   "tratamento_zeros": "receita zero conhecida permanece válida",
   "restricao_soma": "IQR não aditivo; população pequena e isolada",
   "objetivo": null,
   "observacao": "descritivo, não confirma efeito causal nem hipótese P2"
  }
 },
 "definicao_retorno_marginal": {
  "tipo": "medida",
  "kpi": false,
  "funcao": "consulta_retorno_marginal(populacao='exploracao'|'guardada')",
  "formula": "Δ soma(receita) / Δ soma(orcamento) entre quartis adjacentes",
  "fato": "filmes ou filmes_guardados",
  "unidade": "US$ de receita bruta incremental / US$ de orçamento incremental",
  "ramo_arvore": "nucleo",
  "filtro": "receita e orçamento conhecidos; orçamento positivo",
  "tratamento_nulos": "quartil sem retorno válido produz valor nulo",
  "tratamento_zeros": "receita zero conhecida é incluída",
  "restricao_soma": "proxy observacional por quartil, não efeito causal; Q4 guardado exige cautela pelo tamanho da amostra"
 },
 "dimensoes": {
  "faixa_orcamento": {
   "ramo_arvore": "nucleo",
   "regra": "NTILE(4) por população (exploração/guardada), só tem_dado_omdb=1 e orçamento não nulo, ordenado por orcamento, tmdb_id"
  },
  "faixa_duracao": {
   "ramo_arvore": "nucleo",
   "regra": "até 90 min; mais de 90 a 120 min; mais de 120 min"
  },
  "janela_lancamento": {
   "ramo_arvore": "condicional",
   "regra": "trimestres de calendário; cobertura de coleta 71/300 meses"
  }
 },
 "arvore_problemas": {
  "nucleo": [
   "ROI bruto mediano e IQR por gênero",
   "ROI por faixa/quartil de orçamento",
   "retorno marginal entre quartis adjacentes",
   "duração por gênero: faixas amplas e IQR"
  ],
  "condicional": [
   "sazonalidade/janela de lançamento: cobertura de coleta 71/300 meses",
   "crítica versus público: apenas pares com avaliações válidas"
  ],
  "backlog_anexo": {
   "fora_da_matriz_principal": [
    "elenco e duplas",
    "licenciamento",
    "franquias/P2",
    "país e idioma"
   ],
   "indisponiveis_ou_nao_priorizados": {
    "elenco e duplas": "não modelados como dimensões/fatos na Gold",
    "licenciamento": "não há custo ou contrato de licenciamento na Gold",
    "franquias/P2": "fora da matriz principal recalibrada",
    "país e idioma": "disponíveis como dimensões, mas fora da matriz principal"
   }
  }
 }
};

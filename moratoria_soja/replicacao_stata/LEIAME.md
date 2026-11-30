# Pacote de replicação em Stata

**Paper:** Franco, C.; Dalfovo, W.; Pegorini, L. (2026). *Floresta ou política? Revisitando a Moratória da Soja* (versão em inglês: *Forest or Policy? Revisiting the Soy Moratorium*).

## Como rodar

1. Stata 15 ou superior. Instale os pacotes uma vez:
   ```
   ssc install ftools
   ssc install reghdfe
   ssc install ppmlhdfe
   ssc install grmap
   ```
2. Abra o Stata nesta pasta (`replicacao_stata/`) e rode `do replicacao.do`.
3. Saídas: `replicacao.log` (todas as tabelas) e `graficos/` (figuras em PDF e PNG).

## Conteúdo

| Arquivo | Descrição |
|---|---|
| `replicacao.do` | estimações de todas as tabelas e gráficos do paper |
| `dados/mor_municipio_ano.dta` | município × ano, 1995–2024 (5.571 municípios): desmatamento (MapBiomas col. 11), soja (PAM), participação amazônica pelos mapas IBGE 2004 e 2019, indicadores de divisa e de município pecuarista |
| `dados/mor_divisa_2019.dta` | parte amazônica e parte de cerrado (mapa 2019) dos 92 municípios da divisa × ano, 1995–2024 (MapBiomas col. 11) |
| `dados/mor_pontos_celulas.dta` | células município × parte (mapa 2004) × aptidão à soja × área protegida × ano, 2001–2016, com pontos desmatados (`y`) e pontos com vegetação nativa no início do ano (`risco`), a partir da amostra de Heilmayr et al. (2020) |
| `mapa/` | malha municipal simplificada (`municipios.shp`) e linhas da divisa Amazônia–Cerrado pelos mapas de 2004 e 2019 (`linhas.dta`) para a Figura 1 |
| `graficos_paper/` | figuras do paper, para comparar com as geradas pelo do-file (mesmos nomes de arquivo; `fig3_evento_divisa` é a Figura 2 do PDF, e assim por diante) |
| `00_monta_bases.py` | script (Python) que gera as bases a partir dos dados processados do projeto |

Todas as variáveis têm rótulo (`describe` em cada base).

## Correspondência com o paper

| Paper | Seção do do-file |
|---|---|
| Tabela 2 (soja e desmatamento antes e depois) | TABELA 2 |
| Tabela 3 (desenho da divisa, mapas 2019 e 2004) e Figura 2 | TABELA 3, FIGURA 2 |
| Tabela 4 (fronteira legal × fronteira ecológica) e Figura 3 | TABELA 4, FIGURA 3 |
| Tabela 5 (aptidão à soja), Tabela 6 (taxas) e Figura 4 | TABELA 5, TABELA 6, FIGURA 4 |
| Tabela 7 (atividade predominante e uso da terra) | TABELA 7 |
| Tabela 8 (pecuária na fronteira legal) e Figura 5 | TABELA 8, FIGURA 5 |
| Tabela 9 (cronologia: só a moratória, 2006–2008, e depois da restrição de crédito, 2009 em diante) | TABELA 9 |
| Figura 1 (mapa) | GRÁFICOS — Figura 1 |

A Tabela 1 do paper (políticas e seu alcance) é descritiva e não envolve dados.

## Verificação

As bases foram verificadas reestimando, em Python (pyfixest), cada especificação do do-file a partir **apenas** dos arquivos
`.dta` deste pacote: os 32 coeficientes e erros-padrão das Tabelas 3, 4, 5, 7 e 8, as médias da Tabela 2 e as taxas da Tabela 6
coincidem com os valores do paper. A Tabela 9 foi estimada diretamente a partir das bases `.dta` do pacote (script `08_cronologia_credito.py`).

O do-file em si não foi executado, porque não havia Stata disponível. Ao rodá-lo, espere:
- **coeficientes iguais** aos do paper;
- **erros-padrão muito próximos**, com possíveis diferenças na terceira casa decimal, porque o `ppmlhdfe` aplica um ajuste de
  graus de liberdade ligeiramente diferente;
- **número de observações** possivelmente menor, porque o `ppmlhdfe` descarta observações separadas e grupos de efeitos fixos
  com resultado sempre zero; isso não altera as estimativas.

Se algum comando der erro de sintaxe, o log indica a linha; as especificações estão descritas nos comentários de cada bloco.

## Fontes dos dados

- MapBiomas, Coleção 11: desmatamento anual e cobertura por município e bioma (brasil.mapbiomas.org, estatísticas).
- Heilmayr, R. et al. (2020), *Nature Food*: amostra de pontos, Harvard Dataverse, doi:10.7910/DVN/LE42B1 (ano de desmatamento
  pelo MapBiomas Coleção 2; aptidão de Soares-Filho et al., 2014).
- IBGE: mapas de biomas de 2004 e 2019 e malha municipal de 2010, obtidos pelo pacote geobr (Ipea); Produção Agrícola Municipal
  (SIDRA, tabela 5457).

Para reconstruir as bases desde os dados brutos: `00_baixar_dados.sh`, `01a_cobertura.py`, `01_painel.py`, `04a_heilmayr_pontos.py`,
`05a_biomas_2004.py` (na pasta `moratoria_soja/`) e, em seguida, `python replicacao_stata/00_monta_bases.py`.

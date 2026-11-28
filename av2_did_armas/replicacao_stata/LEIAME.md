# Pacote de replicação em Stata

**Paper:** Santos, R. A.; Franco, C.; Dalfovo, W.; Pegorini, L. (2026). *Armas no campo: flexibilização do acesso a armas e
homicídios na fronteira agrícola brasileira* (versão em inglês: *Guns in the Countryside: Firearm Deregulation and Homicides on
Brazil's Agricultural Frontier*).

## Como rodar

1. Stata 17 ou superior. Instale os pacotes uma vez:
   ```
   ssc install ftools, replace
   ssc install reghdfe, replace
   ssc install ppmlhdfe, replace
   ssc install drdid, replace
   ssc install csdid, replace
   ssc install sdid, replace
   ssc install estout, replace
   ```
2. Abra o Stata nesta pasta (`replicacao_stata/`) e rode `do replicacao.do`.
3. Saídas: `replicacao.log` (todas as tabelas), tabelas em `.rtf` e figuras em `graficos/` (PDF e PNG).

## Conteúdo

| Arquivo | Descrição |
|---|---|
| `replicacao.do` | estimações das Tabelas 1 a 7 e Figuras 1 a 6 |
| `dados/AV2_armas_homicidios.dta` | painel município × ano, 5.570 municípios × 2015–2024 (55.700 obs., 50 variáveis rotuladas): registros de armas (SINARM), óbitos (SIM), população, PIB agropecuário, soja (PAM), desmatamento e bioma (MapBiomas), definições de fronteira agrícola e fronteira da soja |
| `dados/sinarm_mensal_cidadao.dta` | novos registros mensais de armas por civis (categoria Cidadão), Brasil, jan/2015 a jun/2026 (Figura 1) |
| `graficos_paper/` | figuras do paper, para comparar com as geradas pelo do-file |

## Correspondência com o paper

| Paper | Seção do do-file |
|---|---|
| Tabela 1 (descritivas por grupo territorial) | TABELA 1 |
| Tabela 2 (efeito principal; coluna Callaway e Sant'Anna) e Figura 5 | TABELA 2 |
| Tabela 3 (estimativas dinâmicas) e Figura 4 | TABELA 3 |
| Tabela 4 (robustez) | TABELA 4 |
| Tabela 5 (SDID) e Figura 6 (painéis a e b) | TABELA 5 |
| Tabela 6 (fronteira da soja) e Figura 6 (painel c) | TABELA 6 |
| Tabela 7 (desmatamento e registros) | TABELA 7 |
| Figuras 1 a 3 (séries descritivas) | FIGURAS 1 a 3 |

## Verificação

A base foi verificada reestimando em Python (pyfixest), a partir **apenas** do arquivo `.dta` deste pacote, 19 estimativas do
paper: as colunas da Tabela 2 (TWFE, fronteira, reversão, Poisson, Min-Max, sem ponderação), os principais testes da Tabela 4
(placebos, tratamento binário, efeitos fixos de UF × ano, intensidade em excesso, subamostras), a Tabela 6 (primeiro estágio e
diferença em diferenças da fronteira da soja) e a Tabela 7. Coeficientes e erros-padrão coincidem com os do paper. Os dados das
Figuras 2 e 3 também coincidem (diferenças abaixo de 0,01 por 100 mil hab. na Figura 3, pela forma de desempatar municípios na
fronteira entre quartis).

O do-file não foi executado, porque não havia Stata disponível. Ao rodá-lo, considere:
- **Regressões lineares (reghdfe) e Poisson (ppmlhdfe):** coeficientes iguais aos do paper; erros-padrão iguais ou com
  diferença na terceira casa decimal.
- **Callaway e Sant'Anna (csdid) e SDID (sdid):** as estimativas do paper vêm de implementações em Python (pacote `differences`
  e implementação própria do SDID). Os pontos estimados devem ser próximos, mas os erros-padrão por bootstrap podem diferir.
- **SDID com tratados ponderados pela população:** o comando `sdid` do Stata não aceita esse peso; essas linhas da Tabela 5
  só são reproduzíveis com o script Python `08_sdid.py` do projeto.
- **Gráficos:** os do Stata têm o mesmo conteúdo das figuras do paper, mas não o mesmo visual. Os painéis do SDID são
  gravados com os nomes gerados pelo próprio `sdid` (prefixos `fig6a_`, `fig6b_`, `fig6c_`).

Se algum comando der erro de sintaxe, o log indica a linha.

## Fontes dos dados

- SINARM/Polícia Federal: registros de armas por município, mês e categoria (cópias públicas no GitHub dos dados abertos da PF).
- SIM/DATASUS (OpenDataSUS): óbitos por causa (homicídios por arma de fogo X93–X95, por arma branca X99, outros meios, trânsito
  V01–V89, COVID-19 B34.2).
- IBGE: população (SIDRA 6579), área (4714), PIB agropecuário (5938), IPCA (1737), soja (PAM, 5457).
- MapBiomas, Coleção 11: desmatamento anual e cobertura por município e bioma.

A base foi montada pelos scripts `00_baixar_dados.sh`, `00a_sim_agregar.py`, `00b_sinarm_agregar.py` e `01_painel_municipal.py`
da pasta `av2_did_armas/`.

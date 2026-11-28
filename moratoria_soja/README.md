# Moratória da Soja: produção, desmatamento e (des)acoplamento na Amazônia

Projeto de pesquisa em andamento. Pergunta central: **a Moratória da Soja desacoplou a expansão da soja do desmatamento na
Amazônia, e esse desacoplamento deslocou o desmatamento para o Cerrado?**

## 1. Contexto

A Moratória da Soja, firmada em 2006 por *tradings* e associações do setor, compromete os signatários a não comprar soja
produzida em áreas do **bioma Amazônia** desmatadas após a data de corte (originalmente 2006; segundo a literatura, passou a
julho de 2008 — **conferir** em Gibbs et al., 2015). O **Cerrado não é coberto**, o que gera um grupo de comparação natural e um
risco de vazamento.

## 2. Hipóteses

1. **Desacoplamento**: após a moratória, a área e a produção de soja continuam crescendo na Amazônia, enquanto o desmatamento
   primário cai (expansão sobre áreas já abertas, sobretudo pastagens).
2. **Efeito causal**: o desmatamento primário cai mais na Amazônia do que no Cerrado comparável.
3. **Vazamento**: parte da expansão e do desmatamento migra para o Cerrado (Matopiba) e para municípios fora do alcance das
   *tradings* signatárias.
4. **Deslocamento indireto** (extensão): a soja ocupa pastagens e o gado avança sobre a floresta.
5. **Violência** (extensão, ligada ao projeto `av2_did_armas`): o vazamento para o Cerrado acompanha mais conflitos e homicídios.

## 3. Estratégia empírica

| Desenho | Unidades | Tratamento | Efeitos fixos | Comentário |
|---|---|---|---|---|
| **(a) Dentro da divisa** (principal) | parte amazônica e parte de cerrado de cada município que tem os dois biomas | parte amazônica × pós-2006 | município × bioma, município × ano | absorve qualquer choque do município no ano (prefeitura, preços, crédito municipal, lista de municípios prioritários) |
| (b) Amazônia vs. Cerrado | municípios sojicultores antes de 2006, só Amazônia ou só Cerrado | Amazônia × pós-2006 | município, UF × ano | grupos muito diferentes; pré-tendências |
| (c) Exposição às *tradings* (v2) | municípios da Amazônia | participação das signatárias nas compras de soja (Trase), adoção escalonada | Callaway & Sant'Anna | como em Gollnow et al. (SSRN 4006677) |
| (d) Aptidão agrícola (v2) | áreas aptas vs. não aptas à soja | aptidão × pós | — | como em Heilmayr et al. (2020) |

Resultados: desmatamento primário e total (MapBiomas), área plantada, área colhida, produção e produtividade de soja (PAM);
extensões: conversão pastagem → soja (transições do MapBiomas), rebanho bovino (PPM), homicídios (SIM).

## 4. Dados (`00_baixar_dados.sh`, `01_painel.py`)

| Fonte | Conteúdo | Período |
|---|---|---|
| IBGE/PAM (SIDRA 5457) | soja: área plantada, colhida, produção | 1995–2024 |
| MapBiomas Col. 11 | desmatamento anual por município **e bioma** (vegetação primária e secundária) | 1987–2025 |
| MapBiomas Col. 11 | cobertura por município **e bioma**: área total, soja, pastagem, floresta, vegetação natural (`01a_cobertura.py`) | 1985–2025 |
| IBGE | municípios, área territorial | 2022 |

Painéis gerados em `dados/processados/`:
- `painel_municipio_ano.csv` — 5.571 municípios × 1995–2024; classificação em Amazônia, Cerrado (≥ 95% da área no bioma) ou divisa
  (≥ 5% da área em cada); sojicultor pré-moratória = média ≥ 1.000 ha de soja em 2001–2005 (PAM); cobertura do MapBiomas.
- `painel_municipio_bioma_ano.csv` — 92 municípios da divisa × 2 partes × 1995–2024, com área, soja, pastagem e vegetação
  natural de cada parte.
- `cobertura_municipio_bioma_ano.csv` — cobertura do MapBiomas agregada por município, bioma e ano.

A tabela de cobertura (Google Drive do MapBiomas) não é baixada por `00_baixar_dados.sh`; o link está na página de estatísticas
do MapBiomas ("Biomas, estados e municípios — cobertura 30m — coleção 11").

## 5. Resultados preliminares (`02_analise_preliminar.py`)

Municípios sojicultores antes da moratória: 35 na Amazônia, 292 no Cerrado e 33 na divisa (92 municípios na divisa no total).

| Média anual | Amazônia 2001–05 | Amazônia 2009–13 | Cerrado 2001–05 | Cerrado 2009–13 |
|---|---|---|---|---|
| Área de soja (mil ha) | 484 | 1.474 (+205%) | 7.303 | 9.025 (+24%) |
| Produção (mil t) | 1.413 | 4.616 (+227%) | 19.173 | 26.614 (+39%) |
| Desmatamento primário (mil ha) | 359 | 64 (**−82%**) | 643 | 390 (−39%) |

| DiD (Poisson, desmatamento primário) | Coef. | EP | Efeito |
|---|---|---|---|
| **(a) Divisa: parte amazônica × pós-2006** | **−0,825** | 0,111 | **−56%** |
| (a) Divisa, só municípios sojicultores | −0,701 | 0,122 | −50% |
| (b) Amazônia vs. Cerrado, EF UF × ano | −0,160 | 0,180 | n.s. |
| (b) Amazônia vs. Cerrado, EF ano | −0,702 | 0,141 | −50% |

**Mecanismo na divisa** (parte amazônica vs. parte de cerrado do mesmo município; Poisson em hectares):

| Resultado | Coef. | EP | Leitura |
|---|---|---|---|
| Área de soja | +0,807 | 0,219 | soja continua crescendo na parte amazônica (com pré-tendência: já crescia mais rápido antes de 2005) |
| Área de pastagem | −0,194 | 0,029 | pastagem encolhe na parte amazônica (queda acelera após 2005) |
| Vegetação natural | −0,027 | 0,016 | praticamente estável |
| Pastagem (% da área da parte, MQO) | −2,52 p.p. | 0,55 | |

A combinação — soja em alta, pastagem em queda, desmatamento primário em queda e vegetação natural estável — indica que, na parte
amazônica, a expansão da soja passou a ocorrer sobre pastagens já abertas (`resultados/fig_mecanismo_divisa.png`). As
pré-tendências em soja e pastagem impedem ler esses dois coeficientes como efeitos causais; o resultado causal mais limpo continua
sendo o do desmatamento.

- No desenho da divisa, **nenhum coeficiente pré-2006 é significativo** e a queda é significativa em todos os anos de 2009 a 2020
  (`resultados/fig_event_study.png`).
- No desenho (b), há pré-tendências significativas (1998–2001), e o efeito some com EF de UF × ano.
- A soja mais que triplica na Amazônia enquanto o desmatamento primário despenca (`resultados/fig_trajetorias.png`):
  produção e desmatamento **não** caminharam juntos após a moratória.

## 6. Principal ameaça à identificação

A queda começa em **2009**, não em 2006. Em 2008 entraram em vigor outras políticas: a data de corte revisada da própria
moratória, a lista de municípios prioritários do PPCDAm e a restrição de crédito rural no bioma Amazônia (Resolução CMN nº
3.545/2008).

**Resolução 3.545** (Assunção, Gandour e Rocha, 2013, sumário executivo em `referencias/`): publicada em 29/02/2008, opcional a
partir de 01/05/2008 e obrigatória a partir de 01/07/2008; condiciona o crédito rural oficial à comprovação de regularidade
ambiental, fundiária e do estabelecimento; vale para **todos os estabelecimentos de municípios total ou parcialmente no bioma
Amazônia**; Pronaf com exigências menores ou isenção. Os autores estimam R$ 2,9 bilhões a menos de crédito em 2008–2011 e
~2.700 km² de desmatamento evitado em 2009–2011, com efeito **só em municípios predominantemente pecuaristas**.

Consequência para o desenho da divisa: como a restrição foi aplicada **por município** (todos os 92 municípios da divisa estão
parcialmente no bioma), ela atinge as duas partes de cada município e é **absorvida pelos EF município × ano**. Resta a
possibilidade de efeito diferencial (a parte amazônica pode ter mais estabelecimentos irregulares), mas a regra de acesso é a mesma.

**Heterogeneidade por atividade** (`03_heterogeneidade_pecuaria.py`; pecuarista = pastagem > 50% da área agropecuária em
2003–2005; Poisson, 1995–2020):

| Municípios da divisa | N | Coef. | EP | Efeito |
|---|---|---|---|---|
| Todos | 92 | −0,898 | 0,123 | −59% |
| Predominantemente pecuaristas | 81 | −1,006 | 0,138 | −63% |
| Predominantemente agrícolas | 11 | −0,180 | 0,227 | n.s. |
| Interação parte amazônica × pós × pecuarista | 92 | −0,827 | 0,257 | p = 0,001 |

A queda se concentra onde predomina a pecuária, o que **não** é o padrão esperado de uma política dirigida à soja. Como o crédito
é absorvido pelos EF, os candidatos são políticas definidas pela localização do imóvel: monitoramento do DETER e embargos do Ibama
no bioma Amazônia, acordos da carne (TAC de 2009) e a própria moratória. Conclusão provisória: o desenho da divisa mede o efeito
conjunto das políticas definidas pelo bioma do imóvel, e não o efeito isolado da moratória. Separá-la exige variação específica da
soja: aptidão à soja dentro da parte amazônica, exposição às *tradings* (Trase) ou desmatamento convertido em soja como resultado.

## 6b. Aptidão à soja: tripla diferença (`04a_heilmayr_pontos.py`, `04_aptidao_soja.py`)

Ideia: DETER, embargos, Res. 3.545 e acordos da carne atingem toda terra no bioma Amazônia; a moratória só pesa onde a soja é
viável. Dentro da divisa, compara-se terra apta e inapta à soja na parte amazônica e na parte de cerrado do mesmo município.

Dados: amostra de pontos de Heilmayr et al. (2020; Harvard Dataverse doi:10.7910/DVN/LE42B1), 1,17 milhão de pontos com vegetação
nativa em 2000, com ano de desmatamento (MapBiomas col. 2, 2001–2016), bioma e aptidão agrícola (Soares-Filho et al., 2014:
inapto vs. apto/muito apto). Divisa: 60.397 pontos em 91 municípios. Unidade: município × bioma × aptidão × ano; Poisson com
exposição = pontos ainda com vegetação; EP por município.

| Especificação | Coef. | EP | p | Efeito |
|---|---|---|---|---|
| Divisa, terra inapta: Amazônia × pós-2006 | +0,107 | 0,110 | 0,33 | n.s. |
| Divisa, terra apta: Amazônia × pós-2006 | −0,118 | 0,082 | 0,15 | n.s. |
| **Divisa, tripla: Amazônia × apta × pós-2006** (EF célula, mun × bioma × ano, mun × aptidão × ano) | **−0,150** | 0,156 | 0,34 | −14%, n.s. |
| Divisa, tripla, pós-2009 | −0,121 | 0,164 | 0,46 | n.s. |
| Divisa, tripla, sem áreas protegidas e TIs | −0,303 | 0,197 | 0,12 | −26%, n.s. |
| Todos os municípios (Amazônia + Cerrado), tripla, EF mun × ano e aptidão × UF × ano | −0,090 | 0,075 | 0,23 | n.s. |
| Divisa, tripla com GAEZ (FAO) acima da mediana | +0,958 | 0,525 | 0,07 | instável: só 506 células |

Taxa anual de desmatamento na divisa (% dos pontos ainda com vegetação):

| Parte | Aptidão | 2001–05 | 2006–16 | Variação |
|---|---|---|---|---|
| Cerrado | inapta | 2,41 | 1,06 | −56% |
| Cerrado | apta | 2,59 | 0,96 | −63% |
| Amazônia | inapta | 2,01 | 0,80 | −60% |
| Amazônia | apta | 3,25 | 1,05 | −68% |

Leitura:
- Não há queda específica da terra apta à soja na parte amazônica que seja estatisticamente distinguível; o ponto estimado (−14% a
  −26%) vai na direção esperada, mas o estudo de evento tem pré-tendência (coeficientes positivos em 2002–2003; teste conjunto
  pré-2005 p = 0,003), o que impede leitura causal (`resultados/fig_evento_aptidao.png`).
- **Discrepância a resolver**: nesta amostra, o efeito do bioma na divisa (as duas aptidões juntas) é pequeno (−10%, p = 0,13),
  contra −48% com o MapBiomas col. 11 no mesmo período 2001–2016 (−56% em 1995–2020). Candidatos: mapa de biomas (a moratória
  usa o IBGE 2004; o MapBiomas col. 11 usa o IBGE 2019, que deslocou a divisa), coleção do MapBiomas (2 vs. 11), e medida
  (taxa por ponto em risco vs. hectares). Até resolver, o −56% não deve ser tratado como estimativa robusta.
- Conclusão provisória: com aptidão, a evidência de um efeito próprio da moratória dentro da divisa é fraca; a queda no bioma é
  ampla e atinge também terra inapta à soja, padrão mais compatível com políticas gerais de comando e controle.

## 6c. Divisa pelo mapa de biomas do IBGE de 2004 (`05a_biomas_2004.py`, `05_divisa_2004.py`)

A moratória (e a Res. 3.545) usam o mapa de biomas do IBGE de **2004**; o MapBiomas col. 11 separa as partes pelo mapa de **2019**,
que deslocou a divisa. Polígonos dos dois mapas e malha municipal de 2010: pacote geobr (Ipea). Os rasters do MapBiomas só podem ser
baixados pelo Google Earth Engine (com conta), então não foi possível recortar o desmatamento pixel a pixel pela divisa de 2004.

- Divisa (≥ 5% da área em cada bioma): 86 municípios pelo mapa de 2004, 93 pelo de 2019, 77 em ambos. A participação amazônica
  dos municípios da divisa de 2019 muda, em média, 13 p.p. entre os mapas. Em 28 municípios a mudança é < 5 p.p. ("divisa estável").
- Os pontos de Heilmayr et al. seguem o mapa de 2004 (ex.: Juína, 49% dos pontos na Amazônia; mapa 2004 = 50%, 2019 = 84%;
  Nova Mutum 8% / 8% / 31%; Conceição do Araguaia 98% / 98% / 61%).

| Desenho (Poisson; parte amazônica × pós-2006) | Coef. | EP | Efeito |
|---|---|---|---|
| Pontos (mapa 2004), divisa 2004, 2001–2016 | −0,121 | 0,063 | −11% (p = 0,05) |
| Pontos (mapa 2004), divisa 2004, 2002–2016 | −0,213 | 0,070 | −19% |
| Pontos (mapa 2004), divisa estável, 2001–2016 | −0,275 | 0,081 | −24% |
| MapBiomas 11 (mapa 2019), divisa 2019, 2001–2016 | −0,654 | 0,085 | −48% |
| MapBiomas 11, divisa estável, 2001–2016 | −0,761 | 0,103 | −53% |
| MapBiomas 11, divisa estável, 2001–2016, taxa (exposição = vegetação natural em t−1) | −0,757 | 0,098 | −53% |

**Teste no nível do município** (desmatamento primário total; EF município e UF × ano; 102 municípios da divisa por qualquer mapa,
1995–2020): participação amazônica × pós-2006.

| Regressor | Sozinho | Juntos |
|---|---|---|
| Participação pelo mapa de 2004 (o da política) | −0,434 (0,259) | +0,335 (0,491) |
| Participação pelo mapa de 2019 | −0,565 (0,220) | **−0,836 (0,426)** |

Leitura:
1. O mapa explica parte da discrepância: com a divisa de 2004, o efeito do bioma nos pontos é pequeno (−11% a −19%).
2. Mas não explica tudo: nos 28 municípios em que a divisa quase não mudou, os pontos dão −24% e o MapBiomas 11 dá −53%. O restante
   vem da fonte (coleção 2 vs. 11, amostra de pontos vs. área total).
3. No nível do município, a queda acompanha a fronteira **ecológica** (mapa de 2019), não a fronteira **legal** (mapa de 2004)
   usada pela moratória e pela Res. 3.545. Quando as duas entram juntas, só a de 2019 importa. Isso sugere que a queda reflete a
   diferença entre floresta e savana (por exemplo, fiscalização por satélite voltada à floresta) mais do que a regra da moratória.
   Ressalvas: as duas participações são correlacionadas, os EP são grandes e o teste não separa partes dentro do município.
4. Conclusão: o −56% do desenho original não é efeito da moratória; mede, em boa parte, uma queda maior do desmatamento em áreas
   florestais. Para um efeito da moratória com a fronteira legal, a estimativa mais defensável é a dos pontos com mapa de 2004:
   −11% a −24% para todo tipo de terra, sem efeito específico da terra apta à soja (seção 6b).

## 7. Próximos passos

1. Transições pastagem → soja por bioma (estatísticas de transição do MapBiomas) e rebanho bovino (PPM) para o deslocamento indireto.
2. Dados da Trase (compras por *trading* e município) para o desenho (c).
3. Rebanho bovino (PPM/IBGE) para o deslocamento indireto.
4. Inferência com poucos clusters no desenho da divisa (92 municípios): *wild cluster bootstrap*.
5. Vazamento: testar se municípios do Cerrado próximos à divisa aceleraram desmatamento após 2006.

## 8. Referências e recursos

- Gibbs, H. K. et al. (2015). Brazil's Soy Moratorium. *Science*, 347(6220), 377–378. doi:10.1126/science.aaa0181
- Soares-Filho, B. et al. (2014). Cracking Brazil's Forest Code. *Science*, 344(6182), 363–364. doi:10.1126/science.1246663
- Heilmayr, R., Rausch, L. L., Munger, J., Gibbs, H. K. (2020). Brazil's Amazon Soy Moratorium reduced deforestation.
  *Nature Food*, 1(12), 801–810. doi:10.1038/s43016-020-00194-5 — dados de replicação: Harvard Dataverse, doi:10.7910/DVN/LE42B1;
  replicação parcial em github.com/Liamxu0106/ASM-replication
- Assunção, J., Gandour, C., Rocha, R. (2013). Crédito afeta desmatamento? Evidência de uma política de crédito rural na
  Amazônia. Sumário executivo, CPI/PUC-Rio. Artigo: Assunção, Gandour, Rocha e Rocha (2020), *Economic Journal*, 130(626),
  290–330. doi:10.1093/ej/uez060
- Assunção, J., Gandour, C., Rocha, R. (2015). Deforestation slowdown in the Brazilian Amazon: prices or policies?
  *Environment and Development Economics*, 20(6), 697–722. doi:10.1017/S1355770X15000078
- Gollnow, F., Cammelli, F., Carlson, K., Garrett, R. Gaps in adoption limit the current and potential effectiveness of
  zero-deforestation supply chain policies for soy. SSRN 4006677 — código: github.com/floriangollnow/zdc_brazil
- Código do MapBiomas para desmatamento associado à soja: github.com/dh-conciani/AMZ_SoybeanMoratorium

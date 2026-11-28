# Floresta ou política? A queda do desmatamento na divisa Amazônia–Cerrado e a Moratória da Soja

> **Versão atual do paper (`paper/`)**: fronteira legal (mapa IBGE 2004) × fronteira da vegetação (mapa IBGE 2019); a queda do
> desmatamento segue a linha da vegetação, não é específica da terra apta à soja e se concentra em municípios pecuaristas, também
> na fronteira legal (`07_fronteira_legal_pecuaria.py`: −24% a partir de 2009 nos pecuaristas, nula nos agrícolas). Mecanismo
> proposto: regras de crédito, de compra de gado e de reserva legal pesam mais sobre a abertura de floresta pela pecuária.
> Regenerar: `python paper/figuras.py [en]`, `python paper/figuras_pecuaria.py [en]`, `python paper/gera_tabelas.py [en]`,
> `python paper/gera_tabelas_pecuaria.py [en]` e `latexmk -pdf paper.tex paper_en.tex` em `paper/`.
> `06_tripla_soja_2019.py` documenta a tripla diferença com o mapa de 2019 (exposição à soja), descartada por pré-tendência.


Projeto de pesquisa em andamento.

**Pergunta central:** a queda do desmatamento na divisa entre Amazônia e Cerrado depois de 2006 seguiu a **fronteira legal**
das políticas (o bioma Amazônia do mapa do IBGE de 2004, usado pela Moratória da Soja e pela Resolução CMN 3.545/2008) ou a
**fronteira ecológica** entre floresta e savana (aproximada pelo mapa do IBGE de 2019)?

**Perguntas derivadas:**
1. Quanto da queda atribuída à Moratória da Soja em desenhos baseados no bioma é, de fato, efeito da moratória?
2. A queda foi maior onde a soja é viável, como seria de esperar se a moratória fosse o mecanismo?
3. A expansão da soja deixou de depender do desmatamento (desacoplamento) e passou a ocorrer sobre pastagens?

## 1. Motivação

Os desenhos usuais comparam o bioma Amazônia com o Cerrado, antes e depois da moratória. Eles atribuem à política toda a
diferença entre os dois lados da divisa. Esse contraste mistura duas coisas:
- a **regra legal**, que vale dentro de um polígono administrativo;
- a **paisagem**, porque de um lado há floresta e do outro, savana.

Floresta e savana diferem em muitos aspectos além da moratória. A fiscalização por satélite e os indicadores oficiais de
desmatamento se concentram em formações florestais (**conferir** o alcance do DETER e do PRODES no período). A pressão de
desmatamento e a composição das atividades também diferem.

O mapa de biomas do IBGE oferece uma forma de separar os dois fatores. A moratória e a Resolução 3.545 usam o mapa de **2004**
(escala 1:5.000.000). O mapa de **2019** (escala 1:250.000) redesenhou a divisa para seguir melhor a vegetação. Em muitos
municípios, terra que era legalmente Cerrado em 2004 é floresta amazônica no mapa de 2019, e vice-versa. Se a queda seguir o
mapa de 2004, a política é o mecanismo provável. Se seguir o mapa de 2019, o mecanismo é o tipo de vegetação.

## 2. Contribuição

- **Método:** usar a diferença entre a fronteira legal e a fronteira ecológica para separar o efeito da regra do efeito da
  paisagem, num contexto em que os dois costumam ser tratados como a mesma coisa.
- **Substância:** reavaliar a magnitude do efeito da Moratória da Soja. Os resultados preliminares indicam que a queda de cerca
  de 56% obtida com o desenho da divisa (MapBiomas col. 11) cai para algo entre 11% e 24% quando se usa a fronteira legal.
- **Mecanismo:** testar se a queda é específica da terra apta à soja e se a expansão da soja passou para áreas de pastagem.
- **Diálogo com a literatura:**
  - Gibbs et al. (2015) e Heilmayr et al. (2020), sobre o efeito da moratória;
  - Assunção, Gandour e Rocha (2015) e Assunção et al. (2020), sobre as políticas de comando e controle e o crédito rural.

## 3. Contexto institucional

| Política | Início | Fronteira | Alcance |
|---|---|---|---|
| Moratória da Soja | jul. 2006 (data de corte revisada para jul. 2008 — **conferir** em Gibbs et al., 2015) | bioma Amazônia, mapa IBGE 2004 | só soja; compradores signatários |
| Res. CMN 3.545/2008 | opcional em mai. 2008, obrigatória em jul. 2008 | municípios total ou parcialmente no bioma Amazônia (mapa 2004) | todo crédito rural oficial; Pronaf com regras mais brandas |
| PPCDAm / municípios prioritários | 2004; lista em 2008 | município | fiscalização e embargos |
| DETER (alertas por satélite) | 2004 | formações florestais da Amazônia Legal (**conferir**) | fiscalização do Ibama |

A Resolução 3.545 foi aplicada por município (Assunção, Gandour e Rocha, 2013). Assim, nos municípios da divisa, ela atinge as
duas partes por igual e é absorvida pelos efeitos fixos de município × ano. Segundo os autores, o efeito da resolução sobre o
desmatamento se concentrou em municípios predominantemente pecuaristas.

## 4. Hipóteses

- **H1 (fronteira legal):** se a moratória for o mecanismo, a queda deve ocorrer no bioma Amazônia do mapa de 2004 e não
  depender do mapa de 2019.
- **H2 (fronteira ecológica):** se o mecanismo for o tipo de vegetação, a queda deve seguir o mapa de 2019 mesmo depois de
  controlar pelo de 2004.
- **H3 (especificidade da soja):** um efeito da moratória deve ser maior em terra apta à soja do que em terra inapta, dentro da
  parte amazônica.
- **H4 (desacoplamento):** a soja continua crescendo na parte amazônica sobre pastagens já abertas, enquanto o desmatamento cai.

## 5. Estratégia empírica

| Desenho | Unidade | Tratamento | Efeitos fixos | Testa |
|---|---|---|---|---|
| (A) Divisa, fronteira legal | parte amazônica e parte de cerrado (mapa 2004) de cada município da divisa | parte amazônica × pós-2006 | parte, município × ano | H1 |
| (B) Fronteira legal × ecológica | município da divisa (por qualquer mapa) | participação amazônica 2004 × pós e participação 2019 × pós, juntas | município, UF × ano | H1 vs. H2 |
| (C) Áreas de discordância (v2) | pixels legalmente Cerrado e ecologicamente Amazônia, e o inverso | tipo de discordância × pós | pixel ou célula, município × ano | H1 vs. H2, com a comparação mais direta |
| (D) Aptidão à soja | município × bioma × aptidão (apta vs. inapta) | Amazônia × apta × pós | célula, município × bioma × ano, município × aptidão × ano | H3 |
| (E) Mecanismo | parte do município | parte amazônica × pós | parte, município × ano | H4 (soja, pastagem, vegetação natural) |

O desenho (C) é o teste ideal: compara terra com a mesma regra legal e vegetação diferente, e terra com a mesma vegetação e regra
diferente. Ele exige os rasters anuais do MapBiomas, que só podem ser baixados pelo Google Earth Engine.

Estimação: Poisson com efeitos fixos, com o desmatamento (em hectares ou em pontos) como resultado. Nos pontos, a exposição é o
número de pontos ainda com vegetação nativa. Erros-padrão agrupados por município. Estudos de evento com base em 2005.

## 6. Dados

| Fonte | Conteúdo | Período | Script |
|---|---|---|---|
| MapBiomas col. 11 | desmatamento anual e cobertura (soja, pastagem, vegetação natural) por município e bioma (mapa 2019) | 1985–2025 | `00_baixar_dados.sh`, `01a_cobertura.py`, `01_painel.py` |
| Heilmayr et al. (2020), Harvard Dataverse doi:10.7910/DVN/LE42B1 | 1,17 milhão de pontos com vegetação nativa em 2000: ano de desmatamento (MapBiomas col. 2), bioma pelo mapa de 2004, município, aptidão agrícola (Soares-Filho et al., 2014; FAO GAEZ) | 2001–2016 | `04a_heilmayr_pontos.py` |
| IBGE, mapas de biomas 2004 e 2019; malha municipal 2010 (via geobr/Ipea) | participação de cada município em cada bioma, pelos dois mapas | — | `05a_biomas_2004.py` |
| IBGE/PAM (SIDRA 5457) | soja: área plantada, colhida, produção | 1995–2024 | `00_baixar_dados.sh` |

Divisa: município com pelo menos 5% da área em cada bioma. São 86 municípios pelo mapa de 2004 e 93 pelo de 2019, dos quais 77
estão nos dois. A participação amazônica dos municípios da divisa de 2019 muda, em média, 13 pontos percentuais entre os mapas;
em 28 deles a mudança é menor que 5 pontos ("divisa estável"). O campo de bioma dos pontos de Heilmayr et al. segue o mapa de
2004. Por exemplo, em Juína, 49% dos pontos estão na Amazônia, contra 50% da área pelo mapa de 2004 e 84% pelo de 2019.

## 7. Resultados preliminares

### 7.1 Ponto de partida: o desenho da divisa com o mapa de 2019 (`02_analise_preliminar.py`)

| Média anual | Amazônia 2001–05 | Amazônia 2009–13 | Cerrado 2001–05 | Cerrado 2009–13 |
|---|---|---|---|---|
| Área de soja (mil ha) | 484 | 1.474 (+205%) | 7.303 | 9.025 (+24%) |
| Produção (mil t) | 1.413 | 4.616 (+227%) | 19.173 | 26.614 (+39%) |
| Desmatamento primário (mil ha) | 359 | 64 (−82%) | 643 | 390 (−39%) |

O desenho da divisa com o MapBiomas col. 11 (partes pelo mapa de 2019) estima −0,825 (EP 0,111), uma queda de **56%** na parte
amazônica depois de 2006, sem pré-tendência. Esse é o número que a literatura tenderia a atribuir à moratória.

### 7.2 Fronteira legal × fronteira ecológica (`05_divisa_2004.py`)

| Desenho (parte amazônica × pós-2006) | Coef. | EP | Efeito |
|---|---|---|---|
| Pontos, divisa pelo mapa 2004, 2001–2016 | −0,121 | 0,063 | −11% |
| Pontos, divisa pelo mapa 2004, 2002–2016 | −0,213 | 0,070 | −19% |
| Pontos, divisa estável | −0,275 | 0,081 | −24% |
| MapBiomas 11, divisa pelo mapa 2019, 2001–2016 | −0,654 | 0,085 | −48% |
| MapBiomas 11, divisa estável, 2001–2016 | −0,761 | 0,103 | −53% |

Desenho (B), no nível do município (102 municípios, 1995–2020; desmatamento primário total; EF município e UF × ano):

| Participação amazônica × pós-2006 | Sozinha | As duas juntas |
|---|---|---|
| Mapa de 2004 (fronteira legal) | −0,434 (0,259) | +0,335 (0,491) |
| Mapa de 2019 (fronteira ecológica) | −0,565 (0,220) | **−0,836 (0,426)** |

Quando as duas entram juntas, só a participação pelo mapa de 2019 importa. Esse padrão favorece H2. As ressalvas são que as duas
participações são correlacionadas e que os erros-padrão são grandes.

### 7.3 Especificidade da soja (`04_aptidao_soja.py`, pontos, divisa)

| Especificação | Coef. | EP | p |
|---|---|---|---|
| Terra inapta: Amazônia × pós | +0,107 | 0,110 | 0,33 |
| Terra apta: Amazônia × pós | −0,118 | 0,082 | 0,15 |
| Tripla: Amazônia × apta × pós | −0,150 | 0,156 | 0,34 |
| Tripla, sem áreas protegidas e terras indígenas | −0,303 | 0,197 | 0,12 |
| Todos os municípios da Amazônia e do Cerrado, tripla | −0,090 | 0,075 | 0,23 |

Não há queda específica da terra apta à soja que se distinga do ruído. O estudo de evento tem pré-tendência (teste conjunto
pré-2005, p = 0,003). A taxa anual de desmatamento cai entre 56% e 68% em todas as combinações de bioma e aptidão, inclusive no
Cerrado e na terra inapta. H3 não encontra apoio.

### 7.4 Atividade e crédito (`03_heterogeneidade_pecuaria.py`)

Desenho da divisa com o mapa de 2019, separando os municípios pela atividade principal em 2003–2005:

| Municípios da divisa | N | Efeito |
|---|---|---|
| Predominantemente pecuaristas | 81 | −63% |
| Predominantemente agrícolas | 11 | −16% (n.s.) |
| Interação (diferença entre os grupos) | 92 | coef. −0,827, p = 0,001 |

A queda se concentra onde predomina a pecuária, e não a soja.

### 7.5 Mecanismo na divisa (H4; mapa de 2019)

| Resultado (parte amazônica × pós-2006) | Coef. | EP |
|---|---|---|
| Área de soja (Poisson) | +0,807 | 0,219 |
| Área de pastagem (Poisson) | −0,194 | 0,029 |
| Vegetação natural (Poisson) | −0,027 | 0,016 |

A soja cresce na parte amazônica enquanto a pastagem encolhe e a vegetação natural fica estável. Isso indica expansão sobre
pastagens. As pré-tendências em soja e pastagem impedem ler esses coeficientes como efeitos causais.

### 7.6 Síntese

O padrão preliminar é consistente: a queda do desmatamento na divisa segue a **fronteira ecológica**, atinge terra apta e inapta à
soja e se concentra em municípios pecuaristas. Os três resultados apontam contra a moratória como mecanismo principal. Com a
fronteira legal, o efeito estimado do bioma cai para −11% a −24%, um limite superior plausível para o efeito da moratória.

## 8. Ameaças e limitações

1. **Fonte dos dados.** Mesmo nos municípios em que a divisa quase não mudou, os pontos (MapBiomas col. 2) dão −24% e o MapBiomas
   col. 11 dá −53%. Parte da diferença entre os desenhos vem da fonte, e não do mapa. O desenho (C) com uma única fonte resolve isso.
2. **Medição entre biomas.** "Vegetação primária" no Cerrado inclui savana e campo, mais difíceis de classificar. Um erro de
   medição que mude com o tempo e difira entre floresta e savana pode imitar H2. Deve-se testar com floresta e savana separadas
   como resultado.
3. **Poucos agrupamentos.** São 28 a 102 municípios, conforme o desenho, o que pede *wild cluster bootstrap*.
4. **Correlação entre as participações.** No desenho (B), as participações pelos mapas de 2004 e 2019 são correlacionadas. A
   identificação vem dos municípios em que a divisa mudou.
5. **Políticas simultâneas.** O PPCDAm, os embargos e a Res. 3.545 são municipais e absorvidos pelos EF de município × ano nos
   desenhos (A), (C) e (D), mas não no (B).

## 9. Próximos passos

1. **Desenho (C):** obter, pelo Google Earth Engine (conta do grupo), o desmatamento anual do MapBiomas col. 11 recortado pelas
   quatro combinações de mapa legal (2004) e mapa ecológico (2019) nos municípios da divisa. Script do MapBiomas:
   `users/mapbiomas/user-toolkit:mapbiomas-user-toolkit-deforestation-regeneration.js`.
2. Estudo de evento do desenho (B) e versão com distância a cada fronteira (descontinuidade espacial).
3. Desmatamento de floresta e de savana separados como resultados, para a ameaça 2.
4. *Wild cluster bootstrap* em todos os desenhos da divisa.
5. Transições pastagem → soja (MapBiomas) e rebanho bovino (PPM) para H4.
6. Exposição às *tradings* signatárias (Trase) como teste adicional de H3.

## 10. Arquivos

| Script | Função | Saída |
|---|---|---|
| `00_baixar_dados.sh` | baixa PAM, MapBiomas, IBGE, mapas de biomas (geobr) e pontos de Heilmayr | `dados/brutos/` |
| `01a_cobertura.py`, `01_painel.py` | painéis município × ano e município × bioma × ano | `dados/processados/` |
| `02_analise_preliminar.py` | desenho da divisa com o mapa de 2019, trajetórias, mecanismo | `resultados/resultados_preliminares.json`, figuras |
| `03_heterogeneidade_pecuaria.py` | heterogeneidade por atividade | `resultados/resultados_pecuaria.json` |
| `04a_heilmayr_pontos.py`, `04_aptidao_soja.py` | pontos de Heilmayr; tripla diferença por aptidão | `resultados/resultados_aptidao.json`, `fig_evento_aptidao.png` |
| `05a_biomas_2004.py`, `05_divisa_2004.py` | participação nos biomas pelos mapas de 2004 e 2019; fronteira legal × ecológica | `dados/processados/municipios_biomas_2004_2019.csv`, `resultados/resultados_divisa_2004.json` |

Paper em LaTeX: `paper/paper.tex` (português) e `paper/paper_en.tex` (inglês); PDFs em `paper/`. Para regenerar: `python paper/figuras.py && python paper/figuras.py en && python paper/gera_tabelas.py && python paper/gera_tabelas.py en && cd paper && latexmk -pdf paper.tex paper_en.tex` (dentro de `moratoria_soja/`). As tabelas e os números do texto são lidos de `resultados/*.json`.

A tabela de cobertura do MapBiomas (Google Drive) não é baixada por `00_baixar_dados.sh`. O link está na página de estatísticas
do MapBiomas ("Biomas, estados e municípios — cobertura 30m — coleção 11").

## 11. Referências

- Assunção, J., Gandour, C., Rocha, R. (2013). Crédito afeta desmatamento? Evidência de uma política de crédito rural na
  Amazônia. Sumário executivo, CPI/PUC-Rio (`referencias/`).
- Assunção, J., Gandour, C., Rocha, R. (2015). Deforestation slowdown in the Brazilian Amazon: prices or policies?
  *Environment and Development Economics*, 20(6), 697–722. doi:10.1017/S1355770X15000078
- Assunção, J., Gandour, C., Rocha, R., Rocha, R. (2020). The effect of rural credit on deforestation: evidence from the
  Brazilian Amazon. *Economic Journal*, 130(626), 290–330. doi:10.1093/ej/uez060
- Gibbs, H. K. et al. (2015). Brazil's Soy Moratorium. *Science*, 347(6220), 377–378. doi:10.1126/science.aaa0181
- Gollnow, F., Cammelli, F., Carlson, K., Garrett, R. Gaps in adoption limit the current and potential effectiveness of
  zero-deforestation supply chain policies for soy. SSRN 4006677. Código: github.com/floriangollnow/zdc_brazil
- Heilmayr, R., Rausch, L. L., Munger, J., Gibbs, H. K. (2020). Brazil's Amazon Soy Moratorium reduced deforestation.
  *Nature Food*, 1(12), 801–810. doi:10.1038/s43016-020-00194-5. Dados: Harvard Dataverse, doi:10.7910/DVN/LE42B1
- IBGE (2004). Mapa de Biomas do Brasil, escala 1:5.000.000.
- IBGE (2019). Biomas e Sistema Costeiro-Marinho do Brasil, escala 1:250.000.
- Pereira, R. H. M., Gonçalves, C. N. et al. geobr: Download Official Spatial Data Sets of Brazil. Ipea.
- Soares-Filho, B. et al. (2014). Cracking Brazil's Forest Code. *Science*, 344(6182), 363–364. doi:10.1126/science.1246663
- Código do MapBiomas para desmatamento associado à soja: github.com/dh-conciani/AMZ_SoybeanMoratorium

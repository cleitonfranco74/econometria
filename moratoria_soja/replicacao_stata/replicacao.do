/*==============================================================================
  Replicação: "Floresta ou política? Revisitando a Moratória da Soja"
  Franco, Dalfovo e Pegorini (2026)

  Requisitos: Stata 15 ou superior; pacotes ppmlhdfe, reghdfe e ftools
      ssc install ftools
      ssc install reghdfe
      ssc install ppmlhdfe
      ssc install grmap       (Figura 1, mapa)
      ssc install estout      (opcional, para exportar tabelas)

  Uso: abra o Stata na pasta replicacao_stata/ e rode
      do replicacao.do
  Os gráficos são gravados em graficos/ (PDF e PNG).

  Bases (pasta dados/, geradas por 00_monta_bases.py):
      mor_municipio_ano.dta   município x ano
      mor_divisa_2019.dta     parte do município x ano (divisa pelo mapa de 2019)
      mor_pontos_celulas.dta  células de pontos (Heilmayr et al., 2020) por
                              município x parte (mapa 2004) x aptidão x área
                              protegida x ano

  Todas as regressões: Poisson (PPML) com efeitos fixos de alta dimensão e
  erros-padrão agrupados por município. Nos pontos, a exposição é o número de
  pontos ainda com vegetação nativa no início do ano (risco).
==============================================================================*/

clear all
set more off
version 15
capture log close
log using "replicacao.log", replace text

global D "dados"
capture mkdir "graficos"
set scheme s1color


/*------------------------------------------------------------------------------
  TABELA 2 — Soja e desmatamento antes e depois da moratória
  (municípios sojicultores com >= 95% da área em um bioma)
------------------------------------------------------------------------------*/
use "$D/mor_municipio_ano.dta", clear
keep if sojicultor_pre == 1 & inlist(grupo_bioma, "Amazônia", "Cerrado")
keep if inrange(ano, 2001, 2005) | inrange(ano, 2009, 2013)
gen periodo = cond(ano <= 2005, 1, 2)
label define per 1 "2001-05" 2 "2009-13"
label values periodo per
collapse (sum) soja_plantada_ha soja_producao_t desmat_prim_ha, by(grupo_bioma periodo ano)
collapse (mean) soja_plantada_ha soja_producao_t desmat_prim_ha, by(grupo_bioma periodo)
foreach v in soja_plantada_ha soja_producao_t desmat_prim_ha {
    replace `v' = `v' / 1000
}
list, sepby(grupo_bioma) noobs abbreviate(20)


/*------------------------------------------------------------------------------
  TABELA 3 — Desenho da divisa: parte amazônica x pós-2006
  Colunas 1-3: MapBiomas col. 11, partes pelo mapa de 2019 (hectares)
  Colunas 4-6: pontos, partes pelo mapa de 2004 (taxa)
------------------------------------------------------------------------------*/
use "$D/mor_divisa_2019.dta", clear
gen pos = ano >= 2006
gen amz_pos = parte_amazonia * pos
egen parte = group(cod_ibge parte_amazonia)

* (1) todos os municípios da divisa de 2019, 1998-2020
ppmlhdfe desmat_prim_ha amz_pos if inrange(ano, 1998, 2020), ///
    absorb(parte cod_ibge#ano) vce(cluster cod_ibge)
estimates store t3_c1
* (2) 2001-2016
ppmlhdfe desmat_prim_ha amz_pos if inrange(ano, 2001, 2016), ///
    absorb(parte cod_ibge#ano) vce(cluster cod_ibge)
estimates store t3_c2
* (3) municípios estáveis (divisa quase igual nos dois mapas), 2001-2016
ppmlhdfe desmat_prim_ha amz_pos if inrange(ano, 2001, 2016) & estavel == 1, ///
    absorb(parte cod_ibge#ano) vce(cluster cod_ibge)
estimates store t3_c3

* pontos: agrega as células em parte do município (mapa 2004) x ano
use "$D/mor_pontos_celulas.dta", clear
keep if div2004 == 1
collapse (sum) y risco (max) estavel pec_mun, by(cod_ibge amaz2004 ano)
gen trat = amaz2004 * (ano >= 2006)
egen parte = group(cod_ibge amaz2004)
* (4) divisa pelo mapa de 2004, 2001-2016
ppmlhdfe y trat, absorb(parte cod_ibge#ano) exposure(risco) vce(cluster cod_ibge)
estimates store t3_c4
* (5) 2002-2016
ppmlhdfe y trat if ano > 2001, absorb(parte cod_ibge#ano) exposure(risco) vce(cluster cod_ibge)
estimates store t3_c5
* (6) municípios estáveis
ppmlhdfe y trat if estavel == 1, absorb(parte cod_ibge#ano) exposure(risco) vce(cluster cod_ibge)
estimates store t3_c6

estimates table t3_c1 t3_c2 t3_c3, keep(amz_pos) b(%9.3f) se(%9.3f) stats(N)
estimates table t3_c4 t3_c5 t3_c6, keep(trat) b(%9.3f) se(%9.3f) stats(N)


/*------------------------------------------------------------------------------
  FIGURA 2 — Estudo de evento do desenho da divisa (base 2005)
------------------------------------------------------------------------------*/
use "$D/mor_divisa_2019.dta", clear
keep if inrange(ano, 1998, 2020)
egen parte = group(cod_ibge parte_amazonia)
forvalues t = 1998/2020 {
    if `t' != 2005 gen e`t' = parte_amazonia * (ano == `t')
}
ppmlhdfe desmat_prim_ha e*, absorb(parte cod_ibge#ano) vce(cluster cod_ibge)
estimates store f3_mapa2019

use "$D/mor_pontos_celulas.dta", clear
keep if div2004 == 1
collapse (sum) y risco, by(cod_ibge amaz2004 ano)
egen parte = group(cod_ibge amaz2004)
forvalues t = 2001/2016 {
    if `t' != 2005 gen e`t' = amaz2004 * (ano == `t')
}
ppmlhdfe y e*, absorb(parte cod_ibge#ano) exposure(risco) vce(cluster cod_ibge)
estimates store f3_mapa2004


/*------------------------------------------------------------------------------
  TABELA 4 — Fronteira legal (mapa 2004) e fronteira ecológica (mapa 2019)
  Município x ano, 1995-2020, municípios da divisa por qualquer dos mapas
------------------------------------------------------------------------------*/
use "$D/mor_municipio_ano.dta", clear
keep if (div2004 == 1 | div2019 == 1) & ano <= 2020
gen pos = ano >= 2006
gen s04_pos = s2004 * pos
gen s19_pos = s2019 * pos
egen uf_ano = group(uf ano)

ppmlhdfe desmat_prim_ha s04_pos,         absorb(cod_ibge uf_ano) vce(cluster cod_ibge)
estimates store t4_c1
ppmlhdfe desmat_prim_ha s19_pos,         absorb(cod_ibge uf_ano) vce(cluster cod_ibge)
estimates store t4_c2
ppmlhdfe desmat_prim_ha s04_pos s19_pos, absorb(cod_ibge uf_ano) vce(cluster cod_ibge)
estimates store t4_c3
estimates table t4_c1 t4_c2 t4_c3, b(%9.3f) se(%9.3f) stats(N)

* FIGURA 3 — estudo de evento com as duas participações (1998-2020, base 2005)
keep if ano >= 1998
forvalues t = 1998/2020 {
    if `t' != 2005 {
        gen L`t' = s2004 * (ano == `t')
        gen E`t' = s2019 * (ano == `t')
    }
}
ppmlhdfe desmat_prim_ha L* E*, absorb(cod_ibge uf_ano) vce(cluster cod_ibge)
estimates store f4


/*------------------------------------------------------------------------------
  TABELA 5 — Aptidão à soja (pontos, partes pelo mapa de 2004)
  Municípios do painel da divisa do MapBiomas (divisa_mb == 1); pós = 2006
------------------------------------------------------------------------------*/
use "$D/mor_pontos_celulas.dta", clear
keep if apto >= 0
tempfile cel
save `cel'

* células município x parte x aptidão x ano (soma sobre áreas protegidas)
keep if divisa_mb == 1
collapse (sum) y risco, by(cod_ibge amaz2004 apto ano)
gen pos      = ano >= 2006
gen amaz_pos = amaz2004 * pos
gen tri      = amaz2004 * apto * pos
gen tri09    = amaz2004 * apto * (ano >= 2009)
egen celula  = group(cod_ibge amaz2004 apto)

* terra inapta e terra apta
ppmlhdfe y amaz_pos if apto == 0, absorb(celula cod_ibge#apto#ano) exposure(risco) vce(cluster cod_ibge)
estimates store t5_inapta
ppmlhdfe y amaz_pos if apto == 1, absorb(celula cod_ibge#apto#ano) exposure(risco) vce(cluster cod_ibge)
estimates store t5_apta
* tripla diferença
ppmlhdfe y tri,   absorb(celula cod_ibge#amaz2004#ano cod_ibge#apto#ano) exposure(risco) vce(cluster cod_ibge)
estimates store t5_tripla
ppmlhdfe y tri09, absorb(celula cod_ibge#amaz2004#ano cod_ibge#apto#ano) exposure(risco) vce(cluster cod_ibge)
estimates store t5_tripla09

* TABELA 6 — taxa anual de desmatamento (% dos pontos ainda com vegetação)
preserve
gen periodo = cond(ano <= 2005, 1, 2)
collapse (sum) y risco, by(amaz2004 apto periodo)
gen taxa = 100 * y / risco
list amaz2004 apto periodo taxa, noobs
restore

* FIGURA 4 — estudo de evento da tripla diferença (base 2005)
forvalues t = 2001/2016 {
    if `t' != 2005 gen z`t' = amaz2004 * apto * (ano == `t')
}
ppmlhdfe y z*, absorb(celula cod_ibge#amaz2004#ano cod_ibge#apto#ano) exposure(risco) vce(cluster cod_ibge)
estimates store f5
testparm z2001 z2002 z2003 z2004

* tripla sem áreas protegidas e terras indígenas
use `cel', clear
keep if divisa_mb == 1 & pa == 0
collapse (sum) y risco, by(cod_ibge amaz2004 apto ano)
gen tri = amaz2004 * apto * (ano >= 2006)
egen celula = group(cod_ibge amaz2004 apto)
ppmlhdfe y tri, absorb(celula cod_ibge#amaz2004#ano cod_ibge#apto#ano) exposure(risco) vce(cluster cod_ibge)
estimates store t5_semap

* tripla com todos os municípios da Amazônia e do Cerrado
use `cel', clear
collapse (sum) y risco (first) uf_cod, by(cod_ibge amaz2004 apto ano)
gen pos      = ano >= 2006
gen amaz_pos = amaz2004 * pos
gen tri      = amaz2004 * apto * pos
egen celula  = group(cod_ibge amaz2004 apto)
ppmlhdfe y tri amaz_pos, absorb(celula cod_ibge#ano apto#uf_cod#ano) exposure(risco) vce(cluster cod_ibge)
estimates store t5_todos

estimates table t5_inapta t5_apta, keep(amaz_pos) b(%9.3f) se(%9.3f) p(%9.3f) stats(N)
estimates table t5_tripla t5_semap t5_todos, keep(tri) b(%9.3f) se(%9.3f) p(%9.3f) stats(N)
estimates table t5_tripla09, keep(tri09) b(%9.3f) se(%9.3f) p(%9.3f) stats(N)


/*------------------------------------------------------------------------------
  TABELA 7 — Atividade predominante e uso da terra (divisa pelo mapa de 2019)
  Painel A: 1995-2020. Painel B: 1998-2020.
------------------------------------------------------------------------------*/
use "$D/mor_divisa_2019.dta", clear
gen trat = parte_amazonia * (ano >= 2006)
gen trat_pec = trat * pec_part
egen parte = group(cod_ibge parte_amazonia)

ppmlhdfe desmat_prim_ha trat if inrange(ano, 1995, 2020), absorb(parte cod_ibge#ano) vce(cluster cod_ibge)
estimates store t7_todos
ppmlhdfe desmat_prim_ha trat if inrange(ano, 1995, 2020) & pec_part == 1, absorb(parte cod_ibge#ano) vce(cluster cod_ibge)
estimates store t7_pec
ppmlhdfe desmat_prim_ha trat if inrange(ano, 1995, 2020) & pec_part == 0, absorb(parte cod_ibge#ano) vce(cluster cod_ibge)
estimates store t7_agr
ppmlhdfe desmat_prim_ha trat trat_pec if inrange(ano, 1995, 2020), absorb(parte cod_ibge#ano) vce(cluster cod_ibge)
estimates store t7_int
estimates table t7_todos t7_pec t7_agr t7_int, keep(trat trat_pec) b(%9.3f) se(%9.3f) stats(N)

* Painel B — uso da terra na parte amazônica
foreach v in soja_ha pastagem_ha natural_ha {
    ppmlhdfe `v' trat if inrange(ano, 1998, 2020), absorb(parte cod_ibge#ano) vce(cluster cod_ibge)
    estimates store t7b_`v'
}
estimates table t7b_soja_ha t7b_pastagem_ha t7b_natural_ha, keep(trat) b(%9.3f) se(%9.3f) stats(N)


/*------------------------------------------------------------------------------
  TABELA 8 — Pecuária na fronteira legal (pontos, partes pelo mapa de 2004)
  Painel A: pós = 2006. Painel B: pós = 2009.
------------------------------------------------------------------------------*/
use "$D/mor_pontos_celulas.dta", clear
keep if div2004 == 1
collapse (sum) y risco (max) pec_mun, by(cod_ibge amaz2004 ano)
gen trat     = amaz2004 * (ano >= 2006)
gen trat09   = amaz2004 * (ano >= 2009)
gen tri      = trat * pec_mun
gen tri09    = trat09 * pec_mun
egen parte   = group(cod_ibge amaz2004)

foreach p in "" "09" {
    ppmlhdfe y trat`p',             absorb(parte cod_ibge#ano) exposure(risco) vce(cluster cod_ibge)
    estimates store t8`p'_todos
    ppmlhdfe y trat`p' if pec_mun == 1, absorb(parte cod_ibge#ano) exposure(risco) vce(cluster cod_ibge)
    estimates store t8`p'_pec
    ppmlhdfe y trat`p' if pec_mun == 0, absorb(parte cod_ibge#ano) exposure(risco) vce(cluster cod_ibge)
    estimates store t8`p'_agr
    ppmlhdfe y trat`p' tri`p',      absorb(parte cod_ibge#ano) exposure(risco) vce(cluster cod_ibge)
    estimates store t8`p'_int
}
estimates table t8_todos t8_pec t8_agr t8_int, keep(trat tri) b(%9.3f) se(%9.3f) p(%9.3f) stats(N)
estimates table t809_todos t809_pec t809_agr t809_int, keep(trat09 tri09) b(%9.3f) se(%9.3f) p(%9.3f) stats(N)

* FIGURA 5 — estudo de evento por grupo (base 2005)
forvalues t = 2001/2016 {
    if `t' != 2005 gen e`t' = amaz2004 * (ano == `t')
}
ppmlhdfe y e* if pec_mun == 1, absorb(parte cod_ibge#ano) exposure(risco) vce(cluster cod_ibge)
estimates store f6_pec
ppmlhdfe y e* if pec_mun == 0, absorb(parte cod_ibge#ano) exposure(risco) vce(cluster cod_ibge)
estimates store f6_agr

/*------------------------------------------------------------------------------
  TABELA 9 — Cronologia: só a moratória (2006-2008) x depois da restrição de
  crédito rural (Res. CMN 3.545, obrigatória em jul/2008) e dos acordos da carne
  (2009 em diante). Painel A: mapa 2019 (MapBiomas). Painel B: mapa 2004 (pontos).
------------------------------------------------------------------------------*/
use "$D/mor_divisa_2019.dta", clear
keep if inrange(ano, 1998, 2020)
gen p1 = parte_amazonia * inrange(ano, 2006, 2008)
gen p2 = parte_amazonia * (ano >= 2009)
egen parte = group(cod_ibge parte_amazonia)
ppmlhdfe desmat_prim_ha p1 p2,                  absorb(parte cod_ibge#ano) vce(cluster cod_ibge)
estimates store t9a_todos
test p1 = p2
ppmlhdfe desmat_prim_ha p1 p2 if pec_part == 1, absorb(parte cod_ibge#ano) vce(cluster cod_ibge)
estimates store t9a_pec
test p1 = p2
ppmlhdfe desmat_prim_ha p1 p2 if pec_part == 0, absorb(parte cod_ibge#ano) vce(cluster cod_ibge)
estimates store t9a_agr
test p1 = p2

use "$D/mor_pontos_celulas.dta", clear
keep if div2004 == 1
collapse (sum) y risco (max) pec_mun, by(cod_ibge amaz2004 ano)
gen p1 = amaz2004 * inrange(ano, 2006, 2008)
gen p2 = amaz2004 * (ano >= 2009)
egen parte = group(cod_ibge amaz2004)
ppmlhdfe y p1 p2,                 absorb(parte cod_ibge#ano) exposure(risco) vce(cluster cod_ibge)
estimates store t9b_todos
test p1 = p2
ppmlhdfe y p1 p2 if pec_mun == 1, absorb(parte cod_ibge#ano) exposure(risco) vce(cluster cod_ibge)
estimates store t9b_pec
test p1 = p2
ppmlhdfe y p1 p2 if pec_mun == 0, absorb(parte cod_ibge#ano) exposure(risco) vce(cluster cod_ibge)
estimates store t9b_agr
test p1 = p2
estimates table t9a_todos t9a_pec t9a_agr t9b_todos t9b_pec t9b_agr, keep(p1 p2) b(%9.3f) se(%9.3f) stats(N)

/*------------------------------------------------------------------------------
  GRÁFICOS — mapa (Figura 1) e estudos de evento (Figuras 2 a 5)
------------------------------------------------------------------------------*/
* Guarda os coeficientes de um estudo de evento num arquivo (2005 = referência)
capture program drop evcoef
program define evcoef
    syntax, est(name) prefix(string) from(integer) to(integer) serie(integer) file(string)
    estimates restore `est'
    tempname h
    postfile `h' serie ano b se using "`file'", replace
    forvalues t = `from'/`to' {
        if `t' == 2005 {
            post `h' (`serie') (`t') (0) (0)
        }
        else {
            post `h' (`serie') (`t') (_b[`prefix'`t']) (_se[`prefix'`t'])
        }
    }
    postclose `h'
end

* Desenha uma ou duas séries de coeficientes com IC de 95%
capture program drop evgraf
program define evgraf
    syntax using/, nome(string) [leg1(string) leg2(string)]
    use "`using'", clear
    gen lo = b - 1.96 * se
    gen hi = b + 1.96 * se
    gen x  = ano + cond(serie == 1, -0.12, 0.12)
    quietly summarize serie
    local duas = r(max) == 2
    local g1 (rcap hi lo x if serie == 1, lcolor(navy)) (scatter b x if serie == 1, mcolor(navy) msize(small))
    local g2
    local leg legend(off)
    if `duas' {
        local g2 (rcap hi lo x if serie == 2, lcolor(maroon)) (scatter b x if serie == 2, mcolor(maroon) msize(small))
        local leg legend(order(2 "`leg1'" 4 "`leg2'") rows(2) position(7) ring(0) region(lstyle(none)) size(small))
    }
    twoway `g1' `g2', yline(0, lcolor(gs10)) xline(2005.5, lpattern(dot) lcolor(gs8)) ///
        ytitle("Coeficiente Poisson (log), IC 95%") xtitle("") xlabel(, labsize(small)) `leg' graphregion(color(white))
    graph export "graficos/`nome'.pdf", replace
    graph export "graficos/`nome'.png", replace width(2000)
end

tempfile a b
* Figura 2: divisa com as partes pelo mapa de 2019 (série 1) e de 2004 (série 2)
evcoef, est(f3_mapa2019) prefix(e) from(1998) to(2020) serie(1) file(`a')
evcoef, est(f3_mapa2004) prefix(e) from(2001) to(2016) serie(2) file(`b')
use `a', clear
append using `b'
tempfile f3
save `f3'
evgraf using `f3', nome(fig3_evento_divisa) leg1("Partes pelo mapa de 2019 (MapBiomas col. 11, hectares)") leg2("Partes pelo mapa de 2004 (pontos, taxa)")

* Figura 3: participações pelo mapa de 2004 (série 1) e de 2019 (série 2), estimadas juntas
evcoef, est(f4) prefix(L) from(1998) to(2020) serie(1) file(`a')
evcoef, est(f4) prefix(E) from(1998) to(2020) serie(2) file(`b')
use `a', clear
append using `b'
tempfile f4
save `f4'
evgraf using `f4', nome(fig4_evento_legal_ecologica) leg1("Participação pelo mapa de 2004 (fronteira legal)") leg2("Participação pelo mapa de 2019 (fronteira ecológica)")

* Figura 4: tripla diferença por aptidão à soja
evcoef, est(f5) prefix(z) from(2001) to(2016) serie(1) file(`a')
evgraf using `a', nome(fig5_evento_aptidao)

* Figura 5: fronteira legal, municípios pecuaristas (série 1) e agrícolas (série 2)
evcoef, est(f6_pec) prefix(e) from(2001) to(2016) serie(1) file(`a')
evcoef, est(f6_agr) prefix(e) from(2001) to(2016) serie(2) file(`b')
use `a', clear
append using `b'
tempfile f6
save `f6'
evgraf using `f6', nome(fig6_evento_pecuaria) leg1("Municípios pecuaristas") leg2("Municípios agrícolas")

* Figura 1: mapa da divisa pelos mapas de 2004 e 2019 (requer grmap)
*   cor: participação amazônica pelo mapa de 2019 menos a do mapa de 2004 (p.p.), só nos municípios da divisa
*   linhas: limite Amazônia-Cerrado pelo mapa de 2004 (preta) e de 2019 (laranja), em mapa/linhas.dta
capture which grmap
if _rc == 0 {
    cd mapa
    spshape2dta municipios, replace saving(mun)
    use mun, clear
    grmap dif_pp, clmethod(custom) clbreaks(-100 -40 -20 -5 5 20 40 100) ///
        fcolor(maroon red*0.6 red*0.3 gs14 eltblue*0.5 eltblue navy) ndfcolor(gs15) osize(vvthin) ///
        line(data(linhas) by(mapa) color(black orange) pattern(solid dash) size(medthin)) ///
        legend(position(7) size(small)) legtitle("2019 - 2004 (p.p.)")
    cd ..
    graph export "graficos/fig1_mapa_divisas.pdf", replace
    graph export "graficos/fig1_mapa_divisas.png", replace width(2000)
}
else {
    display as error "grmap não instalado: rode  ssc install grmap  para gerar a Figura 1"
}

log close

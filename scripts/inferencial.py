"""Unidad 2 (L8–L11): un R Markdown por modelo probabilístico, con la estructura del proyecto modelo del docente
(carga, tabla, gráfica, conjetura del modelo, test de aprobación, probabilidades, intervalos de confianza,
conclusión) y el código de su plantilla Distribuciones.R (fitdistr, curva sobre el histograma, chi-cuadrado).

La inferencia usa la muestra aleatoria simple de la Lección 3 (data/muestras/muestra_aleatoria.csv, n = 1 061):
con los 159 760 análisis el chi-cuadrado rechaza cualquier modelo por diferencias mínimas. Las variables y
modelos se eligieron probando (ver openwiki/workflows): cada uno pasa el chi-cuadrado al 95 %.

Uso: python scripts/inferencial.py [nombre ...]
Salidas: R/inferencial/*.Rmd, docs/rpubs/inf_*.html, docs/img/inferencial/*.png, docs/data/inferencial.json
"""
import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path

from rpubs import AUTORES, RSCRIPT

RAIZ = Path(__file__).resolve().parent.parent
RMD = RAIZ / "R" / "inferencial"
HTML = RAIZ / "docs" / "rpubs"
IMG = RAIZ / "docs" / "img" / "inferencial"
RESUMEN = RAIZ / "docs" / "data" / "inferencial"
URL = "https://github.com/crisrumiguano-art/geoquimica-earthchem-ml/raw/main/"

CABECERA = '''---
title: "{titulo}"
subtitle: "Unidad 2 · Estadística inferencial · Geoquímica de rocas con datos de EarthChem PetDB"
author: "{autores}"
date: "Noviembre de 2026"
output:
  html_document:
    toc: true
    toc_float: true
    theme: flatly
    highlight: tango
---

> Proyecto estrictamente académico (Estadística y Probabilidades, FIGEMPA – UCE). Datos: EarthChem PetDB (CC BY 4.0),
> descargados el 13/10/2026. Web del proyecto: https://crisrumiguano-art.github.io/geoquimica-earthchem-ml/

## 1. Carga de datos

La inferencia se hace con la **muestra aleatoria simple** de la Lección 3: 1 061 porciones de roca sorteadas de las 159 760 de
la base (semilla 2026). Con la base entera, el test de chi-cuadrado rechaza cualquier modelo por diferencias mínimas;
con una muestra aleatoria mide lo que importa.

**Población, marco muestral y muestra.** La población (U) son todas las porciones de roca de la corteza y del manto
superior de la Tierra: es infinita y nunca se conoce. El **marco muestral** es el dataset EarthChem PetDB (159 760 porciones
de roca registradas): la lista de la que se sorteó la muestra. Por eso, en rigor, la inferencia vale para la población
que representa el dataset, con su sesgo hacia las rocas oceánicas (Lección 3). Al final, el dataset completo sirve para
**validar el método**: si el intervalo calculado con la muestra contiene el valor del marco, el procedimiento funcionó.

```{{r carga}}
knitr::opts_chunk$set(echo = TRUE, message = FALSE, warning = FALSE, fig.align = "center")
library(MASS)          # fitdistr(): estima los parámetros del modelo (viene con R)
dir.create("data/muestras", recursive = TRUE, showWarnings = FALSE)
if (!file.exists("data/muestras/muestra_aleatoria.csv")) {{
  download.file("{url}data/muestras/muestra_aleatoria.csv", "data/muestras/muestra_aleatoria.csv", mode = "wb")
}}
muestra <- read.csv("data/muestras/muestra_aleatoria.csv", check.names = FALSE)
dim(muestra)           # filas y columnas
```
'''

# Al final de cada documento: guarda el resumen para la página web (no se muestra en el documento).
GUARDAR = '''
```{{r guardar, include = FALSE}}
if (dir.exists("docs/data")) {{
  dir.create("docs/data/inferencial", showWarnings = FALSE)
  write.csv(data.frame(documento = "{nombre}", variable = "{etiqueta}", tipo = "{tipo}", modelo = "{modelo}",
                       parametros = {parametros}, n = {n_resumen}, chi2 = x2, umbral = umbral, pearson = pearson,
                       ic = {ic_texto}, real = {real}),
            "docs/data/inferencial/{nombre}.csv", row.names = FALSE, fileEncoding = "UTF-8")
}}
```
'''

CONTINUA = '''
## 2. Tabla de distribución de cantidad

Se toma {etiqueta} de las **rocas volcánicas máficas** (basaltos y afines) de la muestra. Mezclar todos los tipos de
roca da una distribución con varios picos que ningún modelo simple describe. Como en la plantilla del curso, los
valores atípicos (regla de la caja) quedan fuera del ajuste: el modelo describe a los basaltos típicos. No se borran de
la base y se informan aquí.

```{{r tabla}}
{calc_muestra}
tipo <- muestra[["Sample Type"]]
x <- x[tipo == "igneous:volcanic:mafic" & !is.na(x) & x > 0]   # basaltos con dato
caja <- boxplot(x, plot = FALSE)                       # límites de la caja (bigotes)
atipicos <- x[x < caja$stats[1] | x > caja$stats[5]]
x <- x[x >= caja$stats[1] & x <= caja$stats[5]]        # datos para el modelo
c(basaltos_con_dato = length(x) + length(atipicos), atipicos = length(atipicos), para_el_modelo = length(x))

h <- hist(x, plot = FALSE)                             # intervalos de Sturges (como hist() en la plantilla)
Li <- h$breaks[-length(h$breaks)]                      # límites inferiores
Ls <- h$breaks[-1]                                     # límites superiores
ni <- h$counts                                         # frecuencia absoluta
hi <- round(ni / sum(ni) * 100, 4)                     # frecuencia relativa (%), 4 decimales
hi[which.max(ni)] <- round(hi[which.max(ni)] + 100 - sum(hi), 4)   # el último decimal que sobre o falte, a la clase mayor: suma 100
TDF <- data.frame(Li, Ls, MC = h$mids, ni, hi)
TDF_suma <- rbind(TDF, data.frame(Li = "TOTAL", Ls = "", MC = "", ni = sum(ni), hi = sum(hi)))
knitr::kable(TDF_suma, caption = "Tabla N° 1: distribución de {etiqueta} en basaltos (muestra aleatoria)")
```

## 3. Gráfica de distribución de cantidad

```{{r grafica, fig.width = 8, fig.height = 4.8}}
hist(x, breaks = h$breaks, col = "#86b6ef", border = "white", las = 1,
     main = "Gráfica N° 1: Distribución de {etiqueta} en basaltos", xlab = "{eje}", ylab = "Cantidad (ni)")
```

{forma}

## 4. Conjetura del modelo

Por la forma del histograma se conjetura un **modelo {modelo}**. `fitdistr()` estima sus parámetros con los datos
(máxima verosimilitud).

```{{r conjetura, fig.width = 8, fig.height = 4.8}}
ajuste <- fitdistr(x, {fit})
ajuste                                                 # parámetros estimados y su error estándar
{param}
techo <- max(h$density, {d_grid}) * 1.1                # alto del gráfico: que entren barras y curva
hist(x, breaks = h$breaks, freq = FALSE, col = "#86b6ef", border = "white", las = 1, ylim = c(0, techo),
     main = "Gráfica N° 2: Histograma y modelo {modelo} de {etiqueta}", xlab = "{eje}", ylab = "Densidad de probabilidad")
curve({d_curva}, add = TRUE, col = "#d95926", lwd = 3)   # curva del modelo
legend("topright", c("datos", "modelo {modelo}"), col = c("#86b6ef", "#d95926"), pch = c(15, NA),
       pt.cex = 2, lwd = c(NA, 3), bty = "n")

# Frecuencias observadas (Fo, los datos) y esperadas (Fe, lo que diría el modelo) en cada intervalo
Fo <- ni
P <- {p_Ls} - {p_Li}                                   # probabilidad de cada intervalo según el modelo
Fe <- P * sum(Fo)
knitr::kable(data.frame(Li, Ls, Fo, Fe = round(Fe, 2)), caption = "Tabla N° 2: frecuencias observadas y esperadas")
```

## 5. Test de aprobación

Dos pruebas, como en la plantilla: la **correlación de Pearson** entre Fo y Fe (si el modelo es bueno, los puntos caen
sobre la recta y = x) y el **chi-cuadrado**, que se compara con el umbral de la tabla al 95 % de confianza.

```{{r test, fig.width = 6, fig.height = 5}}
lim <- range(0, Fo / sum(Fo) * 100, Fe / sum(Fo) * 100)   # mismos ejes en x e y
plot(Fo / sum(Fo) * 100, Fe / sum(Fo) * 100, pch = 19, col = "#3987e5", las = 1, xlim = lim, ylim = lim,
     main = "Gráfica N° 3: Frecuencia observada vs esperada", xlab = "Observada (%)", ylab = "Esperada (%)")
abline(a = 0, b = 1, col = "#d95926", lwd = 2)         # recta y = x: ajuste perfecto

pearson <- cor(Fo, Fe) * 100                           # en %
gl <- length(Fo) - 1                                   # grados de libertad
x2 <- sum((Fo - Fe)^2 / Fe)                            # chi-cuadrado calculado
umbral <- qchisq(0.95, gl)                             # valor crítico (95 %)
resultado <- ifelse(x2 < umbral, "se acepta el modelo", "se rechaza el modelo")
knitr::kable(data.frame(Variable = "{etiqueta}", Pearson = round(pearson, 2), Chi_cuadrado = round(x2, 2),
                        Umbral = round(umbral, 2), Resultado = resultado),
             caption = "Tabla N° 3: pruebas de bondad de ajuste")
```

El chi-cuadrado (`r round(x2, 2)`) es `r ifelse(x2 < umbral, "menor", "mayor")` que el umbral (`r round(umbral, 2)`):
`r resultado`. La correlación entre lo observado y lo esperado es de `r round(pearson, 1)` %.

## 6. Estimación de probabilidades

**{pregunta1}**

```{{r prob1, fig.width = 8, fig.height = 4.8}}
p1 <- {p1}
p1 * 100                                               # en %
xs <- seq(min(x), max(x), length.out = 400)
plot(xs, {d_xs}, type = "l", lwd = 2, las = 1, main = "Gráfica N° 4: {titulo_p1}",
     xlab = "{eje}", ylab = "Densidad de probabilidad")
zona <- xs[{zona1}]                                    # parte de la curva que se pinta
polygon(c(zona[1], zona, zona[length(zona)]), c(0, {d_zona}, 0), col = rgb(0.85, 0.35, 0.15, 0.5), border = NA)
legend("topright", paste0("P = ", round(p1 * 100, 2), " %"), bty = "n", cex = 1.1)
```

**{pregunta2}**

```{{r prob2}}
p2 <- {p2}
c(probabilidad = p2 * 100, basaltos_esperados_de_50 = p2 * 50)
```

## 7. Intervalos de confianza

Intervalo de confianza para la **media poblacional** de {etiqueta} en basaltos, con todos los basaltos de la muestra
(también los atípicos: aquí no se ajusta un modelo, se estima la media). Por el Teorema del Límite Central, la media de
una muestra grande se distribuye normal con error estándar σ/√n; se toma σ = la desviación de la muestra (n grande).

```{{r ic}}
todos <- c(x, atipicos)                                # todos los basaltos con dato
n <- length(todos)
media_m <- mean(todos)
sigma <- sd(todos)
z <- qnorm(0.975)                                      # 1,96 para el 95 %
E <- z * sigma / sqrt(n)                               # error máximo de estimación
IC <- c(inferior = media_m - E, media = media_m, superior = media_m + E)
round(IC, 3)
n_necesario <- ceiling((z * sigma / (E / 2))^2)        # tamaño para un error la mitad de grande
n_necesario
```

**Validación con el marco muestral.** La media de todos los basaltos de la base sí se puede calcular, porque la base es
el marco del que se sorteó la muestra. ¿El intervalo de la muestra la contiene? Es una prueba del método; la media de la
población (todos los basaltos de la Tierra) no se conoce.

```{{r comprobacion, fig.width = 8, fig.height = 3.2}}
if (!file.exists("data/earthchem_limpio.csv.gz")) {{
  download.file("{url}data/earthchem_limpio.csv.gz", "data/earthchem_limpio.csv.gz", mode = "wb")
}}
dataset <- read.csv(gzfile("data/earthchem_limpio.csv.gz", encoding = "UTF-8"), check.names = FALSE)
{calc_base}
poblacion <- poblacion[dataset[["Sample Type"]] == "igneous:volcanic:mafic"]
poblacion <- poblacion[!is.na(poblacion) & poblacion > 0]
media_marco <- mean(poblacion)
c(media_marco = media_marco, dentro_del_intervalo = media_marco >= IC[["inferior"]] & media_marco <= IC[["superior"]])
plot(IC, c(1, 1, 1), type = "b", pch = c(91, 19, 93), cex = 2, yaxt = "n", ylab = "", xlab = "{eje}",
     xlim = range(c(IC, media_marco)) + c(-E, E), main = "Gráfica N° 5: Intervalo del 95 % y media del marco muestral")
abline(v = media_marco, col = "#d95926", lwd = 2, lty = 2)
legend("topright", c("intervalo (muestra)", "media del marco muestral"), col = c("black", "#d95926"),
       lty = c(1, 2), lwd = 2, bty = "n")
```
{tlc}
## 8. Conclusión

El comportamiento de {etiqueta} en los basaltos se representa con un **modelo {modelo}** de parámetros {param_texto}
(chi-cuadrado `r round(x2, 2)` < umbral `r round(umbral, 2)`; Pearson `r round(pearson, 1)` %). {conclusion} Con el
95 % de confianza, la media poblacional está entre `r round(IC[["inferior"]], 2)` y `r round(IC[["superior"]], 2)`
{unidad}, y la media del marco muestral (`r round(media_marco, 2)`, todo el dataset) `r ifelse(media_marco >= IC[["inferior"]] & media_marco <= IC[["superior"]], "cae dentro", "queda fuera")`
del intervalo.
'''

TLC = '''
**Teorema del Límite Central.** Si se sacan muchas muestras de 30 basaltos del dataset y se calcula la media de cada
una, esas medias forman una campana normal centrada en la media del marco, con desviación σ/√30, aunque los datos
originales no sean normales.

```{r tlc, fig.width = 8, fig.height = 4.8}
set.seed(2026)
medias <- replicate(1000, mean(sample(poblacion, 30)))  # 1000 muestras de 30
hist(medias, breaks = 30, freq = FALSE, col = "#86b6ef", border = "white", las = 1,
     main = "Gráfica N° 6: Medias de 1000 muestras de 30 basaltos", xlab = "Media de la muestra", ylab = "Densidad")
curve(dnorm(x, mean(poblacion), sd(poblacion) / sqrt(30)), add = TRUE, col = "#d95926", lwd = 3)
c(desviacion_de_las_medias = sd(medias), sigma_sobre_raiz_n = sd(poblacion) / sqrt(30))
```
'''

MODELOS = {  # parámetros, densidad y acumulada de cada modelo continuo (Q = valor)
    "normal": dict(fit='"normal"', param='media <- ajuste$estimate[["mean"]]\ndesv <- ajuste$estimate[["sd"]]',
                   d="dnorm(Q, media, desv)", p="pnorm(Q, media, desv)", parametros='paste0("media = ", round(media, 3), "; desviación = ", round(desv, 3))',
                   texto="media = `r round(media, 2)` y desviación = `r round(desv, 2)`"),
    "log-normal": dict(fit='"lognormal"', param='media_log <- ajuste$estimate[["meanlog"]]\ndesv_log <- ajuste$estimate[["sdlog"]]',
                       d="dlnorm(Q, media_log, desv_log)", p="plnorm(Q, media_log, desv_log)",
                       parametros='paste0("media log = ", round(media_log, 3), "; desviación log = ", round(desv_log, 3))',
                       texto="media logarítmica = `r round(media_log, 3)` y desviación logarítmica = `r round(desv_log, 3)`"),
    "exponencial": dict(fit='"exponential"', param='lambda <- ajuste$estimate[["rate"]]   # tasa',
                        d="dexp(Q, lambda)", p="pexp(Q, lambda)", parametros='paste0("lambda = ", round(lambda, 3))',
                        texto="λ = `r round(lambda, 3)` (media 1/λ = `r round(1 / lambda, 2)`)"),
}

MODELOS["beta"] = dict(
    fit='"beta", start = list(shape1 = 2, shape2 = 2)',   # la beta necesita valores de partida
    param='a <- ajuste$estimate[["shape1"]]\nb <- ajuste$estimate[["shape2"]]',
    d="dbeta(Q, a, b)", p="pbeta(Q, a, b)", parametros='paste0("a = ", round(a, 2), "; b = ", round(b, 2))',
    texto="forma a = `r round(a, 2)` y forma b = `r round(b, 2)` (media a/(a+b) = `r round(a / (a + b), 3)`)")

# Número de magnesio: Mg# = Mg / (Mg + Fe) en moles. Es una proporción (0 a 1): la variable natural para la beta.
MG_NUMERO = """VAR <- DF[["FeOT (wt%)"]]                             # hierro total como FeO
otra <- DF[["FeO (wt%)"]] + 0.8998 * DF[["Fe2O3 (wt%)"]]   # si falta, se calcula: FeOT = FeO + 0,8998·Fe2O3
VAR[is.na(VAR)] <- otra[is.na(VAR)]
otra <- 0.8998 * DF[["Fe2O3T (wt%)"]]
VAR[is.na(VAR)] <- otra[is.na(VAR)]
mg <- DF[["MgO (wt%)"]] / 40.30                       # moles de MgO (masa molar 40,30)
fe <- VAR / 71.85                                      # moles de FeO (masa molar 71,85)
VAR <- mg / (mg + fe)                                  # número de magnesio, entre 0 y 1
VAR[VAR >= 1] <- NA                                    # sin hierro medido no hay Mg# (la beta exige < 1)"""

CONTINUAS = [
    dict(nombre="inf_04_normal_SiO2", col="SiO2 (wt%)", etiqueta="SiO2", eje="SiO2 (wt%)", unidad="% en peso",
         modelo="normal", tlc=True,
         forma="El histograma es una campana casi simétrica alrededor de 49–50 %: la forma de un modelo normal.",
         pregunta1="¿Cuál es la probabilidad de que un basalto tenga más de 51 % de SiO2 (cerca del límite de 52 % con las rocas intermedias)?",
         titulo_p1="P(SiO2 > 51 %)", q1="51", lado1="mayor",
         pregunta2="Si se analizan 50 basaltos nuevos, ¿cuántos tendrían entre 48 y 50 % de SiO2?", a2="48", b2="50",
         conclusion="Los basaltos tienen una sílice muy constante: el SiO2 los define."),
    dict(nombre="inf_05_lognormal_Zr", col="Zr (ppm)", etiqueta="Zr", eje="Zr (ppm)", unidad="ppm",
         modelo="log-normal", tlc=False,
         forma="El histograma tiene una cola larga hacia la derecha y no baja de cero: la forma típica de los "
               "elementos traza, que se describe con un modelo log-normal (el logaritmo de Zr es normal).",
         pregunta1="¿Cuál es la probabilidad de que un basalto tenga más de 150 ppm de Zr (basaltos enriquecidos, como los de islas oceánicas)?",
         titulo_p1="P(Zr > 150 ppm)", q1="150", lado1="mayor",
         pregunta2="Si se analizan 50 basaltos nuevos, ¿cuántos tendrían entre 50 y 100 ppm de Zr (típico de dorsales)?",
         a2="50", b2="100", conclusion="El circonio se concentra en pocos basaltos enriquecidos y la mayoría tiene valores bajos."),
    dict(nombre="inf_06_exponencial_K2O", col="K2O (wt%)", etiqueta="K2O", eje="K2O (wt%)", unidad="% en peso",
         modelo="exponencial", tlc=False,
         forma="El histograma es máximo cerca de cero y decrece: la mayoría de los basaltos tiene muy poco potasio. "
               "Es la forma del modelo exponencial.",
         pregunta1="¿Cuál es la probabilidad de que un basalto tenga menos de 0,2 % de K2O (basalto de dorsal empobrecido)?",
         titulo_p1="P(K2O < 0,2 %)", q1="0.2", lado1="menor",
         pregunta2="Si se analizan 50 basaltos nuevos, ¿cuántos tendrían entre 0,5 y 1 % de K2O?", a2="0.5", b2="1",
         conclusion="El potasio separa a los basaltos de dorsal (pobres en K2O) de los de arco e intraplaca."),
    dict(nombre="inf_07_beta_Mg", col="Mg#", etiqueta="Mg#", eje="Mg# = Mg/(Mg+Fe)", unidad="(proporción)",
         modelo="beta", tlc=False, calc=MG_NUMERO,
         forma="El número de magnesio (Mg#) es la proporción de magnesio frente a magnesio más hierro: vale entre 0 y 1. "
               "Mide qué tan primitivo es un magma (los magmas recién salidos del manto tienen Mg# cercano a 0,7). Una "
               "variable acotada entre 0 y 1 se describe con el modelo beta, el único de la plantilla para proporciones.",
         pregunta1="¿Cuál es la probabilidad de que un basalto tenga Mg# mayor que 0,65 (magma primitivo, poco evolucionado)?",
         titulo_p1="P(Mg# > 0,65)", q1="0.65", lado1="mayor",
         pregunta2="Si se analizan 50 basaltos nuevos, ¿cuántos tendrían Mg# entre 0,5 y 0,6?", a2="0.5", b2="0.6",
         conclusion="La mayoría de los basaltos ya perdió parte de su magnesio al cristalizar olivino: no son magmas primitivos."),
]


def continua(c):
    m = MODELOS[c["modelo"]]
    calc = c.get("calc", 'VAR <- DF[["' + c["col"] + '"]]')
    c = c | {"calc_muestra": calc.replace("DF", "muestra").replace("VAR", "x"),
             "calc_base": calc.replace("DF", "dataset").replace("VAR", "poblacion")}
    d = lambda q: m["d"].replace("Q", q)  # noqa: E731
    p = lambda q: m["p"].replace("Q", q)  # noqa: E731
    p1 = p(c["q1"]) if c["lado1"] == "menor" else f"1 - {p(c['q1'])}"
    zona1 = f"xs <= {c['q1']}" if c["lado1"] == "menor" else f"xs >= {c['q1']}"
    c = {k: v for k, v in c.items() if k != "tlc"} | {"tlc": TLC if c["tlc"] else ""}
    cuerpo = CONTINUA.format(
        **c, fit=m["fit"], param=m["param"], d_curva=d("x"), d_grid=d("seq(min(x), max(x), length.out = 400)"), p_Ls=p("Ls"), p_Li=p("Li"), d_xs=d("xs"),
        d_zona=d("zona"), p1=p1, zona1=zona1, p2=f"{p(c['b2'])} - {p(c['a2'])}", param_texto=m["texto"],
        url=URL)
    return (CABECERA.format(titulo=f"Inferencia de {c['etiqueta']} en basaltos: modelo {c['modelo']}", autores=AUTORES, url=URL)
            + cuerpo + GUARDAR.format(nombre=c["nombre"], etiqueta=c["etiqueta"], tipo="continua", modelo=c["modelo"],
                                      parametros=m["parametros"], n_resumen="length(x)",
                                      ic_texto='paste0("[", round(IC[["inferior"]], 2), " ; ", round(IC[["superior"]], 2), "]")',
                                      real="round(media_marco, 3)"))


# Variables ordinales/discretas: los 13 pasos que dio el docente para el RPubs de inferencial (clase del 21/12/2026):
# 0 Librerías · 1 Cargando los datos · 2 Selección variable ordinal/discreta · 3 Conteo · 4 TDF · 5 Diagrama de barras
# hi% (local) · 6 Conjetura · 7 Parámetros · 8 Realidad y modelo · 9 Tests · 10 Calcular probabilidades ·
# 11 Indicadores · 12 Conclusión.
CABECERA_DISCRETA = '''---
title: "{titulo}"
subtitle: "Unidad 2 · Estadística inferencial · Geoquímica de rocas con datos de EarthChem PetDB"
author: "{autores}"
date: "Diciembre de 2026"
output:
  html_document:
    toc: true
    toc_float: true
    theme: flatly
    highlight: tango
---

> Proyecto estrictamente académico (Estadística y Probabilidades, FIGEMPA – UCE). Datos: EarthChem PetDB (CC BY 4.0),
> descargados el 13/10/2026. Web del proyecto: https://crisrumiguano-art.github.io/geoquimica-earthchem-ml/

## 0. Librerías

```{{r librerias}}
knitr::opts_chunk$set(echo = TRUE, message = FALSE, warning = FALSE, fig.align = "center")
library(gt)            # tablas con formato
library(dplyr)         # el operador %>% para armar las tablas
f <- function(v, d = 2) format(round(v, d), big.mark = ".", decimal.mark = ",")   # número a texto: 1.061 / 0,52
```

## 1. Cargando los datos

Se usa la **muestra aleatoria simple** de la Lección 3: 1 061 porciones de roca sorteadas de las 159 760 del dataset
EarthChem PetDB (semilla 2026). El dataset completo es el **marco muestral**: al final sirve para comprobar el intervalo
de confianza.

```{{r carga}}
dir.create("data/muestras", recursive = TRUE, showWarnings = FALSE)
if (!file.exists("data/muestras/muestra_aleatoria.csv")) {{
  download.file("{url}data/muestras/muestra_aleatoria.csv", "data/muestras/muestra_aleatoria.csv", mode = "wb")
}}
muestra <- read.csv("data/muestras/muestra_aleatoria.csv", check.names = FALSE)
dim(muestra)           # porciones de roca (filas) y variables (columnas)
```
'''

DISCRETA = '''
## 2. Selección de la variable: {tipo}

{seleccion_texto}

```{{r seleccion}}
{seleccion_codigo}
```

## 3. Conteo

{conteo_texto}

```{{r conteo}}
{construir}
y                                                      # valor de X en cada {unidad}
table(y)                                               # conteo de cada valor: con esto se forma la TDF
```

## 4. Tabla de distribución de frecuencias

```{{r tdf}}
Fo <- as.vector(table(factor(y, levels = 0:max(y))))   # ni: cuántas veces salió 0, 1, 2, ...
hi <- round(Fo / sum(Fo) * 100, 4)                     # frecuencia relativa (%), 4 decimales
hi[which.max(Fo)] <- round(hi[which.max(Fo)] + 100 - sum(hi), 4)   # el decimal que sobre o falte, a la clase mayor: suma 100
TDF <- data.frame(X = as.character(0:max(y)), ni = Fo, hi = hi)
TDF_suma <- rbind(TDF, data.frame(X = "TOTAL", ni = sum(Fo), hi = sum(hi)))
colnames(TDF_suma) <- c("{nombre_x}", "ni", "hi(%)")

{gt_tdf}
```

## 5. Diagrama de barras: hi% (local)

```{{r barras, fig.width = 8, fig.height = 5}}
barplot(hi,
        names.arg = 0:max(y),
        main = "Gráfica N°1: Distribución porcentual de\\n{titulo_grafica}",
        xlab = "{eje}",
        ylab = "Porcentaje (%)",
        col = "#86b6ef",
        ylim = c(0, max(hi) * 1.15),                   # local: la escala llega al máximo de hi
        las = 1,
        cex.names = 0.8)
```

## 6. Conjetura del modelo

{conjetura}

## 7. Parámetros

```{{r parametros}}
{param}
```

{param_texto}

## 8. Realidad y modelo

Se compara lo que pasó en la muestra (frecuencia observada, Fo) con lo que el modelo espera (Fe = P(X = x) · número de
{unidades}). Para el chi-cuadrado cada clase debe esperar al menos 5 casos: los valores altos se juntan en una clase
«o más».

```{{r realidad, fig.width = 8, fig.height = 5}}
valores <- 0:max(y)
P <- {p_puntual}                                       # probabilidad de cada valor según el modelo
P[length(P)] <- {p_cola}                               # el último valor acumula la cola ("o más")
Fe <- P * length(y)                                    # frecuencia esperada
corte <- max(which(Fe >= 5))
Fo2 <- c(Fo[1:(corte - 1)], sum(Fo[corte:length(Fo)]))
Fe2 <- c(Fe[1:(corte - 1)], sum(Fe[corte:length(Fe)]))
clase <- c(0:(corte - 2), if (corte < length(Fo)) paste0(corte - 1, " o más") else corte - 1)
realidad <- data.frame(clase, Fo = Fo2, Fe = round(Fe2, 2))
colnames(realidad) <- c("{nombre_x}", "Observada (Fo)", "Esperada (Fe)")

{gt_realidad}

barplot(rbind(Fo2, Fe2), beside = TRUE, names.arg = clase, col = c("#86b6ef", "#d95926"), border = "white", las = 1,
        ylim = c(0, max(Fo2, Fe2) * 1.2),
        main = "Gráfica N°2: Realidad (Fo) y modelo {modelo} (Fe)", xlab = "{eje}", ylab = "Cantidad")
legend("topright", c("realidad (Fo)", "modelo (Fe)"), fill = c("#86b6ef", "#d95926"), bty = "n")
```

## 9. Tests

**Test de Pearson**: correlación entre lo observado y lo esperado (cerca de 100 % = el modelo copia a la realidad).
**Test de chi-cuadrado**: si χ² es menor que el umbral (95 % de confianza), se acepta el modelo.

```{{r tests, fig.width = 6, fig.height = 5}}
lim <- range(0, Fo2 / sum(Fo2) * 100, Fe2 / sum(Fo2) * 100)   # mismos ejes en x e y
plot(Fo2 / sum(Fo2) * 100, Fe2 / sum(Fo2) * 100, pch = 19, col = "#3987e5", las = 1, xlim = lim, ylim = lim,
     main = "Gráfica N°3: Frecuencia observada vs esperada", xlab = "Observada (%)", ylab = "Esperada (%)")
abline(a = 0, b = 1, col = "#d95926", lwd = 2)

pearson <- if (sd(Fe2) > 0) cor(Fo2, Fe2) * 100 else NA   # si el modelo espera lo mismo en todas las clases, no hay correlación
gl <- length(Fo2) - 1                                  # grados de libertad
x2 <- sum((Fo2 - Fe2)^2 / Fe2)                         # chi-cuadrado
umbral <- qchisq(0.95, gl)                             # valor crítico al 95 %
resultado <- ifelse(x2 < umbral, "se acepta el modelo", "se rechaza el modelo")
tests <- data.frame(Variable = "{variable_y}", Pearson = round(pearson, 2), Chi_cuadrado = round(x2, 2),
                    Umbral = round(umbral, 2), Resultado = resultado)

{gt_tests}
```

El chi-cuadrado (`r f(x2, 2)`) es `r ifelse(x2 < umbral, "menor", "mayor")` que el umbral (`r f(umbral, 2)`):
`r resultado`. `r if (is.na(pearson)) "La correlación de Pearson no se puede calcular: el modelo espera la misma frecuencia en todas las clases." else paste0("La correlación entre lo observado y lo esperado es de ", f(pearson, 1), " %.")`

## 10. Calcular probabilidades

**{pregunta1}**

```{{r prob1, fig.width = 8, fig.height = 4.5}}
p1 <- {p1}
p1 * 100                                               # en %
vp <- 0:{max_vp}                                       # valores que se dibujan
Pp <- {p_grafica}
barplot(Pp * 100, names.arg = vp, las = 1, border = "white", col = ifelse(vp {marca1}, "#d95926", "gray75"),
        ylim = c(0, max(Pp * 100) * 1.25),                # espacio arriba para el rótulo
        main = "Gráfica N°4: {titulo_p1}", xlab = "{eje}", ylab = "Probabilidad (%)")
legend("topright", paste0("P = ", round(p1 * 100, 2), " %"), bty = "n", cex = 1.1)
```

**{pregunta2}**

```{{r prob2}}
{p2}
```
{lgn}
## 11. Indicadores

En inferencial los indicadores salen del modelo: la **esperanza** E(X) (el promedio que se espera a la larga) y la
**varianza** V(X). Se comparan con la media y la varianza de la muestra.

```{{r indicadores}}
{indicadores}
indicadores <- data.frame(Indicador = c("Esperanza E(X)", "Varianza V(X)", "Desviación estándar"),
                          Formula = c("{formula_e}", "{formula_v}", "raíz de V(X)"),
                          Modelo = round(c(EX, VX, sqrt(VX)), 4),
                          Muestra = round(c(mean(y), var(y), sd(y)), 4))

{gt_indicadores}
```

{ic_parte}
## 12. Conclusión

{conclusion} El modelo pasa los tests (chi-cuadrado `r f(x2, 2)` < umbral `r f(umbral, 2)`; `r if (is.na(pearson)) "Pearson no aplica" else paste0("Pearson ", f(pearson, 1), " %")`) y su esperanza es E(X) = `r f(EX, 2)`, frente a una media de `r f(mean(y), 2)` en la
muestra. {conclusion_ic}
'''

IC_PARTE_PROPORCION = '''{ic_texto}

```{{r ic}}
{ic}
```

**Comprobación con el marco muestral.** En el dataset completo (el marco del que se sorteó la muestra) la proporción sí se
puede calcular: ¿el intervalo de la muestra la contiene?

```{{r comprobacion}}
if (!file.exists("data/earthchem_limpio.csv.gz")) {{
  download.file("{url}data/earthchem_limpio.csv.gz", "data/earthchem_limpio.csv.gz", mode = "wb")
}}
dataset <- read.csv(gzfile("data/earthchem_limpio.csv.gz", encoding = "UTF-8"), check.names = FALSE)
todos <- as.character(dataset[["{col}"]])
todos <- todos[!is.na(todos) & todos != ""]
p_marco <- mean(todos == "{categoria}")
c(proporcion_marco = p_marco, dentro_del_intervalo = p_marco >= IC[["inferior"]] & p_marco <= IC[["superior"]])
```

'''

CONCLUSION_IC_PROPORCION = ('Con el 95 % de confianza, la proporción de {exito_texto} está entre `r f(IC[["inferior"]] * 100, 2)` % y '
    '`r f(IC[["superior"]] * 100, 2)` %, y la del marco muestral (`r f(p_marco * 100, 2)` %) '
    '`r ifelse(p_marco >= IC[["inferior"]] & p_marco <= IC[["superior"]], "cae dentro", "queda fuera")` del intervalo.')

SELECCION_SUFIJO = ('\ntable(x)                                               # categorías de la variable en la muestra\n'
    'exito <- x == "{exito_cat}"                            # TRUE = {exito_texto}\n'
    'c(casos = length(x), exitos = sum(exito), proporcion = mean(exito))')

IC_PROPORCION = '''p_m <- mean(exito)                                     # proporción en la muestra
z <- qnorm(0.975)
E <- z * sqrt(p_m * (1 - p_m) / length(exito))         # error máximo de estimación
IC <- c(inferior = p_m - E, proporcion = p_m, superior = p_m + E)
round(IC * 100, 2)                                     # en %'''

LGN = '''
**Probabilidad clásica y ley de los grandes números.** Si se recorre la muestra en el orden del sorteo, la proporción
de éxitos acumulada se estabiliza a medida que crece el número de casos: se acerca a la probabilidad del marco.

```{r lgn, fig.width = 8, fig.height = 4.5}
frecuencia <- cumsum(exito) / seq_along(exito)         # proporción acumulada después de cada caso
plot(frecuencia, type = "l", col = "#3987e5", lwd = 2, las = 1, ylim = c(0, 0.6),
     main = "Gráfica N° 2: Ley de los grandes números", xlab = "Número de casos", ylab = "Proporción de éxitos")
abline(h = mean(exito), col = "#d95926", lwd = 2, lty = 2)
legend("topright", c("proporción acumulada", "proporción final de la muestra"), col = c("#3987e5", "#d95926"),
       lty = c(1, 2), lwd = 2, bty = "n")
```
'''

ALTERACION = ('x <- muestra[["Alteration Grade"]]                   # grado de alteración, guardado como código 0-5\n'
              'x <- x[!is.na(x)]                                      # quita vacíos (en el orden del sorteo)\n'
              'x <- as.character(factor(x, levels = 0:5,              # códigos -> nombres en español\n'
              '                         labels = c("fresca", "leve", "moderada", "extensa", "casi total", "total")))')
CLASE_SIO2 = ('x <- as.character(muestra[["SiO2 Class"]])\n'
              'x <- x[!is.na(x) & x != ""]                            # quita vacíos (en el orden del sorteo)\n'
              'x <- recode(x, "ultrabasica" = "ultrabásica", "basica" = "básica",   # nombres en español\n'
              '            "intermedia" = "intermedia", "acida" = "ácida")')

LOTES = ("lote <- {n}                                            # porciones de roca por lote\n"
         "B <- floor(length(exito) / lote)                       # número de lotes\n"
         "grupo <- rep(1:B, each = lote)                         # a qué lote va cada porción de roca\n"
         "y <- as.vector(tapply(exito[1:(B * lote)], grupo, sum))  # X = éxitos en cada lote")

DISCRETAS = [
    dict(nombre="inf_01_binomial_ambiente", col="Alteration Grade", categoria="0", tipo="ordinal", modelo="binomial",
         titulo="Inferencia de una variable ordinal (grado de alteración): modelo binomial",
         exito_cat="fresca", exito_texto="porciones de roca frescas",
         seleccion_texto="Variable **ordinal**: grado de alteración (fresca < leve < moderada < extensa < casi total < total). "
                         "Cada porción de roca es un ensayo con dos resultados: está **fresca** (éxito) o no.",
         seleccion=ALTERACION, unidad="lote", unidades="lotes",
         conteo_texto="La muestra se reparte, en el orden del sorteo, en lotes de 5 porciones de roca y se cuenta cuántas "
                      "frescas hay en cada lote. Ese conteo es la variable aleatoria **X** (discreta, de 0 a 5).",
         construir=LOTES.format(n=5), nombre_x="X (frescas en el lote)",
         variable_y="X = porciones de roca frescas en un lote de 5", titulo_grafica="porciones de roca frescas en lotes de 5",
         eje="Porciones de roca frescas en el lote",
         conjetura="**Apariencia:** la gráfica empieza baja en 0, sube hasta un máximo en 3 y vuelve a bajar en 5, casi "
                   "simétrica alrededor de 2,5. **Cuándo se aplica:** X cuenta los éxitos en un número fijo de ensayos (n = 5) "
                   "independientes y con la misma probabilidad p. Por las dos cosas se conjetura el **modelo binomial**.",
         param="n_ensayos <- lote                                     # ensayos por lote\n"
               "p <- mean(y) / n_ensayos                               # probabilidad de éxito estimada\n"
               "c(n = n_ensayos, p = p)",
         param_texto="El modelo binomial tiene dos parámetros: n, el número de ensayos (5), y p, la probabilidad de que una "
                     "porción de roca esté fresca, que se estima con la proporción de la muestra.",
         p_puntual="dbinom(valores, n_ensayos, p)", p_cola="1 - pbinom(max(y) - 1, n_ensayos, p)", max_vp=5,
         pregunta1="En un lote de 5 porciones de roca tomadas al azar, ¿cuál es la probabilidad de que 4 o más estén frescas?",
         p1="1 - pbinom(3, n_ensayos, p)", marca1=">= 4", titulo_p1="P(X ≥ 4) en un lote de 5",
         pregunta2="Si se revisan 50 lotes de 5, ¿en cuántos no habría ninguna porción de roca fresca?",
         p2="p0 <- dbinom(0, n_ensayos, p)\nc(probabilidad = p0 * 100, lotes_esperados_de_50 = p0 * 50)",
         indicadores="EX <- n_ensayos * p                                   # esperanza del modelo binomial\n"
                     "VX <- n_ensayos * p * (1 - p)                         # varianza del modelo binomial",
         formula_e="n · p", formula_v="n · p · (1 − p)",
         ic_texto="Intervalo de confianza del 95 % para la **proporción poblacional** de porciones de roca frescas (la p del "
                  "modelo), con la aproximación normal: p ± z·√(p(1 − p)/n).",
         parametros='paste0("n = 5; p = ", round(p, 3))',
         conclusion="El número de porciones de roca frescas en un lote de 5 sigue un **modelo binomial** con n = 5 y "
                    "p = `r f(p, 3)`."),
    dict(nombre="inf_02_geometrica_ultrabasica", col="SiO2 Class", categoria="ultrabasica", tipo="ordinal", modelo="geométrico",
         titulo="Inferencia de una variable ordinal (clase según SiO2): modelo geométrico",
         exito_cat="ultrabásica", exito_texto="rocas ultrabásicas",
         seleccion_texto="Variable **ordinal**: clase según SiO2 (ultrabásica < básica < intermedia < ácida). El éxito es "
                         "encontrar una roca **ultrabásica**.",
         seleccion=CLASE_SIO2, unidad="búsqueda", unidades="búsquedas",
         conteo_texto="Se recorren las porciones de roca en el orden del sorteo y se cuenta cuántas **no** son ultrabásicas "
                      "antes de encontrar una. Ese número de fracasos es la variable aleatoria **X** (discreta: 0, 1, 2, …).",
         construir="posicion <- which(exito)                               # dónde aparece cada ultrabásica\n"
                   "y <- diff(c(0, posicion)) - 1                          # X = fracasos antes de cada éxito",
         nombre_x="X (fracasos antes del éxito)",
         variable_y="X = porciones de roca antes de la primera ultrabásica", titulo_grafica="porciones de roca revisadas antes de una ultrabásica",
         eje="Porciones de roca antes de la primera ultrabásica",
         conjetura="**Apariencia:** la gráfica empieza alta en 0 y baja poco a poco: cada valor es menos probable que el "
                   "anterior y no es simétrica. **Cuándo se aplica:** X cuenta los fracasos antes del primer éxito, en "
                   "ensayos independientes con la misma probabilidad p. Por las dos cosas se conjetura el **modelo geométrico**.",
         param="p <- 1 / (mean(y) + 1)                                 # probabilidad de éxito estimada\np",
         param_texto="El modelo geométrico tiene un solo parámetro: p, la probabilidad de que una porción de roca sea "
                     "ultrabásica. Se estima como 1 / (media de X + 1).",
         p_puntual="dgeom(valores, p)", p_cola="1 - pgeom(max(y) - 1, p)", max_vp=15,
         pregunta1="¿Cuál es la probabilidad de encontrar la primera roca ultrabásica antes de revisar 5 porciones de roca (X ≤ 4)?",
         p1="pgeom(4, p)", marca1="<= 4", titulo_p1="P(X ≤ 4)",
         pregunta2="En promedio, ¿cuántas porciones de roca hay que revisar para encontrar una ultrabásica?",
         p2="c(fracasos_esperados = (1 - p) / p, porciones_a_revisar = 1 / p)",
         indicadores="EX <- (1 - p) / p                                     # esperanza del modelo geométrico\n"
                     "VX <- (1 - p) / p^2                                   # varianza del modelo geométrico",
         formula_e="(1 − p) / p", formula_v="(1 − p) / p²",
         ic_texto="Intervalo de confianza del 95 % para la **proporción poblacional** de rocas ultrabásicas (la p del "
                  "modelo), con la aproximación normal: p ± z·√(p(1 − p)/n).",
         parametros='paste0("p = ", round(p, 3))',
         conclusion="El número de porciones de roca antes de encontrar una ultrabásica sigue un **modelo geométrico** con "
                    "p = `r f(p, 3)`: en promedio hay que revisar `r f(1 / p, 1)` porciones de roca."),
    dict(nombre="inf_03_poisson_intermedias", col="SiO2 Class", categoria="intermedia", tipo="ordinal", modelo="Poisson",
         titulo="Inferencia de una variable ordinal (clase según SiO2): modelo de Poisson",
         exito_cat="intermedia", exito_texto="rocas intermedias",
         seleccion_texto="Variable **ordinal**: clase según SiO2 (ultrabásica < básica < intermedia < ácida). Se cuenta un "
                         "evento poco frecuente: que la porción de roca sea **intermedia** (52 a 63 % de SiO2).",
         seleccion=CLASE_SIO2, unidad="lote", unidades="lotes",
         conteo_texto="La muestra se reparte, en el orden del sorteo, en lotes de 10 porciones de roca y se cuenta cuántas "
                      "intermedias hay en cada lote. Ese conteo es la variable aleatoria **X** (discreta: 0, 1, 2, …). "
                      "Antes se probó con N Analytes (número de analitos) y **no sirvió**: su varianza (122) es once veces su "
                      "media (10,8) y el modelo de Poisson exige que sean parecidas.",
         construir=LOTES.format(n=10) + "\nc(media = mean(y), varianza = var(y))                  # en Poisson deben ser parecidas",
         nombre_x="X (intermedias en el lote)",
         variable_y="X = rocas intermedias en un lote de 10", titulo_grafica="rocas intermedias en lotes de 10",
         eje="Rocas intermedias en el lote",
         conjetura="**Apariencia:** la gráfica tiene su máximo en 1 (cerca del promedio de 1,5 por lote) y baja hacia los "
                   "valores altos con una cola larga a la derecha: no es simétrica. **Cuándo se aplica:** X cuenta las veces que ocurre un evento poco frecuente en un lote, y su "
                   "media y su varianza son parecidas. Por las dos cosas se conjetura el **modelo de Poisson**.",
         param="lambda <- mean(y)                                     # promedio de intermedias por lote\nlambda",
         param_texto="El modelo de Poisson tiene un solo parámetro: λ, el promedio de rocas intermedias por lote, que se "
                     "estima con la media de X.",
         p_puntual="dpois(valores, lambda)", p_cola="1 - ppois(max(y) - 1, lambda)", max_vp=6,
         pregunta1="En un lote de 10 porciones de roca, ¿cuál es la probabilidad de que no haya ninguna roca intermedia?",
         p1="dpois(0, lambda)", marca1="== 0", titulo_p1="P(X = 0) en un lote de 10",
         pregunta2="En 50 lotes de 10 porciones de roca, ¿en cuántos habría 3 o más rocas intermedias?",
         p2="p3 <- 1 - ppois(2, lambda)\nc(probabilidad = p3 * 100, lotes_esperados_de_50 = p3 * 50)",
         indicadores="EX <- lambda                                          # esperanza del modelo de Poisson\n"
                     "VX <- lambda                                          # en Poisson la varianza es igual a la esperanza",
         formula_e="λ", formula_v="λ",
         ic_texto="Intervalo de confianza del 95 % para la **proporción poblacional** de rocas intermedias (λ / 10), con "
                  "la aproximación normal.",
         parametros='paste0("lambda = ", round(lambda, 3))',
         conclusion="El número de rocas intermedias en un lote de 10 porciones de roca sigue un **modelo de Poisson** con "
                    "λ = `r f(lambda, 2)`."),
]


IC_UNIFORME = """Intervalo de confianza del 95 % para la **media poblacional** de X (el modelo dice 4,5), con la
aproximación normal: media ± z·s/√n.

```{r ic}
z <- qnorm(0.975)
E <- z * sd(y) / sqrt(length(y))                       # error máximo de estimación
IC <- c(inferior = mean(y) - E, media = mean(y), superior = mean(y) + E)
round(IC, 2)
```

**Comprobación con el marco muestral.** En el dataset completo la media de X sí se puede calcular: ¿el intervalo de la
muestra la contiene?

```{r comprobacion}
if (!file.exists("data/earthchem_limpio.csv.gz")) {
  download.file("URLAQUIdata/earthchem_limpio.csv.gz", "data/earthchem_limpio.csv.gz", mode = "wb")
}
dataset <- read.csv(gzfile("data/earthchem_limpio.csv.gz", encoding = "UTF-8"), check.names = FALSE)
todos <- dataset[["SiO2 (wt%)"]]
todos <- round(todos[!is.na(todos)] * 10) %% 10
media_marco <- mean(todos)
c(media_marco = media_marco, dentro_del_intervalo = media_marco >= IC[["inferior"]] & media_marco <= IC[["superior"]])
```
""".replace("URLAQUI", URL)

DISCRETAS += [
    dict(nombre="inf_08_bernoulli_fresca", col="Alteration Grade", categoria="0", tipo="ordinal", modelo="Bernoulli",
         titulo="Inferencia de una variable ordinal (grado de alteración): modelo de Bernoulli",
         exito_cat="fresca", exito_texto="porciones de roca frescas",
         seleccion_texto="Variable **ordinal**: grado de alteración (fresca < leve < moderada < extensa < casi total < total). "
                         "Se toma **una** porción de roca y se mira un solo resultado: está **fresca** (éxito) o no.",
         seleccion=ALTERACION, unidad="porción de roca", unidades="porciones de roca",
         conteo_texto="Cada porción de roca es un ensayo: **X = 1** si está fresca y **X = 0** si no. Es la variable más "
                      "simple posible (discreta, con dos valores); el modelo binomial es la suma de varias de estas.",
         construir="y <- as.integer(exito)                                 # X = 1 si está fresca, 0 si no",
         nombre_x="X (1 = fresca)",
         variable_y="X = 1 si la porción de roca está fresca", titulo_grafica="X = 1 si la porción de roca está fresca",
         eje="X (0 = alterada, 1 = fresca)",
         conjetura="**Apariencia:** la gráfica tiene solo dos barras, en 0 y en 1, de altura parecida. **Cuándo se aplica:** "
                   "un solo ensayo con dos resultados posibles (éxito o fracaso). Por las dos cosas se conjetura el "
                   "**modelo de Bernoulli**.",
         param="p <- mean(y)                                          # probabilidad de éxito: proporción de frescas\np",
         param_texto="El modelo de Bernoulli tiene un solo parámetro: p, la probabilidad de que la porción de roca esté "
                     "fresca, que se estima con la proporción de la muestra. Como p sale de la misma muestra, el modelo "
                     "reproduce exactamente las dos frecuencias (en el test, χ² = 0): la prueba de verdad es el intervalo de "
                     "confianza del paso 11, que se compara con el dataset completo.",
         p_puntual="dbinom(valores, 1, p)", p_cola="1 - pbinom(max(y) - 1, 1, p)", max_vp=1,
         pregunta1="Si se toma una porción de roca al azar, ¿cuál es la probabilidad de que esté fresca?",
         p1="dbinom(1, 1, p)", marca1="== 1", titulo_p1="P(X = 1)",
         pregunta2="¿Y la probabilidad de que tenga algún grado de alteración (X = 0)?",
         p2="c(alterada = dbinom(0, 1, p) * 100)                    # en %",
         indicadores="EX <- p                                               # esperanza del modelo de Bernoulli\n"
                     "VX <- p * (1 - p)                                     # varianza del modelo de Bernoulli",
         formula_e="p", formula_v="p · (1 − p)",
         ic_texto="Intervalo de confianza del 95 % para la **proporción poblacional** de porciones de roca frescas (la p del "
                  "modelo), con la aproximación normal: p ± z·√(p(1 − p)/n).",
         parametros='paste0("p = ", round(p, 3))',
         conclusion="Que una porción de roca esté fresca sigue un **modelo de Bernoulli** con p = `r f(p, 3)`."),
    dict(nombre="inf_09_uniforme_decimas", col="SiO2 (wt%)", categoria="", tipo="discreta", modelo="uniforme",
         titulo="Inferencia de una variable discreta (dígito de las décimas del SiO2): modelo uniforme",
         exito_texto="", seleccion=None,
         seleccion_texto="Variable **discreta**: el dígito de las décimas del SiO2 que reportó el laboratorio (en 48,7 % el "
                         "dígito es 7). Toma los valores 0 a 9. Si nadie redondea, ningún dígito debería salir más que otro.",
         seleccion_codigo='sio2 <- muestra[["SiO2 (wt%)"]]\n'
                          'sio2 <- sio2[!is.na(sio2)]                               # quita vacíos (en el orden del sorteo)\n'
                          'x <- round(sio2 * 10) %% 10                             # dígito de las décimas: 48,7 -> 7\n'
                          'head(data.frame(SiO2 = sio2, decimas = x))\n'
                          'length(x)                                               # porciones de roca con SiO2',
         unidad="porción de roca", unidades="porciones de roca",
         conteo_texto="X = dígito de las décimas del SiO2 de cada porción de roca (0, 1, …, 9). Se cuenta cuántas veces salió "
                      "cada dígito.",
         construir="y <- x                                                 # X = dígito de las décimas",
         nombre_x="X (dígito de las décimas)",
         variable_y="X = dígito de las décimas del SiO2", titulo_grafica="dígitos de las décimas del SiO2",
         eje="Dígito de las décimas del SiO2",
         conjetura="**Apariencia:** la gráfica es casi plana: los diez dígitos salen con alturas parecidas, alrededor del "
                   "10 %. **Cuándo se aplica:** todos los valores posibles tienen la misma probabilidad. Por las dos cosas "
                   "se conjetura el **modelo uniforme discreto**.",
         param="a <- 0; b <- 9                                         # valores mínimo y máximo posibles\n"
               "k <- b - a + 1                                         # cantidad de valores posibles\n"
               "c(a = a, b = b, k = k, P = 1 / k)",
         param_texto="El modelo uniforme discreto queda definido por los valores mínimo (a = 0) y máximo (b = 9): cada uno "
                     "de los k = 10 valores tiene probabilidad 1 / k = 0,1. No se estima nada con la muestra.",
         p_puntual="rep(1 / k, length(valores))", p_cola="1 / k", max_vp=9,
         pregunta1="¿Cuál es la probabilidad de que el dígito de las décimas sea 5 o más?",
         p1="5 / k", marca1=">= 5", titulo_p1="P(X ≥ 5)",
         pregunta2="De 100 análisis de SiO2, ¿en cuántos se espera que las décimas terminen en 0?",
         p2="c(probabilidad = 1 / k * 100, analisis_esperados_de_100 = 100 / k)",
         indicadores="EX <- (a + b) / 2                                     # esperanza del modelo uniforme\n"
                     "VX <- (k^2 - 1) / 12                                  # varianza del modelo uniforme",
         formula_e="(a + b) / 2", formula_v="(k² − 1) / 12",
         ic_parte=IC_UNIFORME,
         conclusion_ic='Con el 95 % de confianza, la media de X está entre `r f(IC[["inferior"]], 2)` y '
                       '`r f(IC[["superior"]], 2)`, y la del marco muestral (`r f(media_marco, 2)`) '
                       '`r ifelse(media_marco >= IC[["inferior"]] & media_marco <= IC[["superior"]], "cae dentro", "queda fuera")` '
                       'del intervalo: los laboratorios no prefieren ningún dígito al reportar el SiO2.',
         guardar=dict(ic_texto='paste0("[", round(IC[["inferior"]], 2), " ; ", round(IC[["superior"]], 2), "]")',
                      real="round(media_marco, 2)"),
         parametros='"a = 0; b = 9"',
         conclusion="El dígito de las décimas del SiO2 sigue un **modelo uniforme discreto** entre 0 y 9: cada dígito "
                    "tiene probabilidad 0,1."),
]

LGN5 = LGN.replace("Gráfica N° 2: Ley de los grandes números", "Gráfica N°5: Ley de los grandes números").replace("ylim = c(0, 0.6)", "ylim = c(0, 1)")


def discreta(c):
    from rpubs import gt
    tablas = dict(gt_tdf=gt("TDF_suma", 1, f"Distribución de {c['variable_y']}"),
                  gt_realidad=gt("realidad", 2, "Frecuencias observadas y esperadas"),
                  gt_tests=gt("tests", 3, "Pruebas de bondad de ajuste"),
                  gt_indicadores=gt("indicadores", 4, f"Indicadores del modelo {c['modelo']} y de la muestra"))
    partes = dict(
        seleccion_codigo=c.get("seleccion_codigo") or c["seleccion"] + SELECCION_SUFIJO.format(**c),
        ic_parte=c.get("ic_parte") or IC_PARTE_PROPORCION.format(ic_texto=c["ic_texto"], ic=IC_PROPORCION, url=URL,
                                                                  col=c["col"], categoria=c["categoria"]),
        conclusion_ic=c.get("conclusion_ic") or CONCLUSION_IC_PROPORCION.format(**c))
    cuerpo = DISCRETA.format(**{**c, **partes}, **tablas, url=URL, p_grafica=c["p_puntual"].replace("valores", "vp"),
                             lgn=LGN5 if c["modelo"] == "binomial" else "")
    guardar = c.get("guardar", dict(ic_texto='paste0("[", round(IC[["inferior"]] * 100, 2), " % ; ", round(IC[["superior"]] * 100, 2), " %]")',
                                    real="round(p_marco * 100, 2)"))
    return (CABECERA_DISCRETA.format(titulo=c["titulo"], autores=AUTORES, url=URL) + cuerpo
            + GUARDAR.format(nombre=c["nombre"], etiqueta=c["variable_y"], tipo="discreta", modelo=c["modelo"],
                             parametros=c["parametros"], n_resumen="length(y)", **guardar))


def main():
    for d in (RMD, HTML, IMG, RESUMEN):
        d.mkdir(parents=True, exist_ok=True)
    docs = {c["nombre"]: discreta(c) for c in DISCRETAS} | {c["nombre"]: continua(c) for c in CONTINUAS}
    for nombre, texto in docs.items():
        (RMD / f"{nombre}.Rmd").write_text(texto, encoding="utf-8")
    solo = sys.argv[1:] or list(docs)
    # clean = FALSE deja las figuras en docs/rpubs/<nombre>_files/: se copian a docs/img/inferencial/
    codigo = ("for (f in commandArgs(TRUE)) rmarkdown::render(file.path('R/inferencial', paste0(f, '.Rmd')), "
              "output_dir = 'docs/rpubs', knit_root_dir = getwd(), quiet = TRUE, envir = new.env(), clean = FALSE)")
    script = RMD / "_render.R"
    script.write_text(codigo, encoding="utf-8")
    try:
        for i in range(0, len(solo), 3):   # de a 3: con muchos seguidos R se cae (segfault)
            subprocess.run([RSCRIPT, str(script), *solo[i:i + 3]], cwd=RAIZ, check=True)
    finally:
        script.unlink()
    for nombre in solo:
        figuras = HTML / f"{nombre}_files" / "figure-html"
        for png in figuras.glob("*.png"):
            shutil.copy(png, IMG / f"{nombre}-{png.name.replace('-1.png', '.png')}")
        shutil.rmtree(HTML / f"{nombre}_files", ignore_errors=True)
        for resto in [*RMD.glob(f"{nombre}.*"), *HTML.glob(f"{nombre}.*")]:
            if resto.suffix not in (".Rmd", ".html"):
                resto.unlink()
    filas = []
    for archivo in sorted(RESUMEN.glob("*.csv")):
        filas += list(csv.DictReader(archivo.read_text(encoding="utf-8").splitlines()))
    (RAIZ / "docs" / "data" / "inferencial.json").write_text(json.dumps(filas, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(solo)} documentos -> {HTML}; figuras -> {IMG}")


if __name__ == "__main__":
    main()

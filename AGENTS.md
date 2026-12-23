# AGENTS.md — Geoquímica de rocas: estadística y machine learning

Guía para cualquier agente (Claude Code, Codex, Gemini/Antigravity) que trabaje en este repo.
Leela entera antes de tocar datos o código.

## Qué es el proyecto

Proyecto semestral de la asignatura **Estadística y Probabilidades** (FIGEMPA, Universidad Central del
Ecuador; docente Dr. Christian Mejía E.; paralelo Geología–Minas) sobre composiciones químicas de roca total
(elementos mayores, trazas y tierras raras) de la base **EarthChem / PetDB**.

Equipo (Ingeniería en Minas): Cristoffer Joel Rumiguano Chariguaman, Ana Gabriela Fernández Chuquimarca,
Evelyn Maritza Bustamante Armijos, Jessica Jaqueline Haro Simba, Jhonattan Sebastián Ligña Hernández.

### El curso manda la estructura

Plan del curso: https://cimejia.github.io/proyectos-estadistica/Plan_20_Lecciones_Estadistica.html
Galería de proyectos modelo: https://cimejia.github.io/proyectos-estadistica/ (ver los de Minas, p. ej.
"Geoquímica de minerales críticos"). Cada lección suma una sección a la web, en este orden:

Introducción → Planteamiento del problema → Mapa de ubicación → Objetivos →
Estadística descriptiva (población, individuo, muestra, tabla de variables, TDF, gráficas, tabla de indicadores) →
Estadística inferencial (modelos binomial, geométrico, Poisson, normal, log-normal, exponencial; IC) →
Regresión (lineal, exponencial, polinómica, potencial, logarítmica, múltiple) → Machine Learning (red neuronal).

| Lección | Tema | Evidencia que va a la web |
|---|---|---|
| L2 | Población, individuo, muestra | definición textual y simbólica (hecha) |
| L3 | Muestreo probabilístico + QGIS | mapa de ubicación en QGIS y Python (hecho); muestreo aleatorio, sistemático y estratificado en `R/04_muestreo.R` + `docs/informe_muestreo.pdf` (hecho; n = 1 061, estratos = `Tectonic Group`; la Unidad 2 usa la **aleatoria simple**, con la base como marco muestral) |
| L4 | Variable y escalas de medición | tabla de variables con el formato que pidió el docente (11/11/2026, tomado del proyecto modelo geoquimicaglobal): N°, nombre, **nombre corto**, nombre en español, descripción que **no repite el nombre**, tipo, subtipo, **un solo dominio**, rango observado, instrumento, unidad, escala, **variable de interés (SI/NO)** y **variable de individuo** (hecha) |
| L5 | TDF cualitativas, discretas, continuas | TDF + histograma, ojiva, barras en R (hecho, `/descriptiva/`) |
| L6 | Indicadores | indicadores, boxplots y error de agrupación en R (hecho para SiO2, MgO, Cr; ampliar a más variables) |
| L7 | Exposición etapa I | sitio con descriptiva completa |
| L8–L12 | Inferencial | `/inferencial/` + `R/inferencial/*.Rmd` (scripts/inferencial.py): binomial (nominal), geométrico (ordinal), Poisson (discreta), normal, log-normal y exponencial (continuas, en basaltos) y beta (Mg# de basaltos), chi-cuadrado, Pearson Fo–Fe, probabilidades, IC comprobados con la base completa, LGN y TLC (hecho) |
| L13–L17 | Regresión y series | `/regresion/` + `R/regresion/*.Rmd` (scripts/regresion.py): lineal La–Ce, potencial Zr–Hf, exponencial SiO2–MgO, logarítmica MgO–SiO2, polinómica MgO–CaO, múltiple Nd~La+Sm (VIF, dummy, matricial), logística (¿arco?), serie de tiempo de análisis por año, PCA y k-means (hecho) |
| L18–L20 | Machine learning | `/ml/` + `notebooks/*.ipynb` (scripts/notebooks.py, Keras + Optuna como el proyecto modelo): regresión de log10(Ni) con óxidos mayores y clasificación del ambiente tectónico de rocas volcánicas |

El docente demuestra en R/RStudio, QGIS y Python/Colab. **La estadística se entrega en R** (exigencia del docente):
la carpeta `R/` sigue la estructura de sus plantillas (TDF con Li, Ls, MC, ni, hi, Ni/Hi ascendentes y descendentes;
histograma con `barplot(space = 0)`, polígono, ojiva, boxplot; `e1071` para asimetría y curtosis). Python queda
para limpieza, mapa y web.

## Enlaces del proyecto

- Web: https://crisrumiguano-art.github.io/geoquimica-earthchem-ml/
- Repo: https://github.com/crisrumiguano-art/geoquimica-earthchem-ml
- Base en Google Sheets que el equipo subió para revisarla en Excel: https://docs.google.com/spreadsheets/d/1i8tvb2M3Sn-HuON0TFsDOkX02NfImvWHGwTLIBfBLwc/edit?usp=sharing
  (copia de trabajo del equipo; la fuente de verdad es `data/earthchem_limpio.csv.gz`).
- Formatos del docente: plan del curso https://cimejia.github.io/proyectos-estadistica/Plan_20_Lecciones_Estadistica.html · galería de proyectos modelo https://cimejia.github.io/proyectos-estadistica/

## Requisitos del curso y cómo se cumplen

| Requisito | Estado |
|---|---|
| ≥ 10 000 filas | 159 760 filas (cada fila = un análisis de una muestra) |
| ≥ 30 columnas | 75 columnas |
| Variables nominales | `Sample Name` y `Sample URL` (identificadoras, nominales por pedido del docente), `Sample Type`, `Sample SubType`, `Tectonic Setting`, `Geographic Features`, `Rock Texture`, `Expedition`, `Citation`, `Tectonic Group` (3 grupos + mixto); binaria: `Analyzed Material` |
| Variables ordinales | `SiO2 Class` (ultrabasica < basica < intermedia < acida), `Alteration Grade` (0 fresca … 5 totalmente alterada), `Geologic Age` (período), `Sample Alteration` (texto original) |
| Numéricas discretas | `Publication Year`, `N Analytes` (cuántos analitos se midieron en la muestra) |
| Numéricas continuas | 52 químicas (wt% y ppm), `Latitude`, `Longitude`, elevaciones, edades en Ma |

## Estructura

```
data/raw/earthchem_export_oct13_26_142339.txt   parámetros de la consulta + términos de uso
data/earthchem_limpio.csv.gz                    base limpia (pandas la lee directo)
scripts/limpiar.py                              crudo -> base limpia
scripts/datos_dashboard.py                      base limpia -> docs/data/resumen.json
scripts/informe.py                              informe del proyecto -> docs/informe_proyecto.docx + .pdf (vía Word)
scripts/informe_muestreo.py                     informe de muestreo (L3) -> docs/informe_muestreo.docx + .pdf (después de R/04)
scripts/codigo_r.py                             R/*.R -> docs/data/codigo_r.json (botón «Código R» de cada gráfica; correr tras R)
scripts/tabla_variables.py                      crudo + limpia -> data/tabla_variables.xlsx y docs/data/variables.json
scripts/mapa.py                                 limpia -> data/gis/mapa_ubicacion.gpkg + docs/img/mapa_ubicacion.png
scripts/proyecto_qgis.py                        gpkg -> data/gis/shp/*.shp + mapa_ubicacion.qgz (composiciones A4 y A3) +
                                                docs/img/mapa_qgis.png, docs/mapa_ubicacion_A4.pdf / _A3.pdf y
                                                docs/mapa_qgis_shapefiles.zip (qgz + shp + logo, para el equipo)
data/gis/                                       capas GIS (WGS84) y proyecto QGIS con composición A4
docs/informe_proyecto.docx / .pdf               informe: base de datos, estadística y documentación técnica
R/funciones.R + 01/02/03_*.R                    estadística descriptiva (TDF, gráficas, outliers, indicadores)
R/graficos/NN_*.R                               un script SIMPLE por gráfico (sin funciones propias), generado por
                                                scripts/codigo_r.py desde las plantillas de scripts/codigo_simple.py
R/04_muestreo.R                                 muestreo (L3), simple, sin funciones -> data/muestras/*.csv, Muestreo.xlsx
R/inferencial/*.Rmd, R/regresion/*.Rmd          Unidades 2 y 3 (generados por scripts/inferencial.py y regresion.py);
                                                HTML en docs/rpubs/inf_*.html y reg_*.html, figuras en docs/img/inferencial|regresion
notebooks/*.ipynb                               Unidad 4, Colab (generados y ejecutados por scripts/notebooks.py con
                                                el venv C:/Users/dalem/venv-geoml: TensorFlow + Optuna)
R/rpubs/*.Rmd                                   un R Markdown por variable (formato RPubs del proyecto modelo), generado por
                                                scripts/rpubs.py desde R/graficos/; HTML en docs/rpubs/ (enlazados en la web)
R/05_paso_a_paso.R                              SiO2 y ambiente tectónico SIN funciones propias, estilo plantilla
                                                del docente, línea por línea; al final comprueba que da lo mismo que funciones.R
docs/mapa_ubicacion_A4.pdf / _A3.pdf            mapa QGIS en PDF vectorial para imprimir a escala (100 %, sin ajustar):
                                                A4 1:150 000 000, A3 1:110 000 000 (fijadas en PAPELES de proyecto_qgis.py;
                                                el ancho del marco se calcula; 1:100 M no entra en A3)
R/analisis_agrupacion_outliers.md               por qué y cómo se agrupó y se trataron los outliers
R/salidas/                                      Excel con todas las TDF
docs/index.html, descriptiva/, datos/, equipo/  la web: una página por unidad (HTML + CSS + Plotly, sin build)
docs/assets/                                    estilo.css y app.js compartidos por todas las páginas
docs/data/                                      resumen.json, variables.json y tdf/*.csv (tablas que exporta R)
docs/img/r/                                     gráficas PNG que genera R
docs/img/                                       fotos del equipo, mapas e imágenes generadas con Google Flow
openwiki/                                       documentación explicativa (ver sección OpenWiki)
.claude/skills/                                 skills de agentes: diseño web, openwiki, graphify, gflow-cli
```

```python
import pandas as pd
df = pd.read_csv("data/earthchem_limpio.csv.gz", low_memory=False)
```

## Datos crudos (no están en el repo)

Pesan ~600 MB (GitHub no acepta archivos > 100 MB). Respaldados en Google Drive del usuario:
`G:\Mi unidad\2.- Archivos\Geología\Estadística y probabilidades\TRABAJOS ESTADISTICA\10-26 GDRIVE GEOQUIMICA ROCAS\datos_crudos_earthchem\`. En la PC del usuario, `data/raw/crudos` es una **junction** a esa carpeta
(ignorada por git) y `limpiar.py` / `tabla_variables.py` la usan por defecto (sin argumentos). Las junctions se crean con
PowerShell (`New-Item -ItemType Junction`) desde un .ps1 guardado en UTF-8 **con BOM** (si no, rompe los acentos de la
ruta); los symlinks piden permisos de administrador. Los archivos son:

- `earthchem_export_oct13_26_142339.csv` — 159 760 filas × 2 318 columnas. Cada elemento trae 4
  columnas: valor, `Method`, `Method (comment)`, `Lab`.
- `earthchem_export_oct13_26_142339_sample_metadata.csv` — misma cantidad de filas y **mismo orden**;
  trae ubicación, ambiente tectónico, textura, alteración, edad.

Para regenerar todo, en este orden: `limpiar.py` → `datos_dashboard.py` → `tabla_variables.py` →
`mapa.py` → `proyecto_qgis.py` (con el Python de QGIS) → scripts de `R/` → `informe.py`. Comandos exactos en
[openwiki/workflows/regenerar-y-publicar.md](openwiki/workflows/regenerar-y-publicar.md). Para re-descargar,
la URL de la consulta está en `data/raw/*.txt`.

Material de referencia del curso (plantillas de R de otros años, `BD_LITOGEOQUIMICA.xlsx` con el **formato de la tabla
de variables** en la hoja `Hoja1`, material de QGIS): respaldado en `…\10-26 GDRIVE GEOQUIMICA ROCAS\plantillas_curso_proyecto2\`
y enlazado en el repo como `referencias_curso/` (junction, ignorada por git).

## Decisiones de limpieza (no deshacer sin motivo)

- Se descartan columnas químicas con dato en < 5 % de las filas. Ahí caen los **isótopos**
  (Sr87/Sr86 ~2 700 valores, Nd143/Nd144 ~2 400). Si el análisis los necesita, bajar `MIN_LLENADO`.
- Vacío = "no medido", **nunca cero**. Una celda química que no era un número limpio queda vacía.
- Algunas filas aparecen como varias líneas en `wc -l` porque hay celdas con saltos de línea: contar
  filas siempre con un parser CSV.
- `Alteration Grade`: PetDB usa el texto completo o su inicial (F, S, M, E, A, T). `N` y `N/A` son
  ambiguos y quedan vacíos.
- `SiO2 Class` usa SiO2 tal como viene, sin recalcular a base anhidra.
- Concentraciones negativas (lecturas bajo el límite de detección, ~50 celdas) quedan vacías. Excepción:
  `LOI` puede ser negativa de verdad (la roca gana peso al oxidarse el Fe) y se conserva.
- 5 muestras de la dorsal de Gakkel (Ártico) vienen en PetDB con latitud y longitud invertidas
  (99.85°N, 84.9°E); `lat_lon()` las intercambia cuando |lat| > 90.

## Trampas conocidas de los datos

- **Falta TiO2 (wt%)**: la exportación prácticamente no lo trae (4 valores). Es un mayor clave para
  basaltos; si hace falta, re-exportar desde EarthChem marcándolo.
- Mismo elemento en dos unidades: `Ni/Co/Cu/Zn (wt%)` y `(ppm)`. 1 wt% = 10 000 ppm. No mezclar sin convertir.
- El hierro viene de 4 formas: `FeO`, `Fe2O3`, `FeOT`, `Fe2O3T`. Para comparar, unificar a FeOT
  (FeOT = FeO + 0.8998·Fe2O3).
- Solo ~35 % de las filas tiene los mayores completos: filtrar filas completas por análisis, no imputar a ciegas.
- Datos de miles de papers desde 1932: hay sesgo por publicación y por método analítico.
- `Tectonic Setting` tiene 59 valores, algunos combinados ("FRACTURE ZONE,SPREADING CENTER"). Para ML y
  mapas usar `Tectonic Group` (`GRUPO_TECTONICO` en `limpiar.py`): combinaciones con grupos distintos = "mixto".

## Web (GitHub Pages)

- **Correcciones del docente (14/12/2026, nota 1,1/2; «ya no pueden haber este tipo de errores»):**
  1. **Objetivos** con la estructura del proyecto modelo (geoquimicaglobal.framer.website/introduccion): rótulos
     «General» y «Específicos»; general = «Aplicar métodos estadísticos y machine learning para el análisis estadístico
     de … mediante herramientas computacionales»; específicos con rótulo y verbo, en este orden: «Descripción
     estadística: Conocer…», «Análisis de relaciones entre variables: Deducir…», «Aplicación de modelos de probabilidad:
     Emplear…». Las fotos se quedan (pedido del 21/10).
  2. **Ordinales sin Ni ni Hi**: nominal y ordinal llevan solo ni, hi y TOTAL (las acumuladas son solo de las
     cuantitativas). Se cambió en `codigo_simple.py`, `funciones.R`/`01_cualitativas.R` (CSV de la web), `rpubs.py` y
     `/descriptiva/`; la mediana ordinal se calcula sin acumuladas (`orden[median(as.integer(factor(x, levels = orden)))]`).
  3. **Conclusiones con una sola estructura en todas partes**: la sección 7 de cada RPubs (código visible que calcula las
     cifras + 3 párrafos: categorías/datos/faltantes/moda/menos frecuente · concentración · «Por todo lo anterior…
     beneficioso/perjudicial… porque…»). `rpubs.py` copia esos párrafos a `docs/data/conclusiones_rpubs.json` y
     `/descriptiva/` los muestra bajo cada variable (no hay lecturas escritas a mano). La tabla de `/conclusiones/` y
     la Parte VI del informe (que la lee de ese HTML) usan los mismos veredictos.
  4. **Mapa en grados**: cuadrícula cada 30° rotulada en grados (N/S/E/O) sobre el mapa en EPSG:4087 (la cuadrícula se
     dibuja en el SRC del mapa con paso 30·111 319,49 m; dibujada en EPSG:4326 QGIS repetía los rótulos dentro del mapa).
  5. **Nada de «base» / «base de datos» en el código ni en la tabla de variables**: el objeto R se llama `dataset`, `leer_dataset()`; los rangos dicen «x ∈ dataset». En `regresion.py` el data.frame de la
     regresión múltiple pasó a `tabla`.
  Números de las tablas web: ni con punto de miles siempre (9.389), hi con 4 decimales fijos (16,4630). El informe PDF
  se convierte con `wordcraft-cli convert docs/informe_proyecto.docx docs/informe_proyecto.pdf --update-fields` (no hay Word).
  Tras regenerar: `R/connect_cloud/publicar.R` y reemplazo en RPubs con los ids (los 25 tienen id).

- **Inferencial, clase del 21/12/2026 (pasos del docente para el RPubs de variables ordinales/discretas):**
  0 Librerías · 1 Cargando los datos · 2 Selección de la variable: ordinal/discreta · 3 Conteo (para formar la TDF) ·
  4 TDF (gt, hi 4 decimales, TOTAL) · 5 Diagrama de barras hi% (local, barras verticales) · 6 Conjetura (según la
  apariencia de la gráfica + cuándo se aplica el modelo) · 7 Parámetros · 8 Realidad y modelo (Fo vs Fe) · 9 Tests
  (Pearson y chi-cuadrado) · 10 Calcular probabilidades · 11 Indicadores (versión inferencial: E(X), V(X) del modelo
  frente a la muestra, + IC y comprobación con el marco) · 12 Conclusión. Plantilla `CABECERA_DISCRETA` + `DISCRETA` en
  `scripts/inferencial.py`. Desde entonces los tres discretos salen de **variables ordinales**: binomial = grado de
  alteración (frescas en lotes de 5), geométrico = clase SiO2 (fracasos antes de la primera ultrabásica), Poisson = clase
  SiO2 (intermedias en lotes de 10). Los archivos y slugs conservan el nombre viejo (`inf_01_binomial_ambiente`) para no
  cambiar las direcciones. En `/inferencial/` (y en el informe, Parte III) va la **tabla de modelos discretos** que pidió:
  Uniforme, Bernoulli, Binomial, Poisson, Geométrico × cuándo se aplica, representación simbólica, función de
  probabilidad, apariencia de la gráfica, indicadores (E, V) y ejemplo del proyecto («explicar, no leer; con ejemplos de
  nuestro proyecto»). Como la tabla tiene cinco modelos, el 23/12/2026 se agregaron sus RPubs: **Bernoulli** (`inf_08_bernoulli_fresca`, una porción de roca fresca o no; χ² = 0 por construcción, la prueba es el IC frente al marco) y **uniforme** (`inf_09_uniforme_decimas`, dígito de las décimas del SiO2, χ² 8,31 < 16,92; Pearson no aplica porque Fe es constante; IC de la media 4,5 validado con el dataset: 4,42). El último dígito del año NO es uniforme (χ² 52). Con eso son **nueve** modelos en `/inferencial/` e informe. Las continuas siguen con su plantilla vieja hasta que el docente dé sus pasos. Pendiente: el
  docente pidió sumar al proyecto el uso de IA con QGIS (lo explicará en clase; ya existe `proyecto_qgis.py` con PyQGIS).
- Se publica desde la rama `main`, carpeta `/docs`. Cualquier push a `docs/` actualiza la web en ~1 min.
- Repo público: GitHub Pages gratis no funciona en repos privados.
- Una página por unidad. Orden del menú: Introducción (la portada, `/`; en el menú dice «Introducción» y no «Inicio»
  desde el 22/11/2026 para que se vea desde todas las páginas), Equipo, `/descriptiva/` (U1), `/inferencial/` (U2), `/regresion/` (U3),
  `/ml/` (U4), `/conclusiones/` (al final, página propia desde el 22/11/2026). **Desde el 09/12/2026, pedido del
  docente: conclusiones cortas**, una tabla con las 9 variables de U1 (lo más frecuente, lo menos frecuente y si eso
  beneficia o perjudica, con cifras de `docs/data/tdf/`). El 13/12/2026 dijo que **seguían largas**: ahora una frase
  por celda y sin resumen, y la sección «7. Conclusión» de cada RPubs dice solo lo mismo (lo más frecuente, lo menos
  frecuente, beneficia/perjudica; textos en `DOCUMENTOS` de `scripts/rpubs.py`). **La columna hi debe sumar 100 %**
  (objetó un 100.01 por redondeo y pidió **4 decimales** en vez de 2): hi va con 4 decimales en RPubs (U1 y U2) y en
  las tablas de `/descriptiva/` (`cierra100` en `app.js`, que agrega la fila TOTAL); si aun así sobra o falta 0,0001
  se ajusta en la clase con mayor resto. En las cuantitativas las clases abiertas van como filas («menor» / «mayor»).
  **Formato de la conclusión de cada RPubs** (13/12/2026, ejemplo de otro grupo que mandó el equipo): nombre de la
  variable, moda con cantidad y %, datos faltantes, lo menos frecuente, concentración (débil < 25 % ≤ moderada < 50 % ≤
  fuerte, solo cualitativas) y «Por todo lo anterior, el comportamiento de la variable resulta **beneficioso /
  perjudicial** para el proyecto, porque…» (veredicto y razón en `DOCUMENTOS` de `rpubs.py`; cifras calculadas en R).
  `rpubs.py` renderiza de a 3 documentos: con los 9 seguidos R se cae (segfault). **El menú y el pie se arman en un solo lugar** (`MENU` y `pie` al inicio de
  `docs/assets/app.js`, desde el 22/11/2026): cada HTML trae `<nav id="nav">` vacío (solo el logo, por si no hay JS) y
  `<footer data-nota="…">` con su nota propia. Para agregar o renombrar una página se edita solo `MENU`.
- **Portada única (22/11/2026, pedido del equipo):** Introducción e Inicio son una sola página (`docs/index.html`):
  aviso académico grande + título + cifras arriba, y luego 01 Introducción (origen y preparación de la base),
  02 Planteamiento, 03 Mapa, 04 Objetivos, 05 Recorrido, 06 Tecnologías, 07 Descargas.
  `docs/datos/index.html` solo redirige a `/#introduccion` para no romper enlaces viejos.
- **Correcciones del docente (22/11/2026)**: (1) la página de datos pasa a ser la **Introducción** (luego unida a la portada, ver arriba), con
  el aviso «estrictamente académico» **en grande** (`.aviso-grande`, en su HTML; `app.js` no le agrega el compacto) y el
  título del proyecto; el resto de páginas sigue con la franja compacta. (2) La lista de RPubs «no es práctica»: se
  quitó de la Introducción. **Cada RPubs se abre dentro de su variable**: en `/descriptiva/` cada variable es una
  tarjeta (`tarjeta()` en su script) con una **foto real** de lo que mide; al tocarla se abre la copia local
  `docs/rpubs/*.html` en un `<dialog>` modal (`abrirRPubs` en `app.js`, `closedby="any"` con respaldo para Safari).
  Cualquier enlace a `rpubs.com/rosemeri/<slug>` de cualquier página abre ese visor (slug -> archivo: se quita `desc-`
  y los `-` pasan a `_`). (3) Las fotos (`docs/img/variables/*.jpg`, 1200 px) son de Wikimedia Commons con licencia
  libre; autor, licencia y fuente en `docs/img/variables/creditos.json`, que la tarjeta muestra al pie. Las gráficas
  grises de R ya no van en las cualitativas ni discretas (están dentro del RPubs); en las continuas siguen debajo de la
  tarjeta los gráficos de agrupación y estrato con su botón «Código R».
- **Celular** (revisado el 18/11/2026 a 390 px): el menú se desliza de lado con el borde derecho desvanecido y lleva a la
  vista la página actual (`app.js`); las gráficas de R tienen `min-width: 620px` dentro de un contenedor que se desliza,
  y el botón «Código R» va debajo de la imagen (arriba tapaba el título de la gráfica). Probar cualquier cambio de
  diseño también a 390 px (Chrome DevTools, modo dispositivo).
- La tabla de variables se dibuja desde `docs/data/variables.json`: para cambiar descripciones, editar
  `OTRAS`/`NOMBRES` en `scripts/tabla_variables.py`.
- Agrupación y outliers: **no eliminar outliers**; son otras rocas, no errores. TDF = intervalos de Sturges sobre el
  rango IQR con amplitud redonda + clases abiertas; trazas en log10; repetir por estrato. Ver `R/analisis_agrupacion_outliers.md`.
- Repo y web pertenecen a **crisrumiguano-art** (Cristoffer) desde el 15/10/2026. Desde el 18/10/2026 los cambios se
  hacen con la cuenta **rosemeri1492-lgtm** (Write); DalemberV ya no es colaborador y su autoría se reescribió en el
  historial. En la PC del usuario, este repo hace push con el token de `.env` (`GH_ROSEMERI_TOKEN`, ignorado por git)
  mediante un `credential.helper` local, y firma los commits como rosemeri (`git config` local).
  URLs: https://crisrumiguano-art.github.io/geoquimica-earthchem-ml/ · https://github.com/crisrumiguano-art/geoquimica-earthchem-ml
  Cristoffer usa Jules (agente de Google) y solo GitHub en el celular: revisar sus PR antes de asumir que algo cambió
  (el PR #1 cambió el título al revés de lo pedido; se corrigió a "La geoquímica de la Tierra").
- Regresiones (Unidad 3): alcanzan los datos (p. ej. La–Ce 31 690 pares, MgO–Ni 9 379, 6 óxidos completos 46 308),
  pero usar log10 en trazas (Zr–Hf r = 0,15 lineal vs 0,97 en log), filas completas por par (sin imputar) y
  estratificar por roca o `Tectonic Group`. Tabla en la sección 10 del informe.
- Correcciones del docente (21/10/2026; la introducción volvió el 22/11/2026 como página propia): sin sección de introducción; el planteamiento no lleva pregunta sino
  **importancia, uso de la estadística y caso de estudio**; objetivo general corto; **3 objetivos específicos** que
  cubren todo el proyecto, cada uno con imagen; aviso de proyecto **estrictamente académico** en el pie de todas las
  páginas; mapa QGIS con **cuadrícula con coordenadas y membrete** (formato de `referencias_curso/QGIS/1.- Mapa de
  Ubicacion/Plantilla1.qpt`, logo `data/gis/UCE.png`).
- Mapa QGIS en **EPSG:4087** (equidistante cilíndrica WGS84, metros): 1° = 111,32 km en todo el mapa, así la escala,
  la barra en km y la cuadrícula coinciden (el docente objetó que en EPSG:4326 no cuadraban, 29/10/2026). Cuadrícula
  y rótulos en metros al principio; **desde el 14/12/2026 el docente pidió grados** (ver arriba). Barra con punto de miles (`QgsBasicNumericFormat`).
- **El código R que se muestra y se explica es SIMPLE** (pedido del equipo, 08/11/2026): paso a paso, sin funciones
  propias, como la plantilla del docente. `R/graficos/` y el botón «Código R» salen de `scripts/codigo_simple.py`;
  cada plantilla reproduce el PNG byte a byte (probarlo al tocarlas). `funciones.R` + 01–03 quedan solo para
  regenerar todo en bucle (ver `R/LEEME.md`).
- Cada gráfica de R en la web tiene un botón **Código R** (pedido del docente): muestra el script y las funciones exactas
  que la generaron, desde `docs/data/codigo_r.json` (`scripts/codigo_r.py`), en versión **autónoma y por gráfico** (`fragmento()` arma
  solo las líneas de ese PNG con los argumentos del bucle; muestreo muestra el script entero) (descarga la base
  de GitHub si falta, luego las funciones, luego el script sin `source()`; probado en carpeta vacía: PNG idénticos),
  con resaltado de sintaxis propio
  (`resaltarR` en `app.js`, colores tipo VS Code en `.codigo-r .r-*`). Los comentarios didácticos viven en los `.R`.
  La sección 07 de `/descriptiva/` («Cómo leer el código R») explica variable, vector, función y la equivalencia con
  la plantilla `Analisis_SiO2.R`; el equipo no entendía las funciones (29/10/2026). Si se agrega un PNG en `docs/img/r/`
  con un prefijo nuevo, sumarlo a `SCRIPTS` en ese archivo.
- Correcciones de la tabla de variables (11/11/2026, quitó 0,2): faltaba nombre corto; descripciones redundantes; una sola columna de dominio; rango mal definido (ahora `R={x/x ∈ R ^ min ≤ x ≤ max}` o las categorías observadas); **elevación = razón** y **edad geológica = intervalo** (las tres columnas de edad); faltaban variable de interés y de individuo. Proyecto modelo: https://geoquimicaglobal.framer.website/ (su tabla es un Google Sheet; su código R está en RPubs, un documento por variable). Nuestros equivalentes: `R/rpubs/*.Rmd` -> `docs/rpubs/*.html`; publicados el 13/11/2026 en https://rpubs.com/rosemeri (cuenta del equipo; slugs desc-NN-*, inf-NN-*, reg-NN-*; la web enlaza ahí). Para republicar: `markdown::rpubsUpload(titulo, html)` y abrir el continueUrl con la sesión iniciada; el título no puede llevar tildes en esa función (falla con multibyte: subir en ASCII y corregir el título en el formulario). RPubs cierra publicaciones nuevas el 30/06/2027. **Plan B: Posit Connect Cloud** (probado el 14/12/2026): cuenta de Rose Meri vinculada en esta PC
  con `rsconnect::connectCloudUser()` (código en el navegador de la sesión de Rose Meri; queda en
  `rsconnect::accounts()` como `rosemeri` / `connect.posit.cloud`). Para publicar un HTML ya renderizado: copiarlo como
  `index.html` a una carpeta fuera del repo y `rsconnect::deployApp(appDir, appFiles = "index.html", appPrimaryDoc =
  "index.html", appName, appTitle, account = "rosemeri", server = "connect.posit.cloud")`; queda público en
  `https://<id>.share.connect.posit.cloud/`. Desde el 14/12/2026 **los 25 documentos también están en Connect Cloud**: `Rscript R/connect_cloud/publicar.R
  [archivo.html …]` publica o actualiza (misma dirección: el registro de cada uno está en `R/connect_cloud/<doc>/rsconnect/`,
  en git) y escribe `docs/data/connect_cloud.json`; el visor de `app.js` muestra «RPubs ↗» y «Connect Cloud ↗». Al
  regenerar un RPubs, correr también este script. La tabla de Conclusiones enlaza cada variable a su documento. Desde el 14/12/2026 los ids de
  RPubs de las 7 inferenciales están en `.subidas_rpubs.csv` (las inf_03–07 se borraron y se republicaron con la misma
  dirección).
- Correcciones del docente (16/11/2026): el aviso «estrictamente académico» va **al inicio** de cada página (dentro de `.hero-in`, desde `app.js`, sin botón de cerrar). El 18/11/2026 se achicó a una franja con borde magma («Proyecto estrictamente académico · FIGEMPA – UCE · sin fines comerciales»): el bloque grande tapaba media pantalla en el celular y repetía el subtítulo. Sigue primero y visible; no volver al bloque grande. Otras correcciones de ese día: el **individuo es la porción de roca**, no el análisis (muestra = porciones de roca registradas en PetDB; variable de individuo = «X de cada una de las porciones de roca…»); se quitó la columna «% dato»; en las cualitativas, dominio = conjunto de categorías posibles y rango = categorías de la base (dict `CUALITATIVAS` en `tabla_variables.py`, sin definiciones largas ni conteos); el grado de alteración se escribe con palabras (fresca, leve, moderada, extensa, casi total, total), no con números.
- Revisión conceptual del 16/11/2026: la base PetDB es el **marco muestral** (no la población: U = todas las rocas de la Tierra); los IC se *validan* contra el marco. Edad geológica (período) = ordinal; edades en Ma = intervalo. La portada tiene «Conclusiones» (objetivo general + 3 específicos + limitaciones) y el informe del proyecto incluye las Unidades 2–4.
- Revisión del 16/11/2026 (para evitar más correcciones): grado de alteración con palabras también en TDF, gráficas, código R y RPubs; etiquetas de categorías en español con tildes (tipos de roca traducidos, «básica», «oceánica»); «Gráfica N°» en todas y numeración seguida en /descriptiva/ (cualitativas 1–8, discretas 9–14, continuas 15–32); rótulo «Cantidad» separado del eje y tortas que solo rotulan porciones ≥ 3 % (la leyenda lleva el %); cuando «análisis» funcionaba como individuo se cambió a «porción de roca». Los 15 scripts simples siguen dando PNG idénticos byte a byte; RPubs se actualiza con `rpubsUpload(titulo, html, id = <id de la subida>)` y conserva el título.
- Unidades 2–4 (12/11/2026), decisiones: la inferencia usa la **muestra aleatoria simple** de L3 (con 159 760 datos el chi-cuadrado rechaza todo); continuas en el estrato de basaltos (`igneous:volcanic:mafic`); atípicos fuera del ajuste como en la plantilla `Distribuciones.R`, pero no se borran de la base. Cada variable/par se eligió por **prueba y error** (50 químicas × 3 modelos; 28 pares × 5 modelos) y los documentos muestran la comparación y lo que falló (N Analytes no es Poisson). Regresión La–Ce excluye Ce/La fuera de 0,5–5 (puntos con distancia de Cook enorme); SiO2–MgO solo rocas silicatadas (SiO2 35–80). Las figuras se validan visualmente (hojas de contacto) antes de publicar.
- **Formato RPubs que mostró el docente en clase (18/11/2026)**: https://rpubs.com/dcmendez/1446860 («Categoría de
  Cuerpos de Agua», de otro grupo; tema `readable`/`paper` con índice flotante). Secciones: 1. Librerías (`gt`, `dplyr`)
  · 2. Leer datos (`read.csv`) · 3. Selección de variable (`recode` de códigos a nombres en español) · 4. Tabla de
  distribución de frecuencia (`gt()` con título «*Tabla Nro. N*», subtítulo en negrita, nota «Autor: Grupo N», bordes
  negros y filas cebra; columnas ni, hi(%) y fila TOTAL) · 5. Gráficas, **cada una aparte**: 5.1 barras de cantidad
  (dos: escala al máximo y escala al total), 5.2 barras porcentuales (al máximo y a 100 %), 5.3 circular con `paste0(hi,
  " %")` y leyenda «Leyenda» · 6. Indicadores estadísticos (tabla `gt` con Variable, Rango, X, Me, Mo, V, Sd, Cv, As, K,
  Valores atípicos; «-» en lo que no aplica a una cualitativa) · 7. Conclusión (una frase con la moda). Títulos
  «Gráfica N°k: …» con salto de línea, `las = 1`, `cex.names = 0.8`. Desde el 18/11/2026 los 9 documentos de la Unidad 1
  (`R/rpubs/*.Rmd`, generados por `scripts/rpubs.py`) **siguen este formato**: torta con la leyenda en un panel propio
  (`layout`), cuantitativas con 5.1 histograma, 5.2 polígono, 5.3 ojivas y 5.4 caja, y en las continuas una Tabla Nro. 3
  de error de agrupación. Se reemplazaron en RPubs con las mismas direcciones (`rpubsUpload(titulo, html, id)`); los ids
  privados están en `R/rpubs/.subidas_rpubs.csv` (ignorado por git: con ese id cualquiera reemplaza el documento).
  Faltan los 16 de inferencial y regresión (`inf_*`, `reg_*`), que siguen con su formato anterior; de esos solo hay ids
  guardados para inf_01, inf_02 y reg_01 a reg_09.
- El docente pide **uno de cada tipo** (todas las distribuciones de su plantilla, incluida la beta; todas las regresiones, incluida la logística): al agregar contenido, cubrir cada tipo aunque haya que buscar la variable que lo cumpla. La portada tiene la sección «Tecnologías usadas» (logos de Simple Icons en `docs/img/logos/`, CC0) y todas las páginas enlazan el repositorio en el pie.
- El proyecto QGIS usa **shapefiles** (`data/gis/shp/`, 9 campos en muestras, anchos fijos con CAST en OGR SQL e índice
  `.qix`), no el GeoPackage: el equipo trabaja QGIS "de forma tradicional" y el gpkg de 35 MB le colgaba QGIS. El
  planteamiento del problema es **una sola redacción continua**, sin subtítulos ni columnas (cubre importancia, uso de
  la estadística y caso de estudio), pedido del docente (23/10/2026).
- Población/individuo/muestra: la compilación PetDB (n = 159 760) es el marco muestral, **no probabilístico**; en L3 se
  sortearon muestras aleatoria simple, sistemática y estratificada, y la inferencia (Unidad 2) usa la **aleatoria simple**.
- Diseño "basalto": tema oscuro editorial, acento magma `#ff6b2c`, Fraunces (títulos) + Instrument Sans
  (texto) + JetBrains Mono (cifras). Tokens en `:root` de `docs/assets/estilo.css`; no meter colores sueltos.
- Colores de datos: paleta validada (azul/naranja/aqua para ≤ 3 series, rampa azul para ordinales). Los mismos
  en la web, `mapa.py` y `proyecto_qgis.py`. No más de 3 colores categóricos por gráfico; el resto, "mixto"/"Otros".
- Imágenes ilustrativas (`hero`, `andes`, `barco`, `nucleos`) generadas con `gflow image t2i` (skill
  `gflow-cli`); la web lo aclara en los pies. Las fotos del equipo son reales: no regenerarlas con IA.

## Convenciones

- Código y comentarios en español; nombres de columnas originales de PetDB en inglés.
- Python 3.13, pandas, numpy, scikit-learn (`requirements.txt`).
- Leer los CSV con `python -I` si vienen de una descarga nueva. Los scripts que importan a sus vecinos
  (`tabla_variables.py`, `informe.py`) se corren sin `-I`.
- El informe se edita en `scripts/informe.py` (python-docx), no en el .docx: el .docx y el .pdf se regeneran. La
  parte técnica (Parte VII; sección 19, librerías y versiones) hay que actualizarla a mano si cambia el stack. El informe
  cubre las cuatro unidades (Partes II–V) y las conclusiones (Parte VI), que leen los JSON de docs/data/.
- La licencia de los datos es CC BY 4.0: citar EarthChem/PetDB y la fecha de descarga en cualquier gráfico o informe.

## OpenWiki

This repository has documentation located in the /openwiki directory.

Start here:
- [OpenWiki quickstart](openwiki/quickstart.md)

OpenWiki includes repository overview, architecture notes, workflows, domain concepts, operations, integrations, testing guidance, and source maps.

When working in this repository, read the OpenWiki quickstart first, then follow its links to the relevant architecture, workflow, domain, operation, and testing notes.

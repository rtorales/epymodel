# Simulación de modelos epidemiológicos — EpyModel

**Modelos compartimentales (SEIR / SEIR-H) con transmisibilidad variable para proyectar contagios y demanda hospitalaria, y su publicación en una plataforma web abierta.**

Proyecto **PINV20-40** cofinanciado por el Consejo Nacional de Ciencia y Tecnología (CONACYT, Paraguay) con recursos del FEEI. Desarrollado en la Facultad de Ciencia y Tecnología de la Universidad Autónoma de Asunción (UAA).

> **English summary.** Open-source code behind *EpyModel*, a web platform that published COVID-19 projections for Paraguay during the pandemic (daily new cases, general-ward and ICU occupancy, deaths, effective reproduction number). It includes SEIR and SEIR-H compartmental models with time-varying transmissibility estimated by sliding-window optimization, implemented in Python, R and MATLAB, plus a Django + D3.js application that serves the projections through a REST-style API and interactive charts. The work is documented in peer-reviewed publications (see [Publications](#publicaciones)) and is now being evolved into a reusable, country-agnostic toolkit for epidemic forecasting and hospital-capacity planning.

---

## Contenido

- [Motivación](#motivación)
- [Qué hace](#qué-hace)
- [Modelo matemático](#modelo-matemático)
- [Estructura del repositorio](#estructura-del-repositorio)
- [Instalación y ejecución](#instalación-y-ejecución)
- [Datos](#datos)
- [Publicaciones](#publicaciones)
- [Hoja de ruta: evolución del proyecto](#hoja-de-ruta-evolución-del-proyecto)
- [Equipo](#equipo)
- [Cómo citar](#cómo-citar)
- [Licencia](#licencia)
- [Financiamiento](#financiamiento)

## Motivación

Durante la pandemia de COVID-19, las autoridades sanitarias de países de ingresos medios necesitaban estimar con días o semanas de anticipación cuántas camas generales y de terapia intensiva iban a requerirse. Los modelos disponibles solían asumir parámetros constantes, lo que produce errores crecientes a medida que se alarga la ventana de proyección, y rara vez se publicaban de forma abierta y comprensible para el público.

Este proyecto aborda ambos problemas:

1. **Transmisibilidad variable:** el parámetro de contagio β(t) se reestima por ventanas deslizantes sobre los casos reportados, capturando los cambios de comportamiento de la población y de las medidas sanitarias.
2. **Recursos hospitalarios:** el modelo se extiende con compartimientos de internación general (H), terapia intensiva (U) y fallecimientos (F), para traducir la dinámica de contagios en demanda de camas.
3. **Acceso abierto:** los resultados se publican en una aplicación web con gráficos interactivos, descarga de datos en CSV y una API.

## Qué hace

- Ajusta modelos **SEIR** y **SEIR-H (SEIRHUF)** a series diarias de casos confirmados, internados, internados en UTI y fallecidos.
- Estima β(t) y el **número de reproducción** R(t) mediante optimización por ventanas (`scipy.optimize`, `patternsearch`/`ga` en MATLAB).
- Analiza la sensibilidad del error respecto a las condiciones iniciales (E₀, I₀) y al tamaño de ventana (30–90 días).
- Genera **escenarios y proyecciones** de casos reportados (R), hospitalizados (H), UTI (U) y fallecidos (F).
- Publica todo en una **aplicación web Django + D3.js** con:
  - series históricas de reportados y número de reproducción,
  - proyecciones por escenario con bandas de incertidumbre,
  - susceptibles e inmunizados,
  - endpoints JSON (`/api/proyeccionR`, `/api/proyeccionH`, `/api/proyeccionU`, `/api/proyeccionF`, `/api/numero_reproduccion`, …) y descarga CSV,
  - interfaz bilingüe (español / inglés).

## Modelo matemático

Dinámica de transmisión (SEIR con importados):

```
dS/dt = -β(t) · S · I / N
dE/dt =  β(t) · S · I / N − α · E
dI/dt =  α · E − γ · I
dR/dt =  γ · I + importados(t)
```

donde α = 1/periodo de incubación, γ = 1/periodo infeccioso, N = población y β(t) se ajusta por ventanas minimizando el error cuadrático medio contra los casos reportados. El submodelo hospitalario (H, U, F) toma como entrada los nuevos reportados y estima ocupación de camas generales, de terapia intensiva y fallecimientos. La formulación completa está en el [Reporte Técnico II](python_code_d3/static/file/RepTecII_PINV20_40.pdf) y en las publicaciones.

## Estructura del repositorio

```
.
├── python_code_d3/          # Aplicación web (Django 2.2 + D3.js) y modelos en Python
│   ├── models/              #   SEIR.py, SEIRHUD.py: ajuste de β(t) y análisis de error
│   ├── cleaning/            #   limpieza y documentación del dataset de casos
│   ├── data/                #   series agregadas y salidas de simulación que consume la web
│   ├── play/                #   app Django: vistas, API, plantillas y gráficos D3
│   ├── d3ex/                #   configuración del proyecto Django
│   ├── locale/              #   traducciones es / en
│   └── static/file/         #   Reporte Técnico II del proyecto (PDF)
├── r_code/                  # SEIR modificado con casos importados (deSolve)
├── matlab_code/             # SEIR con optimización por ventanas e intervalos de confianza
└── data/                    # notebooks de obtención de datos y resultados por tamaño de ventana
```

## Instalación y ejecución

Requisitos: Python 3.8–3.10 (Django 2.2 no funciona en 3.13) y Git LFS (algunos CSV de `data/` se versionan con LFS).

```bash
git clone https://github.com/rtorales/epymodel.git
cd epymodel
git lfs pull
```

```bash
python -m venv env
source env/bin/activate        # Windows: env\Scripts\activate
pip install -r requirements.txt
```

```bash
cd python_code_d3
python manage.py migrate
python manage.py runserver
```

La aplicación queda disponible en `http://localhost:8000/`.

En producción, definir `DJANGO_SECRET_KEY` (clave propia) y `DJANGO_DEBUG=False` como variables de entorno.

Para los modelos en Python fuera de la web se requieren además `scipy` y `matplotlib`. El código R usa `deSolve`; el de MATLAB, el *Global Optimization Toolbox*.

## Datos

- Series diarias agregadas de casos confirmados, internados, UTI, fallecidos y recuperados de Paraguay (desde el 7 de marzo de 2020), a partir de reportes públicos del Ministerio de Salud Pública y Bienestar Social.
- Salidas de simulación (`sim_*.csv`, `proy*.csv`, `Rnumber.csv`) que alimentan los gráficos de la aplicación.
- Resultados de β(t) por tamaño de ventana en `data/window_based_data/`.
- Los microdatos por paciente usados en la etapa de limpieza **no se publican** por confidencialidad; los scripts de `python_code_d3/cleaning/` documentan su procesamiento.

## Publicaciones

- Capítulo publicado en Springer Nature (2023): <https://doi.org/10.1007/978-3-031-36357-3_5>
- Shin, H. H., Sauer Ayala, C., Pérez-Estigarribia, P., Grillo, S., Segovia-Cabrera, L., *et al.* (2021). *A Mathematical Model for COVID-19 with Variable Transmissibility and Hospitalizations: A Case Study in Paraguay*. **Applied Sciences**, 11(20), 9726. <https://doi.org/10.3390/app11209726>
- Proyecto CONACYT PINV20-40 (2021). *Reporte Técnico II: Simulación de modelos epidemiológicos para predicción y contingencia del COVID-19*. Universidad Autónoma de Asunción. [PDF](python_code_d3/static/file/RepTecII_PINV20_40.pdf)

## Hoja de ruta: evolución del proyecto

La primera etapa (2020–2021) respondió a una emergencia concreta. La siguiente etapa busca convertir este trabajo en una herramienta reutilizable para cualquier enfermedad transmisible y cualquier país o región:

1. **Paquete Python reutilizable**: extraer los modelos (SEIR, SEIR-H, estimación de β(t) por ventanas) a un paquete instalable con API documentada, independiente de la aplicación web.
2. **Generalización**: parámetros, población y fuentes de datos configurables (no solo Paraguay ni solo COVID-19: dengue, influenza y otras enfermedades con impacto hospitalario).
3. **Reproducibilidad**: tests automatizados, integración continua, entorno reproducible y notebooks que reproducen las figuras de las publicaciones.
4. **Modernización de la aplicación web**: migración a Django 4.x/5.x, configuración por variables de entorno y despliegue en contenedores.
5. **Cuantificación de incertidumbre**: intervalos de confianza sistemáticos y validación retrospectiva de las proyecciones.
6. **Documentación bilingüe** y ejemplos para equipos de vigilancia epidemiológica y gestión hospitalaria.

Se aceptan *issues* y *pull requests*.

## Equipo

Eduardo De los Santos, Carlos Gaona, Miguel García, Sebastián Grillo, Sandra Irala, Esther Pedrozo, Pastor Pérez-Estigarribia, Carlos Sauer, Leticia Segovia, Hyun Ho Shin, Ricardo Torales, José Luis Vázquez, Silvia Vázquez.

## Cómo citar

Si usás este código, citá el capítulo publicado (<https://doi.org/10.1007/978-3-031-36357-3_5>) y el artículo de *Applied Sciences* (<https://doi.org/10.3390/app11209726>).

## Licencia

Código distribuido bajo licencia [MIT](LICENSE).

## Financiamiento

La publicación se realizó en el marco del proyecto PINV20-40, cofinanciado por el Consejo Nacional de Ciencia y Tecnología (CONACYT) con recursos del FEEI. Las opiniones y conclusiones son de exclusiva responsabilidad de los autores y las instituciones beneficiarias.

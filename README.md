# NEPTUNO ATACA — HUCard Edition V1.2.1

**THE ULTIMATE EUROSHOOTER** · Tony C. Ware · 2026 · PC Engine

<img src="02_CARATULAS/NEPTUNO_ATACA_PCE_OFICIAL_JAPON_ORIGINAL.png" alt="Carátula oficial japonesa" width="420">

Los mutantes de Neptuno invaden la Tierra. A los mandos del Cielo Rojo, interceptor de la Fuerza Anti Mutante Europea (F.A.M.E.), recorre cinco escenarios y combate seis jefes.

## Versión oficial

- [Release V1.2.1](https://github.com/OnRail76/Neptuno-Ataca-HUCard-Edition/releases/tag/v1.2.1) — ROM y fuentes.
- [ROM V1.2.1](rom/NEPTUNO_ATACA_PCE_V1.2.1.pce) · 1 MiB · [SHA-256](SHA256_ROM.txt).
- [Instrucciones vigentes](06_DOCUMENTACION/LEEME_V1.2.1.txt) · [Validación](06_DOCUMENTACION/VALIDACION_V1.2.1.txt).

NORMAL conserva el combate aprobado de V1.1. FÁCIL mantiene el 50 % de las balas de enemigos comunes y el 70 % de las de los seis jefes; el rayo especial del Eiffel no cambia. Las oleadas, la resistencia y la velocidad permanecen iguales. Se incorporan los voladores pesados y los insectos en las cinco fases.

Izquierda/derecha en el título para elegir dificultad; RUN inicia. Cruceta y botón I durante la partida. Selector secreto: abajo, abajo, RUN; izquierda/derecha y RUN.

## Compilación y pruebas

Desde `fuentes/`, con Python 3, Pillow, numpy y scikit-learn:

```sh
python3 build_campaign.py
python3 test_campaign.py
python3 test_music.py
python3 test_revision3.py
python3 test_air_damage.py
python3 test_difficulty.py
```

La ROM pública es la V1.2.1. Los objetos intermedios de fase no son ROM autónomas. Las pruebas funcionales no equivalen a certificación en consola real.

## Edición histórica y material artístico

- [Edición definitiva V1.2.1](https://github.com/OnRail76/Neptuno-Ataca-HUCard-Edition/releases/download/v1.2.1/NEPTUNO_ATACA_PCE_V1.2.1_EDICION_DEFINITIVA.zip): juego, fuentes, arte, audio e historia.
- [Dossier histórico V1.0](06_DOCUMENTACION/NEPTUNO_ATACA_PCE_V1.0_DOSSIER.pdf) · 34 páginas. Las dificultades nuevas se documentan en las instrucciones V1.2.1.
- [Carátulas](02_CARATULAS) · [Atlas](03_ATLAS) · [Audio](04_AUDIO) · [Historia](05_HISTORIA).

Del ZX Spectrum a Master System y PC Engine. Motor GRIT ENGINE PCE. Dirección y autoría: **Tony C. Ware**. Referencia musical: **FutureDark**. Desarrollo asistido por IA.

Código bajo [MIT](LICENSE). Los recursos artísticos y musicales conservan sus derechos respectivos; MIT no se extiende automáticamente a ellos.

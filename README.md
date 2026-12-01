# NEPTUNO ATACA — HUCard Edition V1.0

**THE ULTIMATE EUROSHOOTER** · Tony C. Ware · 2026 · PC Engine

<img src="02_CARATULAS/NEPTUNO_ATACA_PCE_OFICIAL_JAPON_ORIGINAL.png" alt="Carátula oficial japonesa" width="420">

Los mutantes de Neptuno invaden la Tierra. A los mandos del Cielo Rojo, interceptor de la Fuerza Anti Mutante Europea (F.A.M.E.), recorre cinco escenarios y combate seis jefes.

## Descargas oficiales

- [Release V1.0](https://github.com/OnRail76/Neptuno-Ataca-HUCard-Edition/releases/tag/v1.0): ROM, edición definitiva ZIP, fuentes y dossier.
- [ROM V1.0](rom/NEPTUNO_ATACA_PCE_V1.0.pce) · 1 MiB · [SHA-256](SHA256_ROM.txt).
- [Dossier ilustrado](06_DOCUMENTACION/NEPTUNO_ATACA_PCE_V1.0_DOSSIER.pdf) · 34 páginas.
- [Carátulas](02_CARATULAS) · [Atlas](03_ATLAS) · [Audio](04_AUDIO) · [Historia](05_HISTORIA).

## El juego

Shooter vertical nativo para PC Engine, con cinco fases (Mediterráneo, Grecia, Siria, Francia y Barcelona), seis combates contra jefes con danmaku propios, regreso de RODAS II, música PSG y final ilustrado. Desarrollado con GRIT ENGINE PCE.

Cruceta para mover el Cielo Rojo; botón de disparo y RUN para iniciar. Consulta el dossier para las instrucciones completas.

## Compilación y pruebas

Desde `fuentes/`, con Python 3, Pillow, numpy y scikit-learn:

```sh
python3 build_campaign.py
python3 test_campaign.py
python3 test_music.py
python3 test_revision3.py
```

La ROM pública es la V1.0. Las ROM por fase son objetos intermedios que genera el compilador, no versiones jugables independientes. Consulta [las notas de V1.0](06_DOCUMENTACION/LEEME_V1.0.txt). Las pruebas funcionales no equivalen a certificación en consola real.

## Historia y créditos

Del ZX Spectrum a Master System y PC Engine. La edición definitiva conserva las fuentes, las dos carátulas (japonesa oficial y occidental alternativa), el sheet industrial del Cielo Rojo y la memoria ilustrada del desarrollo.

Dirección y autoría: **Tony C. Ware**. Referencia musical: **FutureDark**. Desarrollo asistido por IA.

Código bajo [MIT](LICENSE). Los recursos artísticos y musicales conservan sus derechos respectivos; MIT no se extiende automáticamente a ellos.

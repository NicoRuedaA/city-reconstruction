# City Camera

Guarda el punto de vista de una calle y vuelve a él en el juego para revisar una fachada. Es el script que uso en **Albacete · mundo abierto**, con un adaptador independiente para [Open City](https://github.com/NicoRuedaA/open-city).

En Albacete me sirve para resolver preguntas concretas. Si una cornisa se ve demasiado alta, primero compruebo dónde estaba la cámara, a qué altura y con qué inclinación. Después vuelvo a mirar desde la esquina. Si el error sigue ahí, reviso el modelo con medidas independientes.

**[Cómo empezar a modelar una manzana](METODO.md)** · [Probar con Murcia](#probar-con-murcia) · [Usar otra ciudad](#usar-otra-ciudad)

## Instalar

Con Node.js 22.18 o posterior, Git y una sesión de escritorio, abre una terminal y ejecuta estos comandos.

```bash
git clone https://github.com/rubmoyanop/city-camera.git
cd city-camera
npm ci
npx playwright install chromium
npm test
```

El [script original](tools/street-view.cjs) y sus dependencias locales están en `tools/`. Usa `npm start` para que [el lanzador](start.cjs) encuentre Playwright y Chromium en tu equipo. Para usar otro Chrome puedes definir `CHROME_EXECUTABLE` con la ruta al ejecutable.

## Guardar una cámara

```bash
npm start -- --zona belluga "Plaza del Cardenal Belluga, Murcia"
```

1. Elige la panorámica en Maps. También puedes iniciar el programa con la URL larga de Maps entre comillas en lugar del nombre del sitio.
2. Encuadra, suelta el ratón y espera a que se estabilice la dirección del navegador.
3. En la terminal escribe **`vista` y pulsa Intro**. Verás la ruta de un JSON con la cámara. Repite desde otro ángulo o escribe `salir`.

**Con Street View usa `vista`.** Intro en blanco activa la captura de imagen del script original. Las [directrices de Google sobre Street View](https://about.google/brand-resource-center/products-and-services/geo-guidelines/) prohíben las capturas de sus panorámicas. Los modos de imagen requieren autorización específica. Usa fotos propias o con licencia compatible para materiales, texturas y comparativas que quieras compartir.

| Orden en la terminal | Comportamiento original |
| --- | --- |
| `vista` | Guarda solo la ficha de cámara, con enlace a la panorámica. |
| `rechazar` | Intenta pulsar «Rechazar todo» en el aviso de cookies. |
| `limpia` | Guarda PNG, JSON y HTML. Intenta ocultar controles si reconoce al proveedor. |
| `interfaz` | Guarda los mismos archivos con los controles visibles. |
| Intro en blanco | Equivale a `limpia`, o a `interfaz` si arrancaste con `--con-interfaz`. |
| `salir` | Cierra el navegador. |

El archivo queda en `data/raw/zones/belluga/street-view/` o en `data/raw/street-view/` si omites la zona. Se actualiza el índice local `data/raw/referencias-zonas.html`. Puedes reconstruirlo con `npm run referencias`. La carpeta `data/` está excluida de Git. Guarda tu propia copia privada.

**Si la cámara no se guarda**, verifica que estés dentro de una panorámica. Una búsqueda, un enlace corto y una petición con `viewpoint` todavía no identifican la posición efectiva. El lector interpreta la URL larga de escritorio, un formato que puede cambiar. Un rumbo omitido solo se acepta si la URL confirma expresamente el norte.

## Probar con Murcia

Necesitas una copia de [Open City](https://github.com/NicoRuedaA/open-city/blob/main/docs/ENTORNO_DESARROLLO.md) junto a esta carpeta. El ejemplo funciona sin abrir Maps. Usa una [cámara de prueba](examples/belluga.json) calculada a partir del punto de inicio de Murcia.

```bash
npm run open-city -- examples/belluga.json ../open-city/ciudades/murcia
```

El adaptador lee `city.toml` y, si existe, `relief.toml`. Imprime una orden para Bash. **Copia la línea que empieza por `OC_CIUDAD=` y ejecútala desde la raíz de Open City**. El juego toma una imagen, la guarda como `vista-murcia-….png` y se cierra. Para usar tu propia cámara sustituye `examples/belluga.json` por la ruta del JSON que imprimió `vista`.

Con la [versión de referencia](https://github.com/NicoRuedaA/open-city/tree/9575138fadc33d7eaa45f32bb7e0410a66def843), el ojo queda en `[330, 1.2615, 113]` m. El suelo está a −0,4385 m y la cámara de ejemplo a 1,70 m sobre él. La orden usa las [variables de captura del juego](https://github.com/NicoRuedaA/open-city/blob/9575138fadc33d7eaa45f32bb7e0410a66def843/crates/city_app/src/main.rs#L364-L373).

- `OC_CAM` recibe posición y punto de mira. `OC_BENCH_RES` conserva la resolución del visor. El personaje conserva su inicio habitual.
- `OC_CAM` no controla el campo de visión. El juego puede mostrar más o menos fachada aunque coincidan posición y dirección. Revisa el encuadre antes de corregir geometría.
- En PowerShell define por separado las cuatro variables con `$env:NOMBRE="valor"` y después ejecuta `cargo run --release -p city_app`.
- El adaptador solo lee archivos e imprime la orden. El juego y sus recursos se instalan por separado.

## Usar otra ciudad

Hay perfiles para [Murcia](https://github.com/NicoRuedaA/open-city/blob/9575138fadc33d7eaa45f32bb7e0410a66def843/tools/ciudades/murcia/pnoa.py) y [Santander](https://github.com/NicoRuedaA/open-city/blob/9575138fadc33d7eaa45f32bb7e0410a66def843/tools/ciudades/santander/genera.py#L37-L55). En ambas se proyecta en ETRS89 / UTM 30N y se ajusta el rumbo al norte de la cuadrícula. La carpeta de la ciudad determina el perfil.

Para una ciudad nueva indica un punto con coordenadas conocidas tanto en el mundo real como en el juego. Por ejemplo, si has situado el origen de Albacete en el centro del distrito `[0, 0]`, guarda este archivo como `data/anclaje.json` tras crear la carpeta `data`.

```json
{ "lat": 38.9946, "lon": -1.8544, "x": 128, "z": 128, "projection": "local" }
```

```bash
npm run open-city -- data/camara.json ../open-city/ciudades/mi_ciudad data/anclaje.json
```

Usa tu ficha en lugar de `data/camara.json`. Elige `local` para una proyección equirectangular como la de Albacete o `EPSG:25830` si la ciudad se construyó en esa cuadrícula. Ambas suponen metros, X este y Z sur. Comprueba otro punto alejado del primero. Si hay rotación adicional, otra escala o proyección, adapta [open-city.mjs](open-city.mjs) antes de usarlo. El exportador rechaza cámaras fuera de los distritos instalados o del relieve disponible.

## Qué contiene la ficha original

- `lat`, `lon` en grados WGS84. `heading` es el rumbo desde el norte en sentido horario. `pitch` es positivo al mirar arriba. `fov` recoge el campo interpretado como vertical por el script de Albacete. `viewport` guarda ancho y alto en píxeles.
- `heightAboveGround` se estima en 2,5 m. Si conoces la altura en metros define `STREET_VIEW_HEIGHT`. `STREET_VIEW_WIDTH` y `STREET_VIEW_HEIGHT_PX` cambian el visor, de 1200 × 800 por defecto.
- `capturedAt` indica cuándo guardaste la ficha. Anota por separado la fecha que muestra la panorámica.
- **`x`, `z`, `game` y el HTML original pertenecen a Albacete.** Su origen es el Altozano. El enlace `?vista=` necesita un juego compatible, configurable con `STREET_VIEW_GAME_URL`. Open City usa las coordenadas geográficas de la ficha y vuelve a proyectarlas para cada ciudad.

## Autor y contribuciones

**[Rubén Moyano](https://github.com/rubmoyanop)** · [Licencia MIT](LICENSE) para el código y la documentación. Las fuentes y fotografías de terceros conservan sus condiciones.

Para proponer cambios, ejecuta `npm test` y abre un PR con una prueba reproducible. Usa datos sintéticos y evita incluir originales, direcciones privadas, perfiles de navegador o el contenido de `data/`.

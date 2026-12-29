# Catedral de San Juan Bautista · dos piezas y una pendiente

| Fotografía de Hetemacaba | Ensayo de cámara en Blender |
| --- | --- |
| ![Fachada occidental a través de los árboles](../../docs/casos/catedral.jpg) | ![Vista de estudio con la puerta cerrada, sin árboles](../../docs/casos/catedral-foto.webp) |

[Fotografía original en Commons](https://commons.wikimedia.org/wiki/File:Catedral_de_San_Juan_de_Albacete.jpg), 10 de septiembre de 2026, [CC0](https://creativecommons.org/publicdomain/zero/1.0/). Miniatura de Wikimedia de 1280 × 1700. El encuadre del render se estimó mirando la fachada. En la foto se ve la entrada abierta. Comprueba también el rosetón, la altura de los faroles y la talla del tímpano.

## Repite el encuadre

Ejecuta desde la raíz con [las herramientas instaladas](../../README.md#instalar). Para comparar los archivos incluidos basta con la segunda orden.

```bash
blender -b --factory-startup --python-exit-code 1 -P tools/zones/render.py -- examples/catedral/zona.json foto
npm run comparar -- docs/casos/catedral.jpg docs/casos/catedral-foto.webp
npm run auditar -- examples/catedral/zona.json
```

Para revisar tu render sustituye el segundo archivo por `data/estudio/catedral-foto.webp`. En [zona.json](zona.json), cada vista contiene ojo, objetivo y campo vertical en grados. Prueba también `portada`, `escalera` y `conjunto`. Añade `--lod1` al final para cargar las dos mallas de distancia.

## Delimita la plaza

![Huellas sobre PNOA, con las doce partes unidas en amarillo](../../docs/casos/catedral-planta.webp)

```bash
npm run dossier -- examples/catedral/zona.json --fotos 2
npm run lidar -- data/dossiers/catedral/lidar.json --plan
npm run alturas -- data/dossiers/catedral --plan
```

La primera orden consulta fuentes públicas. En la [prueba de diciembre de 2026](../../docs/investigacion/README.md) aparecieron 253 partes sobre rasante, 12 de ellas en la referencia 9271101WJ9197A. Medir solo el templo requiere la tesela 599-4317. Para cubrir el entorno, el plan conservador reserva cuatro.

La mediana de 4 323 puntos de suelo alrededor del conjunto fue 683,375 m. Los percentiles 10 y 95 dieron 680,815 y 685,525 m. **Hay 4,71 m de diferencia**. Una base plana dejaría un escalón enterrado o suspendido. La parte 3 solo tuvo dos retornos interiores clasificados como edificio. Dejamos su altura sin resolver con ese filtro.

## Fija una cota común

| Conjunto de estudio | Encuentro de peldaños y rellano |
| --- | --- |
| ![Catedral y acceso](../../docs/casos/catedral-conjunto.webp) | ![Desniveles de la escalinata](../../docs/casos/catedral-escalera.webp) |

Las mallas comparten el cero vertical de la receta R6. La escalera se desplaza −19,74 m en X y −10,72 m en Z y gira −1,9993 rad. Los descansos de la receta están a +0,885 y +2,02 m sobre ese cero. Evita trasladar la corrección del terreno del juego a una escena sin relieve. Los faldones inferiores quedan visibles al aislar el edificio. Estos GLB sirven para estudiar el encuentro. La ciudad jugable de este repositorio es [Feria](../feria/city.toml).

El [control de detalle](../../docs/optimizacion/README.md) detecta un cambio de caja y una intersección. Comprueba ambos antes de reutilizar la variante lejana. Para probar el acceso en otro motor hay que preparar terreno y colisiones y recorrerlo.

## Procedencia

Modelos de Rubén Moyano, *Albacete · mundo abierto*, Catedral y escalinata R6, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Talla propia sobre [Universal Base Characters de Quaternius](https://quaternius.com/packs/universalbasecharacters.html), CC0. Referencias de [Catastro, IGN y OpenStreetMap](../../docs/casos/README.md). Se descomprimieron las mallas y se convirtieron sus texturas a PNG dentro de los GLB. Los renders son de estudio.

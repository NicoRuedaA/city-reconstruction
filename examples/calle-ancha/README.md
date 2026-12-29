# Calle Ancha · Casa Cabot y los comercios vecinos

| Fachada desde el eje de la calle | Oblicua hacia la esquina |
| --- | --- |
| ![Dos miradores con balcones a ambos lados](../../docs/casos/calle-ancha-conjunto.webp) | ![Fachada en escorzo](../../docs/casos/calle-ancha-esquina.webp) |

**Objetivo.** Reconstruir un frente comercial sin invadir la finca de al lado. El GLB representa la referencia 9369014WJ9196G. El mirador curvo de la esquina de Mayor pertenece a otra finca, 9369013WJ9196G. En una foto oblicua pueden parecer un solo edificio.

## Repite el estudio

Desde la raíz, con [las herramientas instaladas](../../README.md#instalar), ejecuta estas órdenes.

```bash
npm run dossier -- examples/calle-ancha/zona.json --fotos 2
npm run lidar -- data/dossiers/calle-ancha/lidar.json --plan
npm run alturas -- data/dossiers/calle-ancha --plan
npm run auditar -- examples/calle-ancha/zona.json
blender -b --factory-startup --python-exit-code 1 -P tools/zones/render.py -- examples/calle-ancha/zona.json mirador
```

La consulta geográfica requiere Internet en la primera ejecución. El auditor y el render funcionan con los archivos incluidos. Alterna `conjunto`, `esquina`, `mirador` y `locales` en la última orden. El [archivo de zona](zona.json) fija las vistas de estudio y el eje local de la calle.

## Sigue la acera

![El eje cian atraviesa el plano de norte a sur. En naranja se ven los tramos candidatos y en amarillo la planta de Cabot](../../docs/casos/calle-ancha-planta.webp)

En la consulta de diciembre de 2026 aparecieron 438 partes y 23 posibles frentes. En `data/dossiers/calle-ancha/frentes.json` busca 9369014WJ9196G. A la izquierda en el sentido del eje se suman 16,32 m de frente candidato. El [algoritmo de selección](../../docs/catastro/README.md) propone tres locales a menos de 1,5 m. Comprueba quién ocupa cada hueco con la [ficha de comercios](../../docs/comercios/README.md).

![Anclajes, forja y dos miradores en el modelo](../../docs/casos/calle-ancha-mirador.webp)

El perfil de la tesela 599-4317 devuelve 328 puntos de suelo y 1 063 puntos de edificio en la huella erosionada. La mediana de cubierta es 22,03 m y el p95 llega a 23,25 m. La caja del modelo termina en Y 22,18 m. Antes de elevarla, localiza sobre la planta qué retornos superan la cornisa y comprueba el origen de alturas. La diferencia queda abierta.

## Procedencia

Casa Cabot HD de Rubén Moyano, *Albacete · mundo abierto*. Geometría y materiales originales del proyecto bajo [CC0](https://creativecommons.org/publicdomain/zero/1.0/). Texturas de síntesis y rótulos interpretados con tipografía [DejaVu](https://dejavu-fonts.github.io/License.html). Se descomprimieron las mallas y se convirtieron las texturas a PNG dentro de los GLB. Las marcas pertenecen a sus titulares. Consulta las [fuentes geográficas y créditos de las láminas](../../docs/casos/README.md). La escena incluye una finca aislada, sin la calle jugable completa.

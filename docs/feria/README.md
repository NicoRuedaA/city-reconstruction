# Puerta de Hierros · procedencia y cámaras

La puerta está en el acceso principal al Recinto Ferial de Albacete. Las fotos y los renders se pueden comparar sin conexión. Tras clonar el repositorio, abre [comparar.html](comparar.html) en un navegador. Arrastra la línea o usa las flechas. En GitHub el enlace muestra el código fuente del HTML.

## Fotografías

Hetemacaba tomó las tres fotos el 11 de septiembre de 2026. Se descargaron de Wikimedia Commons, con licencia [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Se han reducido a 1360 × 1024 y convertido a WebP, sin recortar ni corregir la perspectiva.

| Archivo | Original | Qué permite comprobar |
| --- | --- | --- |
| [foto-plaza.webp](foto-plaza.webp) | [Puerta de Hierros de Albacete (13989)](https://commons.wikimedia.org/wiki/File:Puerta_de_Hierros_de_Albacete_%2813989%29.jpg) | Las tres cubiertas y el mástil que oculta el centro |
| [foto-detalle.webp](foto-detalle.webp) | [Puerta de Hierros de Albacete (35131)](https://commons.wikimedia.org/wiki/File:Puerta_de_Hierros_de_Albacete_%2835131%29.jpg) | El arco, el alero y el frontón |
| [foto-interior.webp](foto-interior.webp) | [Puerta de Hierros](https://commons.wikimedia.org/wiki/File:Puerta_de_Hierros.jpg) | La cara interior, los apoyos y la profundidad del túnel |

## Qué se ha renderizado

Los archivos `ejercicio-*.webp` proceden de [puerta.py](../../examples/feria/puerta.py). Los archivos `modelo-*.webp` son renders de estudio del modelo detallado de **Albacete · mundo abierto**, revisión R6, aislado de la ciudad y con suelo plano. Ambos se hicieron en Blender 5.3.1 con Cycles. El ejemplo incluye el GLB didáctico, que se puede reconstruir sin descargar texturas ni usar fotografías como material.

El modelo de Albacete usa seis materiales y 52 679 triángulos en su versión de cerca. El nivel lejano tiene 4 455. El escudo pétreo se interpretó a partir de [Albacete Escudo oficial](https://commons.wikimedia.org/wiki/File:Albacete_Escudo_oficial.png), Ignacio Gavira, dominio público según Commons. Los renders muestran el trabajo de modelado, con iluminación y entorno distintos de los de la foto.

- Geometría y cámaras de trabajo adaptadas del proyecto Albacete · mundo abierto, Rubén Moyano. Los archivos de la ciudad de ejemplo y sus renders se ofrecen con [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Código bajo [MIT](../../LICENSE).
- La huella del recinto corresponde a la parcela 7973001WJ9177D de la [Dirección General del Catastro](https://www.sedecatastro.gob.es/), partes 6 a 10. Se utilizan dimensiones simplificadas del proyecto.
- Referencias geográficas del proyecto original, ortofoto PNOA-MA, relieve y PNOA-LiDAR del [IGN/CNIG](https://www.scne.es/) con atribución CC BY 4.0 y [© colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright) bajo ODbL. La plaza de prueba, las casas y el mobiliario son ilustrativos.

## Capturas de Open City

[Ejercicio](open-city-demo.webp) y [versión detallada](open-city-r6.webp) se capturaron en [Open City, de NicoRuedaA y colaboradores](https://github.com/NicoRuedaA/open-city/tree/9575138fadc33d7eaa45f32bb7e0410a66def843). Mismo distrito, cámara, 16 h, tiempo seco, calidad alta y fotograma 480. Consulta sus [créditos](https://github.com/NicoRuedaA/open-city/blob/9575138fadc33d7eaa45f32bb7e0410a66def843/CREDITS.md) y [fuentes y licencias](https://github.com/NicoRuedaA/open-city/blob/9575138fadc33d7eaa45f32bb7e0410a66def843/docs/FUENTES_Y_LICENCIAS.md) para el entorno. Los recursos de terceros conservan sus licencias.

Para la segunda prueba se sustituyó el GLB del ejercicio en una copia temporal por el modelo de Albacete, tras descomprimir meshopt, deshacer la cuantización y convertir las texturas WebP a PNG. El GLB R6 se conserva en el proyecto de origen. El repositorio público incluye sus imágenes y el modelo simplificado del ejercicio.

## Cómo leer las diferencias

Todas las cámaras usan 1,70 m sobre el suelo como **estimación**. Las distancias se miden en horizontal hasta el centro de la puerta, situado en X −1205,9 y Z −263,2 en Albacete. La posición del centro equivale a X 128 y Z 128 en el ejemplo de Open City.

| Ficha | Distancia | Uso |
| --- | ---: | --- |
| [plaza](../../examples/feria/plaza.json) | 70,78 m | Posición publicada para la foto 13989. Estimación de rumbo, inclinación y óptica |
| [gps](../../examples/feria/gps.json) | 59,24 m | Posición publicada para la foto 35131, apuntando al centro del conjunto |
| [detalle](../../examples/feria/detalle.json) | 17,20 m | Posición estimada sobre el eje a partir del encuadre de la misma foto |
| [juego](../../examples/feria/juego.json) | 31,00 m | Comparación con campo vertical de 60° en Blender y Open City |
| [frontal](../../examples/feria/frontal.json) | 54,07 m | Cámara de trabajo para comparar los tres cuerpos |
| [oblicua](../../examples/feria/oblicua.json) | 47,49 m | Cámara de trabajo para revisar el fondo y los aleros |

En la foto 35131, el arco y el alero ocupan casi todo el cuadro. La posición publicada deja ver las tres torres al usar el campo vertical estimado de 51°. Al ajustar la posición, el rumbo y la inclinación, conservamos ese campo. La proximidad visual no demuestra el punto de toma exacto. Un recorte o una óptica distinta también cambian las proporciones aparentes.

[Volver al ejercicio](../../README.md)

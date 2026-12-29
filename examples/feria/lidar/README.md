# Puerta de Hierros · muestra de LiDAR

Desde la raíz, ejecuta `npm run lidar -- --muestra`. Sigue la [guía ilustrada](../../../docs/lidar/README.md) para interpretar el alzado o repetir la descarga. La [ficha](puerta.json) usa dimensiones del [modelo simplificado](../puerta.py). El [índice HTTPS](indice.json) descarga estos mismos recortes.

**Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 [scne.es](https://www.scne.es/)**. IGN y organismos participantes, distribución CNIG. Recorte y adaptación de Rubén Moyano bajo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

| LAZ de la campaña CLM-ESTE 2025, H30 NPC01 | Puntos conservados |
| --- | ---: |
| [597-4318](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=12805753) | 12 884 |
| [598-4318](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=12784865) | 9 423 |

Estos dos fragmentos abarcan juntos un cuadrado de 60 m de lado centrado en E 597 998,11 y N 4 317 048,77 m (EPSG:25830). Conservan XYZ y clase 2 a 6, sin puntos marcados para exclusión, color ni tiempos de vuelo. Usa los originales del CNIG en otra zona.

## Nube del recinto

[feria.ply](feria.ply) contiene **416.359 puntos** de cuatro teselas de LiDAR-PNOA-cob3, campaña 2025 CLM-ESTE, huso 30 NPC01. Las claves son `597-4317`, `597-4318`, `598-4317` y `598-4318`. [Centro de Descargas del CNIG](https://centrodedescargas.cnig.es/CentroDescargas/lidar-tercera-cobertura) · [Guía del visor y regeneración](../../../docs/lidar/README.md#explorar-el-recinto-en-3d).

- Se transformaron los puntos desde EPSG:25830 al sistema local de [la puerta](puerta.json). X recorre la fachada hacia el norte, Y sigue el paseo hacia el Templete y Z crece hacia arriba. El recorte abarca X de −105 a 105 m e Y de −35 a 285 m.
- Se restaron 677,447 m, mediana de 2.267 puntos de suelo próximos a la puerta. Las cotas del resto de la plaza se refieren a ese mismo cero.
- PLY binario de orden little-endian, con XYZ en metros de 32 bits, RGB de 8 bits calculado por altura y el campo `classification` de 8 bits. Se conservan las clases 2 a 6 y se excluyen los retornos marcados para descarte. El [exportador](../../../tools/lidar/recinto.py) no incluye fotografías ni color del vuelo.

Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC-BY 4.0 [scne.es](https://www.scne.es/). IGN y organismos participantes, distribución CNIG. Recorte, proyección y escala de color de Rubén Moyano, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

# Caja universal CubeCell + BME680 — prototipo v1

Diseño paramétrico inicial en FreeCAD para las placas adaptadoras CubeCell v0 y v1 y la batería 18650. No incluye carcasa exterior para el sensor BME680.

## Archivos

- `CubeCell_BME680_v1.FCMacro`: genera el documento FreeCAD y exporta los STL.
- `CubeCell_BME680_Universal_v1.FCStd`: documento editable generado por la macro.
- `caja_base_v1.stl`, `caja_tapa_v1.stl`: piezas principales para imprimir.
- `logo_makers_bierzo_v1.stl`: placa con la marca en relieve para pegar o combinar con la tapa en el laminador.
- `freecad-build.log`: resultado local de la última ejecución (ignorado por Git).

Los archivos `.FCStd` y `.stl` los crea la macro al ejecutarla con FreeCAD. Si todavía no están presentes, abre `CubeCell_BME680_v1.FCMacro` desde FreeCAD o ejecútala desde la consola de Python de FreeCAD.

## Vista previa 3D

Base y tapa en vista explosionada, renderizadas desde los STL actuales:

<img src="vista_previa_base_tapa.png" alt="Vista 3D explosionada de la base y la tapa" width="700">

Vista lateral adicional para apreciar mejor el soporte de antena:

<img src="vista_previa_soporte_antena.png" alt="Vista lateral del soporte de antena" width="700">

Para regenerar ambas imágenes desde `3d/`, ejecuta con el Python incluido en FreeCAD:
`python -B -c "import render_pcb_caja as r; r.render_enclosure_previews()"`

## Compatibilidad considerada

Las dimensiones y agujeros se han tomado de los archivos KiCad. En FreeCAD, las placas de referencia incluyen los cuatro agujeros de montaje pasantes de Ø2 mm en estas coordenadas:

| Versión | Contorno PCB | Agujeros superiores (relativos al borde superior) | Agujeros inferiores |
|---|---:|---|---|
| v0 | 81,28 × 66,04 mm | x=3,81/77,47; y=25,40 mm | x=3,81/77,47; y=62,23 mm |
| v1 | 81,28 × 73,025 mm | x=3,81/77,47; y=25,40 mm | x=9,525/71,755; y=70,485 mm |

La pareja superior usa postes fijos de Ø6 mm; los puntos inferiores tienen pilotos separados sobre raíles estrechos, extendidos y con extremos redondeados para las posiciones v0 y v1. La huella del portapilas MPD BH-18650-PC2 está en ambas placas; se ha incluido un volumen de referencia oculto para revisar el espacio de la celda.

## Supuestos del prototipo

- Se elimina el pasacables lateral y se añaden tres ranuras redondeadas de ventilación en cada lateral, desplazadas hacia el extremo de la antena para separarlas de las pestañas de sujeción, dejando 19 mm desde el centro de las ranuras hasta el extremo de la antena. Se conservan las alturas originales. Una campana común por lateral cubre las tres ranuras: perfil de cápsula como la del prototipo v2, con techo y suelo planos tangentes a un casquete semicircular (Ø24 mm, altura 24 mm, z 7–31) que cierra el testero orientado hacia la antena; la boca queda abierta en el extremo opuesto para el intercambio de aire. Vuela 8 mm desde la cara exterior del muro con cascarón uniforme de 2 mm (techo, suelo, casquete y frente) y se apoya 0,4 mm en el muro. Desvía la lluvia directa, pero no sella la caja ni le da clasificación IP.
- La base incorpora en el centro de la cara del extremo opuesto a la batería un tubo tumbado, perpendicular a esa cara, para una antena compacta de 868 MHz de hasta 70 mm. Sobresale 70 mm, mide 14 mm de diámetro exterior y 10 mm de diámetro interior, y tiene la punta redondeada. Una transición cónica refuerza la unión con la cara. La tapa permanece plana; comprobar el ajuste con la antena y el coaxial reales.
- Las esquinas exteriores de base y tapa tienen un radio de 4 mm y los bordes superiores, de 0,8 mm. La cavidad conserva el espacio rectangular para las PCB. La placa del logo también está redondeada; no se modifican las letras ni el símbolo.
- La tapa es desmontable con cuatro tornillos M3. La ranura perimetral está pensada para cordón de silicona de 1,5 mm.
- El faldón de la tapa lleva alivios de Ø7,6 mm alrededor de los cuatro tornillos, con 1 mm de holgura radial sobre los resaltes de la base (Ø5,6 mm), para evitar interferencias en las esquinas.
- Los postes, los raíles inferiores y los tres apoyos redondeados bajo la pila tienen 4 mm de altura desde el suelo interior y alcanzan el mismo plano de apoyo del PCB. Los tornillos de rosca chapa son de 2 mm y usan pilotos de Ø1,5 mm.
- El documento FreeCAD coloca sobre la tapa una placa con el logotipo vectorial de Makers Bierzo, reutilizado de `hardware/Adaptador_CubeCell_v1/Custom_lib.pretty/logo_mb_50x17mm.kicad_mod`. Se exporta como STL separado para poder imprimirlo en otro color y pegarlo o combinarlo con la tapa en el laminador.
- La base tiene dos pestañas exteriores opuestas, anchas junto a la caja (60 mm) y estrechas hacia fuera, de 12 mm de vuelo y 4 mm de grosor, con esquinas redondeadas. Incluyen agujeros pasantes de Ø4,5 mm para tornillos M4 y ranuras de aligeramiento, inspiradas en la referencia visual. Sustituyen los agujeros de montaje en la base; se conservan las fijaciones de la PCB y los pilotos de la tapa.

## Impresión y validación

Es una primera versión geométrica: comprobar con la PCB real antes de imprimir la caja completa. Se recomienda imprimir primero una prueba de las pestañas y de los postes/ranuras.

- Material sugerido: PETG para prototipo exterior; ASA para exposición prolongada al sol si la impresora lo permite.
- Orientar base y tapa con la cara plana sobre la cama.
- Revisar tolerancias de impresora, ajuste de tornillos, acceso al USB y separación de la antena antes de cerrar.
- La macro mantiene un bloque de parámetros al principio para ajustar márgenes, alturas y agujeros.

Este diseño no sustituye pruebas de ajuste, resistencia UV, entrada de agua ni seguridad de la batería.

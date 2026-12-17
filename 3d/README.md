# Caja universal CubeCell + BME680 — prototipo v1

Diseño paramétrico inicial en FreeCAD para las placas adaptadoras CubeCell v0 y v1, batería 18650 y la plaquita BME680 separada que aparece en la fotografía.

## Archivos

- `CubeCell_BME680_v1.FCMacro`: genera el documento FreeCAD y exporta los STL.
- `CubeCell_BME680_Universal_v1.FCStd`: documento editable generado por la macro.
- `caja_base_v1.stl`, `caja_tapa_v1.stl`: piezas principales para imprimir.
- `soporte_sensor_v1.stl`, `visera_sensor_v1.stl`: soporte ajustable aproximado y visera ventilada.
- `logo_makers_bierzo_v1.stl`: placa con la marca en relieve para pegar o combinar con la tapa en el laminador.
- `freecad-build.log`: resultado local de la última ejecución (ignorado por Git).

Los archivos `.FCStd` y `.stl` los crea la macro al ejecutarla con FreeCAD. Si todavía no están presentes, abre `CubeCell_BME680_v1.FCMacro` desde FreeCAD o ejecútala desde la consola de Python de FreeCAD.

## Compatibilidad considerada

Las dimensiones y agujeros se han tomado de los archivos KiCad. En FreeCAD, las placas de referencia incluyen los cuatro agujeros de montaje pasantes de Ø2 mm en estas coordenadas:

| Versión | Contorno PCB | Agujeros superiores (relativos al borde superior) | Agujeros inferiores |
|---|---:|---|---|
| v0 | 81,28 × 66,04 mm | x=3,81/77,47; y=25,40 mm | x=3,81/77,47; y=62,23 mm |
| v1 | 81,28 × 73,025 mm | x=3,81/77,47; y=25,40 mm | x=9,525/71,755; y=70,485 mm |

La pareja superior usa postes fijos y las dos posiciones inferiores comparten ranuras diagonales. La huella del portapilas MPD BH-18650-PC2 está en ambas placas; se ha incluido un volumen de referencia oculto para revisar el espacio de la celda.

## Supuestos del prototipo

- La plaquita BME680 es una breakout típica de aproximadamente 16–20 mm por lado. El soporte deja una envolvente de 22 × 22 mm y usa ranuras para tolerar diferencias entre fabricantes.
- La caja principal tiene paso de cable de 6 mm hacia el soporte del sensor; verificar diámetro del cable y poner un pasamuros/prensaestopas adecuado.
- El soporte y la visera del sensor son piezas separadas en esta primera iteración; su anclaje final depende de comprobar la plaquita y el recorrido real del cable.
- Las esquinas exteriores de base y tapa tienen un radio de 4 mm y los bordes superiores, de 0,8 mm. La cavidad conserva el espacio rectangular para las PCB. El soporte y la visera del sensor también están redondeados, al igual que la placa del logo; no se modifican las letras ni el símbolo.
- La tapa es desmontable con cuatro tornillos M3. La ranura perimetral está pensada para cordón de silicona de 1,5 mm.
- El documento FreeCAD coloca sobre la tapa una placa con el logotipo vectorial de Makers Bierzo, reutilizado de `hardware/Adaptador_CubeCell_v1/Custom_lib.pretty/logo_mb_50x17mm.kicad_mod`. Se exporta como STL separado para poder imprimirlo en otro color y pegarlo o combinarlo con la tapa en el laminador.
- La base tiene dos pestañas exteriores opuestas, anchas junto a la caja (60 mm) y estrechas hacia fuera, de 12 mm de vuelo y 4 mm de grosor, con esquinas redondeadas. Incluyen agujeros pasantes de Ø4,5 mm para tornillos M4 y ranuras de aligeramiento, inspiradas en la referencia visual. Sustituyen los agujeros de montaje en la base; se conservan las fijaciones de la PCB, los pilotos de la tapa y el pasacables del sensor.
- La visera tiene aberturas para que el sensor mida el aire. **No es una caja estanca ni tiene clasificación IP**; evitar lluvia directa y comprobar condensación, radiación solar y lecturas en el montaje real.

## Impresión y validación

Es una primera versión geométrica: comprobar con la PCB real antes de imprimir la caja completa. Se recomienda imprimir primero el soporte del sensor y una prueba de los postes/ranuras.

- Material sugerido: PETG para prototipo exterior; ASA para exposición prolongada al sol si la impresora lo permite.
- Orientar base y tapa con la cara plana sobre la cama.
- Revisar tolerancias de impresora, ajuste de tornillos, recorrido del cable, acceso al USB y separación de la antena antes de cerrar.
- La macro mantiene un bloque de parámetros al principio para ajustar márgenes, alturas, agujeros y medidas del sensor.

Este diseño no sustituye pruebas de ajuste, resistencia UV, entrada de agua ni seguridad de la batería.

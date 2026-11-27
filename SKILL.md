---
name: cjg_donacion
description: Arma un contrato de donación de dinero en PDF con el formato del estudio (modelo Caucas) a partir de partes, CBU, monto y fecha de transferencia. Usar con /cjg_donacion.
---

# cjg_donacion — Contrato de donación de dinero en PDF

Genera el contrato de donación con el formato del estudio (modelo "Contrato Donación Caucas"): A4, una
página, título centrado con línea, texto justificado en DejaVu Sans, cláusulas con título en el mismo
renglón ("PRIMERA — OBJETO. …") y firmas con línea arriba, nombre en negrita y DNI.
Es la versión de donación de la skill cjg_mutuo: **no tiene cláusula de devolución**. Al contrario,
la cláusula CUARTA aclara que no es préstamo y que no hay obligación de devolver.

## 1. Datos que hay que pedir

Cristian pasa los datos; si falta alguno de los obligatorios, preguntar todo lo que falte en un solo mensaje antes de generar.

**Obligatorios**
- **Partes:** quién dona (donante) y quién recibe (donatario/a). De cada una: nombre completo, DNI, CUIL y domicilio. Si manda fotos del DNI, sacar los datos de ahí: el frente tiene el nombre, el DNI y el sexo, y el dorso el domicilio y el CUIL. Cotejar con la zona MRZ.
- **CBU/CVU** de la cuenta que envía y de la que recibe. Si es CVU, poner `"tipo_cuenta": "CVU"`.
- **Monto** donado.
- **Fecha de la transferencia.**

**Con valores por defecto (avisar cuál se usó)**
- Fecha del contrato: la misma que la transferencia, salvo que diga otra cosa. Si pide dejarla en blanco para completar a mano (como en el modelo Caucas), usar `"fecha_contrato": null`: el día queda como "________" y el mes y el año salen de la transferencia.
- Ciudad: la del domicilio de las partes si coinciden. Si no, preguntar.
- Sexo: sale del DNI. Define "EL DONANTE / LA DONANTE", "EL DONATARIO / LA DONATARIA" y "Sr./Sra.".

**Validaciones antes de generar**
- Cada CBU o CVU tiene 22 dígitos.
- El CUIL coincide con el DNI.
- Si el pedido habla de devolución, cuotas o interés, no es una donación: avisar y sugerir `/cjg_mutuo`.

## 2. Generar

0. Si `scripts/generar_donacion.py` no está disponible, escribirlo en el directorio de trabajo con el contenido completo del Anexo A (también está en el repo GitHub `cjg044-wq/cjg_donacion`).
1. Escribir un JSON con la estructura del Anexo B (`ejemplos/datos_ejemplo.json`):
   - `fecha_contrato` (AAAA-MM-DD o `null` para dejarla en blanco) y `fecha_transferencia` (AAAA-MM-DD).
   - `donante` / `donatario`: `nombre`, `sexo` (M/F), `dni` (con puntos), `cuil`, `domicilio` (texto completo, ej. "Osvaldo Soriano 1583, barrio Castelli 1, ciudad de Río Cuarto, provincia de Córdoba"), `cbu`, `tipo_cuenta` (opcional, CBU por defecto).
   - `monto`: número.
   - `clausulas_extra`: lista de `{"titulo","texto"}`, que se insertan antes de CONFORMIDAD.
2. Ejecutar `python3 scripts/generar_donacion.py datos.json Contrato_Donacion_<Apellido>.pdf`. Requiere reportlab y fuentes DejaVu.
3. Verificar con `pdftotext` que monto, fechas y CBU estén bien y que entre en una página. Renderizar la página y mirarla.
4. Entregar el PDF directamente.

## 3. Cláusulas que genera

1. Encabezado: lugar, fecha, partes con DNI, CUIL y domicilio. Las partes "convienen documentar y ratificar una donación de dinero".
2. PRIMERA — OBJETO: donación voluntaria, a título gratuito y sin cargo, con el monto en letras y números.
3. SEGUNDA — TRANSFERENCIA BANCARIA: fecha y CBU de origen y de destino.
4. TERCERA — RECEPCIÓN Y ACEPTACIÓN: la entrega queda cumplida.
5. CUARTA — NATURALEZA DE LA OPERACIÓN: es una liberalidad; no es préstamo ni pago, y no hay obligación de devolver.
6. QUINTA — FECHA DEL INSTRUMENTO Y CONSTANCIAS: el comprobante de la transferencia puede adjuntarse.
7. Cláusulas extra, si las hay.
8. CONFORMIDAD: dos ejemplares.

Los tiempos verbales se ajustan solos según cómo se compara la fecha del contrato con la de la transferencia:

| Caso | Cláusula PRIMERA | Cláusula SEGUNDA |
|---|---|---|
| Transferencia anterior o fecha en blanco (como el modelo Caucas) | "manifiesta que ha donado" | "se realizó" |
| Mismo día | "dona en este acto" | "se realiza" |
| Transferencia posterior | "dona" | "se realizará" |

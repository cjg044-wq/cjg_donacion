#!/usr/bin/env python3
"""Genera un CONTRATO DE DONACIÓN DE DINERO en PDF (formato "Contrato Donación Caucas").

Uso:  python3 generar_donacion.py datos.json salida.pdf
Ver ejemplos/datos_ejemplo.json para la estructura de los datos.
"""
import json
import sys
from datetime import date

from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.platypus.flowables import HRFlowable

# ---------------------------------------------------------------- números en letras
_U = ["", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez",
      "once", "doce", "trece", "catorce", "quince", "dieciséis", "diecisiete", "dieciocho",
      "diecinueve", "veinte", "veintiuno", "veintidós", "veintitrés", "veinticuatro",
      "veinticinco", "veintiséis", "veintisiete", "veintiocho", "veintinueve"]
_D = ["", "", "", "treinta", "cuarenta", "cincuenta", "sesenta", "setenta", "ochenta", "noventa"]
_C = ["", "ciento", "doscientos", "trescientos", "cuatrocientos", "quinientos", "seiscientos",
      "setecientos", "ochocientos", "novecientos"]


def _hasta999(n):
    if n == 0:
        return ""
    if n == 100:
        return "cien"
    c, r = divmod(n, 100)
    parts = [_C[c]] if c else []
    if r < 30:
        if r:
            parts.append(_U[r])
    else:
        d, u = divmod(r, 10)
        parts.append(_D[d] + (" y " + _U[u] if u else ""))
    return " ".join(parts)


def letras(n, apocope=True):
    """Entero a letras. apocope=True: 'un', 'veintiún' (para 'un millón', 'veintiún mil pesos')."""
    n = int(n)
    if n == 0:
        return "cero"
    millones, resto = divmod(n, 1_000_000)
    miles, unidades = divmod(resto, 1000)
    out = []
    if millones:
        out.append("un millón" if millones == 1 else letras(millones) + " millones")
    if miles:
        out.append("mil" if miles == 1 else _apoc(_hasta999(miles)) + " mil")
    if unidades:
        txt = _hasta999(unidades)
        out.append(_apoc(txt) if apocope else txt)
    return " ".join(out)


def _apoc(txt):
    if txt.endswith("veintiuno"):
        return txt[:-9] + "veintiún"
    if txt.endswith("uno"):
        return txt[:-3] + "un"
    return txt


def pesos(monto):
    m = int(round(monto))
    txt = letras(m)
    return f"PESOS {txt.upper()} ($ {m:,.0f})".replace(",", ".")


MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def d(s):
    return date.fromisoformat(s)


def dia_txt(f):
    return f"{letras(f.day, apocope=False)} ({f.day})"


def fecha_larga(f):
    return f"{dia_txt(f)} de {MESES[f.month - 1]} de {f.year}"


def sumar_meses(f, n, dia):
    m = f.month - 1 + n
    return date(f.year + m // 12, m % 12 + 1, dia)


# ---------------------------------------------------------------- textos
def roles(p, rol):
    """Devuelve (tratamiento con artículo, rol con artículo). Ej: ('la Sra.', 'LA DONATARIA')."""
    fem = p.get("sexo", "M").upper().startswith("F")
    if rol == "DONATARIO":
        rol_txt = "LA DONATARIA" if fem else "EL DONATARIO"
    else:
        rol_txt = "LA DONANTE" if fem else "EL DONANTE"
    return ("la Sra." if fem else "el Sr."), rol_txt


BLANCO = "________"


def construir(datos):
    dte, dto = datos["donante"], datos["donatario"]
    tr_dte, DTE = roles(dte, "DONANTE")
    tr_dto, DTO = roles(dto, "DONATARIO")
    ciudad = datos.get("ciudad", "Córdoba")
    provincia = datos.get("provincia", "Córdoba")
    f_tr = d(datos["fecha_transferencia"])
    monto = datos["monto"]
    # Sin fecha_contrato: se deja el día en blanco (como el modelo Caucas), con el mes y año de la transferencia.
    f_con = d(datos["fecha_contrato"]) if datos.get("fecha_contrato") else None

    if f_con is None or f_tr < f_con:
        dona, verbo = "manifiesta que ha donado", "se realizó"
        recibe = "declara haber recibido"
        cumplida = "las partes reconocen que la entrega del dinero ya se encuentra cumplida"
    elif f_tr == f_con:
        dona, verbo = "dona en este acto", "se realiza"
        recibe = "declara recibir"
        cumplida = "las partes reconocen que la entrega del dinero queda cumplida con dicha transferencia"
    else:
        dona, verbo = "dona", "se realizará"
        recibe = "recibirá"
        cumplida = "las partes reconocen que la entrega del dinero quedará cumplida con dicha transferencia"

    if f_con:
        encab = (f"a los {letras(f_con.day, apocope=False)} ({f_con.day}) días del mes de "
                 f"{MESES[f_con.month - 1]} de {f_con.year}")
        suscribe = fecha_larga(f_con)
    else:
        ref = f_tr
        encab = f"a los {BLANCO} días del mes de {MESES[ref.month - 1]} de {ref.year}"
        suscribe = f"{BLANCO} de {MESES[ref.month - 1]} de {ref.year}"

    def parte(p, tr, rol_txt):
        return (f"{tr} {p['nombre'].upper()}, DNI Nº {p['dni']}, CUIL {p['cuil']}, "
                f"con domicilio en {p['domicilio']}, en adelante {rol_txt}")

    cl = [
        f"En la ciudad de {ciudad}, provincia de {provincia}, República Argentina, {encab}, entre "
        f"{parte(dte, tr_dte, DTE)}; y {parte(dto, tr_dto, DTO)}; convienen documentar y ratificar una "
        f"donación de dinero, con arreglo a las siguientes cláusulas:",

        f"PRIMERA — OBJETO. {DTE} {dona} a {DTO}, en forma voluntaria y a título gratuito, sin cargo ni "
        f"contraprestación, la suma de {pesos(monto)}, que {DTO} acepta expresamente.",

        f"SEGUNDA — TRANSFERENCIA BANCARIA. Las partes dejan constancia de que la entrega del dinero "
        f"correspondiente a la donación {verbo} el día {fecha_larga(f_tr)}, mediante transferencia "
        f"bancaria por el importe indicado en la cláusula primera, desde la cuenta identificada con "
        f"{dte.get('tipo_cuenta', 'CBU')} {dte['cbu']}, de titularidad de {DTE}, hacia la cuenta "
        f"identificada con {dto.get('tipo_cuenta', 'CBU')} {dto['cbu']}, de titularidad de {DTO}.",

        f"TERCERA — RECEPCIÓN Y ACEPTACIÓN. {DTO} reconoce y {recibe} en su cuenta bancaria el importe "
        f"donado, presta plena conformidad con la operación y acepta la donación en todos sus términos. "
        f"En consecuencia, {cumplida}.",

        f"CUARTA — NATURALEZA DE LA OPERACIÓN. Ambas partes declaran que la transferencia individualizada "
        f"responde exclusivamente a una liberalidad de {DTE}; no constituye préstamo, pago por bienes o "
        f"servicios ni origina obligación convencional de devolución a cargo de {DTO}, sin perjuicio de lo "
        f"que pudiera corresponder por disposición legal.",

        f"QUINTA — FECHA DEL INSTRUMENTO Y CONSTANCIAS. El presente documento se suscribe el {suscribe}, "
        f"con el único objeto de dejar constancia escrita de la donación efectuada mediante transferencia "
        f"el {f_tr.day} de {MESES[f_tr.month - 1]} de {f_tr.year}. El comprobante bancario de la "
        f"transferencia podrá adjuntarse al presente como documentación respaldatoria.",
    ]

    ord_ = ["SEXTA", "SÉPTIMA", "OCTAVA", "NOVENA", "DÉCIMA"]
    i = 0
    for extra in datos.get("clausulas_extra", []):
        cl.append(f"{ord_[i]} — {extra['titulo'].upper()}. {extra['texto']}")
        i += 1
    cl.append(f"{ord_[i]} — CONFORMIDAD. Leído el presente y en prueba de conformidad, las partes lo firman "
              f"en dos (2) ejemplares de un mismo tenor y a un solo efecto, en el lugar y fecha indicados.")
    return cl


# ---------------------------------------------------------------- PDF
def generar(datos, salida):
    fdir = "/usr/share/fonts/truetype/dejavu/"
    pdfmetrics.registerFont(TTFont("DV", fdir + "DejaVuSans.ttf"))
    pdfmetrics.registerFont(TTFont("DVB", fdir + "DejaVuSans-Bold.ttf"))
    title = ParagraphStyle("t", fontName="DVB", fontSize=12, alignment=TA_CENTER, leading=15)
    body = ParagraphStyle("b", fontName="DV", fontSize=8.6, leading=14.2, alignment=TA_JUSTIFY,
                          spaceAfter=10)
    sn = ParagraphStyle("s", fontName="DVB", fontSize=7.6, leading=10)
    sd = ParagraphStyle("d", fontName="DV", fontSize=7.2, leading=10)

    story = [Spacer(1, 4 * mm), Paragraph("CONTRATO DE DONACIÓN DE DINERO", title), Spacer(1, 2 * mm),
             HRFlowable(width="100%", thickness=0.8, color="black", spaceBefore=2, spaceAfter=12)]
    story += [Paragraph(c, body) for c in construir(datos)]
    story.append(Spacer(1, 14 * mm))

    dte, dto = datos["donante"], datos["donatario"]
    w = A4[0] - 40 * mm
    sig = Table([[Paragraph(dte["nombre"].upper(), sn), "", Paragraph(dto["nombre"].upper(), sn)],
                 [Paragraph("DNI " + dte["dni"], sd), "", Paragraph("DNI " + dto["dni"], sd)]],
                colWidths=[w * 0.46, w * 0.08, w * 0.46])
    sig.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (0, 0), 0.7, "black"), ("LINEABOVE", (2, 0), (2, 0), 0.7, "black"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, 0), 5),
        ("TOPPADDING", (0, 1), (-1, 1), 0)]))
    story.append(sig)

    SimpleDocTemplate(salida, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm,
                      bottomMargin=16 * mm, title="CONTRATO DE DONACIÓN DE DINERO").build(story)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Uso: python3 generar_donacion.py datos.json salida.pdf")
    with open(sys.argv[1], encoding="utf-8") as fh:
        generar(json.load(fh), sys.argv[2])
    print("PDF generado:", sys.argv[2])

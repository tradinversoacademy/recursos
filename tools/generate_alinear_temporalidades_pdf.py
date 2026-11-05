"""Guía para alinear temporalidades: la alta da la dirección, la baja la entrada.

Reutiliza el estilo de la guía de los FVG.
"""

from pathlib import Path

from reportlab.lib.colors import Color, white
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from generate_tipos_fvg_pdf import (
    BLUE, DARK, GREEN, ICE, INK, LINE, LOGO, MUTED, NAVY, PAPER, RED, SKY,
    checklist_row, page_base, page_title, paragraph,
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output" / "pdf" / "alinear-temporalidades.pdf"
W, H = A4

# (alta, baja, veces, para quién)
PAREJAS = [
    ("4 HORAS", "15 MINUTOS", "x16", "La más tranquila: pocas operaciones y más tiempo para decidir."),
    ("1 HORA", "5 MINUTOS", "x12", "La del ejemplo: intradía con referencias claras de sesión."),
    ("15 MINUTOS", "5 MINUTOS", "x3", "Intradía rápido: la zona y la entrada están muy cerca."),
    ("5 MINUTOS", "1 MINUTO", "x5", "La más rápida: exige estar delante de la pantalla."),
]

# Ejemplo del Reel. Gráfico de 1 hora: dos máximos iguales en 100 dejan
# liquidez por encima; la última vela la barre (103) y cierra dentro (98).
VELAS_1H = [
    (86, 90, 91, 85), (90, 94, 95, 89), (94, 92, 96, 91), (92, 97, 98, 91),
    (97, 95, 100, 94), (95, 92, 96, 90), (92, 88, 93, 87), (88, 93, 94, 87),
    (93, 97, 98, 92), (97, 99, 100, 96), (99, 98, 103, 97),
]
MAXIMO = 100
MINIMOS = 87
# Gráfico de 5 minutos tras el barrido: vuelve al máximo, lo rechaza, cierra
# por debajo (confirmación) y cae hasta los mínimos anteriores.
VELAS_5M = [
    (98, 100, 101, 97.5), (100, 102, 102.5, 99.5), (102, 101.5, 103, 101),
    (101.5, 99, 102.6, 98.6),
    (99, 97, 99.5, 96.5), (97, 94, 97.5, 93.5), (94, 92, 94.5, 91), (92, 89, 92.5, 88.5),
    (89, 90, 90.5, 87.5), (90, 87.5, 90.5, 86.8),
]
CONFIRMA = 3
ENTRADA = 99
STOP = 104


def velas_panel(c, x, y, width, height, velas, suelo, techo, titulo):
    c.setFillColor(PAPER)
    c.setStrokeColor(LINE)
    c.roundRect(x, y - height, width, height, 7, fill=1, stroke=1)
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(x + 12, y - 16, titulo)
    pad_top, pad_bottom = 28, 22
    base = y - height + pad_bottom
    alto = height - pad_top - pad_bottom

    def py(precio):
        return base + (precio - suelo) / (techo - suelo) * alto

    zona_x = x + 14
    zona_w = width - 98
    paso = zona_w / len(velas)
    ancho = min(10, paso * 0.55)

    def vx(i):
        return zona_x + paso * (i + 0.5)

    for i, (o, cl, h, l) in enumerate(velas):
        color = GREEN if cl >= o else RED
        c.setStrokeColor(color)
        c.setFillColor(color)
        c.setLineWidth(1.1)
        c.line(vx(i), py(l), vx(i), py(h))
        abajo = py(min(o, cl))
        c.rect(vx(i) - ancho / 2, abajo, ancho, max(py(max(o, cl)) - abajo, 1.6), fill=1, stroke=0)
    return py, vx, zona_x, zona_w


def nivel(c, py, x0, x1, precio, texto, color, dash=True, abajo=False):
    c.setStrokeColor(color)
    c.setLineWidth(1)
    if dash:
        c.setDash(4, 3)
    c.line(x0, py(precio), x1, py(precio))
    c.setDash()
    c.setFillColor(color)
    c.setFont("Helvetica-Bold", 6.8)
    c.drawString(x1 + 5, py(precio) - (9 if abajo else 2.4), texto)


def ejemplo_chart(c, x, y, width, height):
    mitad = (width - 14) / 2
    # 1 hora: la zona y la dirección.
    py, vx, zx, zw = velas_panel(c, x, y, mitad, height, VELAS_1H, 82, 106, "1 HORA · LA DIRECCIÓN")
    nivel(c, py, zx, zx + zw, MAXIMO, "LIQUIDEZ", NAVY)
    nivel(c, py, zx, zx + zw, MINIMOS, "MÍNIMOS", GREEN)
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 7)
    o, cl, h, l = VELAS_1H[-1]
    c.drawRightString(vx(len(VELAS_1H) - 1) - 7, py(h) - 2, "BARRIDO")
    c.setFillColor(RED)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(x + 12, y - height + 8, "BUSCAS VENTAS")

    # 5 minutos: la entrada.
    x2 = x + mitad + 14
    py, vx, zx, zw = velas_panel(c, x2, y, mitad, height, VELAS_5M, 82, 106, "5 MINUTOS · LA ENTRADA")
    nivel(c, py, zx, zx + zw, MAXIMO, "MÁXIMO 1H", NAVY)
    nivel(c, py, vx(CONFIRMA), zx + zw, STOP, "STOP", RED, dash=False)
    nivel(c, py, vx(CONFIRMA), zx + zw, ENTRADA, "ENTRADA", BLUE, dash=False, abajo=True)
    nivel(c, py, zx, zx + zw, MINIMOS, "OBJETIVO", GREEN)
    o, cl, h, l = VELAS_5M[CONFIRMA]
    c.setFillColor(DARK)
    c.circle(vx(CONFIRMA), py(l) - 11, 6.5, fill=1, stroke=0)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 7.5)
    c.drawCentredString(vx(CONFIRMA), py(l) - 13.6, "C")
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 7)
    c.drawString(x2 + 12, y - 29, "C · RECHAZA EL MÁXIMO Y CIERRA DEBAJO")
    c.setFillColor(MUTED)
    c.setFont("Helvetica-Bold", 7.5)
    c.drawString(x2 + 12, y - height + 8, "OBJETIVO: LOS MÍNIMOS ANTERIORES")

    # Flecha entre los dos paneles.
    c.setFillColor(BLUE)
    cy = y - height / 2
    ax = x + mitad + 7
    p = c.beginPath()
    p.moveTo(ax - 5, cy + 7)
    p.lineTo(ax + 5, cy)
    p.lineTo(ax - 5, cy - 7)
    p.close()
    c.drawPath(p, fill=1, stroke=0)


def parejas_grafico(c, y):
    """Las cuatro parejas: alta -> baja, con cuántas veces las separa."""
    alto = 70
    for alta, baja, veces, nota in PAREJAS:
        c.setFillColor(PAPER)
        c.setStrokeColor(LINE)
        c.roundRect(38, y - alto, W - 76, alto, 7, fill=1, stroke=1)
        c.setFillColor(DARK)
        c.roundRect(52, y - 50, 120, 32, 6, fill=1, stroke=0)
        c.setFillColor(white)
        c.setFont("Helvetica-Bold", 11)
        c.drawCentredString(112, y - 38, alta)
        c.setFillColor(MUTED)
        c.setFont("Helvetica", 6.5)
        c.drawCentredString(112, y - 60, "DIRECCIÓN Y ZONA")
        c.setStrokeColor(BLUE)
        c.setLineWidth(1.6)
        c.line(180, y - 34, 214, y - 34)
        c.setFillColor(BLUE)
        p = c.beginPath()
        p.moveTo(214, y - 29)
        p.lineTo(222, y - 34)
        p.lineTo(214, y - 39)
        p.close()
        c.drawPath(p, fill=1, stroke=0)
        c.setFillColor(BLUE)
        c.roundRect(228, y - 50, 120, 32, 6, fill=1, stroke=0)
        c.setFillColor(white)
        c.setFont("Helvetica-Bold", 11)
        c.drawCentredString(288, y - 38, baja)
        c.setFillColor(MUTED)
        c.setFont("Helvetica", 6.5)
        c.drawCentredString(288, y - 60, "ENTRADA")
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(364, y - 28, f"{veces} más pequeña")
        paragraph(c, nota, 364, y - 43, W - 38 - 364 - 10, size=8.3, leading=10.6)
        y -= alto + 10
    return y


def cajas(c, items, yy, alto_caja, tonos=None):
    for indice, (tag, titulo, texto) in enumerate(items):
        tono = tonos[indice] if tonos else BLUE
        c.setFillColor(PAPER)
        c.setStrokeColor(LINE)
        c.roundRect(38, yy - alto_caja, W - 76, alto_caja, 7, fill=1, stroke=1)
        c.setFillColor(tono)
        c.roundRect(38, yy - alto_caja, 104, alto_caja, 7, fill=1, stroke=0)
        c.setFillColor(white)
        c.setFont("Helvetica-Bold", 9.5)
        c.drawCentredString(90, yy - alto_caja / 2 - 3, tag)
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 12.5)
        c.drawString(158, yy - 28, titulo)
        paragraph(c, texto, 158, yy - 47, W - 212, size=9, leading=12.2)
        yy -= alto_caja + 12
    return yy


def nota(c, kicker, titulo, texto, oscuro=True, y0=62, alto=76):
    c.setFillColor(DARK if oscuro else ICE)
    c.roundRect(38, y0, W - 76, alto, 7, fill=1, stroke=0)
    c.setFillColor(SKY if oscuro else BLUE)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(54, y0 + alto - 22, kicker)
    c.setFillColor(white if oscuro else INK)
    c.setFont("Helvetica-Bold", 12.5)
    c.drawString(54, y0 + alto - 43, titulo)
    paragraph(c, texto, 54, y0 + alto - 61, W - 108, size=9, leading=12,
              color=Color(1, 1, 1, 0.76) if oscuro else MUTED)


def build():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(OUTPUT), pagesize=A4)
    c.setTitle("Alinear temporalidades - TRADINVERSO")
    c.setAuthor("TRADINVERSO")

    # Portada
    c.setFillColor(DARK)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(BLUE)
    c.rect(0, H - 18, W, 18, fill=1, stroke=0)
    c.setFillColor(white)
    c.roundRect(40, H - 118, 82, 82, 6, fill=1, stroke=0)
    c.drawImage(str(LOGO), 49, H - 109, width=64, height=64, preserveAspectRatio=True, mask="auto")
    c.setFillColor(SKY)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(40, H - 170, "TEMPORALIDAD ALTA - TEMPORALIDAD BAJA - ENTRADA")
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 30)
    c.drawString(40, H - 220, "ALINEA TUS")
    c.drawString(40, H - 260, "TEMPORALIDADES")
    c.setFont("Helvetica-Bold", 19)
    c.drawString(40, H - 294, "LA ALTA DIRIGE, LA BAJA EJECUTA")
    paragraph(
        c,
        "Qué temporalidad mirar para la dirección, en cuál buscar la entrada y cómo usarlas juntas sin cambiar de gráfico cada cinco minutos.",
        40, H - 338, W - 80, size=11.5, leading=16, color=Color(1, 1, 1, 0.76),
    )
    box_w = (W - 96) / 4
    for indice, (alta, baja, veces, _nota) in enumerate(PAREJAS):
        bx = 40 + indice * (box_w + 5.3)
        c.setFillColor(NAVY)
        c.setStrokeColor(BLUE)
        c.roundRect(bx, H - 470, box_w, 76, 5, fill=1, stroke=1)
        c.setFillColor(SKY)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(bx + 10, H - 420, alta)
        c.setFillColor(white)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(bx + 10, H - 447, "→ " + baja)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(40, 66, "TRADINVERSO")
    c.setFillColor(Color(1, 1, 1, 0.55))
    c.setFont("Helvetica", 8.5)
    c.drawString(40, 49, "Recurso educativo - davidrosell.fx")
    c.showPage()

    # Página 2 - La idea
    page_base(c, "La idea", 2)
    page_title(
        c,
        "01 - Dos gráficos, dos trabajos",
        "La alta te da la dirección, la baja la entrada",
        "Cada temporalidad responde a una pregunta distinta. Si las mezclas, acabas cambiando de gráfico sin parar o entrando en contra de lo que te dice el gráfico grande.",
    )
    cajas(c, [
        ("ALTA", "Dónde está la liquidez y hacia dónde ir",
         "En la temporalidad alta marcas los máximos y mínimos donde se acumula la liquidez y esperas a que el precio la barra. Ese barrido te dice qué buscas: ventas si barre un máximo, compras si barre un mínimo."),
        ("BAJA", "Cuándo entrar y dónde poner el stop",
         "En la temporalidad baja no decides la dirección: solo buscas la confirmación de que el precio rechaza la zona. Te da una entrada más precisa y un stop más corto."),
        ("ALINEADAS", "La baja solo opera a favor de la alta",
         "Si la alta te dice ventas, en la baja solo buscas ventas. Una señal de compra en 5 minutos no vale nada si la hora acaba de barrer un máximo."),
    ], H - 236, 104, tonos=[DARK, BLUE, NAVY])
    nota(c, "LOS DOS ERRORES QUE EVITA", "Cambiar de gráfico y liarte. Entrar contra la dirección.",
         "Una pareja fija resuelve el primero; operar solo a favor de la alta, el segundo.", y0=62, alto=78)
    c.showPage()

    # Página 3 - Las parejas
    page_base(c, "Las cuatro parejas", 3)
    page_title(
        c,
        "02 - Qué baja usar con cada alta",
        "Cuatro parejas que funcionan",
        "La temporalidad baja tiene que ser lo bastante pequeña para afinar la entrada, pero no tanto que pierdas de vista la zona. Estas son las parejas que usamos.",
    )
    yy = parejas_grafico(c, H - 236)
    paragraph(c, "Entre la alta y la baja hay entre 3 y 16 veces de diferencia. Es el margen que se usa en el análisis multitemporal clásico: menos, y las dos dicen lo mismo; mucho más, y la baja no tiene nada que ver con la alta.",
              38, yy - 8, W - 76, size=9, leading=12.4)
    nota(c, "REGLA", "Elige una pareja y no la cambies a mitad de sesión.",
         "Bajar a 1 minuto porque en 5 no ves la entrada es buscar una excusa para entrar, no una confirmación.", y0=62, alto=78)
    c.showPage()

    # Página 4 - El ejemplo
    page_base(c, "El ejemplo", 4)
    page_title(
        c,
        "03 - De 1 hora a 5 minutos",
        "Barrido en la hora, entrada en cinco",
        "El mismo movimiento visto en las dos temporalidades. La hora te dice qué buscar; los cinco minutos, cuándo entrar.",
    )
    ejemplo_chart(c, 38, H - 222, W - 76, 280)
    pasos = [
        ("Barrido en 1 hora", "El precio supera el máximo y recoge la liquidez que había encima. Después de ese barrido, buscas ventas."),
        ("Bajas a 5 minutos", "El precio vuelve al máximo de la hora, lo rechaza y una vela cierra por debajo. Esa es la confirmación."),
        ("Stop y objetivo", "Stop por encima del máximo del barrido. Objetivo en los mínimos anteriores, que marcas en la temporalidad alta."),
    ]
    yy = H - 528
    for indice, (titulo, texto) in enumerate(pasos):
        c.setFillColor(BLUE)
        c.roundRect(38, yy - 22, 26, 22, 5, fill=1, stroke=0)
        c.setFillColor(white)
        c.setFont("Helvetica-Bold", 9)
        c.drawCentredString(51, yy - 15, f"0{indice + 1}")
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 12.5)
        c.drawString(76, yy - 15, titulo)
        paragraph(c, texto, 76, yy - 32, W - 114, size=9.2, leading=12)
        yy -= 62
    nota(c, "LA COMPRA ES IGUAL, AL REVÉS", "Barrido de un mínimo en la alta, compras en la baja.",
         "El precio vuelve al mínimo, lo rechaza y cierra por encima. Stop debajo, objetivo en los máximos anteriores.",
         oscuro=False, y0=50, alto=74)
    c.showPage()

    # Página 5 - Paso a paso
    page_base(c, "Paso a paso", 5)
    page_title(
        c,
        "04 - El proceso completo",
        "Cinco pasos, siempre en el mismo orden",
        "Primero la alta, después la baja. Nunca al revés: si empiezas por la baja, cualquier vela te parece una oportunidad.",
    )
    cajas(c, [
        ("1 · ALTA", "Marca la liquidez",
         "Máximos y mínimos claros de la temporalidad alta: los del día anterior, los de la sesión o máximos y mínimos iguales. Ahí está el objetivo del mercado."),
        ("2 · ALTA", "Espera el barrido",
         "Que el precio supere el nivel y recoja la liquidez no es la entrada: es lo que te dice en qué dirección vas a buscarla."),
        ("3 · BAJA", "Baja a tu pareja",
         "4 horas a 15 minutos, 1 hora a 5, 15 a 5 o 5 a 1. La que elegiste antes de empezar."),
        ("4 · BAJA", "Espera la confirmación",
         "El precio vuelve al nivel barrido, lo rechaza y cierra al otro lado. Sin ese cierre no hay entrada, por bonito que se vea el barrido."),
        ("5 · RIESGO", "Stop detrás, objetivo en la alta",
         "Stop por encima del máximo del barrido (o por debajo del mínimo). El objetivo es la liquidez contraria de la temporalidad alta."),
    ], H - 236, 74, tonos=[DARK, DARK, BLUE, BLUE, NAVY])
    c.showPage()

    # Página 6 - Errores
    page_base(c, "Errores", 6)
    page_title(
        c,
        "05 - Lo que rompe la alineación",
        "Cuatro errores frecuentes",
        "Casi todos los problemas con las temporalidades vienen de usar un gráfico para algo que no le toca.",
    )
    cajas(c, [
        ("SALTAR", "Cambiar de gráfico buscando una entrada",
         "Pasar de 5 a 1 minuto, o de 1 hora a 15, porque en tu pareja no ves nada. Si tu pareja no da confirmación, no hay operación."),
        ("CONTRA", "Entrar contra la dirección de la alta",
         "Comprar en 5 minutos justo después de que la hora barra un máximo. La baja no decide la dirección: solo la ejecuta."),
        ("ANTICIPAR", "Entrar en el barrido",
         "Vender en cuanto el precio toca el máximo, sin esperar a que la baja confirme el rechazo. El barrido puede convertirse en ruptura."),
        ("OBJETIVO", "Poner el objetivo en la baja",
         "Cerrar en el primer mínimo de 5 minutos. El objetivo lo marca la temporalidad alta: los mínimos o máximos anteriores de ese gráfico."),
    ], H - 236, 88, tonos=[RED, RED, NAVY, BLUE])
    nota(c, "REGLA TRADINVERSO", "La alta dirige, la baja ejecuta.",
         "Si dudas de qué hacer en la baja, vuelve a la alta: ahí está la respuesta.", y0=50, alto=70)
    c.showPage()

    # Página 7 - Checklist
    page_base(c, "Checklist", 7)
    page_title(
        c,
        "06 - Checklist",
        "Antes de entrar",
        "Marca cada condición. Si falta una, todavía no hay operación.",
    )
    items = [
        ("01", "He elegido mi pareja antes de empezar y no la voy a cambiar en esta sesión."),
        ("02", "Tengo marcada la liquidez de la temporalidad alta: máximos y mínimos claros."),
        ("03", "El precio ha barrido un nivel en la temporalidad alta."),
        ("04", "Solo busco operaciones en la dirección contraria al barrido."),
        ("05", "En la temporalidad baja, el precio ha vuelto al nivel y lo ha rechazado."),
        ("06", "Una vela de la temporalidad baja ha cerrado al otro lado del nivel."),
        ("07", "El stop está detrás del extremo del barrido."),
        ("08", "El objetivo está en la liquidez contraria de la temporalidad alta."),
    ]
    yy = H - 245
    for numero, texto in items:
        checklist_row(c, yy, numero, texto)
        yy -= 46
    nota(c, "REGLA FINAL", "Si la baja no confirma, la alta no basta.",
         "El barrido te dice qué buscar. La confirmación de la temporalidad baja te dice cuándo.", y0=88, alto=84)
    c.showPage()

    # Página 8 - Siguiente paso
    page_base(c, "Tu proceso", 8)
    page_title(
        c,
        "07 - Integración",
        "Mide tu pareja",
        "Apunta cada barrido que veas en tu temporalidad alta, lo operes o no. En veinte sesiones sabrás si tu pareja encaja contigo.",
    )
    campos = [
        ("Pareja", "4h-15m / 1h-5m / 15m-5m / 5m-1m"),
        ("Nivel barrido", "Máximo / Mínimo (cuál)"),
        ("Confirmación en la baja", "Rechazo y cierre / No llegó"),
        ("Objetivo alcanzado", "Sí / No"),
        ("Resultado", "R conseguido"),
        ("Aprendizaje", "Qué repetir o corregir"),
    ]
    yy = H - 245
    for etiqueta, pista in campos:
        c.setFillColor(PAPER)
        c.setStrokeColor(LINE)
        c.roundRect(38, yy - 43, W - 76, 43, 5, fill=1, stroke=1)
        c.setFillColor(BLUE)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(52, yy - 26, etiqueta.upper())
        c.setFillColor(MUTED)
        c.setFont("Helvetica", 8.5)
        c.drawRightString(W - 52, yy - 26, pista)
        yy -= 56
    c.setFillColor(DARK)
    c.roundRect(38, 88, W - 76, 148, 7, fill=1, stroke=0)
    c.setFillColor(SKY)
    c.setFont("Helvetica-Bold", 9)
    c.drawString(54, 207, "SIGUIENTE PASO")
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 18)
    c.drawString(54, 177, "Accede a la clase gratuita")
    paragraph(c, "Una estrategia sencilla que te dice dónde comprar, dónde vender y cuándo no operar.",
              54, 151, W - 108, size=10, leading=14, color=Color(1, 1, 1, 0.76))
    c.setFillColor(SKY)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(54, 116, "CLASE.TRADINVERSO.COM")
    c.showPage()

    c.save()
    print(OUTPUT)


if __name__ == "__main__":
    build()

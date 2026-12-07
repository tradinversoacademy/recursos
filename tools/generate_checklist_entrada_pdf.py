"""Checklist antes de entrar al mercado. Reutiliza el estilo de la guía de los FVG.

Sustituye al checklist.pdf antiguo (sin generador): mismo contenido, marca nueva.
"""

from pathlib import Path

from reportlab.lib.colors import Color, white
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from marca_pdf import GOLD, LOGO_OSCURO, TITULAR
from generate_tipos_fvg_pdf import (
    DARK, INK, LINE, NAVY, PAPER, SKY, page_base, page_title, paragraph,
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "checklist-entrada-mercado" / "checklist.pdf"
W, H = A4

SECCIONES = [
    ("1", "Contexto del mercado", [
        ("La tendencia principal está clara.", "No estoy forzando una dirección porque quiero operar."),
        ("El precio está en una zona relevante.", "Soporte, resistencia, liquidez, apertura, rango o nivel trabajado."),
        ("La volatilidad encaja con mi plan.", "No entro justo cuando el movimiento ya se ha escapado."),
    ]),
    ("2", "Señal de entrada", [
        ("Tengo confirmación, no solo intuición.", "La vela, ruptura, rechazo o patrón ya existe en el gráfico."),
        ("Sé exactamente dónde la idea deja de tener sentido.", "El stop no está puesto por comodidad, sino por estructura."),
        ("No estoy entrando por miedo a perderme el movimiento.", "Si la entrada llega tarde, la operación se descarta."),
    ]),
    ("3", "Gestión del riesgo", [
        ("El tamaño de posición está calculado.", "La pérdida máxima está decidida antes de hacer clic."),
        ("La relación beneficio/riesgo merece la operación.", "El objetivo no depende de una esperanza poco realista."),
        ("He revisado eventos y noticias relevantes.", "No me expongo sin saber si hay datos importantes cerca."),
    ]),
    ("4", "Plan de salida", [
        ("Tengo objetivo o zona de toma de beneficios.", "No improviso la salida cuando la operación ya está abierta."),
        ("Sé cómo gestionaré la operación si avanza.", "Parcial, break even, trailing o salida completa están definidos."),
        ("Acepto la pérdida antes de entrar.", "Si toca stop, no muevo la línea para tener razón."),
    ]),
    ("5", "Estado mental", [
        ("Estoy tranquilo y puedo esperar.", "No opero para recuperar, entretenerme o demostrar algo."),
        ("Respeto mi límite diario.", "Si ya he perdido foco, cierro la plataforma."),
        ("La operación podrá revisarse después.", "Captura, motivo de entrada y resultado quedarán registrados."),
    ]),
]


def seccion(c, y, numero, titulo, items):
    c.setFillColor(DARK)
    c.roundRect(38, y - 26, 26, 26, 5, fill=1, stroke=0)
    c.setFillColor(GOLD)
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(51, y - 17.5, numero)
    c.setFillColor(INK)
    c.setFont(TITULAR, 17)
    c.drawString(76, y - 19, titulo.upper())
    y -= 36
    for titulo_item, texto in items:
        c.setFillColor(PAPER)
        c.setStrokeColor(LINE)
        c.roundRect(38, y - 40, W - 76, 40, 6, fill=1, stroke=1)
        c.setStrokeColor(INK)
        c.setLineWidth(1.2)
        c.rect(52, y - 26.5, 13, 13, fill=0, stroke=1)
        c.setLineWidth(1)
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(78, y - 17, titulo_item)
        paragraph(c, texto, 78, y - 30, W - 130, size=8.8, leading=11)
        y -= 46
    return y - 8


def build():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(OUTPUT), pagesize=A4)
    c.setTitle("Checklist antes de entrar al mercado - TRADINVERSO")
    c.setAuthor("TRADINVERSO")

    # Portada
    c.setFillColor(DARK)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(GOLD)
    c.rect(0, H - 18, W, 18, fill=1, stroke=0)
    c.drawImage(str(LOGO_OSCURO), 40, H - 112, width=172, height=64, preserveAspectRatio=True, mask="auto")
    c.setFillColor(SKY)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(40, H - 170, "CONTEXTO - SEÑAL - RIESGO - SALIDA - ESTADO MENTAL")
    c.setFillColor(white)
    c.setFont(TITULAR, 38)
    c.drawString(40, H - 220, "CHECKLIST DEL TRADER")
    c.drawString(40, H - 262, "ANTES DE ENTRAR")
    c.setFont("Helvetica-Bold", 19)
    c.drawString(40, H - 296, "15 COMPROBACIONES ANTES DE ARRIESGAR")
    paragraph(
        c,
        "Un filtro práctico para evitar entradas impulsivas, ordenar el contexto y decidir con más calma antes de arriesgar capital. Marca solo lo que esté objetivamente cumplido: si dudas en una casilla, esa casilla todavía no está lista.",
        40, H - 340, W - 80, size=11.5, leading=16, color=Color(1, 1, 1, 0.76),
    )
    box_w = (W - 96 - 16) / 5
    for indice, (numero, titulo, _items) in enumerate(SECCIONES):
        bx = 40 + indice * (box_w + 8)
        c.setFillColor(NAVY)
        c.setStrokeColor(GOLD)
        c.roundRect(bx, H - 486, box_w, 76, 5, fill=1, stroke=1)
        c.setFillColor(SKY)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(bx + 10, H - 432, f"0{numero}")
        c.setFillColor(white)
        c.setFont("Helvetica-Bold", 8.6)
        palabras = titulo.split(" ")
        c.drawString(bx + 10, H - 456, palabras[0].upper())
        if len(palabras) > 1:
            c.drawString(bx + 10, H - 468, " ".join(palabras[1:]).upper())
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(40, 66, "TRADINVERSO")
    c.setFillColor(Color(1, 1, 1, 0.55))
    c.setFont("Helvetica", 8.5)
    c.drawString(40, 49, "Checklist educativo. No constituye recomendación financiera.")
    c.showPage()

    # Página 2: contexto, señal y riesgo
    page_base(c, "Antes de entrar", 2)
    page_title(c, "01 - 03 - La operación", "Contexto, señal y riesgo",
               "Si una casilla no está clara, la operación todavía no está lista.")
    y = H - 214
    for numero, titulo, items in SECCIONES[:3]:
        y = seccion(c, y, numero, titulo, items)
    c.showPage()

    # Página 3: salida y estado mental
    page_base(c, "Antes de entrar", 3)
    page_title(c, "04 - 05 - Tú", "Salida y estado mental",
               "La operación también se decide por cómo vas a salir y por cómo estás tú.")
    y = H - 214
    for numero, titulo, items in SECCIONES[3:]:
        y = seccion(c, y, numero, titulo, items)
    c.setFillColor(DARK)
    c.roundRect(38, 88, W - 76, 84, 7, fill=1, stroke=0)
    c.setFillColor(SKY)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(54, 146, "REGLA SIMPLE")
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 13.5)
    c.drawString(54, 122, "Si fallan contexto, stop o estado mental, no entras.")
    paragraph(c, "La operación no pasa el filtro aunque el resto de casillas estén marcadas.",
              54, 102, W - 108, size=9.2, leading=12, color=Color(1, 1, 1, 0.76))
    c.showPage()

    c.save()
    print(OUTPUT)


if __name__ == "__main__":
    build()

"""Genera las social cards (Open Graph, 1200x630) de todos los recursos.

Marca de diciembre de 2026: fondo negro, acento oro (#FFC83A), logo nuevo,
titular en Anton (mayúsculas) y texto en Inter. Estas cards son lo que se ve al compartir
un enlace por DM, WhatsApp o redes.
"""

from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "img" / "social"
LOGO = ROOT / "assets" / "img" / "marca" / "logo_2lineas_negro_sinlema.png"
FONTS = ROOT / "tools" / "fonts"

W, H = 1200, 630
NEGRO = (0, 0, 0)
GRIS = (20, 20, 20)
ORO = (255, 200, 58)
TEXTO_2 = (189, 189, 189)

FONT_TITULO = str(FONTS / "Anton-Regular.ttf")
FONT_TEXTO = str(FONTS / "Inter-Variable.ttf")


def inter(size, weight):
    font = ImageFont.truetype(FONT_TEXTO, size)
    try:
        font.set_variation_by_axes([min(32, max(14, size)), weight])
    except Exception:
        pass
    return font


CARDS = {
    "biblioteca": ("Biblioteca de recursos", "Trading, mentalidad, DATA e IA"),
    "checklist-entrada-mercado": ("Checklist antes de entrar", "Contexto, riesgo y estado mental"),
    "orb-nasdaq": ("ORB Nasdaq", "Entrada de apertura paso a paso"),
    "amd-ifvg": ("AMD + IFVG", "Acumulación, manipulación y distribución"),
    "apertura-0000-nueva-york": ("Apertura 00:00 NY", "Abre, manipula y expande"),
    "plan-trader-rentable": ("El plan contrario", "10 errores que frenan tu rentabilidad"),
    "guia-5-conceptos-trading": ("5 conceptos esenciales", "La base para leer el precio"),
    "ifvg": ("Inverse FVG", "La prueba del cambio de intención"),
    "data-tradinverso": ("DATA TRADINVERSO", "El centro de control del trader"),
    "metodo-c3": ("Método C3", "El sistema de trabajo de TRADINVERSO"),
    "programa-tradinverso": ("Programa TRADINVERSO", "Todo lo que incluye nuestro programa"),
    "test-objetividad-sistema": ("Test de objetividad", "¿Tu sistema tiene reglas claras?"),
    "claridad-trader": ("Claridad para tu trading", "Descubre qué frena tus resultados"),
    "protocolo-mental-trader": ("Protocolo mental", "Frena el impulso. Ejecuta tu plan."),
    "rango-asiatico": ("Rango asiático", "Estructura, manipulación y ejecución"),
    "manipulacion-maximos-minimos": ("Máximos y mínimos", "Toma de liquidez y confirmación"),
    "modelo-liquidez-estructura-fvg": ("Liquidez + Estructura + FVG", "El modelo de compra en tres pasos"),
    "amd": ("AMD", "Acumulación, manipulación y distribución"),
    "backtesting-orb": ("Backtesting del ORB", "Vídeo y plantilla para medir tus datos"),
    "judas-swing": ("El Judas Swing de las 9:30", "La trampa de la apertura de Nueva York"),
    "tipos-fair-value-gap": ("Los 3 fair value gaps", "La tercera vela decide cuál tienes"),
    "mechas-velas": ("Cómo leer las mechas", "Quién tiene el control del mercado"),
    "alinear-temporalidades": ("Temporalidades", "La alta da la dirección, la baja la entrada"),
    "volume-profile": ("Volume Profile", "Montañas, valles y el SVP en Nasdaq"),
    "vela-diaria-anterior": ("La vela diaria y su 50%", "Qué buscar hoy y cuándo no operar"),
    "orb-temporalidades": ("ORB: 30, 15 o 5 min", "La misma estrategia en tu temporalidad"),
    "estrategias-tradinverso": ("Las 3 estrategias", "Zonas, Liquidez y Nasdaq con datos reales"),
}


def load_logo():
    logo = Image.open(LOGO).convert("RGBA")
    box = logo.getbbox()
    return logo.crop(box) if box else logo


def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines, current = [], ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if draw.textlength(candidate, font=font) <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fit_title(draw, text, max_width, start=104, minimum=64):
    size = start
    while size > minimum:
        font = ImageFont.truetype(FONT_TITULO, size)
        lines = wrap_text(draw, text, font, max_width)
        if len(lines) <= 2:
            return font, lines
        size -= 4
    font = ImageFont.truetype(FONT_TITULO, minimum)
    return font, wrap_text(draw, text, font, max_width)[:2]


def build_card(slug, title, subtitle):
    image = Image.new("RGB", (W, H), NEGRO)
    draw = ImageDraw.Draw(image)

    # Isotipo muy tenue a la derecha, como en el resto de piezas de la marca.
    iso = Image.open(LOGO.parent / "isotipo_oro.png").convert("RGBA")
    iso = iso.crop(iso.getbbox())
    iso.thumbnail((360, 290), Image.Resampling.LANCZOS)
    alpha = iso.getchannel("A").point(lambda a: int(a * 0.08))
    iso.putalpha(alpha)
    image.paste(iso, (W - iso.width - 40, 40), iso)

    # Logo nuevo, sin caja.
    logo = load_logo()
    logo.thumbnail((220, 82), Image.Resampling.LANCZOS)
    image.paste(logo, (72, 60), logo)

    kicker = inter(26, 800)
    draw.text((74, 214), "RECURSO GRATUITO", font=kicker, fill=ORO)

    title_font, title_lines = fit_title(draw, title.upper(), W - 152)
    y = 254
    for line in title_lines:
        draw.text((72, y), line, font=title_font, fill=(255, 255, 255))
        y += int(title_font.size * 1.08)

    subtitle_font = inter(34, 500)
    for line in wrap_text(draw, subtitle, subtitle_font, W - 152)[:2]:
        draw.text((74, y + 14), line, font=subtitle_font, fill=TEXTO_2)
        y += 46

    # Pie: dominio y botón oro con texto negro.
    footer = inter(26, 500)
    draw.text((76, H - 78), "recursos.tradinverso.com", font=footer, fill=TEXTO_2)
    chip_font = inter(26, 800)
    chip_text = "Biblioteca de recursos →"
    chip_w = draw.textlength(chip_text, font=chip_font)
    draw.rounded_rectangle((W - chip_w - 132, H - 96, W - 72, H - 44), radius=26, fill=ORO)
    draw.text((W - chip_w - 102, H - 87), chip_text, font=chip_font, fill=NEGRO)

    # Línea oro abajo.
    draw.rectangle((0, H - 10, W, H), fill=ORO)

    OUTPUT.mkdir(parents=True, exist_ok=True)
    image.save(OUTPUT / f"{slug}.png", optimize=True)


def main():
    for slug, (title, subtitle) in CARDS.items():
        build_card(slug, title, subtitle)
        print(OUTPUT / f"{slug}.png")


if __name__ == "__main__":
    main()

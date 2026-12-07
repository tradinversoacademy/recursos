"""Marca de diciembre de 2026 para las guías en PDF: negro, oro #FFC83A y blanco.

Las páginas interiores van en blanco (como los PDF de Trading de la formación) y
la portada en negro. El oro nunca va como texto sobre blanco: ahí el acento es el
negro y el oro va en bandas, cajas y líneas. Titulares en Anton.
"""

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parents[1]
MARCA = ROOT / "assets" / "img" / "marca"

LOGO_CLARO = MARCA / "logo_2lineas_tinta_sinlema.png"   # sobre fondo blanco (sin lema: va pequeño)
LOGO_OSCURO = MARCA / "logo_2lineas_negro_sinlema.png"  # sobre fondo negro (sin lema)

GOLD = HexColor("#FFC83A")
GOLD_SOFT = HexColor("#FFF3D1")

TITULAR = "Anton"
pdfmetrics.registerFont(TTFont(TITULAR, str(ROOT / "tools" / "fonts" / "Anton-Regular.ttf")))

import skia
from skia import textlayout

from illustrations import Artwork

PALETTES = {
    "Marigold": ("#ffe2a4", "#ff9459", "#e95839", "#96364b", "#372039"),
    "Lagoon": ("#d4f6db", "#7bdccb", "#319f9c", "#226575", "#102e47"),
    "Lilac": ("#f5dcff", "#e2a0eb", "#bc6ad4", "#7548a2", "#321d55"),
}


def color_value(hex_code: str) -> int:
    return int("ff" + hex_code[1:], 16)


def paragraph(fonts, text, size, color, family="Arial", width=920):
    style = textlayout.TextStyle()
    style.setFontFamilies([family, "DejaVu Sans"])
    style.setFontSize(size)
    style.setColor(color_value(color))
    builder = textlayout.ParagraphBuilder.make(
        textlayout.ParagraphStyle(), fonts, skia.Unicode.ICU_Make()
    )
    builder.pushStyle(style)
    builder.addText(" ".join(text.split()))
    result = builder.Build()
    result.layout(width)
    return result


def render_png(title: str, body: str, position: int, palette: str, credit: str,
               style: str, topics: tuple[str, ...]) -> bytes:
    surface = skia.Surface(1080, 1080)
    canvas = surface.getCanvas()
    colors = tuple(map(color_value, PALETTES[palette]))
    canvas.clear(colors[0])
    artwork = Artwork(canvas, colors)
    canvas.save()
    canvas.translate(0, 118)
    if style == "Cartoon":
        artwork.cartoon(position, topics[position])
    else:
        artwork.infographic(position, topics)
    canvas.restore()
    canvas.drawRect(skia.Rect.MakeXYWH(0, 970, 1080, 110), skia.Paint(Color=colors[-1]))
    fonts = textlayout.FontCollection()
    fonts.setDefaultFontManager(skia.FontMgr.RefDefault())
    ink = PALETTES[palette][-1]
    paragraph(fonts, "✽  StoryRang", 32, ink).paint(canvas, 80, 62)
    paragraph(fonts, f"0{position + 1} / 03", 32, ink).paint(canvas, 870, 62)
    for size in range(94, 15, -4):
        heading = paragraph(fonts, title, size, ink, "Georgia")
        description = paragraph(fonts, body, min(size // 2, 42), ink)
        if heading.Height + description.Height <= 374:
            break
    top = 542 + (374 - heading.Height - description.Height) / 2
    heading.paint(canvas, 80, top)
    description.paint(canvas, 80, top + 24 + heading.Height)
    footer = credit if len(credit) <= 50 else credit[:47] + "…"
    paragraph(fonts, footer, 28, "#ffffff").paint(canvas, 80, 1002)
    return bytes(surface.makeImageSnapshot().encodeToData(skia.kPNG, 100))

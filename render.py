import qrcode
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


def draw_footer(canvas, fonts, source_url: str | None, colors) -> int:
    matrix = []
    if source_url:
        code = qrcode.QRCode(border=4, error_correction=qrcode.constants.ERROR_CORRECT_L)
        code.add_data(source_url, optimize=0)
        try:
            matrix = code.get_matrix()
        except qrcode.exceptions.DataOverflowError:
            matrix = []
    unit = max(2, 192 // len(matrix)) if matrix else 0
    side = unit * len(matrix)
    height = max(220, side + 32) if source_url else 110
    top = 1080 - height
    canvas.drawRect(skia.Rect.MakeXYWH(0, top, 1080, height), skia.Paint(Color=colors[-1]))
    if not source_url:
        paragraph(fonts, "StoryRang Studio   /   Sample edition", 28, "#ffffff").paint(canvas, 80, 1002)
        return top

    left = 1016 - side
    if matrix:
        start = top + (height - side) // 2
        canvas.drawRect(skia.Rect.MakeXYWH(left, start, side, side), skia.Paint(Color=skia.ColorWHITE))
        black = skia.Paint(Color=skia.ColorBLACK)
        for row, modules in enumerate(matrix):
            for column, dark in enumerate(modules):
                if dark:
                    rect = skia.Rect.MakeXYWH(left + column * unit, start + row * unit, unit, unit)
                    canvas.drawRect(rect, black)

    width = left - 108
    label = "SOURCE    /    SCAN TO OPEN" if matrix else "SOURCE"
    paragraph(fonts, label, 23, "#ffffff").paint(canvas, 72, top + 32)
    for size in range(34, 21, -2):
        link = paragraph(fonts, source_url, size, "#ffffff", width=width)
        if link.Height <= height - 92 and link.LongestLine <= width:
            break
    else:
        link = paragraph(fonts, source_url[:34] + "…" + source_url[-18:], 23, "#ffffff", width=width)
    link.paint(canvas, 72, top + 74)
    return top


def render_png(title: str, body: str, position: int, palette: str, source_url: str | None,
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
    fonts = textlayout.FontCollection()
    fonts.setDefaultFontManager(skia.FontMgr.RefDefault())
    footer_top = draw_footer(canvas, fonts, source_url, colors)
    available = footer_top - 596
    ink = PALETTES[palette][-1]
    paragraph(fonts, "✽  StoryRang", 32, ink).paint(canvas, 80, 62)
    paragraph(fonts, f"0{position + 1} / 03", 32, ink).paint(canvas, 870, 62)
    for size in range(94, 15, -4):
        heading = paragraph(fonts, title, size, ink, "Georgia")
        description = paragraph(fonts, body, min(size // 2, 42), ink)
        if heading.Height + description.Height <= available:
            break
    top = 542 + (available - heading.Height - description.Height) / 2
    heading.paint(canvas, 80, top)
    description.paint(canvas, 80, top + 24 + heading.Height)
    return bytes(surface.makeImageSnapshot().encodeToData(skia.kPNG, 100))

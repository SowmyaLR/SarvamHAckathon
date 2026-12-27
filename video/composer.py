import skia

from skia import textlayout

from illustrations import Artwork

from render import (
    PALETTES,
    color_value,
    paragraph,
)

from video.config import CONFIG
from video.models import VideoScene


def draw_character(
    canvas,
    artwork,
    scene,
    colors,
    x,
    y,
    scale=1.0,
):

    light, soft, accent, deep, ink = colors

    canvas.save()
    canvas.translate(x, y)
    canvas.scale(scale, scale)

    robot = scene.character == "robot"

    skin = (
        soft if robot
        else color_value("#f5bd91")
    )

    clothing = (
        deep
        if scene.character == "developer"
        else accent
    )

    artwork.box(
        -120, 130,
        240, 270,
        55, clothing,
    )

    if robot:

        artwork.box(
            -105, -105,
            210, 235,
            35, skin,
        )

        artwork.line(
            (0, -105),
            (0, -145),
        )

        artwork.dot(
            0, -150,
            15, accent, 4,
        )

    else:

        artwork.dot(
            0, 0,
            118, ink,
        )

        artwork.dot(
            0, 20,
            100, skin, 5,
        )

    eye_radius = (
        13
        if scene.expression == "surprised"
        else 8
    )

    artwork.dot(
        -35, 5,
        eye_radius, ink,
    )

    artwork.dot(
        35, 5,
        eye_radius, ink,
    )

    if scene.expression == "surprised":

        artwork.dot(
            0, 58,
            18, ink,
        )

    elif scene.expression == "happy":

        smile = skia.Path()

        smile.moveTo(-30, 45)

        smile.quadTo(
            0, 85,
            30, 45,
        )

        artwork.path(
            smile,
            stroke=7,
        )

    elif scene.expression == "thinking":

        artwork.line(
            (-20, 55),
            (10, 50),
            width=6,
        )

        artwork.line(
            (15, -20),
            (48, -28),
            width=5,
        )

    elif scene.expression == "serious":

        artwork.line(
            (-50, -20),
            (-20, -12),
            width=5,
        )

        artwork.line(
            (20, -12),
            (50, -20),
            width=5,
        )

        artwork.line(
            (-20, 55),
            (20, 55),
            width=6,
        )

    else:

        artwork.line(
            (-20, 55),
            (20, 55),
            width=6,
        )

    if scene.action == "point":

        artwork.line(
            (105, 180),
            (170, 110),
            (245, 75),
            color=ink,
            width=24,
        )

    elif scene.action == "celebrate":

        artwork.line(
            (-105, 180),
            (-165, 50),
            color=ink,
            width=24,
        )

        artwork.line(
            (105, 180),
            (165, 50),
            color=ink,
            width=24,
        )

    elif scene.action == "explain":

        artwork.line(
            (105, 180),
            (180, 220),
            (235, 170),
            color=ink,
            width=24,
        )

    elif scene.action == "react":

        artwork.line(
            (-105, 180),
            (-155, 95),
            color=ink,
            width=24,
        )

        artwork.line(
            (105, 180),
            (155, 95),
            color=ink,
            width=24,
        )

    else:

        artwork.line(
            (-105, 185),
            (-150, 300),
            color=ink,
            width=24,
        )

        artwork.line(
            (105, 185),
            (150, 300),
            color=ink,
            width=24,
        )

    canvas.restore()


def draw_background(
    artwork,
    scene,
    colors,
):

    light, soft, accent, deep, ink = colors

    artwork.box(
        60, 460,
        960, 750,
        48, soft, 0,
    )

    if scene.background == "office":

        artwork.box(
            120, 510,
            300, 230,
            15, light,
        )

        artwork.line(
            (270, 510),
            (270, 740),
        )

        artwork.line(
            (120, 625),
            (420, 625),
        )

    elif scene.background == "classroom":

        artwork.box(
            120, 510,
            840, 180,
            20, deep,
        )

        for index in range(3):

            artwork.line(
                (160, 550 + index * 45),
                (450, 550 + index * 45),
                color=light,
                width=6,
            )

    elif scene.background == "abstract":

        artwork.dot(
            850, 580,
            100, accent,
        )

        artwork.dot(
            180, 1050,
            80, light,
        )

    else:

        artwork.sparkle(
            180, 580, 24
        )

        artwork.sparkle(
            900, 580, 20
        )


def draw_source_image(
    canvas,
    data,
    x,
    y,
    width,
    height,
):

    image = skia.Image.MakeFromEncoded(
        skia.Data.MakeWithCopy(data)
    )

    if image is None:

        return False

    ratio = min(
        width / image.width(),
        height / image.height(),
    )

    w = image.width() * ratio
    h = image.height() * ratio

    destination = skia.Rect.MakeXYWH(
        x + (width - w) / 2,
        y + (height - h) / 2,
        w,
        h,
    )

    canvas.drawImageRect(
        image,
        destination,
    )

    return True


def fit_text(
    fonts,
    text,
    color,
    width,
    height,
    start_size,
    min_size=24,
):

    for size in range(
        start_size,
        min_size - 1,
        -2,
    ):

        result = paragraph(
            fonts,
            text,
            size,
            color,
            width=width,
        )

        if (
            result.Height <= height
            and result.LongestLine <= width
        ):

            return result

    raise ValueError(
        "Scene text exceeds available space."
    )


def compose_scene(
    scene: VideoScene,
    position: int,
    total: int,
    title: str,
    narration: str,
    source_title: str,
    source_image: bytes | None = None,
    palette: str = "Marigold",
) -> bytes:

    surface = skia.Surface(
        CONFIG.width,
        CONFIG.height,
    )

    canvas = surface.getCanvas()

    palette_hex = PALETTES[palette]

    colors = tuple(
        map(color_value, palette_hex)
    )

    light, soft, accent, deep, ink = colors

    canvas.clear(light)

    artwork = Artwork(
        canvas,
        colors,
    )

    fonts = textlayout.FontCollection()

    fonts.setDefaultFontManager(
        skia.FontMgr.RefDefault()
    )

    artwork.box(
        65, 80,
        950, 95,
        35, soft, 0,
    )

    paragraph(
        fonts,
        "STORYRANG / VIDEO",
        34,
        palette_hex[-1],
        width=740,
    ).paint(
        canvas, 100, 105
    )

    paragraph(
        fonts,
        f"{position + 1:02d}/{total:02d}",
        32,
        palette_hex[-1],
        width=150,
    ).paint(
        canvas, 830, 105
    )

    heading = fit_text(
        fonts,
        title,
        palette_hex[-1],
        width=880,
        height=220,
        start_size=76,
    )

    heading.paint(
        canvas, 100, 215
    )

    draw_background(
        artwork,
        scene,
        colors,
    )

    has_image = False

    if source_image:

        has_image = draw_source_image(
            canvas,
            source_image,
            400, 650,
            540, 400,
        )

    if has_image:

        draw_character(
            canvas,
            artwork,
            scene,
            colors,
            230, 760,
            scale=0.75,
        )

        paragraph(
            fonts,
            "SOURCE VISUAL",
            24,
            palette_hex[-1],
            width=500,
        ).paint(
            canvas, 430, 1090
        )

    else:

        draw_character(
            canvas,
            artwork,
            scene,
            colors,
            350, 740,
            scale=1.0,
        )

        artwork.icon(
            scene.prop,
            760, 850,
            1.4,
        )

    artwork.box(
        70, 1260,
        940, 440,
        42, ink, 0,
    )

    subtitle = fit_text(
        fonts,
        narration,
        "#ffffff",
        width=820,
        height=340,
        start_size=48,
        min_size=24,
    )

    subtitle.paint(
        canvas,
        130,
        1310,
    )

    footer = fit_text(
        fonts,
        f"Source: {source_title}",
        palette_hex[-1],
        width=880,
        height=100,
        start_size=28,
        min_size=22,
    )

    footer.paint(
        canvas,
        100,
        1750,
    )

    return bytes(
        surface.makeImageSnapshot()
        .encodeToData(
            skia.kPNG,
            100,
        )
    )
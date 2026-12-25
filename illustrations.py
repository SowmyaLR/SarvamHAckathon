import re

import skia


TOPICS = {
    "Bus": "bus buses commute transit",
    "Coffee": "coffee tea cafe café chai",
    "Camera": "photo photos picture camera memory memories sketch",
    "Privacy": "privacy protect protection protected security secure safety guard guardrail guardrails shield guardflow pii sensitive personal",
    "Code": "code developer developers app software coding programming sdk github repository python laptop",
    "Message": "mail email message messages chat text send communication",
    "AI": "ai llm llms robot chatbot model models machine automation",
    "Money": "pay salary budget money finance expenses savings bank cost price",
    "Learning": "read books book study learning school student students research paper education",
    "Nature": "green tree nature plants environment climate garden grow growth",
    "Health": "health healthcare medical care heart doctor hospital",
    "Travel": "map journey trip walk travel city route places explore location",
    "Idea": "idea ideas innovation solution discovery discover light",
    "Search": "search question find investigate detective problem challenge",
    "Success": "finish goal win success done result results complete",
}


def suggest_topics(cards):
    topics = []
    for card, fallback in zip(cards, ("Search", "Idea", "Success")):
        words = re.findall(r"[\w]+", f"{card.title} {card.title} {card.body}".casefold())
        scores = {topic: sum(words.count(word) for word in terms.split())
                  for topic, terms in TOPICS.items()}
        best = max(scores, key=scores.get)
        topics.append(best if scores[best] else fallback)
    return topics


CREAM = 0xFFFFFCED
GOLD = 0xFFFFCD45
SKIN = 0xFFED9968


class Artwork:
    def __init__(self, canvas, colors):
        self.canvas = canvas
        self.light, self.soft, self.accent, self.deep, self.ink = colors

    def shape(self, draw, fill=None, stroke=6, outline=None):
        if fill is not None:
            draw(skia.Paint(Color=fill, AntiAlias=True))
        if stroke:
            draw(skia.Paint(Color=outline or self.ink, AntiAlias=True, Style=skia.Paint.kStroke_Style,
                            StrokeWidth=stroke, StrokeCap=skia.Paint.kRound_Cap,
                            StrokeJoin=skia.Paint.kRound_Join))

    def dot(self, left, top, radius, fill, stroke=0):
        self.shape(lambda paint: self.canvas.drawCircle(left, top, radius, paint), fill, stroke)

    def box(self, left, top, width, height, radius, fill, stroke=6):
        rect = skia.Rect.MakeXYWH(left, top, width, height)
        self.shape(lambda paint: self.canvas.drawRoundRect(rect, radius, radius, paint), fill, stroke)

    def line(self, *points, color=None, width=7):
        path = skia.Path().moveTo(*points[0])
        for point in points[1:]:
            path.lineTo(*point)
        self.shape(lambda paint: self.canvas.drawPath(path, paint), stroke=width, outline=color)

    def path(self, path, fill=None, stroke=6):
        self.shape(lambda paint: self.canvas.drawPath(path, paint), fill, stroke)

    def sparkle(self, left, top, size):
        self.line((left - size, top), (left + size, top), width=5)
        self.line((left, top - size), (left, top + size), width=5)

    def icon(self, topic, left, top, scale):
        self.canvas.save()
        self.canvas.translate(left, top)
        self.canvas.scale(scale, scale)
        self.draw_icon(topic)
        self.canvas.restore()

    def draw_icon(self, topic):
        if topic == "Bus":
            self.box(-85, -57, 170, 103, 20, GOLD)
            for offset in (-70, -24, 22):
                self.box(offset, -42, 37, 37, 6, CREAM, 5)
            self.line((-83, 12), (82, 12), color=self.accent, width=10)
            for offset in (-52, 52):
                self.dot(offset, 47, 18, self.ink)
                self.dot(offset, 47, 8, CREAM)
        elif topic == "Coffee":
            self.dot(53, 10, 30, GOLD, 7)
            self.dot(53, 10, 14, CREAM, 5)
            self.box(-63, -27, 114, 88, 26, self.soft)
            self.line((-78, 65), (74, 65))
            for offset in (-31, 2, 35):
                self.path(skia.Path().moveTo(offset, -45).rCubicTo(18, -16, -15, -17, 0, -36))
        elif topic == "Camera":
            self.box(-38, -63, 72, 40, 10, GOLD)
            self.box(-82, -43, 164, 105, 15, self.accent)
            self.dot(0, 9, 39, CREAM, 6)
            self.dot(0, 9, 26, self.ink)
            self.dot(9, 0, 8, CREAM)
            self.dot(60, -23, 6, GOLD)
        elif topic == "Privacy":
            shield = skia.Path().moveTo(0, -80).lineTo(70, -52)
            shield.cubicTo(70, 28, 49, 57, 0, 82).cubicTo(-49, 57, -70, 28, -70, -52)
            self.path(shield.close(), self.accent)
            self.line((-34, -3), (-9, 21), (36, -26), color=CREAM, width=14)
        elif topic == "Code":
            self.box(-74, -58, 148, 111, 12, self.deep)
            self.line((-89, 59), (89, 59), width=14)
            for sign in (-1, 1):
                self.line((28 * sign, -21), (48 * sign, -3), (28 * sign, 15), color=CREAM)
            self.line((-8, 24), (8, -30), color=GOLD)
        elif topic == "Message":
            self.box(-82, -56, 164, 105, 24, self.soft)
            self.line((-45, 49), (-45, 73), (-15, 49))
            for offset in (-37, 0, 37):
                self.dot(offset, -4, 8, self.ink)
        elif topic == "AI":
            self.line((0, -65), (0, -39))
            self.dot(0, -70, 12, GOLD, 5)
            self.box(-81, -12, 162, 40, 14, self.accent)
            self.box(-66, -41, 132, 104, 25, self.soft)
            self.box(-49, -19, 98, 45, 20, self.ink, 0)
            for offset in (-23, 23):
                self.dot(offset, 3, 9, CREAM)
            self.line((-15, 43), (15, 43))
        elif topic == "Money":
            self.dot(0, 0, 75, GOLD, 7)
            self.dot(0, 0, 60, self.light, 3)
            self.line((-30, -36), (29, -36))
            self.line((-30, -16), (25, -16))
            self.path(skia.Path().moveTo(-6, -36).cubicTo(25, -36, 27, 6, -26, 6).lineTo(17, 43))
        elif topic == "Learning":
            for side in (-1, 1):
                page = skia.Path().moveTo(0, -41).rQuadTo(36*side, -25, 80*side, -13)
                self.path(page.rLineTo(0, 106).rQuadTo(-42*side, -10, -80*side, 12).close(), CREAM)
                for level in (-21, 1, 23):
                    self.line((19*side, level), (60*side, level - 6), color=self.accent, width=5)
        elif topic == "Nature":
            for side, level in [(-1, -49), (1, -20)]:
                leaf = skia.Path().moveTo(0, level + 57).rQuadTo(-5*side, -62, 72*side, -68)
                self.path(leaf.rQuadTo(0, 73, -72*side, 68).close(), self.accent)
            self.line((0, 0), (0, 73))
            self.line((-48, 73), (48, 73))
        elif topic == "Health":
            heart = skia.Path().moveTo(0, 73).cubicTo(-155, -36, -44, -108, 0, -42)
            self.path(heart.cubicTo(44, -108, 155, -36, 0, 73).close(), self.accent)
            self.line((-44, 0), (-18, 0), (-7, -18), (7, 19), (18, 0), (44, 0), color=CREAM)
        elif topic == "Travel":
            self.line((-53, 76), (53, 76))
            pin = skia.Path().moveTo(0, 65).cubicTo(-185, -125, 185, -125, 0, 65)
            self.path(pin.close(), self.accent)
            self.dot(0, -24, 21, CREAM, 5)
        elif topic == "Idea":
            self.dot(0, -12, 50, GOLD, 7)
            self.box(-23, 30, 46, 32, 9, self.soft)
            self.line((-11, 73), (11, 73))
            for side in (-1, 1):
                self.line((52*side, -62), (65*side, -76))
                self.line((69*side, -12), (85*side, -12))
        elif topic == "Search":
            self.line((16, 18), (65, 69), width=26)
            self.dot(-16, -16, 54, self.soft, 9)
            self.path(skia.Path().moveTo(-45, -16).rQuadTo(0, -25, 26, -29))
        else:
            self.dot(0, 0, 74, self.accent, 7)
            self.line((-37, -3), (-9, 26), (40, -27), color=CREAM, width=15)

    def cartoon(self, position, topic):
        self.box(63, 17, 954, 377, 64, self.soft, 0)
        self.dot(361, 206, 170, self.light)
        self.box(597, 56, 303, 241, 52, self.deep, 0)
        self.box(586, 44, 303, 241, 52, CREAM, 7)
        tail = skia.Path().moveTo(590, 182).lineTo(545, 235).lineTo(602, 222)
        self.path(tail, CREAM, 7)
        self.icon(topic, 738, 165, 1.26)
        self.sparkle(131, 139, 18)
        self.sparkle(940, 232, 14)
        self.sparkle(538, 81, 12)
        self.dot(173, 90, 7, CREAM)
        self.dot(905, 308, 9, CREAM)
        self.dot(284, 163, 97, self.ink)
        self.dot(317, 105, 72, self.ink)
        self.dot(394, 113, 70, self.ink)
        self.dot(270, 222, 71, self.ink)
        shirt = skia.Path().moveTo(184, 394).quadTo(191, 275, 336, 278)
        self.path(shirt.quadTo(470, 269, 493, 394).close(), self.accent, 8)
        self.box(310, 224, 75, 90, 36, SKIN, 7)
        self.box(278, 86, 179, 185, 78, SKIN, 7)
        self.dot(280, 192, 24, SKIN, 6)
        self.dot(307, 110, 52, self.ink)
        self.dot(359, 83, 43, self.ink)
        self.dot(406, 76, 40, self.ink)
        self.line((313, 173), (450, 173), width=6)
        for center in (346, 427):
            self.dot(center, 173, 32, CREAM, 6)
            self.dot(center + 9, 170, 11, self.ink)
            self.dot(center + 13, 166, 3, CREAM)
        self.line((329, 131), (355, 126 if position != 1 else 138), width=6)
        self.line((412, 132), (437, 126), width=6)
        self.dot(326, 217, 10, 0xFFE77352)
        if position == 1:
            self.dot(398, 230, 10, self.ink)
        else:
            self.path(skia.Path().moveTo(372, 222).quadTo(396, 253, 420, 218), stroke=7)
        self.line((431, 348), (496, 367), (557, 293), width=52)
        self.line((431, 348), (496, 367), (557, 293), color=SKIN, width=38)
        self.dot(556, 288, 28, SKIN, 6)
        self.line((557, 280), (575, 258), width=24)
        self.line((557, 280), (575, 258), color=SKIN, width=12)
        self.line((252, 391), (255, 351))
        self.line((385, 389), (388, 346))
        self.line((145, 395), (932, 395), width=8)

    def infographic(self, position, topics):
        self.box(63, 17, 954, 377, 52, CREAM, 0)
        for left in (383, 693):
            self.line((left - 21, 188), (left + 21, 188), width=6)
            self.line((left + 6, 171), (left + 23, 188), (left + 6, 205), width=6)
        for index, topic in enumerate(topics):
            center = 230 + 310 * index
            active = position == index
            if active:
                self.dot(center, 188, 122, self.soft, 6)
            else:
                self.dot(center, 188, 99, self.light)
            self.icon(topic, center, 188, 1.05 if active else .76)
            self.box(center - 55, 340, 110, 12, 6, self.deep if active else self.soft, 0)

"""Generate the repository's synthetic fruit illustrations for safe demonstrations."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "images"
SIZE = (320, 240)
BACKGROUND = (248, 246, 239)
INK = (76, 65, 52)


def canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    image = Image.new("RGB", SIZE, BACKGROUND)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((10, 10, 310, 230), radius=18, outline=(220, 214, 202), width=2)
    return image, draw


def draw_apple(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], stem: bool = True) -> None:
    left, top, right, bottom = box
    draw.ellipse((left, top + 10, right, bottom), fill=(205, 48, 54), outline=(143, 34, 39), width=3)
    # A small indentation and stem make the sample illustration recognisable as an apple.
    if stem:
        cx = (left + right) // 2
        draw.line((cx, top + 13, cx + 3, top - 2), fill=(102, 72, 43), width=7)
        draw.ellipse((cx + 2, top - 3, cx + 43, top + 16), fill=(75, 142, 76), outline=(48, 104, 53), width=2)
    draw.arc((left + 18, top + 31, right - 20, bottom - 10), 205, 285, fill=(245, 126, 119), width=4)


def draw_banana(draw: ImageDraw.ImageDraw, offset: int = 0) -> None:
    points = [
        (55 + offset, 78), (82 + offset, 68), (117 + offset, 100),
        (155 + offset, 119), (193 + offset, 122), (226 + offset, 103),
        (258 + offset, 74), (270 + offset, 83), (247 + offset, 126),
        (216 + offset, 153), (177 + offset, 165), (133 + offset, 153),
        (93 + offset, 127), (64 + offset, 96),
    ]
    draw.polygon(points, fill=(246, 207, 69), outline=(175, 132, 35))
    draw.line(points + [points[0]], fill=(175, 132, 35), width=3, joint="curve")
    draw.line((70 + offset, 82, 58 + offset, 71), fill=(93, 74, 42), width=8)
    draw.line((264 + offset, 78, 274 + offset, 70), fill=(93, 74, 42), width=7)
    draw.arc((85 + offset, 87, 238 + offset, 154), 10, 155, fill=(255, 232, 126), width=5)


def draw_orange(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    left, top, right, bottom = box
    draw.ellipse((left, top, right, bottom), fill=(239, 139, 35), outline=(179, 89, 21), width=3)
    draw.ellipse((left + 15, top + 13, right - 18, bottom - 16), outline=(249, 177, 79), width=3)
    cx = (left + right) // 2
    draw.line((cx, top + 3, cx + 3, top - 12), fill=(100, 79, 43), width=6)
    draw.ellipse((cx + 2, top - 13, cx + 44, top + 5), fill=(77, 143, 71), outline=(51, 103, 48), width=2)


def save(name: str, painter) -> None:
    image, draw = canvas()
    painter(draw)
    image.save(OUT / name, format="PNG", optimize=True)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    save("apple_001.png", lambda d: draw_apple(d, (91, 57, 205, 179)))
    save("apple_002.png", lambda d: draw_apple(d, (104, 67, 208, 174)))
    save("banana_001.png", lambda d: draw_banana(d, 0))
    save("banana_002.png", lambda d: draw_banana(d, -12))
    save("orange_001.png", lambda d: draw_orange(d, (104, 65, 216, 177)))

    def mixed(draw: ImageDraw.ImageDraw) -> None:
        draw_apple(draw, (35, 83, 126, 177))
        draw_orange(draw, (183, 86, 276, 177))
    save("mixed_001.png", mixed)

    def empty(_: ImageDraw.ImageDraw) -> None:
        # Background-only image for testing the no_object class.
        pass
    save("no_object_001.png", empty)
    print(f"Generated 7 synthetic images in {OUT}")


if __name__ == "__main__":
    main()

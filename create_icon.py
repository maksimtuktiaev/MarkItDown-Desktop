from pathlib import Path

from PIL import Image, ImageDraw


def main():
    target = Path(__file__).resolve().parent
    image = Image.new("RGBA", (256, 256))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((8, 8, 248, 248), radius=51, fill="#123052")
    draw.polygon([(63, 38), (153, 38), (194, 79), (194, 215), (63, 215)], fill="#F3FAFF")
    draw.polygon([(153, 38), (153, 79), (194, 79)], fill="#8EC3F4")
    draw.line([(84, 159), (84, 109), (109, 136), (134, 109), (134, 159)],
              fill="#123052", width=12, joint="curve")
    draw.polygon([(154, 131), (154, 109), (166, 109), (166, 131),
                  (179, 131), (160, 158), (141, 131)], fill="#007E77")
    draw.rounded_rectangle((83, 179, 169, 189), radius=5, fill="#8EC3F4")
    image.save(target / "MarkItDown.png")
    image.save(target / "MarkItDown.ico", sizes=[(n, n) for n in (16, 24, 32, 48, 64, 128, 256)])
    image.save(target / "MarkItDown.icns")


if __name__ == "__main__":
    main()

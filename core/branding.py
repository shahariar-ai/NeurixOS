import math
from PIL import Image, ImageDraw, ImageFont


def build_icon_image(size: int = 256) -> Image.Image:
    """Hexagonal circuit-style icon matching the FutureTech.ai brand look.
    Shared by the system tray and the app window icon so both stay in sync."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cx, cy = size / 2, size / 2
    r = size * 0.46

    hex_points = []
    for i in range(6):
        angle = math.pi / 180 * (60 * i - 30)
        hex_points.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))

    draw.polygon(hex_points, fill=(12, 16, 28, 255))
    draw.line(hex_points + [hex_points[0]], fill=(0, 160, 255, 255), width=max(2, size // 42))

    for (x, y) in hex_points:
        dx, dy = x - cx, y - cy
        length = math.hypot(dx, dy)
        ux, uy = dx / length, dy / length
        tick = size * 0.055
        x2, y2 = x + ux * tick, y + uy * tick
        draw.line([(x, y), (x2, y2)], fill=(0, 200, 255, 255), width=max(1, size // 64))
        dot = max(2, size // 51)
        draw.ellipse([x2 - dot, y2 - dot, x2 + dot, y2 + dot], fill=(0, 220, 255, 255))

    try:
        font = ImageFont.truetype("segoeuib.ttf", int(size * 0.47))
    except Exception:
        font = ImageFont.load_default()

    text = "N"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(
        (cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]),
        text, font=font, fill=(255, 255, 255, 255),
    )
    return img


def save_icon_ico(path: str):
    """Generates the brand icon and saves it as a multi-resolution .ico
    file, used for the Windows window/taskbar icon."""
    img = build_icon_image(256)
    img.save(path, format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
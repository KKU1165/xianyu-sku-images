# -*- coding: utf-8 -*-
"""通用绘图助手：渐变/字体/圆角面板/文字排版/PDF 渲染/页脚标注。
全部可商用字体（Noto Sans CJK OFL / 阿里巴巴普惠体，禁微软雅黑）。
由 主管 output/闲鱼/补图物料-2026-08-17/_scripts/helpers.py 重构，FONT_DIR 可配置。"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

DEFAULT_FONT_DIR = os.environ.get("XIANYU_FONT_DIR", "")

_font_cache = {}


def configure(fonts_dir=None):
    """设置字体目录（SKU 配置 fonts_dir / 环境变量 XIANYU_FONT_DIR / --fonts 均可）。"""
    global FONT_DIR, FONT_BOLD, FONT_REG, FONT_PUHUI
    FONT_DIR = fonts_dir or os.environ.get("XIANYU_FONT_DIR") or DEFAULT_FONT_DIR or None
    FONT_BOLD = os.path.join(FONT_DIR, "NotoSansCJKsc-Bold.otf") if FONT_DIR else None
    FONT_REG  = os.path.join(FONT_DIR, "NotoSansCJKsc-Regular.otf") if FONT_DIR else None
    FONT_PUHUI = os.path.join(FONT_DIR, "Alibaba-PuHuiTi-Bold.ttf") if FONT_DIR else None
    _font_cache.clear()

def _require_fonts():
    if FONT_DIR is None:
        raise RuntimeError(
            "未配置字体目录：请在 SKU 配置里写 fonts_dir，或加 --fonts <目录>，"
            "或设置环境变量 XIANYU_FONT_DIR（需可商用字体，如 Noto Sans CJK / 阿里巴巴普惠体）")

configure()

INK    = (40, 46, 60, 255)      # 深墨蓝
BLUE   = (31, 111, 235, 255)    # 品牌蓝
BLUE_D = (22, 74, 165, 255)
ORANGE = (232, 121, 39, 255)
GREEN  = (22, 163, 74, 255)
RED    = (220, 58, 58, 255)
YELLOW = (255, 209, 102, 255)
WHITE  = (255, 255, 255, 255)
GRAY   = (120, 128, 142, 255)

def font(path, size):
    _require_fonts()
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]

def fbold(size):  return font(FONT_BOLD, size)
def freg(size):   return font(FONT_REG, size)
def fpu(size):    return font(FONT_PUHUI, size)

def tw(d, s, f):
    return d.textlength(s, font=f)

def fit_font(d, s, max_w, start, minimum, bold=True, step=4):
    size = start
    while size > minimum:
        f = fbold(size) if bold else freg(size)
        if tw(d, s, f) <= max_w:
            return f
        size -= step
    return fbold(minimum) if bold else freg(minimum)

def vgrad(w, h, top, bottom):
    t = np.linspace(0.0, 1.0, h)[:, None, None]
    top = np.array(top, float); bottom = np.array(bottom, float)
    arr = np.repeat((top * (1 - t) + bottom * t).astype(np.uint8), w, axis=1)
    return Image.fromarray(arr, "RGB")

def hgrad(w, h, left, right):
    t = np.linspace(0.0, 1.0, w)[None, :, None]
    left = np.array(left, float); right = np.array(right, float)
    arr = np.repeat((left * (1 - t) + right * t).astype(np.uint8), h, axis=0)
    return Image.fromarray(arr, "RGB")

def dtext(d, xy, s, f, fill, shadow=None, dx=4, dy=5, anchor=None):
    x, y = xy
    if shadow is not None:
        d.text((x + dx, y + dy), s, font=f, fill=shadow, anchor=anchor)
    d.text((x, y), s, font=f, fill=fill, anchor=anchor)

def shadow_rect(img, box, radius=24, blur=18, alpha=70, offset=(0, 10)):
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x0, y0, x1, y1 = box
    x0 += offset[0]; y0 += offset[1]; x1 += offset[0]; y1 += offset[1]
    d.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=(20, 30, 50, alpha))
    ov = ov.filter(ImageFilter.GaussianBlur(blur))
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGBA"), (0, 0))
    return img

def render_pdf_page(pdf_path, page_idx, target_h):
    """渲染 PDF 页面到 PIL RGB，高度=target_h。"""
    import fitz
    doc = fitz.open(pdf_path)
    page = doc[page_idx]
    zoom = target_h / page.rect.height
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    doc.close()
    return img

def fit_into(img, max_w, max_h):
    w, h = img.size
    k = min(max_w / w, max_h / h)
    return img.resize((max(int(w * k), 1), max(int(h * k), 1)), Image.LANCZOS)

def paste_center(img, sub, cx, cy, shadow=True, radius=0):
    """把 sub 放到 img 的 (cx,cy) 中心，带投影。返回 sub 左上坐标。"""
    sub = sub.convert("RGBA")
    x0 = cx - sub.width // 2; y0 = cy - sub.height // 2
    if shadow:
        shadow_rect(img, [x0 - 14, y0 - 14, x0 + sub.width + 14, y0 + sub.height + 14], radius=radius + 10, blur=16, alpha=60)
    img.paste(sub, (x0, y0), sub)
    return x0, y0

def panel(d, box, radius, fill, outline=None, width=0):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def arrow(d, x1, y1, x2, y2, color, width=6, head=16):
    d.line([x1, y1, x2, y2], fill=color, width=width)
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    for da in (math.pi - 0.45, math.pi + 0.45):
        px = x2 + head * math.cos(ang + da)
        py = y2 + head * math.sin(ang + da)
        d.line([x2, y2, px, py], fill=color, width=width)

def draw_footer(img, left="老张·资料小店", right="示例/部分内容 · 拍下发完整版", y=None):
    """浅色卡片页脚。"""
    d = ImageDraw.Draw(img)
    if y is None: y = img.height - 70
    f = freg(34)
    d.text((70, y), left, font=f, fill=(90, 98, 112, 255))
    rw = tw(d, right, f)
    d.text((img.width - 70 - rw, y), right, font=f, fill=(90, 98, 112, 255))
    d.line([70, y - 24, img.width - 70, y - 24], fill=(220, 226, 235, 255), width=2)

def light_bg(w, h, accent=BLUE):
    img = vgrad(w, h, (248, 250, 253), (232, 238, 247)).convert("RGBA")
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.ellipse([w - 260, -160, w + 200, 300], fill=accent[:3] + (14,))
    d.ellipse([-240, h - 260, 260, h + 240], fill=(255, 255, 255, 90))
    d.ellipse([w//2 - 60, -120, w//2 + 260, 200], fill=(255, 255, 255, 60))
    img = Image.alpha_composite(img, ov)
    return img

# ---------- 深色方形卡（服务/素材包 800x800 风格） ----------
def base_dark(top=(31, 42, 68), bottom=(16, 22, 40), accent=BLUE):
    W = H = 1600
    img = vgrad(W, H, top, bottom).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.ellipse([1150, -300, 1950, 500], fill=(255, 255, 255, 18))
    d.ellipse([-380, 1150, 420, 1950], fill=(255, 255, 255, 14))
    return Image.alpha_composite(img, ov)

def tag_pill(d, x, y, text, accent=BLUE):
    f = fbold(40)
    w = tw(d, text, f) + 72
    panel(d, [x, y, x + w, y + 60], radius=30, fill=accent[:3] + (255,))
    d.text((x + 36, y + 8), text, font=f, fill=(255, 255, 255, 255))
    return w

def footer_dark(img, left="老张·资料小店", right="示例说明 · 仅供学习参考"):
    d = ImageDraw.Draw(img)
    f = freg(32)
    d.text((120, 1500), left, font=f, fill=(255, 255, 255, 175))
    rw = tw(d, right, f)
    d.text((1600 - 120 - rw, 1500), right, font=f, fill=(255, 255, 255, 195))

def save_sq(img, out):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.convert("RGB").resize((800, 800), Image.LANCZOS).save(out)
    print("OK", out)
    return out

def header_band(img, title, sub, badge="示例 · 部分内容"):
    d = ImageDraw.Draw(img)
    d.text((70, 44), title, font=fbold(54), fill=INK)
    d.text((70, 120), sub, font=freg(32), fill=GRAY)
    bf = fbold(30); bw = tw(d, badge, bf) + 56
    panel(d, [img.width - 70 - bw, 52, img.width - 70, 114], radius=31,
          fill=(255, 244, 229, 255), outline=(245, 178, 104, 255), width=2)
    d.text((img.width - 70 - bw + 28, 62), badge, font=bf, fill=(200, 108, 34, 255))

def wrap_text(s, n):
    out, cur = [], ""
    for ch in s:
        cur += ch
        if len(cur) >= n:
            out.append(cur); cur = ""
    if cur: out.append(cur)
    return out


# -*- coding: utf-8 -*-
"""素材包类商品图生成器：内容抽样（zip 内真实文件渲染）/ 许可与使用说明 / 文件清单 / 图标网格。
由 make_pack_images.py 重构为配置驱动（采样图直接给文件路径或 PDF 页码，不硬编码 zip 路径）。"""
import os
from helpers import *

W = H = 1600

# ---------- 许可与使用说明（800x800 深色） ----------
def license_card(out_path, title, sub, rows, footer_right="示例说明 · 仅供学习参考", accent=(31, 111, 235)):
    img = base_dark(accent=accent)
    d = ImageDraw.Draw(img)
    tag_pill(d, 120, 84, "许可与使用说明", (22, 163, 74))
    d.text((120, 200), title, font=fit_font(d, title, W - 240, 92, 56),
           fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 120))
    d.text((120, 320), sub, font=freg(40), fill=(220, 226, 238, 255))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(ov)
    y = 440
    step = 205
    n = len(rows)
    box_h = min(170, (1380 - 440 - step * (n - 1)) if n > 1 else 170)
    for i, (name, desc) in enumerate(rows):
        y0 = y + i * step
        pd.rounded_rectangle([120, y0, W - 120, y0 + box_h], radius=32, fill=(255, 255, 255, 246))
        pd.rounded_rectangle([160, y0 + 28, 160 + 280, y0 + box_h - 28], radius=22, fill=(236, 250, 242, 255))
        pd.text((190, y0 + (box_h - 28) // 2 - 30), name, font=fbold(40), fill=(22, 163, 74, 255))
        f = freg(36)
        pd.text((500, y0 + (box_h - 28) // 2 - 26), desc, font=f, fill=(50, 56, 72, 255))
    img = Image.alpha_composite(img, ov)
    footer_dark(img, "老张·资料小店", footer_right)
    save_sq(img, out_path)

# ---------- 内容抽样卡（1600x900 浅色）：渲染 PDF 页或 PNG 图 + 标签 ----------
def sample_card(out_path, title, subtitle, samples, badge="示例 · 部分内容",
                footer_right="示例/部分内容 · 拍下发完整版", page_h=470, gap=40):
    """samples: [{"label": str, "src": 绝对路径, "pages": [0]} 或 {"label": str, "src": png路径}]"""
    W, H = 1600, 900
    imgs = []
    for s in samples:
        src = s["src"]
        if src.lower().endswith(".pdf"):
            pages = s.get("pages", [0])
            for pi in pages:
                imgs.append((s.get("label", ""), render_pdf_page(src, pi, page_h)))
        else:
            imgs.append((s.get("label", ""), Image.open(src).convert("RGB")))
    img = light_bg(W, H)
    header_band(img, title, subtitle, badge)
    total = sum(im.width * page_h / im.height for _, im in imgs) + gap * (len(imgs) - 1)
    k = (W - 240) / total if total else 1
    x = 120
    cy = 470
    d = ImageDraw.Draw(img)
    for name, im in imgs:
        w = max(int(im.width * page_h / im.height * k), 1)
        h = max(int(page_h * k), 1)
        sub = im.resize((w, h), Image.LANCZOS)
        paste_center(img, sub, x + w // 2, cy, shadow=True, radius=6)
        if name:
            f = fbold(42)
            tw_ = tw(d, name, f)
            d.rounded_rectangle([x + w // 2 - tw_ // 2 - 26, cy + h // 2 + 24,
                                 x + w // 2 + tw_ // 2 + 26, cy + h // 2 + 24 + 58],
                                radius=29, fill=(255, 255, 255, 245), outline=(218, 226, 236, 255), width=2)
            d.text((x + w // 2, cy + h // 2 + 24 + 10), name, font=f, fill=(40, 46, 60, 255), anchor="mm")
        x += w + gap
    draw_footer(img, "老张·资料小店", footer_right)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.convert("RGB").save(out_path)
    print("OK", out_path)
    return out_path

# ---------- 文件清单卡（1600x900 浅色）：分类 + 数量 + 说明 ----------
def file_list_card(out_path, title, subtitle, rows, badge="示例 · 部分内容",
                   footer_right="示例/部分内容 · 拍下发完整版"):
    """rows: [{"name": 分类, "count": 数量, "desc": 说明, "files": [文件名抽样]}]"""
    W, H = 1600, 900
    img = light_bg(W, H)
    d = ImageDraw.Draw(img)
    header_band(img, title, subtitle, badge)
    y = 220
    for r in rows:
        h = 118
        d.rounded_rectangle([120, y, 820, y + h], radius=20, fill=(255, 255, 255, 255), outline=(218, 226, 236, 255), width=3)
        d.rounded_rectangle([160, y + 26, 420, y + h - 26], radius=14, fill=(31, 111, 235, 255))
        d.text((196, y + 32), r["name"], font=fbold(30), fill=(255, 255, 255, 255))
        d.text((450, y + 26), f"{r.get('count','')} 个", font=freg(32), fill=(60, 68, 84, 255))
        if r.get("desc"):
            d.text((450, y + 68), r["desc"], font=freg(30), fill=(100, 108, 122, 255))
        d.rounded_rectangle([880, y, 1480, y + h], radius=20, fill=(255, 255, 255, 255), outline=(218, 226, 236, 255), width=3)
        d.text((920, y + 30), "文件抽样", font=fbold(30), fill=(40, 46, 60, 255))
        files = r.get("files", [])
        d.text((920, y + 74), " · ".join(files[:2]) if files else "（见完整清单）", font=freg(28), fill=(100, 108, 122, 255))
        y += h + 16
    draw_footer(img, "老张·资料小店", footer_right)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.convert("RGB").save(out_path)
    print("OK", out_path)
    return out_path

# ---------- 图标/图片网格卡（1600x900 浅色）：把一组小图排成网格 ----------
def icon_grid_card(out_path, title, subtitle, image_files, count_note="", cols=10,
                   badge="示例 · 部分内容", footer_right="示例/部分内容 · 拍下发完整版"):
    W, H = 1600, 900
    img = light_bg(W, H)
    d = ImageDraw.Draw(img)
    header_band(img, title, subtitle, badge)
    ncol, cell = cols, 120
    gx0, gy0 = 70, 200
    picked = image_files[: ncol * 5]
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    pd = ImageDraw.Draw(ov)
    for i in range(len(picked)):
        row, col = divmod(i, ncol)
        x0 = gx0 + col * cell + 8; y0 = gy0 + row * cell + 8
        pd.rounded_rectangle([x0, y0, x0 + cell - 16, y0 + cell - 16], radius=16,
                             fill=(255, 255, 255, 220), outline=(225, 231, 240, 255), width=2)
    img = Image.alpha_composite(img.convert("RGBA"), ov)
    for i, fp in enumerate(picked):
        row, col = divmod(i, ncol)
        cx = gx0 + col * cell + cell // 2
        cy = gy0 + row * cell + cell // 2
        try:
            im = Image.open(fp).convert("RGBA")
            sub = fit_into(im, cell - 60, cell - 60)
            img.paste(sub, (cx - sub.width // 2, cy - sub.height // 2), sub)
        except Exception:
            pass
    d = ImageDraw.Draw(img)
    if count_note:
        d.text((70, 780), count_note, font=fbold(34), fill=(60, 68, 84, 255))
    draw_footer(img, "老张·资料小店", footer_right)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.convert("RGB").save(out_path)
    print("OK", out_path)
    return out_path

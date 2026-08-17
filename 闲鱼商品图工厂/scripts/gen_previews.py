# -*- coding: utf-8 -*-
"""PDF 内页预览卡（1600x900）生成器：标题 + 副标题 + 「示例·部分内容」角标 + PDF 内页渲染 + 页脚。
由 make_previews.py 重构，改为配置驱动（标题/副标题/源 PDF/页码/输出路径均可配）。"""
import os
from helpers import *

def preview_card(out_path, title, subtitle, pdf_path, pages, badge="示例 · 部分内容",
                 footer_right="示例/部分内容 · 拍下发完整版", page_h=760, page_gap=36):
    W, H = 1600, 900
    img = light_bg(W, H)
    d = ImageDraw.Draw(img)
    f1 = fbold(54)
    d.text((70, 44), title, font=f1, fill=INK)
    f2 = freg(32)
    d.text((70, 120), subtitle, font=f2, fill=GRAY)
    bf = fbold(30)
    bw = tw(d, badge, bf) + 56
    panel(d, [W - 70 - bw, 52, W - 70, 52 + 62], radius=31, fill=(255, 244, 229, 255),
          outline=(245, 178, 104, 255), width=2)
    d.text((W - 70 - bw + 28, 52 + 10), badge, font=bf, fill=(200, 108, 34, 255))
    page_imgs = [render_pdf_page(pdf_path, pi, page_h) for pi in pages]
    total_w = sum(p.width for p in page_imgs) + page_gap * (len(page_imgs) - 1)
    x = (W - total_w) // 2
    cy = 505
    for p in page_imgs:
        paste_center(img, p, x + p.width // 2, cy, shadow=True, radius=8)
        x += p.width + page_gap
    draw_footer(img, "老张·资料小店", footer_right)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.convert("RGB").save(out_path)
    print("OK", out_path)
    return out_path

if __name__ == "__main__":
    import sys, json
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    preview_card(cfg["out"], cfg["title"], cfg["subtitle"], cfg["pdf"],
                 cfg["pages"], cfg.get("badge", "示例 · 部分内容"),
                 cfg.get("footer_right", "示例/部分内容 · 拍下发完整版"),
                 cfg.get("page_h", 760))

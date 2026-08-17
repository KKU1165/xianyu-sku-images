# -*- coding: utf-8 -*-
"""主图生成器（800x800）：渐变背景 + 大字卖点 + 里面有什么面板 + 价格锚点 + 底部署名。
由 细分SKU物料-2026-08-17/_scripts/gen_images.py 重构，输出路径/配色/文案全部由 SKU 配置驱动。"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import helpers
from helpers import *

W = H = 1600
OUT = 800
PRICE_YELLOW = (255, 209, 102, 255)

def draw_sku(cfg, out_path):
    base = vgrad(W, H, cfg["top"], cfg["bottom"]).convert("RGB")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.ellipse([1180, -320, 1980, 480], fill=(255, 255, 255, 26))
    d.ellipse([-360, 1180, 400, 1940], fill=(255, 255, 255, 20))
    d.ellipse([240, -180, 760, 400], fill=(255, 255, 255, 12))

    x0, x1 = 120, 1480
    maxw = x1 - x0

    tag = cfg.get("tag", "电子资料 · 拍下即发")
    tf = font(helpers.FONT_BOLD, 50)
    twd = tw(d, tag, tf)
    ph, pw = 76, twd + 84
    d.rounded_rectangle([x0, 56, x0 + pw, 56 + ph], radius=ph // 2,
                        fill=(255, 255, 255, 58), outline=(255, 255, 255, 140), width=3)
    d.text((x0 + 42, 56 + 8), tag, font=tf, fill=(255, 255, 255, 255))

    y = 240
    f1 = fit_font(d, cfg["h1"], maxw, 190, 90)
    dtext(d, (x0, y), cfg["h1"], f1, (255, 255, 255, 255), shadow=(0, 0, 0, 90))
    y += int(f1.size * 1.32)

    f2 = fit_font(d, cfg["h2"], maxw, 124, 58)
    dtext(d, (x0, y + 20), cfg["h2"], f2, (255, 255, 255, 255), shadow=(0, 0, 0, 80))
    y += int(f2.size * 1.32) + 20

    f3 = fit_font(d, cfg["h3"], maxw, 78, 44)
    dtext(d, (x0, y + 24), cfg["h3"], f3, (255, 255, 255, 230), shadow=(0, 0, 0, 70))
    y += int(f3.size * 1.32) + 24

    py = y + 72
    p_h = 410
    panel_img = Image.new("RGBA", (maxw, p_h), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel_img)
    pd.rounded_rectangle([0, 0, maxw, p_h], radius=40, fill=(255, 255, 255, 248))
    hf = font(helpers.FONT_BOLD, 60)
    pd.text((52, 34), "里面有什么", font=hf, fill=(40, 46, 60, 255))
    pd.rectangle([52, 118, 52 + 96, 124], fill=cfg["dot"] + (255,))
    bf = font(helpers.FONT_REG, 52)
    by = 152
    for b in cfg["bullets"]:
        dotr = 15
        pd.ellipse([52, by + 24 - dotr, 52 + dotr * 2, by + 24 + dotr], fill=cfg["dot"] + (255,))
        pd.text((100, by), b, font=bf, fill=(50, 56, 72, 255))
        by += 88
    base = Image.alpha_composite(base.convert("RGBA"), ov).convert("RGBA")
    base.paste(panel_img, (x0, py), panel_img)

    ov2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(ov2)
    pt = py + p_h + 52
    pf = font(helpers.FONT_BOLD, 150)
    price_s = "¥" + str(cfg["price"])
    pw_ = tw(d2, price_s, pf)
    dtext(d2, (x0, pt), price_s, pf, PRICE_YELLOW, shadow=(0, 0, 0, 100))
    of = font(helpers.FONT_BOLD, 58)
    orig_s = "原价 ¥" + str(cfg["orig"])
    dtext_strike(d2, (x0 + pw_ + 40, pt + 78), orig_s, of, (255, 255, 255, 235),
                 (255, 255, 255, 210), lw=5)

    ff = font(helpers.FONT_REG, 42)
    d2.text((x0, 1526), cfg["footer_left"], font=ff, fill=(255, 255, 255, 205))
    fw = tw(d2, cfg["footer_right"], ff)
    d2.text((x1 - fw, 1526), cfg["footer_right"], font=ff, fill=(255, 255, 255, 215))

    out = Image.alpha_composite(base, ov2).convert("RGB")
    out = out.resize((OUT, OUT), Image.LANCZOS)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    out.save(out_path)
    print("OK", out_path)
    return out_path

def dtext_strike(d, xy, s, f, fill, line_fill, lw=6):
    x, y = xy
    d.text((x, y), s, font=f, fill=fill)
    w = tw(d, s, f)
    asc, desc = f.getmetrics()
    cy = y + (asc + desc) // 2
    d.line([(x - 2, cy), (x + w + 2, cy)], fill=line_fill, width=lw)

if __name__ == "__main__":
    import sys, json
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    draw_sku(cfg, sys.argv[2])

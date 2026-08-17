# -*- coding: utf-8 -*-
"""Excel 表格预览卡（1600x900）生成器：真实表头 + 示例数据重绘，自动合计可绿色标公式。
由 make_excel_script.py excel_card 重构，配置驱动。"""
import os
from helpers import *

def excel_card(out_path, title, subtitle, headers, rows, notes, accent=(31, 111, 235),
               widths=None, badge="示例 · 部分内容", footer_right="示例/部分内容 · 拍下发完整版",
               first_col_strong=True, page_gap=0):
    W, H = 1600, 900
    img = light_bg(W, H, accent=accent)
    d = ImageDraw.Draw(img)
    f1 = fbold(54); d.text((70, 44), title, font=f1, fill=INK)
    f2 = freg(32); d.text((70, 120), subtitle, font=f2, fill=GRAY)
    bf = fbold(30); bw = tw(d, badge, bf) + 56
    panel(d, [W - 70 - bw, 52, W - 70, 52 + 62], radius=31, fill=(255, 244, 229, 255),
          outline=(245, 178, 104, 255), width=2)
    d.text((W - 70 - bw + 28, 52 + 10), badge, font=bf, fill=(200, 108, 34, 255))
    x0, x1, y0 = 120, W - 120, 230
    ncol = len(headers)
    if widths is None:
        widths = [1] * ncol
    total = sum(widths)
    colws = [(x1 - x0) * w / total for w in widths]
    rowh = 92
    nrow = len(rows)
    table_h = rowh * (nrow + 1)
    panel(d, [x0 - 20, y0 - 20, x1 + 20, y0 + table_h + 40], radius=24, fill=(255, 255, 255, 255),
          outline=(218, 226, 236, 255), width=3)
    for j, h in enumerate(headers):
        hx0 = x0 + int(sum(colws[:j])); hx1 = hx0 + int(colws[j])
        d.rectangle([hx0, y0, hx1, y0 + rowh], fill=accent[:3] + (255,))
        f = fbold(34)
        d.text((hx0 + 18, y0 + 26), h, font=f, fill=(255, 255, 255, 255))
    yy = y0 + rowh
    for i, row in enumerate(rows):
        fillc = (246, 249, 253, 255) if i % 2 == 0 else (255, 255, 255, 255)
        d.rectangle([x0, yy, x1, yy + rowh], fill=fillc)
        for j, v in enumerate(row):
            hx0 = x0 + int(sum(colws[:j]))
            col = (22, 163, 74, 255) if (isinstance(v, str) and v.startswith("=")) else (40, 46, 60, 255)
            f = freg(34)
            d.text((hx0 + 18, yy + 24), str(v), font=f, fill=col)
        yy += rowh
    ny = yy + 24
    for nt in notes:
        d.text((x0, ny), nt, font=freg(30), fill=(100, 108, 122, 255))
        ny += 46
    draw_footer(img, "老张·资料小店", footer_right)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.convert("RGB").save(out_path)
    print("OK", out_path)
    return out_path

if __name__ == "__main__":
    import sys, json
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    excel_card(cfg["out"], cfg["title"], cfg["subtitle"], cfg["headers"], cfg["rows"],
               cfg["notes"], tuple(cfg.get("accent", [31, 111, 235])),
               cfg.get("widths"), cfg.get("badge", "示例 · 部分内容"),
               cfg.get("footer_right", "示例/部分内容 · 拍下发完整版"))

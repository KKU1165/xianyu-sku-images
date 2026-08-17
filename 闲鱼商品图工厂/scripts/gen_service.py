# -*- coding: utf-8 -*-
"""服务/技术单类定制卡片生成器（800x800 深色风格与主图一致，1600x900 交付样张）。
由 make_service_images.py 重构，全部配置驱动：流程卡 / 前后对比 / 做什么+下单 / 代码+终端 / 样音字幕 / 表格样张 / 网页样张。"""
import os
from helpers import *

W = H = 1600

def _accent(cfg, default):
    return tuple(cfg.get("accent", default))

# ---------- 服务流程卡 ----------
def flow_card(out_path, title, sub, steps, footer_left="老张·资料小店",
              footer_right="示例 · 不承诺效果 · 站内交易", accent=(31, 111, 235), tag="服务流程"):
    img = base_dark(accent=accent)
    d = ImageDraw.Draw(img)
    tag_pill(d, 120, 84, tag, accent)
    f1 = fit_font(d, title, W - 240, 96, 60)
    d.text((120, 200), title, font=f1, fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 120))
    f2 = freg(40)
    d.text((120, 330), sub, font=f2, fill=(220, 226, 238, 255))
    panel_rect = [120, 430, W - 120, 1380]
    panel_img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel_img)
    pd.rounded_rectangle(panel_rect, radius=44, fill=(255, 255, 255, 246))
    n = len(steps)
    y = 430
    box_h = 210
    gap = (1380 - 430 - box_h * n) // (n - 1) if n > 1 else 0
    for i, s in enumerate(steps):
        cy = y + box_h // 2
        pd.ellipse([170, cy - 52, 274, cy + 52], fill=accent[:3] + (255,))
        pd.text((222, cy - 40), str(i + 1), font=fbold(64), fill=(255, 255, 255, 255), anchor="mm")
        f = freg(46)
        pd.text((320, cy - f.size // 2 - 6), s, font=f, fill=(45, 52, 68, 255))
        if i < n - 1:
            ax = 222
            dline = ImageDraw.Draw(panel_img)
            dline.line([ax, y + box_h + 8, ax, y + box_h + gap - 8], fill=(200, 208, 222, 255), width=6)
            dline.polygon([(ax - 14, y + box_h + gap - 22), (ax + 14, y + box_h + gap - 22), (ax, y + box_h + gap)], fill=(200, 208, 222, 255))
        y += box_h + gap
    img = Image.alpha_composite(img, panel_img)
    footer_dark(img, footer_left, footer_right)
    save_sq(img, out_path)

# ---------- 做什么 + 怎么下单 ----------
def feature_flow_card(out_path, title, sub, bullets, steps, accent=(31, 111, 235), tag="服务类 · 轻服务",
                      footer_left="老张·资料小店", footer_right="流程说明示例 · 不承诺效果 · 站内交易"):
    img = base_dark(accent=accent)
    d = ImageDraw.Draw(img)
    tag_pill(d, 120, 84, tag, accent)
    f1 = fit_font(d, title, W - 240, 92, 58)
    d.text((120, 200), title, font=f1, fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 120))
    f2 = freg(40)
    d.text((120, 320), sub, font=f2, fill=(220, 226, 238, 255))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(ov)
    p1 = [120, 420, W - 120, 1010]
    pd.rounded_rectangle(p1, radius=40, fill=(255, 255, 255, 246))
    hf = fbold(48)
    pd.text((176, 470), "【做什么】", font=hf, fill=accent[:3] + (255,))
    by = 560
    for b in bullets:
        r = 14
        pd.ellipse([190, by + 14 - r, 190 + r * 2, by + 14 + r], fill=accent[:3] + (255,))
        f = freg(44)
        pd.text((240, by), b, font=f, fill=(50, 56, 72, 255))
        by += 108
    p2 = [120, 1050, W - 120, 1380]
    pd.rounded_rectangle(p2, radius=40, fill=(245, 248, 252, 255), outline=(210, 218, 230, 255), width=3)
    pd.text((176, 1096), "【怎么下单】", font=hf, fill=accent[:3] + (255,))
    sy = 1186
    for i, s in enumerate(steps, 1):
        f = freg(42)
        pd.text((190, sy), f"{i}. {s}", font=f, fill=(50, 56, 72, 255))
        sy += 66
    img = Image.alpha_composite(img, ov)
    footer_dark(img, footer_left, footer_right)
    save_sq(img, out_path)

# ---------- 前后对比卡 ----------
def before_after_card(out_path, title, sub, before_lines, after_lines,
                      footer_right="示例样张 · 非客户案例"):
    img = base_dark(accent=BLUE)
    d = ImageDraw.Draw(img)
    tag_pill(d, 120, 84, "示例样张", ORANGE)
    f1 = fit_font(d, title, W - 240, 92, 56)
    d.text((120, 200), title, font=f1, fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 120))
    f2 = freg(40)
    d.text((120, 320), sub, font=f2, fill=(220, 226, 238, 255))
    half = (W - 360) // 2
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(ov)
    bx = 120
    pd.rounded_rectangle([bx, 440, bx + half, 1360], radius=36, fill=(245, 246, 250, 255))
    pd.text((bx + 50, 500), "改前", font=fbold(56), fill=(120, 128, 142, 255))
    f = freg(44)
    yy = 610
    for ln in before_lines:
        for i, seg in enumerate(wrap_text(ln, 22)):
            pd.text((bx + 50, yy), seg, font=f, fill=(110, 118, 132, 255))
            yy += 72
    ax = bx + half + 120
    pd.rounded_rectangle([ax, 440, ax + half, 1360], radius=36, fill=(236, 246, 255, 255), outline=(150, 200, 255, 255), width=4)
    pd.text((ax + 50, 500), "改后", font=fbold(56), fill=BLUE_D)
    yy = 610
    for ln in after_lines:
        for i, seg in enumerate(wrap_text(ln, 22)):
            pd.text((ax + 50, yy), seg, font=f, fill=(30, 45, 80, 255))
            yy += 72
    img = Image.alpha_composite(img, ov)
    footer_dark(img, "老张·资料小店", footer_right)
    save_sq(img, out_path)

# ---------- 代码 + 终端示例 ----------
def code_terminal_card(out_path, title, sub, code_lines, term_lines,
                       footer_right="示例样张 · 非客户案例"):
    img = base_dark(accent=(22, 74, 165))
    d = ImageDraw.Draw(img)
    tag_pill(d, 120, 84, "示例交付", GREEN)
    f1 = fit_font(d, title, W - 240, 88, 54)
    d.text((120, 200), title, font=f1, fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 120))
    f2 = freg(40)
    d.text((120, 316), sub, font=f2, fill=(220, 226, 238, 255))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(ov)
    cw = 620
    pd.rounded_rectangle([120, 430, 120 + cw, 1380], radius=28, fill=(17, 24, 39, 255))
    pd.text((160, 470), "示例脚本（自制示意）", font=fbold(38), fill=(125, 211, 252, 255))
    f = freg(40)
    yy = 560
    for ln in code_lines:
        pd.text((160, yy), ln, font=f, fill=(200, 220, 240, 255))
        yy += 62
    tx = 120 + cw + 60
    tw_ = W - 120 - tx
    pd.rounded_rectangle([tx, 430, tx + tw_, 1380], radius=28, fill=(10, 14, 22, 255), outline=(60, 70, 90, 255), width=3)
    pd.rounded_rectangle([tx, 430, tx + tw_, 510], radius=28, fill=(28, 36, 52, 255))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        pd.ellipse([tx + 40 + i * 56, 452, tx + 40 + i * 56 + 40, 492], fill=c + (255,))
    pd.text((tx + 220, 452), "运行输出", font=fbold(36), fill=(160, 172, 190, 255))
    f = freg(38)
    yy = 560
    for ln in term_lines:
        col = (120, 255, 160, 255) if ln.startswith("✔") else (255, 255, 255, 235)
        pd.text((tx + 46, yy), ln, font=f, fill=col)
        yy += 62
    img = Image.alpha_composite(img, ov)
    footer_dark(img, "老张·资料小店", footer_right)
    save_sq(img, out_path)

# ---------- 样音/交付物 + 字幕节选 ----------
def srt_card(out_path, title, sub, srt_lines, note, accent=(22, 74, 165)):
    img = base_dark(accent=accent)
    d = ImageDraw.Draw(img)
    tag_pill(d, 120, 84, "样音 · 交付物", ORANGE)
    f1 = fit_font(d, title, W - 240, 88, 54)
    d.text((120, 200), title, font=f1, fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 120))
    f2 = freg(40)
    d.text((120, 316), sub, font=f2, fill=(220, 226, 238, 255))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(ov)
    pd.rounded_rectangle([120, 430, W - 120, 1300], radius=36, fill=(255, 255, 255, 246))
    pd.text((176, 480), "交付物", font=fbold(50), fill=(31, 111, 235, 255))
    f = freg(44)
    yy = 580
    for ln in note:
        pd.text((176, yy), ln, font=f, fill=(50, 56, 72, 255))
        yy += 78
    pd.rounded_rectangle([120, yy + 20, W - 120, 1380], radius=24, fill=(244, 248, 252, 255), outline=(205, 216, 230, 255), width=3)
    pd.text((176, yy + 60), "样音字幕节选（示例）", font=fbold(40), fill=(90, 98, 112, 255))
    f = freg(38)
    sy = yy + 130
    for ln in srt_lines:
        pd.text((176, sy), ln, font=f, fill=(60, 68, 84, 255))
        sy += 58
    img = Image.alpha_composite(img, ov)
    footer_dark(img, "老张·资料小店", "示例样张 · 非客户案例")
    save_sq(img, out_path)

# ---------- Excel 自动计算示例交付 ----------
def table_sample_card(out_path, title, subtitle, headers, rows, note="公式示例：示意数据",
                      accent=(22, 163, 74)):
    img = base_dark(accent=accent)
    d = ImageDraw.Draw(img)
    tag_pill(d, 120, 84, "示例交付", GREEN)
    d.text((120, 200), title, font=fit_font(d, title, W - 240, 88, 54),
           fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 120))
    d.text((120, 316), subtitle, font=freg(40), fill=(220, 226, 238, 255))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(ov)
    pd.rounded_rectangle([120, 420, W - 120, 1340], radius=36, fill=(255, 255, 255, 248))
    x0, x1, y0 = 180, W - 180, 520
    ncol = len(headers)
    colw = (x1 - x0) // ncol
    rowh = 120
    for j, h in enumerate(headers):
        pd.rounded_rectangle([x0 + j * colw, y0, x0 + (j + 1) * colw, y0 + rowh], radius=0, fill=(31, 111, 235, 255))
        pd.text((x0 + j * colw + 16, y0 + 34), h, font=fbold(38), fill=(255, 255, 255, 255))
    yy = y0 + rowh
    for i, row in enumerate(rows):
        fillc = (245, 248, 252, 255) if i % 2 == 0 else (255, 255, 255, 255)
        pd.rounded_rectangle([x0, yy, x1, yy + rowh], radius=0, fill=fillc)
        for j, v in enumerate(row):
            col = (22, 163, 74, 255) if j in (5, 7) else (55, 62, 76, 255)
            pd.text((x0 + j * colw + 16, yy + 34), v, font=freg(36), fill=col)
        yy += rowh
    pd.text((x0, yy + 30), note, font=freg(34), fill=(90, 98, 112, 255))
    img = Image.alpha_composite(img, ov)
    footer_dark(img, "老张·资料小店", "示例样张 · 非客户案例")
    save_sq(img, out_path)

# ---------- 网页落地页示例交付 ----------
def web_mock_card(out_path, title, subtitle, accent=(140, 84, 172)):
    img = base_dark(accent=accent)
    d = ImageDraw.Draw(img)
    tag_pill(d, 120, 84, "示例交付", GREEN)
    d.text((120, 200), title, font=fit_font(d, title, W - 240, 88, 52),
           fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 120))
    d.text((120, 316), subtitle, font=freg(40), fill=(220, 226, 238, 255))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(ov)
    bx, by, bw, bh = 260, 430, W - 520, 900
    pd.rounded_rectangle([bx, by, bx + bw, by + bh], radius=28, fill=(255, 255, 255, 255))
    pd.rounded_rectangle([bx, by, bx + bw, by + 90], radius=28, fill=(232, 236, 243, 255))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        pd.ellipse([bx + 30 + i * 54, by + 30, bx + 30 + i * 54 + 34, by + 64], fill=c + (255,))
    pd.rounded_rectangle([bx + 210, by + 26, bx + bw - 30, by + 64], radius=19, fill=(255, 255, 255, 255))
    pd.text((bx + 240, by + 34), "https://mydemo.example.com", font=freg(30), fill=(120, 128, 142, 255))
    pd.rounded_rectangle([bx + 60, by + 160, bx + bw - 60, by + 400], radius=20, fill=accent[:3] + (255,))
    pd.text((bx + 110, by + 210), "你的工具站 · 标题", font=fbold(54), fill=(255, 255, 255, 255))
    pd.text((bx + 110, by + 310), "一句话说明你解决什么问题，用户一看就懂", font=freg(36), fill=(245, 240, 255, 255))
    pd.rounded_rectangle([bx + 110, by + 460, bx + 360, by + 560], radius=24, fill=(255, 255, 255, 255))
    pd.text((bx + 145, by + 490), "立即开始", font=fbold(40), fill=accent[:3] + (255,))
    pd.rounded_rectangle([bx + 400, by + 460, bx + bw - 110, by + 560], radius=24, fill=(245, 242, 255, 255), outline=(200, 180, 235, 255), width=3)
    pd.text((bx + 435, by + 490), "查看功能介绍", font=fbold(38), fill=(110, 90, 160, 255))
    feats = ["功能1：自动整理", "功能2：一键导出", "功能3：数据看板"]
    fx = bx + 60
    for ft in feats:
        pd.rounded_rectangle([fx, by + 620, fx + 300, by + 760], radius=20, fill=(248, 246, 253, 255), outline=(225, 218, 240, 255), width=3)
        pd.text((fx + 40, by + 660), ft, font=fbold(38), fill=(80, 70, 120, 255))
        fx += 340
    img = Image.alpha_composite(img, ov)
    footer_dark(img, "老张·资料小店", "示例样张 · 非客户案例")
    save_sq(img, out_path)

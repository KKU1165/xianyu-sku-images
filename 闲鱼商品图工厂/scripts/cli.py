# -*- coding: utf-8 -*-
"""闲鱼商品图工厂 · 统一 CLI（对外发布版）
用法：
  python cli.py <SKU配置.json> [--out-dir 输出目录] [--date 2026-08-17] [--fonts 字体目录] [--ocr-script OCR脚本] [--no-ocr]

输入：SKU 配置 JSON（含 main 主图参数 + details 详情图列表，见 examples/）
流程：生成 01-主图 → 按类型生成 02~ 详情图 → OCR+违规词质检 → 输出 _质检报告.md 与 _清单.md
退出码：0=全部生成且质检通过；1=已生成但有质检待处理项；2=生成失败
提示：字体目录用 SKU 配置 fonts_dir / --fonts / 环境变量 XIANYU_FONT_DIR 配置；OCR 用 --ocr-script / XIANYU_OCR_SCRIPT（可选）"""
import os, sys, io, json, argparse, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import helpers
from gen_main import draw_sku
import gen_previews, gen_excel, gen_service, gen_pack, qc

DEFAULT_OUT_ROOT = "output/闲鱼"
MAIN_FILE = "01-主图.png"

def resolve(path, base):
    if not path:
        return path
    p = os.path.expandvars(os.path.expanduser(path))
    return p if os.path.isabs(p) else os.path.normpath(os.path.join(base, p))

def build_out_dir(cfg, out_dir_opt, date_str, cfg_dir):
    sku = cfg.get("sku_id", "sku")
    if out_dir_opt:
        return out_dir_opt
    tpl = cfg.get("out_dir")
    if tpl:
        tpl = tpl.replace("{date}", date_str).replace("{sku_id}", sku)
        if os.path.isabs(tpl):
            return tpl
        return os.path.normpath(os.path.join(cfg_dir, tpl))
    root = os.environ.get("XIANYU_OUT_ROOT") or DEFAULT_OUT_ROOT
    if not os.path.isabs(root):
        root = os.path.join(cfg_dir, root)
    return os.path.join(root, f"补图物料-{date_str}", sku)

def write_manifest(out_dir, sku_id, sku_name, files, desc_lines):
    lines = [f"# 闲鱼 SKU 商品图物料清单 · {sku_id} {sku_name}", ""]
    lines.append(f"> 输出目录：`{out_dir}`")
    lines.append("> 规格：01-主图 800×800；详情图 1600×900 横图或 800×800 方图；可商用字体（Noto Sans CJK / 阿里巴巴普惠体，无微软雅黑）。")
    lines.append("> 合规：示例一律标注；无二维码/条形码/联系方式/真实身份；署名老张·资料小店。")
    lines.append("")
    lines.append("## 文件清单")
    lines.append("")
    lines.append("| 文件 | 说明 |")
    lines.append("|---|---|")
    for f, d in zip(files, desc_lines):
        lines.append(f"| {os.path.basename(f)} | {d} |")
    lines.append("")
    lines.append("> 生成：闲鱼商品图工厂 skill · 本地脚本，未碰浏览器 / 未上架 / 未改任何现有文件。")
    out = os.path.join(out_dir, "_清单.md")
    with io.open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))
    print("written", out)
    return out

# 配置键 → 各卡片函数形参名映射（subtitle/sub/before/after 等统一用配置键名）
KEY_MAP = {
    "flow": {"subtitle": "sub"},
    "feature_flow": {"subtitle": "sub"},
    "before_after": {"subtitle": "sub", "before": "before_lines", "after": "after_lines"},
    "code_terminal": {"subtitle": "sub", "code": "code_lines", "term": "term_lines"},
    "srt": {"subtitle": "sub", "srt": "srt_lines"},
    "license": {"subtitle": "sub"},
}

DETAIL_HANDLERS = {
    "preview": (gen_previews.preview_card, ["title", "subtitle", "src", "pages"]),
    "excel": (gen_excel.excel_card, ["title", "subtitle", "headers", "rows", "notes"]),
    "flow": (gen_service.flow_card, ["title", "subtitle", "steps"]),
    "before_after": (gen_service.before_after_card, ["title", "subtitle", "before", "after"]),
    "feature_flow": (gen_service.feature_flow_card, ["title", "subtitle", "bullets", "steps"]),
    "code_terminal": (gen_service.code_terminal_card, ["title", "subtitle", "code", "term"]),
    "srt": (gen_service.srt_card, ["title", "subtitle", "srt", "note"]),
    "table_sample": (gen_service.table_sample_card, ["title", "subtitle", "headers", "rows"]),
    "web_mock": (gen_service.web_mock_card, ["title", "subtitle"]),
    "license": (gen_pack.license_card, ["title", "subtitle", "rows"]),
    "sample": (gen_pack.sample_card, ["title", "subtitle", "samples"]),
    "file_list": (gen_pack.file_list_card, ["title", "subtitle", "rows"]),
    "icon_grid": (gen_pack.icon_grid_card, ["title", "subtitle", "images"]),
}

def render_detail(item, out_dir, cfg_dir):
    d = dict(item)
    typ = d.pop("type")
    d.pop("desc", None)
    d["out"] = os.path.join(out_dir, d.pop("file"))
    for old_k, new_k in KEY_MAP.get(typ, {}).items():
        if old_k in d:
            d[new_k] = d.pop(old_k)
    if typ == "preview":
        d["pdf_path"] = resolve(d.pop("src"), cfg_dir)
    elif typ == "sample":
        for s in d.get("samples", []):
            if "src" in s:
                s["src"] = resolve(s["src"], cfg_dir)
    elif typ == "icon_grid":
        d["image_files"] = [resolve(p, cfg_dir) for p in d.pop("images")]
    fn, _ = DETAIL_HANDLERS[typ]
    fn(d["out"], **{k: v for k, v in d.items() if k != "out"})
    return d["out"]

def run(cfg, out_dir_opt=None, date_str=None, fonts_dir=None, ocr_script=None, no_ocr=False):
    cfg_dir = os.path.dirname(os.path.abspath(cfg.get("_config_path", "config.json")))
    if fonts_dir:
        helpers.configure(fonts_dir)
    elif cfg.get("fonts_dir"):
        helpers.configure(cfg["fonts_dir"])
    date_str = date_str or datetime.date.today().isoformat()
    sku_id = cfg.get("sku_id", "sku")
    sku_name = cfg.get("sku_name", "")
    out_dir = build_out_dir(cfg, out_dir_opt, date_str, cfg_dir)
    os.makedirs(out_dir, exist_ok=True)

    files, descs = [], []
    # 01-主图（JSON 颜色列表归一化为 tuple）
    main_cfg = cfg.get("main")
    if main_cfg:
        for k in ("top", "bottom", "dot"):
            if k in main_cfg and isinstance(main_cfg[k], list):
                main_cfg[k] = tuple(main_cfg[k])
        main_out = os.path.join(out_dir, MAIN_FILE)
        draw_sku(main_cfg, main_out)
        files.append(main_out); descs.append("主图：大字卖点 + 价格锚点 + 底部署名（800×800）")
    # 02~ 详情图
    for item in cfg.get("details", []):
        if "accent" in item and isinstance(item["accent"], list):
            item["accent"] = tuple(item["accent"])
        out = render_detail(item, out_dir, cfg_dir)
        files.append(out); descs.append(item.get("desc", item.get("type", "")))
    write_manifest(out_dir, sku_id, sku_name, files, descs)

    # OCR 质检
    if no_ocr:
        print(f"\n[QC] 已跳过 OCR 质检（--no-ocr）。共 {len(files)} 张图。")
        return 0
    problems = qc.main(out_dir, ocr_script)
    if problems:
        print(f"\n[QC] {len(problems)} 个待处理项，见 _质检报告.md。")
        return 1
    print(f"\n[QC] 全部通过：{len(files)} 张图 0 问题。")
    return 0

def main():
    ap = argparse.ArgumentParser(description="闲鱼 SKU 商品图工厂")
    ap.add_argument("config")
    ap.add_argument("--out-dir", default=None, help="输出目录（默认 output/闲鱼/补图物料-{date}/{sku_id}）")
    ap.add_argument("--date", default=None, help="日期用于目录名，默认今天")
    ap.add_argument("--fonts", default=None, help="可商用字体目录（默认 helpers 内置路径）")
    ap.add_argument("--ocr-script", default=None, help="本地 OCR 脚本路径")
    ap.add_argument("--no-ocr", action="store_true", help="跳过 OCR 质检")
    a = ap.parse_args()
    cfg = json.load(io.open(a.config, encoding="utf-8-sig"))
    cfg["_config_path"] = os.path.abspath(a.config)
    code = run(cfg, a.out_dir, a.date, a.fonts, a.ocr_script, a.no_ocr)
    sys.exit(code)

if __name__ == "__main__":
    main()

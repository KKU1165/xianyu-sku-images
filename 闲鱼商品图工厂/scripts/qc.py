# -*- coding: utf-8 -*-
"""OCR + 违规词质检：可读性（词数）、示例标注、违规词（真实身份/联系方式/二维码等）。
由 ocr_check.py 重构：OCR 脚本路径与违禁词表可配置，输出 markdown 质检报告。"""
import os, sys, subprocess, io

DEFAULT_OCR = os.environ.get("XIANYU_OCR_SCRIPT", "")
BAN_DEFAULT = ["手机号", "微信号", "二维码", "条形码",
               "qq号", "微信：", "QQ：", "tel:", "电话:", "加v", "vx：", "收款码"]

def run_ocr(image_path, ocr_script=None):
    ocr_script = ocr_script or os.environ.get("XIANYU_OCR_SCRIPT") or DEFAULT_OCR
    if not ocr_script or not os.path.exists(ocr_script):
        return None
    r = subprocess.run([sys.executable, "-X", "utf8", ocr_script, image_path],
                       capture_output=True, timeout=180)
    return r.stdout.decode("utf-8", errors="replace")

def parse_words(text):
    words = [w.split("@")[0] for w in text.replace(" | ", " ").split() if "@" in w]
    return words

def check_image(image_path, ocr_script=None, ban_words=None, min_words=8):
    """返回 (words, sample_ok, hits, err)。未配置 OCR 时返回 skipped 标记。"""
    ban_words = ban_words or BAN_DEFAULT
    text = run_ocr(image_path, ocr_script)
    if text is None:
        return [], False, [], "SKIP:未配置OCR脚本，跳过OCR检查（可用 --ocr-script 或环境变量 XIANYU_OCR_SCRIPT 开启）"
    words = parse_words(text)
    joined = "".join(words).lower()
    hits = [b for b in ban_words if b.lower() in joined]
    sample_ok = ("示例" in joined) or ("样张" in joined)
    err = None if words else "OCR 无输出（可能是图片空白/不可读/OCR 引擎未就绪）"
    return words, sample_ok, hits, err

def scan_dir(out_dir, ocr_script=None, ban_words=None, min_words=8, skip_dirs=("_scripts", "_work")):
    """扫描目录内所有 png，返回 rows=[(rel, words, sample_ok, hits, err)]。"""
    rows = []
    for root, dirs, files in os.walk(out_dir):
        dirs[:] = [d for d in dirs if d not in skip_dirs]
        for f in sorted(files):
            if not f.lower().endswith(".png"):
                continue
            img = os.path.join(root, f)
            rel = os.path.relpath(img, out_dir)
            words, sample_ok, hits, err = check_image(img, ocr_script, ban_words, min_words)
            rows.append((rel, words, sample_ok, hits, err))
    return rows

def is_main_image(rel):
    """主图（01-*.png）不要求示例标注（商品封面，非预览图）。"""
    return os.path.basename(rel).startswith("01-")

def evaluate(rows, min_words=8):
    """返回 (problems, summary)。problems=[(rel, flag)]。"""
    problems = []
    for rel, words, sample_ok, hits, err in rows:
        n = len([w for w in words if w.strip()])
        flag = ""
        if err and not err.startswith("SKIP:"):
            flag += f" [OCR异常: {err}]"
        if n and n < min_words:
            flag += f" [文字过少({n}<{min_words})]"
        if n and not sample_ok and not is_main_image(rel):
            flag += " [缺示例标注]"
        if hits:
            flag += f" [违规词: {hits}]"
        if flag:
            problems.append((rel, flag))
    return problems

def write_report(out_dir, rows, problems, out_name="_质检报告.md", min_words=8):
    lines = ["# 闲鱼 SKU 商品图质检报告", "",
             f"> 生成：{out_dir}", "",
             "## 一、逐图结果", "",
             "| 文件 | 词数 | 示例标注 | 违规词 | 结论 |", "|---|---|---|---|---|"]
    for rel, words, sample_ok, hits, err in rows:
        n = len([w for w in words if w.strip()])
        skipped = isinstance(err, str) and err.startswith("SKIP:")
        bad = (err and not skipped) or (n and n < min_words) or (n and not sample_ok and not is_main_image(rel)) or hits
        concl = "⏭ 跳过" if skipped else ("✅ 通过" if not bad else "⚠️ 待处理")
        lines.append(f"| {rel} | {n} | {'✅' if sample_ok else '❌'} | {','.join(hits) or '无'} | {concl} |")
    lines += ["", "## 二、问题清单", ""]
    if problems:
        for rel, flag in problems:
            lines.append(f"- {rel} {flag}")
    else:
        lines.append("- 无问题，全部通过。")
    lines += ["", f"共 {len(rows)} 张图，{len(problems)} 个待处理。", "",
              "> 合规检查项：无联系方式/收款码（手机号/微信号/QQ）、无二维码/条形码、含示例/样张标注、可读。",
              "> 说明：主图通常不含「示例」标注（属正常，商品主图不要求示例标注），如需要可人工复核。"]
    text = "\n".join(lines)
    out = os.path.join(out_dir, out_name)
    with io.open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print("written", out)
    return out

def main(out_dir, ocr_script=None, ban_words=None, min_words=8):
    rows = scan_dir(out_dir, ocr_script, ban_words, min_words)
    problems = evaluate(rows, min_words)
    print(f"{'文件':55s} {'词数':>5s} {'示例标':>6s} 违规词")
    for rel, words, sample_ok, hits, err in rows:
        n = len([w for w in words if w.strip()])
        print(f"{rel:55s} {n:5d} {str(sample_ok):>6s} {','.join(hits) or '-'} {err or ''}")
    print("\n===== 问题清单 =====")
    for rel, flag in problems:
        print(rel, flag)
    print(f"\n共 {len(rows)} 张图，{len(problems)} 个待处理")
    write_report(out_dir, rows, problems, min_words=min_words)
    return problems

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--ocr-script", default=None)
    ap.add_argument("--min-words", type=int, default=8)
    a = ap.parse_args()
    main(a.out_dir, a.ocr_script, min_words=a.min_words)

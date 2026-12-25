# -*- coding: utf-8 -*-
r"""《夢溪筆談》竖排雕版 1 册 + 独立总目 生成器（2026-12-25）。

定稿版式（与《抱朴子內篇》《鹽鐵論》等十本同套）：
  · 每段只写一行 \hspace*{2em}…\\，折列全交 class；末段 \par 收尾。
  · 宫墙红 #9A2E2E 版框 + class 原生 title 框钤印 + 书口 18pt/16pt \hfil 居中。
  · 封面标题 2.0 倍（54.4pt，4 字书名入框）；卷题独占列。
  · 底本：C:/git/core-books/笔记/梦溪笔谈-宋-沈括.txt
    （UTF-8，序＋26 卷＋补笔谈 3 卷＋续笔谈 103,287 汉字，简体，42 处 PUA、18 处噪声）。
  · 清洗：PUA 与＊5、［］、… 等噪声 → □；部件组合去括号；重文号 々 先展开；
    繁体终形后查字体 cmap 缺字 → □。底本反切夹注（如「鮠五回反」）无括号标记，照录存真。
  · 简繁 opencc s2t（保护说义「云」）；现代标点 → 圆圈句读（保留《》【】○◇）。
  · 目录：序 1＋正文 30 卷＝31 条，正文 PDF 回查实际首见页。
"""
import collections
import pathlib
import re
import shutil
import subprocess
import sys

import opencc

BASE = pathlib.Path(__file__).resolve().parent
ROOT = BASE.parent
OUT = ROOT / "源码"
DIST = ROOT / "成品"
SRC = pathlib.Path("C:/git/core-books/笔记/梦溪笔谈-宋-沈括.txt")
SEAL = ROOT / "模板" / "yshs.png"
FONT_PATH = "C:/Users/Administrator/Desktop/LaTex/fonts/"
MAIN_FONT_PATH = "C:/Users/Administrator/texmf/fonts/opentype/public/GenRyuMin2TW/"
XIELATEX = "xelatex"

CN = "一二三四五六七八九十"
BOX = "□"
HOLD = "\x02"
KEEP_SYMBOLS = set("，。、：；？！《》【】○◇·□（）“”‘’")

YUN_CLOUD_AFTER = (
    "南中州县陽龍夢氣表巖溪霄霧安漢峰洞嶺內臺城岡谷水海門寺宮觀樓橋棧"
    "騎旗車師物霓霞煙影色勢路程逵衢階閣榭廊窗軒亭蓋際居頂岫澤杜和兩雨"
    "雪霜露風日星天垓極端杪外間底頭/"
)
YUN_CLOUD_BEFORE = "白密縉青蒼黃瑞祥浮屯積連凌攀乘駕騰飛景卿慶彩紫玄素紅丹翠碧煙風霄漢"

PREAMBLE = r"""\documentclass{zhvt-classic}
\usepackage{xcolor}
\usepackage{graphicx}
\definecolor{gongqianghong}{HTML}{9A2E2E}
\ExplSyntaxOn
\color_set:nnn { gongqianghong } { HTML } { 9A2E2E }
\ExplSyntaxOff
\zhvtset{
  grid color       = gongqianghong,
  main font        = GenRyuMin2TW-SB,
  main font path   = @MAIN_FONTPATH@,
  jiazhu font      = GenRyuMin2TW-M,
  jiazhu font path = @MAIN_FONTPATH@,
  shukou page number chars = 5,
  shukou title chars = 4,
}

\newCJKfontfamily{\qijifont}[Path=@FONTPATH@, Extension=.ttf, RawFeature={vertical:+vert:+vhal}]{qiji-combo}

\title{夢溪筆談}[@DISPLAY@][2.0]
\author{宋·沈括　撰}
\maker{闲叟漫记·重製}

\ExplSyntaxOn
\AtBeginDocument{
  \dim_set:Nn \l__zhvt_shukou_chapter_title_start_dim
    { \l__zhvt_shukou_title_height_dim + \l__zhvt_font_size_dim * 2 }
  \dim_set:Nn \l__zhvt_shukou_page_number_start_dim
    { \l__zhvt_shukou_chapter_title_start_dim + \l__zhvt_shukou_chapter_title_height_dim }
}
\NewDocumentCommand { \smartclear } { } {
  \int_compare:nNnTF { \value{thisframe} } = { 2 }
    { \newpage\newpage }
    { \clearpage }
}
% 卷题命令：#1=书口短题，#2=卷端完整题；目录单列
\NewDocumentCommand { \juan } { mm } {
  \smartclear
  \tl_set:Nn \l__zhvt_chapter_title_tl { #1 }
  \tl_set:Nn \l_tmpa_tl { #2 }
  \tl_set:Nx \l_tmpb_tl { \zhnum { page } }
  \tl_put_left:Nn \l_tmpb_tl { \hspace { 1em } }
  \tl_put_left:Nn \l_tmpb_tl { #2 }
  \tl_put_left:Nn \l_tmpb_tl { \par \hspace { 2em } \fontsize{27.2pt}{14.4mm}\selectfont }
  \addtocontents { toc } { \l_tmpb_tl }
  \skip_horizontal:n { \l__zhvt_font_size_dim * 4 }
  \l_tmpa_tl
  \par
  \thispagestyle { empty }
}
\ExplSyntaxOff

\begin{document}
\xeCJKDeclareCharClass{CJK}{"25A1,"25CB,"25C7,"25CE}

\ExplSyntaxOn
\cs_set_protected:Npn \__zhvt_set_shukou_content: {
  \setstaticcontents * { title } {
    \vbox_to_ht:nn { \l__zhvt_baseline_skip_dim } {
      \vskip 14.2pt
      \hbox_to_wd:nn { \l__zhvt_shukou_title_height_dim } {
        \hfil
        \rotatebox [ origin = c ] { 90 } {
          \includegraphics [ width = 7mm , height = 33.8mm ] { yshs.png }
        }
        \hfil
      }
    }
  }
  \setdynamiccontents * { chapter }
  { \color{gongqianghong} \vbox { \vskip 8.2pt \hbox to \l__zhvt_shukou_chapter_title_height_dim
      { \hfil \fontsize{18pt}{18pt}\selectfont \l__zhvt_title_str \quad \l__zhvt_chapter_title_tl \hfil } } }
  \setdynamiccontents * { page~number }
  { \color{gongqianghong} \vbox { \vskip 9.2pt \hbox to \l__zhvt_shukou_page_number_height_dim
      { \hfil \fontsize{16pt}{16pt}\selectfont \zhnum { page } \hfil } } }
}
\__zhvt_set_shukou_content:
\ExplSyntaxOff

\maketitle
\tableofcontents
"""

TOC_PREAMBLE_EXTRA = r"""
\RenewDocumentCommand \tableofcontents { } {
  \clearpage
  目錄
  \input{mulu.toc}
  \clearpage
}
"""


def head(display):
    return (PREAMBLE.replace("@FONTPATH@", FONT_PATH)
                    .replace("@MAIN_FONTPATH@", MAIN_FONT_PATH)
                    .replace("@DISPLAY@", display))


def int2cn(n):
    d = "零一二三四五六七八九"
    s = ""
    if n >= 100:
        a, n = divmod(n, 100)
        s += (d[a] if a > 1 else "") + "百"
        if n == 0:
            return s
        if n < 10:
            s += "零"
    if n >= 10:
        a, n = divmod(n, 10)
        s += (d[a] if a > 1 else "") + "十"
    if n:
        s += d[n]
    return s


def cn2int(s):
    s = s.replace("零", "").replace("〇", "")
    d = {c: i for i, c in enumerate(CN, 1)}
    total = 0
    if "百" in s:
        a, b = s.split("百", 1)
        total += (d.get(a, 1) if a else 1) * 100
        s = b
    if "十" in s:
        a, b = s.split("十", 1)
        total += (d.get(a, 1) if a else 1) * 10
        s = b
    if s:
        total += d.get(s, 0)
    return total


CC = opencc.OpenCC("s2t")


def is_pua(c):
    return "\ue000" <= c <= "\uf8ff"


def is_han(c):
    return "\u4e00" <= c <= "\u9fff" or 0x3400 <= ord(c) <= 0x4DBF or ord(c) > 0x20000


def load_cmap():
    from fontTools.ttLib import TTFont
    return TTFont(str(pathlib.Path(MAIN_FONT_PATH) / "GenRyuMin2TW-SB.otf")).getBestCmap()


def clean_text(s, log):
    def ctx(tok):
        i = s.find(tok)
        if i < 0:
            return s[:80]
        a, b = max(0, i - 18), min(len(s), i + len(tok) + 22)
        return ("…" if a else "") + s[a:b] + ("…" if b < len(s) else "")

    def m_sq(m):
        log[("〔〕取补文", m.group(1))] += 1
        return m.group(1)
    s = re.sub(r"〔([^〕]{0,20})〕", m_sq, s)

    def m_part(m):
        inner = (m.group(1) if m.group(1) is not None else m.group(2)).strip()
        log[("部件组合去括号", m.group())] += 1
        return inner if inner else BOX
    s = re.sub(r"\{([^{}]{0,16})\}|<([^<>]{0,16})>", m_part, s)

    def m_brk(m):
        log[("方括号占位→□", m.group())] += 1
        return BOX
    s = re.sub(r"\[[^\]]{0,20}\]", m_brk, s)

    rest = [c for c in s if is_pua(c)]
    if rest:
        for c in set(rest):
            log[("PUA→□", "U+%04X %s" % (ord(c), ctx(c)))] += rest.count(c)
        s = "".join(BOX if is_pua(c) else c for c in s)

    while "々" in s:
        s2 = re.sub(r"(.)々", lambda m: m.group(1) * 2, s)
        if s2 == s:
            s = s.replace("々", BOX)
            break
        s = s2

    bad = [c for c in s if not is_han(c) and c not in KEEP_SYMBOLS and not c.isspace()]
    if bad:
        for c in set(bad):
            log[("OCR噪声→□", "%s %s" % (c, ctx(c)))] += bad.count(c)
        s = "".join(BOX if (not is_han(c) and c not in KEEP_SYMBOLS and not c.isspace()) else c
                    for c in s)
    return s.strip()


def check_glyphs(s, log, cmap):
    miss = sorted({c for c in s if is_han(c) and ord(c) not in cmap})
    if miss:
        for c in miss:
            i = s.find(c)
            ctx = ("…" if i > 25 else "") + s[max(0, i - 25):min(len(s), i + 65)]
            log[("字体缺字形→□", "%s U+%04X %s" % (c, ord(c), ctx))] += s.count(c)
        for c in miss:
            s = s.replace(c, BOX)
    return s


def to_fan(s):
    s = s.replace("云", HOLD)
    s = CC.convert(s)
    out = []
    for i, c in enumerate(s):
        if c == HOLD:
            nxt = s[i + 1] if i + 1 < len(s) else ""
            prv = s[i - 1] if i else ""
            out.append("雲" if (nxt in YUN_CLOUD_AFTER or prv in YUN_CLOUD_BEFORE) else "云")
        else:
            out.append(c)
    return "".join(out)


def to_judu(s):
    for ch in "“”‘’（）()…—":
        s = s.replace(ch, "")
    s = s.replace("：", "。").replace("！", "。").replace("？", "。")
    s = s.replace("；", "、").replace("，", "、")
    s = s.replace(":", "。").replace("!", "。").replace("?", "。")
    s = s.replace(",", "、").replace(".", "。")
    return s


def han_count(s):
    return sum(1 for c in s if "\u4e00" <= c <= "\u9fff")


def shukou_short(title):
    """书口短题 ≤4 字：故事一／藥議／補筆一／續筆談。"""
    t = re.sub(r"\s+", "", title)
    if t.startswith("補筆談卷"):
        return "補筆" + t[-1]
    if t.startswith("續筆談"):
        return "續筆談"
    parts = re.split(r"[　\s]+", t)
    if len(parts) >= 2:
        return parts[1][:4]
    return t[:4]


def parse():
    lines = open(SRC, encoding="utf-8").read().splitlines()
    cmap = load_cmap()
    log = collections.Counter()
    vols = []
    cur_v = None
    in_body = False
    for ln, raw in enumerate(lines, 1):
        if ln < 36:  # 跳过书名与底本自带卷目表（第 1~34 行）
            continue
        t = raw.strip().replace("\ufeff", "")
        if not t:
            continue
        if t == "序" and not in_body:
            in_body = True
            title = check_glyphs(to_fan("序"), log, cmap)
            cur_v = {"title": title, "short": "序", "paras": []}
            vols.append(cur_v)
            continue
        if not in_body:
            continue
        m_j = re.match(r"^(卷[一二三四五六七八九十百]+[\s　]*.+|补笔谈卷[一二三]|续笔谈十一篇)$", t)
        if m_j:
            title = check_glyphs(to_fan(re.sub(r"[　\s]+", "　", t)), log, cmap)
            cur_v = {"title": title, "short": shukou_short(title), "paras": []}
            vols.append(cur_v)
            continue
        if cur_v is None:
            continue
        c = to_judu(to_fan(clean_text(t, log)))
        c = check_glyphs(c, log, cmap)
        if c:
            cur_v["paras"].append(c)
    return vols, log


def body_lines(vols):
    out = []
    npara = nchar = 0
    for v in vols:
        out.append("\\juan{%s}{%s}" % (v["short"], v["title"]))
        nz = [x for x in v["paras"] if x]
        for k, para in enumerate(nz):
            out.append("\\hspace*{2em}%s%s" % (para, "\\\\" if k < len(nz) - 1 else "\\par"))
            npara += 1
            nchar += han_count(para)
    return out, npara, nchar


def compile_tex(tex_path, jobname):
    cwd = str(tex_path.parent)
    log = ""
    for _ in range(2):
        r = subprocess.run([XIELATEX, "-interaction=nonstopmode", "-jobname", jobname,
                            "-output-directory", cwd, str(tex_path)],
                           capture_output=True, cwd=cwd)
        log = r.stdout.decode("utf-8", "ignore") + r.stderr.decode("utf-8", "ignore")
    pdf = pathlib.Path(cwd) / (jobname + ".pdf")
    if pdf.exists():
        try:
            import pymupdf
            with pymupdf.open(str(pdf)) as d:
                pages = len(d)
        except Exception:
            pages = -1
    else:
        pages = -1
    return pages, log


def fix_toc_pages(pdf_path, toc_path, skip_pages):
    import pymupdf
    with pymupdf.open(str(pdf_path)) as d:
        pages = ["".join(p.get_text().split()) for p in d]
        n = len(pages)
    lines = toc_path.read_text(encoding="utf-8").splitlines()
    fixed = 0
    for i, line in enumerate(lines):
        m = re.search(r"selectfont (.+?)\s*\\hspace\s*\{1em\}(\S+)", line)
        if not m:
            continue
        title = "".join(m.group(1).split())
        old = cn2int(m.group(2))
        hit = next((p + 1 for p in range(skip_pages, n) if title in pages[p]), None)
        if hit and hit != old:
            lines[i] = line[:m.start(2)] + int2cn(hit) + line[m.end(2):]
            fixed += 1
    toc_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return fixed


def write_logs(log):
    lines = ["《夢溪筆談》底本清洗汇总",
             "底本：C:/git/core-books/笔记/梦溪笔谈-宋-沈括.txt",
             "口径：PUA/OCR 噪声 → □，部件组合去括号，重文号展开，字体缺字 → □；反切夹注照录。",
             "=" * 72, ""]
    by_kind = collections.defaultdict(list)
    for (kind, tok), n in log.most_common():
        by_kind[kind].append((tok, n))
    for kind, items in by_kind.items():
        lines.append("【%s】共 %d 类 / %d 处" % (kind, len(items), sum(x[1] for x in items)))
        for tok, n in items[:60]:
            lines.append("   %-24s × %d" % (tok[:24], n))
        if len(items) > 60:
            lines.append("   … 其余 %d 类" % (len(items) - 60))
        lines.append("")
    (BASE / "清洗汇总.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    args = sys.argv[1:]
    sample = None
    if len(args) >= 2 and args[0] == "--sample":
        sample = int(args[1])
    vols, log = parse()
    write_logs(log)
    npara = sum(len(v["paras"]) for v in vols)
    nchar = sum(han_count(x) for v in vols for x in v["paras"])
    print("条目 %d | 段 %d | 汉字 %d | 清洗类别 %d" %
          (len(vols), npara, nchar, len(log)), flush=True)
    shutil.copyfile(SEAL, OUT / "yshs.png")

    if sample:
        small = [dict(vols[0])]
        small[0]["paras"] = small[0]["paras"][:sample]
        body, npa2, nc2 = body_lines(small)
        tex = head("夢溪筆談　樣張") + "\n" + "\n".join(body) + "\\end{document}\n"
        out = OUT / "样张.tex"
        out.write_text(tex, encoding="utf-8")
        pages, lg = compile_tex(out, "mxbt_sample")
        print("样张 → %d 段 %d 汉字，%d 页 (Overfull %d / Missing %d / Error %d)" %
              (npa2, nc2, pages, lg.count("Overfull"), lg.count("Missing character"),
               len(re.findall(r"^!", lg, re.M))))
        return

    body, npara, nchar = body_lines(vols)
    tex = head("夢溪筆談") + "\n" + "\n".join(body) + "\n\\end{document}\n"
    tex_path = OUT / "夢溪筆談.tex"
    tex_path.write_text(tex, encoding="utf-8")
    pages, lg = compile_tex(tex_path, "mxbt")
    over = lg.count("Overfull")
    missing = lg.count("Missing character")
    err = len(re.findall(r"^!", lg, re.M))
    print("正文: %d 条目 %d 段 %d 汉字 → %d 页 (Overfull %d / Missing %d / Error %d)" %
          (len(vols), npara, nchar, pages, over, missing, err), flush=True)

    import pymupdf
    pdf_path = OUT / "mxbt.pdf"
    first_para = re.sub(r"[^一-鿿]", "", vols[0]["paras"][0])[:12]
    with pymupdf.open(str(pdf_path)) as d:
        skip = next((p.number for p in d
                     if first_para in "".join(p.get_text().split())), 0)
    toc_path = OUT / "mxbt.toc"
    fixed = fix_toc_pages(pdf_path, toc_path, skip_pages=skip)
    toc_text = toc_path.read_text(encoding="utf-8")
    print("目录回查：正文起始索引 %d，修正 %d / %d 处" %
          (skip, fixed, len(toc_text.splitlines())), flush=True)
    (OUT / "mulu.toc").write_text(toc_text, encoding="utf-8")
    mulu = (head("夢溪筆談　總目")
            .replace("\n\\tableofcontents\n", "\n" + TOC_PREAMBLE_EXTRA + "\n\\tableofcontents\n")
            + "\n\\end{document}\n")
    mp = OUT / "夢溪筆談_總目.tex"
    mp.write_text(mulu, encoding="utf-8")
    p2, lg2 = compile_tex(mp, "mxbt_mulu")
    print("總目: %d 条 → %d 页 (Overfull %d / Error %d)" %
          (len(toc_text.splitlines()), p2, lg2.count("Overfull"),
           len(re.findall(r"^!", lg2, re.M))), flush=True)

    DIST.mkdir(exist_ok=True)
    shutil.copyfile(pdf_path, DIST / "夢溪筆談.pdf")
    shutil.copyfile(OUT / "mxbt_mulu.pdf", DIST / "夢溪筆談_總目.pdf")


if __name__ == "__main__":
    main()

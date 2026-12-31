#!/usr/bin/env python3
r"""Check a converted manuscript for leftover template placeholders, wrong-language text,
literal-translation phrasing and unfinished figure scripts.

The style follows the template: --style auto (default) reads \documentclass in the main .tex
(IEEEtran -> ieee, llncs -> lncs, elsarticle/cas -> elsevier, ctex -> zh, anything else ->
article). A manuscript written in a Word template (.docx, no .tex) is checked the same way.

Errors (exit code 1): [[...]] placeholders left from the template (.tex, .bib, .docx),
.tex files that are not UTF-8, an unescaped % right after a number (LaTeX drops the rest of
the line as a comment), Chinese characters or full-width punctuation in an English
manuscript, and figure scripts that still set DEMO = True.
Hints: wording that usually comes from word-for-word translation or competition papers,
IEEE reference style (ieee only), competition and vague wording in Chinese manuscripts,
Chinese strings in figure scripts of English manuscripts, a manuscript without figures,
and running text far shorter than a typical paper. Rewrite each hint, or record in
validation/ why it stays. Comments and the bibliography are not phrase-checked.
"""
import argparse
import html
import io
from pathlib import Path
import re
import sys
import tokenize
import zipfile

CJK = re.compile(
    "[\u2e80-\u2fdf\u3000-\u303f\u3040-\u30ff\u3100-\u312f\u3190-\u31ff"
    "\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\ufe30-\ufe4f\uff00-\uffef]+"
)

# A space in a pattern matches any whitespace, so phrases broken across lines are found.
PHRASES = [
    (r"in order to\b", "usually just 'to'"),
    (r"(?:this|the present) (?:paper|article|study) (?:establishes|builds|constructs|adopts|uses|puts forward|carries out)\b",
     "write 'We develop / We propose / We use ...'"),
    (r"establish(?:es|ed|ing)? (?:a |an |the )?(?:[\w-]+ ){0,3}?models?\b",
     "'establish a model' is a literal translation; use develop, formulate or build"),
    (r"put(?:s|ting)? forward\b", "use 'propose'"),
    (r"it can be (?:seen|found|known|concluded|obtained|observed)\b",
     "state the finding with its evidence, e.g. 'Fig. 3 shows that ...'"),
    (r"we can (?:see|find|know|get|obtain|conclude)\b", "state the finding directly"),
    (r"it is (?:not difficult|easy) to (?:see|find)\b", "state the finding and point to the evidence"),
    (r"(?:the )?(?:above|following|below) (?:figures?|tables?|formulas?|equations?)\b",
     "refer by number: Fig. 2, Table I, (3)"),
    (r"as (?:is )?shown (?:in|by) the (?:following|above|below)\b", "refer by number: 'as shown in Fig. 2'"),
    (r"(?:has|have|had|achieves?|achieved|shows?|showed|obtains?|obtained) (?:a |an )?(?:very |relatively )?"
     r"(?:good|better|great|certain|obvious|ideal|satisfactory) (?:effects?|results?|performance)\b",
     "give the metric, its value and the baseline instead"),
    (r"(?:certain|great|important|high|strong) (?:reference|practical|guiding|application|popularization|promotion) "
     r"(?:value|significance)\b", "say concretely how the result can be used, or delete"),
    (r"with the (?:rapid |continuous |vigorous |steady )?(?:development|progress|advancement) of\b",
     "cliche opening; start from the specific problem"),
    (r"more and more\b", "use 'increasingly' or 'a growing number of'"),
    (r"plays? (?:an? )?(?:important|vital|key|crucial|significant) roles?\b", "say what it actually does"),
    (r"(?:firstly|secondly|thirdly)\b", "use First, Second, Third, or restructure"),
    (r"and so on\b", "list the items, or use 'such as'"),
    (r"(?:to sum up|in a word|all in all)\b", "delete and state the conclusion"),
    (r"(?:according to|based on|from) the (?:above|previous|aforementioned) (?:analysis|calculations?|results?|discussion)\b",
     "point to the specific evidence (Table II, (5)) or delete"),
    (r"through (?:the )?(?:calculations?|solving|solution)\b", "state the result, e.g. 'Solving (5) yields ...'"),
    (r"(?:obviously|it is obvious that|undoubtedly|needless to say)\b", "support with evidence or delete"),
    (r"(?:fully|effectively|greatly) (?:proves?|proved|verif(?:y|ies|ied)|demonstrates?|demonstrated|reflects?|reflected)\b",
     "overclaim; state the evidence and its scope"),
    (r"(?:the )?(?:model|method|algorithm|result|scheme)s? (?:is|are) (?:reasonable|feasible|reliable|scientific|ideal|satisfactory)\b",
     "support with a validation metric"),
    (r"(?:make|makes|made|making) full use of\b", "use 'exploit' or 'use'"),
    (r"(?:very|quite) (?:good|high|low|large|small|important|obvious|significant|accurate)\b", "quantify"),
    (r"can effectively\b", "quantify the improvement"),
    (r"(?:problems?|questions?|tasks?|sub-?problems?) (?:one|two|three|four|five|[1-5])\b",
     "competition numbering; name the research question"),
    (r"in this question\b", "competition wording; name the research question"),
    (r"according to the (?:title|topic|question|problem statement|attachments?|annex)\b",
     "competition wording; describe the data source or objective"),
    (r"(?:attachments?|annex(?:es)?)\s*\d+", "competition attachment; name the dataset and its source"),
]
# IEEE reference style; other publishers allow e.g. "Eq. (1)" or "Figure 1".
IEEE_PHRASES = [
    (r"Eq\.\s*~?\s*(?:\\(?:eq)?ref|\()", "IEEE style: refer to equations as (1); 'Equation (1)' only at a sentence start"),
    (r"(?-i:equation)\s*~?\s*(?:\\(?:eq)?ref|\()", "IEEE style: refer to equations as (1)"),
    (r"figure\s*~?\s*\\ref", "IEEE style: 'Fig.~\\ref{...}', even at a sentence start"),
    (r"(?-i:Ref\.|ref\.|references?)\s*~?\s*\\cite", "IEEE style: cite as [3]; 'Reference [3]' only at a sentence start"),
]
# Competition wording and vague claims in Chinese manuscripts (zh style).
ZH_PHRASES = [
    (r"问题[一二三四五六七八九十]|第[一二三四五六七八九十]问|子问题\s*[0-9一二三四五]",
     "竞赛题号；改为说明研究的具体问题"),
    (r"本题|题目(?:要求|给出|中)|附件\s*[0-9一二三四五]", "竞赛措辞；说明数据来源或研究目标"),
    (r"(?:取得|达到|获得)了?(?:较好|良好|很好|显著|不错)的(?:效果|结果|性能)", "给出指标、数值和对比基线"),
    (r"具有(?:一定|较高|重要)的(?:参考|实用|推广|应用)(?:价值|意义)", "具体说明结果可以怎样使用，或删去"),
    (r"随着.{0,12}的(?:快速|迅速|不断|飞速|蓬勃)发展", "套话开头；直接从具体问题写起"),
    (r"综上所述|由此可见|不难看出|显而易见", "直接陈述结论并指向证据（表 2、式 (5)）"),
    (r"(?:充分|有效)(?:证明|验证|说明)了", "过度结论；说明证据及其适用范围"),
]


def compile_phrases(phrases, prefix):
    return [(re.compile(prefix + p.replace(" ", r"\s+"), re.I), advice) for p, advice in phrases]


PATTERNS = compile_phrases(PHRASES, r"(?<![\w-])")
IEEE_PATTERNS = compile_phrases(IEEE_PHRASES, r"(?<![\w-])")
ZH_PATTERNS = compile_phrases(ZH_PHRASES, "")
PLACEHOLDER = re.compile(r"\[\[[^\[\]\n]{1,160}\]\]")
STYLES = ("ieee", "lncs", "elsevier", "article", "zh")
CLASS_STYLES = {"ieeetran": "ieee", "llncs": "lncs", "elsarticle": "elsevier", "cas-sc": "elsevier",
                "cas-dc": "elsevier", "ctexart": "zh", "ctexrep": "zh", "ctexbook": "zh"}
# Literal code and URLs may contain "%" after a digit legitimately.
VERBATIM = re.compile(r"\\begin\{(verbatim\*?|Verbatim|lstlisting|minted|comment)\}.*?\\end\{\1\}", re.S)
URL_ARGS = re.compile(r"\\(?:url|href)\s*\{[^{}\n]*\}")
MATH = re.compile(r"\$\$.*?\$\$|\$[^$]*\$|\\\[.*?\\\]|\\\(.*?\\\)"
                  r"|\\begin\{((?:equation|align|gather|multline|eqnarray)\*?)\}.*?\\end\{\1\}", re.S)
# Arguments that are keys, labels or file names, not running text.
KEY_ARGS = re.compile(r"\\(?:label|[a-z]*ref|cite[a-z]*|includegraphics|input|include|bibliography(?:style)?"
                      r"|usepackage|documentclass|begin|end|url|href)\*?\s*(?:\[[^\]]*\]\s*)?\{[^{}]*\}")
WORD = re.compile(r"[A-Za-z]+(?:['\u2019-][A-Za-z]+)*")
# Far below a typical journal or conference paper: likely an outline or a summary.
MIN_CJK, MIN_WORDS = 5000, 2500
TITLE_PATTERNS = [
    (re.compile(r"^\s*(?:research|study|studies|analysis|discussion|exploration)\s+(?:on|of)\b", re.I),
     "title reads as a translation of '...的研究'; name the problem and the method directly"),
    (re.compile(r"\bbased\s+on\b", re.I), "'... Based on ...' titles read as translations; consider '<Method>-Based ...' or '... Using <Method>'"),
]


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def blank(match):
    return re.sub(r"[^\n]", " ", match.group(0))


def strip_comments(text):
    """Replace LaTeX comments with spaces, keeping offsets and line numbers."""
    return re.sub(r"(?<!\\)%[^\n]*", blank, text)


def title_span(text):
    match = re.search(r"\\title\s*\{", text)
    if not match:
        return None
    depth, end = 1, match.end()
    while end < len(text) and depth:
        depth += {"{": 1, "}": -1}.get(text[end], 0)
        end += 1
    return match.end(), end - 1


def check_placeholders(text, rel, errors):
    for match in PLACEHOLDER.finditer(text):
        errors.append(f"{rel}:{line_of(text, match.start())}: template placeholder left: {match.group(0)}")


def check_percent(raw, rel, errors):
    """A % right after a number starts a comment and silently drops the rest of the line."""
    text = URL_ARGS.sub(blank, VERBATIM.sub(blank, raw))
    for number, line in enumerate(text.split("\n"), 1):
        for match in re.finditer("%", line):
            head = line[:match.start()]
            if (len(head) - len(head.rstrip("\\"))) % 2:
                continue  # \% is a literal percent sign
            before = head.rstrip()
            if before and before[-1].isdigit():
                errors.append(f"{rel}:{number}: unescaped % after a number ('{before[-24:].strip()}%'): "
                              "LaTeX drops the rest of the line as a comment; write \\%")
            break  # the rest of the line is a comment


def text_size(text):
    """(CJK characters, English words) of running text, without math, commands and keys."""
    body = KEY_ARGS.sub(" ", MATH.sub(" ", text))
    body = re.sub(r"\\[A-Za-z@]+\*?", " ", body)
    return sum(len(m) for m in CJK.findall(body)), len(WORD.findall(body))


def check_prose(prose, rel, style, errors, hints):
    """Language and phrasing checks shared by LaTeX and Word manuscripts."""
    if style != "zh":
        for match in CJK.finditer(prose):
            errors.append(f"{rel}:{line_of(prose, match.start())}: Chinese text or full-width punctuation: {match.group(0)[:40]}")
    patterns = PATTERNS + (IEEE_PATTERNS if style == "ieee" else []) + (ZH_PATTERNS if style == "zh" else [])
    for pattern, advice in patterns:
        for match in pattern.finditer(prose):
            found = " ".join(match.group(0).split())
            hints.append((rel, line_of(prose, match.start()), f'"{found}": {advice}'))


def check_tex(path, rel, style, errors, hints):
    """Check one .tex file; return (figures, CJK characters, English words) of its body."""
    try:
        raw = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        errors.append(f"{rel}: not UTF-8 encoded; save it as UTF-8")
        return 0, 0, 0
    check_percent(raw, rel, errors)
    text = strip_comments(raw)
    check_placeholders(text, rel, errors)
    prose = re.sub(r"\\begin\{thebibliography\}.*?\\end\{thebibliography\}", blank, text, flags=re.S)
    # Publisher-mandated wording (e.g. Elsevier's AI declaration sentence) is not phrase-checked.
    prose = re.sub(r"\\section\*?\{Declaration of generative AI[^}]*\}.*?(?=\\section|\\bibliography|\\end\{document\})",
                   blank, prose, flags=re.S)
    check_prose(prose, rel, style, errors, hints)
    span = title_span(prose)
    if span and style != "zh":
        title = prose[span[0]:span[1]]
        for pattern, advice in TITLE_PATTERNS:
            if pattern.search(title):
                hints.append((rel, line_of(prose, span[0]), advice))
    start = re.search(r"\\begin\{document\}", prose)
    body = prose[start.end():] if start else prose
    return (len(re.findall(r"\\includegraphics\b", body)),) + text_size(body)


def check_bib(path, rel, errors):
    text = path.read_text(encoding="utf-8", errors="replace")
    check_placeholders(re.sub(r"(?m)^\s*%[^\n]*", blank, text), rel, errors)


def docx_xml(path):
    with zipfile.ZipFile(path) as archive:
        return archive.read("word/document.xml").decode("utf-8", errors="replace")


def docx_text(path, xml=None):
    """Paragraph text of a .docx, one paragraph per line, without third-party packages."""
    xml = docx_xml(path) if xml is None else xml
    paragraphs = []
    for paragraph in re.findall(r"<w:p[ >].*?</w:p>", xml, flags=re.S):
        runs = re.findall(r"<w:t(?:\s[^>]*)?>([^<]*)</w:t>", paragraph)
        paragraphs.append(html.unescape("".join(runs)))
    return "\n".join(paragraphs)


def check_docx(path, rel, style, errors, hints):
    """Check one Word manuscript; return (figures, CJK characters, English words)."""
    try:
        xml = docx_xml(path)
    except (OSError, KeyError, zipfile.BadZipFile) as exc:
        errors.append(f"{rel}: cannot read the Word document ({exc})")
        return 0, 0, 0
    text = docx_text(path, xml)
    check_placeholders(text, rel, errors)
    check_prose(text, rel, style, errors, hints)
    return (len(re.findall(r"<w:drawing\b|<w:pict\b", xml)),) + text_size(text)


def main_tex(tex_files):
    with_class = [p for p in tex_files if re.search(r"^[ \t]*\\documentclass", read_text(p), re.M)]
    preferred = [p for p in with_class if p.name.lower() in ("main.tex", "document.tex")]
    return (preferred or with_class or [None])[0]


def read_text(path):
    return path.read_text(encoding="utf-8", errors="replace")


def detect_style(tex_files, docx_files):
    """Return (style, reason) from the main document's class or language."""
    main = main_tex(tex_files)
    if main is not None:
        text = strip_comments(read_text(main))
        match = re.search(r"\\documentclass\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}", text)
        cls = match.group(1).strip() if match else ""
        if cls.lower() in CLASS_STYLES:
            return CLASS_STYLES[cls.lower()], f"\\documentclass{{{cls}}} in {main.name}"
        if re.search(r"\\usepackage\s*(?:\[[^\]]*\])?\s*\{[^}]*\b(?:ctex|xeCJK)\b", text):
            return "zh", f"ctex/xeCJK package in {main.name}"
        # Journal classes that load ctex themselves: go by the language of the text.
        chinese = words = 0
        for path in tex_files:
            sizes = text_size(strip_comments(read_text(path)))
            chinese, words = chinese + sizes[0], words + sizes[1]
        if chinese >= 200 and chinese > words:
            return "zh", f"Chinese text under \\documentclass{{{cls or '?'}}}"
        return "article", f"\\documentclass{{{cls or '?'}}} in {main.name}"
    for path in docx_files:
        try:
            text = docx_text(path)
        except (OSError, KeyError, zipfile.BadZipFile):
            continue
        chinese = sum(len(m) for m in CJK.findall(text))
        return ("zh" if chinese >= 30 else "article"), f"language of {path.name}"
    return "article", "no main document found"


def check_script(path, rel, style, errors, hints):
    source = path.read_text(encoding="utf-8", errors="replace")
    for match in re.finditer(r"^DEMO\s*=\s*True\b", source, re.M):
        errors.append(f"{rel}:{line_of(source, match.start())}: DEMO = True; replace load_data() with the "
                      "study's results, set DEMO = False and rerun")
    if style == "zh":
        return  # Chinese figure text is expected in a Chinese manuscript
    kinds = {tokenize.STRING} | {getattr(tokenize, n) for n in ("FSTRING_MIDDLE", "TSTRING_MIDDLE") if hasattr(tokenize, n)}
    try:
        for token in tokenize.generate_tokens(io.StringIO(source).readline):
            if token.type in kinds and CJK.search(token.string):
                hints.append((rel, token.start[0], f"Chinese string {token.string.strip()[:40]}: "
                              "fine for reading data, but labels, legends and ticks must be English"))
    except (tokenize.TokenError, SyntaxError) as exc:
        hints.append((rel, 1, f"could not scan strings ({exc})"))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--project", type=Path, default=Path.cwd(), help="manuscript directory")
    parser.add_argument("--style", choices=("auto",) + STYLES, default="auto",
                        help="rules to apply; auto reads \\documentclass of the main .tex")
    parser.add_argument("--report", type=Path, help="also write the report to this UTF-8 file, e.g. validation/manuscript-check.txt")
    args = parser.parse_args()
    project = args.project.expanduser().resolve()
    visible = lambda p: not any(part.startswith(".") for part in p.relative_to(project).parts)
    tex_files = sorted(p for p in project.rglob("*.tex") if visible(p))
    # Word manuscripts only; temporary lock files (~$name.docx) are skipped.
    docx_files = [] if tex_files else sorted(
        p for p in project.rglob("*.docx") if visible(p) and not p.name.startswith("~$"))
    if not tex_files and not docx_files:
        parser.error(f"no .tex or .docx file in {project}; pass the manuscript directory with --project")
    bib_files = sorted(p for p in project.rglob("*.bib") if visible(p))
    scripts = sorted(p for p in (project / "figures").rglob("*.py") if visible(p) and p.name != "conference_style.py")
    if args.style == "auto":
        style, reason = detect_style(tex_files, docx_files)
    else:
        style, reason = args.style, "--style"
    errors, hints, sizes = [], [], []
    for path in tex_files:
        sizes.append(check_tex(path, path.relative_to(project).as_posix(), style, errors, hints))
    for path in docx_files:
        sizes.append(check_docx(path, path.relative_to(project).as_posix(), style, errors, hints))
    figures, cjk, words = (sum(column) for column in zip(*sizes))
    main_file = main_tex(tex_files) or (docx_files or tex_files)[0]
    anchor = main_file.relative_to(project).as_posix()
    if not figures:
        hints.append((anchor, 1, "稿件没有插图：原稿支撑主线的关键图（方法示意、主要结果、验证）要重绘或保留后放进新稿"
                      if style == "zh" else "no figures: put the key figures of the source paper (method, main "
                      "results, validation) into the manuscript, redrawn or kept"))
    if style == "zh" and cjk < MIN_CJK:
        hints.append((anchor, 1, f"正文约 {cjk} 字，明显短于常见的期刊论文：检查原稿支撑主线的模型、方法细节、"
                                 "结果表和图是否都已写入"))
    elif style != "zh" and words < MIN_WORDS:
        hints.append((anchor, 1, f"about {words} words of running text, far shorter than a typical paper: check "
                                 "that the models, method details, result tables and figures of the source paper "
                                 "are all written in"))
    for path in bib_files:
        check_bib(path, path.relative_to(project).as_posix(), errors)
    for path in scripts:
        check_script(path, path.relative_to(project).as_posix(), style, errors, hints)
    documents = f"{len(tex_files)} .tex file(s)" if tex_files else f"{len(docx_files)} Word document(s)"
    lines = [
        f"Checked {documents}, {len(bib_files)} .bib file(s) and {len(scripts)} figure script(s) in {project}",
        f"Style: {style} ({reason})",
    ]
    if errors:
        lines += ["", "Errors (must fix):"] + [f"  {e}" for e in errors]
    if hints:
        lines += ["", "Hints (rewrite, or record in validation/ why the wording stays):"]
        lines += [f"  {rel}:{line}: {message}" for rel, line, message in sorted(hints)]
    lines += ["", f"Result: {len(errors)} error(s), {len(hints)} hint(s)."]
    report = "\n".join(lines)
    print(report)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(report + "\n", encoding="utf-8")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

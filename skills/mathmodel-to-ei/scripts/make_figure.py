#!/usr/bin/env python3
r"""Copy a figure template into <manuscript>/figures/scripts/ and render it.

The copy is the figure's source: replace its demo load_data() with the study's results,
set DEMO = False, and rerun the copied script. Existing scripts are never overwritten.

Figure sizes and fonts follow the manuscript's template: --style auto (default) reads
\documentclass in the main .tex and records the profile in figures/scripts/figure_style.json,
which every figure script of the manuscript then uses. For a template with other column
widths, pass its \columnwidth and \textwidth with --column-pt and --page-pt.
"""
import argparse
import ast
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

TEMPLATES = Path(__file__).resolve().parents[1] / "assets" / "figure-templates"
STYLE = "conference_style.py"
STYLE_SETTINGS = "figure_style.json"
PROFILES = ("ieee", "lncs", "elsevier", "article", "zh")
CLASS_PROFILES = {"ieeetran": "ieee", "llncs": "lncs", "elsarticle": "elsevier", "cas-sc": "elsevier",
                  "cas-dc": "elsevier", "ctexart": "zh", "ctexrep": "zh", "ctexbook": "zh"}


def available_templates():
    found = {}
    for path in sorted(TEMPLATES.glob("*.py")):
        if path.name != STYLE:
            doc = ast.get_docstring(ast.parse(path.read_text(encoding="utf-8"))) or ""
            found[path.stem] = " ".join(doc.split("\n\n")[0].split())
    return found


def detect_profile(project):
    """Return (profile, known, reason) from \\documentclass of the manuscript's main .tex."""
    sources = sorted(project.glob("*.tex"), key=lambda p: (p.name.lower() not in ("main.tex", "document.tex"), p.name))
    for path in sources:
        text = re.sub(r"(?<!\\)%[^\n]*", "", path.read_text(encoding="utf-8", errors="replace"))
        match = re.search(r"\\documentclass\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}", text)
        if not match:
            continue
        cls = match.group(1).strip()
        if cls.lower() in CLASS_PROFILES:
            return CLASS_PROFILES[cls.lower()], True, f"\\documentclass{{{cls}}} in {path.name}"
        if re.search(r"\\usepackage\s*(?:\[[^\]]*\])?\s*\{[^}]*\b(?:ctex|xeCJK)\b", text):
            return "zh", False, f"ctex/xeCJK in {path.name}"
        return "article", cls.lower() == "article", f"\\documentclass{{{cls}}} in {path.name}"
    return "article", False, "no \\documentclass found"


def write_settings(scripts, args, project):
    """Create or update figures/scripts/figure_style.json; keep it unless asked to change it."""
    path = scripts / STYLE_SETTINGS
    explicit = args.style != "auto" or args.column_pt or args.page_pt
    current = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None
    if current is not None and not explicit:
        print(f"Figure profile: {current.get('profile', 'ieee')} (from {path.name})")
        return
    profile, known, reason = detect_profile(project)
    if args.style != "auto":
        profile, known, reason = args.style, True, "--style"
    settings = {"profile": profile}
    if args.column_pt:
        settings["column_pt"] = args.column_pt
    if args.page_pt:
        settings["page_pt"] = args.page_pt
    if settings == current:
        print(f"Figure profile: {profile} (from {path.name})")
        return
    path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
    print(f"Figure profile: {profile} ({reason}); saved to {path}")
    if current is not None:
        print("The profile changed: rerun the other scripts in figures/scripts/ so all figures match.")
    if not known and not (args.column_pt and args.page_pt):
        print("Note: the template class is not one of the built-in ones. Compile it with "
              "\\typeout{\\the\\columnwidth, \\the\\textwidth} and rerun with --column-pt and --page-pt.")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    templates = available_templates()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("template", nargs="?", choices=sorted(templates), help="template id")
    parser.add_argument("--project", type=Path, default=Path.cwd(), help="manuscript directory containing the .tex source")
    parser.add_argument("--name", help="output name, e.g. convergence -> figures/convergence.pdf (default: template id)")
    parser.add_argument("--style", choices=("auto",) + PROFILES, default="auto",
                        help="figure profile; auto reads \\documentclass of the manuscript")
    parser.add_argument("--column-pt", type=float, help="the template's \\columnwidth in pt")
    parser.add_argument("--page-pt", type=float, help="the template's \\textwidth in pt")
    parser.add_argument("--list", action="store_true", help="list the templates")
    args = parser.parse_args()
    if args.list or not args.template:
        for key, summary in templates.items():
            print(f"{key:<9} {summary}")
        return 0
    name = args.name or args.template
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", name):
        parser.error("--name may contain only letters, digits, '-' and '_'")
    project = args.project.expanduser().resolve()
    if not any(project.glob("*.tex")):
        parser.error(f"no .tex file in {project}; pass the manuscript directory with --project")
    missing = [module for module in ("numpy", "matplotlib") if importlib.util.find_spec(module) is None]
    if missing:
        parser.error(f"{', '.join(missing)} not installed for {sys.executable}; install into the project environment")
    scripts = project / "figures" / "scripts"
    scripts.mkdir(parents=True, exist_ok=True)
    target = scripts / f"{name}.py"
    if target.exists():
        parser.error(f"{target} already exists; edit and rerun it directly (nothing overwritten)")
    style = scripts / STYLE
    if not style.exists():
        shutil.copyfile(TEMPLATES / STYLE, style)
    elif style.read_bytes() != (TEMPLATES / STYLE).read_bytes():
        print(f"Keeping the existing {style}, which differs from the bundled version.")
    write_settings(scripts, args, project)
    shutil.copyfile(TEMPLATES / f"{args.template}.py", target)
    sys.stdout.flush()  # keep this script's messages before the figure script's output
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    result = subprocess.run([sys.executable, str(target)], cwd=scripts, env=env)
    if result.returncode != 0:
        return result.returncode
    print(f"Script: {target}")
    print("Next: replace load_data() with the study's results, set DEMO = False, and rerun the script.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Create a new manuscript directory from an academic paper template; never overwrite.

Built-in templates live in assets/template/<id>/ and their publisher files are checked
against assets/academic-template-sha256.json before anything is copied. A custom template (a
folder the user provides) is copied as is with --source. template.json stays in the template; everything else is copied.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "assets" / "template"
CHECKSUMS = ROOT / "assets" / "academic-template-sha256.json"
DEFAULT_TEMPLATE = "ieee-conference"
SKIPPED = {"template.json"}
WORD_SUFFIXES = {".docx", ".dotx"}
# Build output left by compiling the template in an editor; never part of a manuscript.
ARTIFACT_SUFFIXES = (".aux", ".log", ".synctex.gz", ".synctex", ".fdb_latexmk", ".fls", ".blg", ".bbl",
                     ".out", ".toc", ".lof", ".lot", ".xdv", ".bcf", ".run.xml")


def builtin_templates():
    found = {}
    for path in sorted(TEMPLATES.iterdir()):
        manifest = path / "template.json"
        if path.is_dir() and manifest.is_file():
            data = json.loads(manifest.read_text(encoding="utf-8"))
            found[path.name] = data
    return found


def read_manifest(directory: Path) -> dict:
    manifest = directory / "template.json"
    if not manifest.is_file():
        return {}
    try:
        return json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def find_entry(directory: Path, manifest: dict) -> str | None:
    entry = manifest.get("entryFile")
    if isinstance(entry, str) and (directory / entry).is_file():
        return entry
    for name in ("main.tex", "document.tex"):
        if (directory / name).is_file():
            return name
    candidates = sorted(p.name for p in directory.glob("*.tex"))
    if candidates:
        return candidates[0]
    words = sorted(p.name for p in directory.iterdir() if p.suffix.lower() in WORD_SUFFIXES)
    return words[0] if words else None


def files_to_copy(source: Path, entry: str) -> list[Path]:
    compiled_entry = Path(entry).with_suffix(".pdf").as_posix()
    files = []
    for path in sorted(source.rglob("*")):
        relative = path.relative_to(source)
        if relative.parts[0] in SKIPPED or "__pycache__" in relative.parts:
            continue
        # Hidden files and folders (.git, editor state, .latexmkrc), latexmkrc and build output
        # stay behind: latexmk would run an rc file it finds in the manuscript directory.
        if any(part.rstrip(" .").startswith(".") for part in relative.parts) or path.name.lower() == "latexmkrc":
            continue
        if path.name.lower().endswith(ARTIFACT_SUFFIXES) or relative.as_posix() == compiled_entry:
            continue
        if path.is_symlink():
            raise SystemExit(f"Template contains a symbolic link; nothing copied: {relative}")
        if path.is_file():
            files.append(relative)
    return files


def verify_builtin(template_id: str, files: list[Path]) -> None:
    checksums = json.loads(CHECKSUMS.read_text(encoding="utf-8"))
    prefix = f"{template_id}/"
    expected = {key[len(prefix):]: value for key, value in checksums.items() if key.startswith(prefix)}
    for relative in files:
        key = relative.as_posix()
        if key in expected:
            digest = hashlib.sha256((TEMPLATES / template_id / relative).read_bytes()).hexdigest()
            if digest != expected[key]:
                raise SystemExit(f"Bundled template checksum mismatch: {template_id}/{key}")


def engine_for(entry: Path) -> str:
    if entry.suffix.lower() != ".tex":
        return "word"
    head = entry.read_text(encoding="utf-8", errors="replace")[:20000]
    if "ctex" in head or "xeCJK" in head or "fontspec" in head:
        return "xelatex"
    return "pdflatex"


def prepare_output(output: Path, parser: argparse.ArgumentParser) -> Path:
    output = output.expanduser().absolute()
    if output.exists():
        if not output.is_dir() or any(output.iterdir()):
            parser.error(
                f"Output already exists; nothing overwritten: {output}\n"
                "Continue editing that manuscript, or pass a new --output (e.g. add -2 to the name)."
            )
    else:
        output.mkdir(parents=True)
    return output


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    templates = builtin_templates()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--template", choices=sorted(templates), help=f"built-in template id (default {DEFAULT_TEMPLATE})")
    group.add_argument("--source", type=Path, help="custom template folder, copied as is")
    parser.add_argument("--output", type=Path, help="new manuscript directory")
    parser.add_argument("--list", action="store_true", help="list the built-in templates")
    args = parser.parse_args()

    if args.list:
        for key, data in templates.items():
            name = data.get("name", {}).get("en", key)
            print(f"{key:<16} {name}")
        return 0
    if not args.output:
        parser.error("--output is required")

    if args.source:
        source = args.source.expanduser().resolve()
        if not source.is_dir():
            parser.error(f"Template folder not found: {source}")
        template_id = None
    else:
        template_id = args.template or DEFAULT_TEMPLATE
        source = TEMPLATES / template_id

    manifest = read_manifest(source)
    entry = find_entry(source, manifest)
    if not entry:
        parser.error(f"No .tex entry or Word template found in {source}")
    files = files_to_copy(source, entry)
    if template_id:
        # Validate the bundled class and style files before creating any user output.
        verify_builtin(template_id, files)

    output = prepare_output(args.output, parser)
    for relative in files:
        target = output / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source / relative, target)
    (output / "figures").mkdir(exist_ok=True)
    (output / "validation").mkdir(exist_ok=True)

    engine = engine_for(output / entry)
    print(f"Created {output}")
    print(f"Template: {template_id or source}")
    print(f"Entry: {entry}")
    if engine == "word":
        print("The entry is a Word template: follow references/word-templates.md to write the manuscript.")
    else:
        flag = "-xelatex" if engine == "xelatex" else "-pdf"
        print(f"Compile: latexmk {flag} -interaction=nonstopmode -halt-on-error -file-line-error {entry}")
        print("Read the rules at the top of the entry file first. Every [[...]] is a placeholder to replace.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Flatten Gradle AAR/JAR compile classpaths into one D8 classpath JAR."""
from pathlib import Path
import argparse
import io
import zipfile

def add_archive(source: Path, output: zipfile.ZipFile, seen: set[str]) -> int:
    added = 0
    try:
        with zipfile.ZipFile(source) as archive:
            if source.suffix.lower() == ".aar":
                candidates = [n for n in archive.namelist()
                              if n == "classes.jar" or (n.startswith("libs/") and n.endswith(".jar"))]
                for name in candidates:
                    nested = archive.read(name)
                    with zipfile.ZipFile(io.BytesIO(nested)) as jar:
                        for item in jar.infolist():
                            if item.filename.endswith(".class") and item.filename not in seen:
                                output.writestr(item.filename, jar.read(item.filename))
                                seen.add(item.filename)
                                added += 1
            else:
                for item in archive.infolist():
                    if item.filename.endswith(".class") and item.filename not in seen:
                        output.writestr(item.filename, archive.read(item.filename))
                        seen.add(item.filename)
                        added += 1
    except (zipfile.BadZipFile, OSError):
        return 0
    return added

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--classpath-list", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = args.classpath_list.read_text(encoding="utf-8").strip()
    paths = [Path(p) for p in raw.split(":") if p]
    seen: set[str] = set()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    total = 0
    with zipfile.ZipFile(args.output, "w", compression=zipfile.ZIP_DEFLATED) as output:
        for path in paths:
            if path.is_file() and path.suffix.lower() in {".jar", ".aar"}:
                total += add_archive(path, output, seen)
    if not total:
        raise SystemExit("No .class entries were found in the resolved Android compile classpath")
    print(f"Flattened {len(paths)} dependencies and {total} unique class files into {args.output}")

if __name__ == "__main__":
    main()

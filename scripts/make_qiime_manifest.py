#!/usr/bin/env python3
"""Create QIIME 2 manifest TSV for single-end or paired-end FASTQ files."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


FASTQ_SUFFIXES = (".fastq.gz", ".fq.gz", ".fastq", ".fq")


PAIR_PATTERNS = [
    (re.compile(r"(.+?)(?:_R?1)([^/]*)(\.f(?:ast)?q(?:\.gz)?)$"), re.compile(r"(.+?)(?:_R?2)([^/]*)(\.f(?:ast)?q(?:\.gz)?)$")),
    (re.compile(r"(.+?)(?:\.R?1)([^/]*)(\.f(?:ast)?q(?:\.gz)?)$"), re.compile(r"(.+?)(?:\.R?2)([^/]*)(\.f(?:ast)?q(?:\.gz)?)$")),
]


def find_fastqs(root: Path) -> list[Path]:
    return sorted(p.resolve() for p in root.rglob("*") if p.is_file() and p.name.endswith(FASTQ_SUFFIXES))


def strip_suffix(name: str) -> str:
    for suffix in FASTQ_SUFFIXES:
        if name.endswith(suffix):
            name = name[: -len(suffix)]
            break
    for prefix in ("trim.", "filtered.", "clean."):
        if name.startswith(prefix):
            name = name[len(prefix) :]
    return name


def sample_from_pair_name(name: str) -> tuple[str | None, str | None]:
    for r1_pattern, r2_pattern in PAIR_PATTERNS:
        match1 = r1_pattern.match(name)
        if match1:
            return match1.group(1).rstrip("._-"), "forward"
        match2 = r2_pattern.match(name)
        if match2:
            return match2.group(1).rstrip("._-"), "reverse"
    return None, None


def make_single(files: list[Path]) -> list[tuple[str, str, str]]:
    rows = []
    for path in files:
        rows.append((strip_suffix(path.name), str(path), "forward"))
    return rows


def make_paired(files: list[Path]) -> list[tuple[str, str, str]]:
    rows = []
    seen: dict[tuple[str, str], Path] = {}
    for path in files:
        sample_id, direction = sample_from_pair_name(path.name)
        if sample_id is None or direction is None:
            raise SystemExit(f"Could not infer pair direction from file name: {path.name}")
        key = (sample_id, direction)
        if key in seen:
            raise SystemExit(f"Duplicate {direction} file for sample {sample_id}: {seen[key]} and {path}")
        seen[key] = path

    samples = sorted({sample for sample, _direction in seen})
    for sample in samples:
        if (sample, "forward") not in seen or (sample, "reverse") not in seen:
            raise SystemExit(f"Missing mate for sample: {sample}")
        rows.append((sample, str(seen[(sample, "forward")]), "forward"))
        rows.append((sample, str(seen[(sample, "reverse")]), "reverse"))
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Create QIIME 2 manifest TSV.")
    parser.add_argument("--input", required=True, help="FASTQ folder")
    parser.add_argument("--mode", choices=["single", "paired"], required=True)
    parser.add_argument("--out", required=True, help="Output manifest TSV")
    args = parser.parse_args()

    root = Path(args.input).expanduser().resolve()
    out = Path(args.out).expanduser().resolve()
    files = find_fastqs(root)
    if not files:
        raise SystemExit(f"No FASTQ files found under {root}")

    rows = make_single(files) if args.mode == "single" else make_paired(files)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as handle:
        handle.write("sample-id\tabsolute-filepath\tdirection\n")
        for sample_id, filepath, direction in rows:
            handle.write(f"{sample_id}\t{filepath}\t{direction}\n")

    print(f"FASTQ files: {len(files)}")
    print(f"Manifest rows: {len(rows)}")
    print(f"Wrote: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


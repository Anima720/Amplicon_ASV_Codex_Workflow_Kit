#!/usr/bin/env python3
"""Inspect amplicon FASTQ files for sample count, read lengths, and quality."""

from __future__ import annotations

import argparse
import gzip
from pathlib import Path
from statistics import mean, median


FASTQ_SUFFIXES = (".fastq.gz", ".fq.gz", ".fastq", ".fq")


def open_text(path: Path):
    if path.name.endswith(".gz"):
        return gzip.open(path, "rt", errors="replace")
    return path.open("rt", errors="replace")


def sample_id_from_name(path: Path) -> str:
    name = path.name
    for suffix in FASTQ_SUFFIXES:
        if name.endswith(suffix):
            name = name[: -len(suffix)]
            break
    for prefix in ("trim.", "filtered.", "clean."):
        if name.startswith(prefix):
            name = name[len(prefix) :]
    return name


def inspect_file(path: Path, max_records: int) -> dict[str, object]:
    reads = 0
    lengths: list[int] = []
    mean_qualities: list[float] = []
    first_header = ""

    with open_text(path) as handle:
        while True:
            header = handle.readline()
            if not header:
                break
            seq = handle.readline().strip()
            plus = handle.readline()
            qual = handle.readline().strip()
            if not first_header:
                first_header = header.strip()
            reads += 1
            if len(lengths) < max_records:
                lengths.append(len(seq))
                if qual:
                    mean_qualities.append(sum(ord(ch) - 33 for ch in qual) / len(qual))

    return {
        "file": str(path),
        "sample_id_guess": sample_id_from_name(path),
        "reads": reads,
        "length_min": min(lengths) if lengths else 0,
        "length_median": int(median(lengths)) if lengths else 0,
        "length_max": max(lengths) if lengths else 0,
        "mean_q_sampled": round(mean(mean_qualities), 2) if mean_qualities else 0,
        "first_header": first_header,
    }


def find_fastqs(root: Path) -> list[Path]:
    files = [p for p in root.rglob("*") if p.is_file() and p.name.endswith(FASTQ_SUFFIXES)]
    return sorted(files)


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect FASTQ files.")
    parser.add_argument("--input", required=True, help="FASTQ folder")
    parser.add_argument("--out", required=True, help="Output TSV")
    parser.add_argument("--max-records", type=int, default=20000)
    args = parser.parse_args()

    root = Path(args.input).expanduser().resolve()
    out = Path(args.out).expanduser().resolve()
    files = find_fastqs(root)

    out.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "file",
        "sample_id_guess",
        "reads",
        "length_min",
        "length_median",
        "length_max",
        "mean_q_sampled",
        "first_header",
    ]

    with out.open("w", encoding="utf-8", newline="") as handle:
        handle.write("\t".join(fields) + "\n")
        for path in files:
            row = inspect_file(path, args.max_records)
            handle.write("\t".join(str(row[field]) for field in fields) + "\n")

    print(f"FASTQ files: {len(files)}")
    print(f"Wrote: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


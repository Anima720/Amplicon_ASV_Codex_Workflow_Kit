# Outputs and handoff checklist

_What a completed ASV run must produce before Codex says the workflow is complete._

---

## Required final files

| Output | Typical path | Required | Meaning |
| --- | --- | --- | --- |
| QIIME 2 ASV table | `results/table.qza` | yes | Feature table artifact |
| Representative ASV sequences | `results/rep-seqs.qza` | yes | ASV sequence artifact |
| DADA2 stats | `results/denoising-stats.qza` | yes | Per-sample read retention |
| ASV table TSV | `exported/asv_table/asv_table.tsv` | yes | Human-readable ASV count table |
| Representative FASTA | `exported/rep_seqs/asv_rep_seqs.fasta` | yes | FASTA of ASV sequences |
| DADA2 stats export | `exported/dada2_stats/*` | yes | Exported stats |
| Demux visualization | `results/demux.qzv` | yes | Input quality and sample counts |
| Table visualization | `results/table.qzv` | yes | Feature and sample summaries |
| Representative sequence visualization | `results/rep-seqs.qzv` | yes | ASV sequence overview |
| Run report | `run_report.md` | yes | Reproducibility summary |
| Taxonomy artifact | `results/taxonomy.qza` | optional | Taxonomy assignment |
| Taxonomy TSV | `exported/taxonomy/taxonomy.tsv` | optional | Exported taxonomy |

## Minimum verification commands

```bash
test -s results/table.qza
test -s results/rep-seqs.qza
test -s results/denoising-stats.qza
test -s exported/asv_table/asv_table.tsv
test -s exported/rep_seqs/asv_rep_seqs.fasta
grep -c '^>' exported/rep_seqs/asv_rep_seqs.fasta
```

The FASTA count should be greater than zero. The TSV should have more than one line.

## Report template

```markdown
# ASV run report

_Project: <name>. Run date: <date>. Operator: Codex._

## Input

- FASTQ path:
- File count:
- Sample count:
- Read layout:
- Marker and region:
- Primer status:

## Environment

- OS:
- QIIME 2 version:
- DADA2 plugin version:
- CPU threads used:
- Working directory:

## Commands

```bash
<paste key import, summarize, DADA2, export commands>
```

## Key decisions

- Import format:
- Primer trimming:
- DADA2 mode:
- Trim/truncation:
- Max expected errors:

## Results

- Input reads per sample:
- Retained reads per sample:
- Number of ASVs:
- Chimera removal notes:
- Warnings:

## Deliverables

- ASV table:
- Representative sequences:
- Denoising stats:
- QIIME 2 visualizations:
- Taxonomy outputs:
```

## Handoff notes for downstream analysis

Do not start diversity statistics until:

- Sample metadata is complete and matches ASV table sample IDs
- ASV table has no unexpected zero-depth samples
- DADA2 retention is acceptable
- Taxonomy, if needed, uses the correct marker database
- Rarefaction depth is chosen from `table.qzv`, not guessed


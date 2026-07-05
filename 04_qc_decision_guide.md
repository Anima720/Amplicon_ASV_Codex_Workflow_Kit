# QC decision guide

_Rules for deciding primer trimming, DADA2 truncation, and rerun strategy._

---

## Decide read layout first

| Observation | Interpretation | DADA2 command |
| --- | --- | --- |
| One FASTQ per sample, no paired marker | single-end or joined | `qiime dada2 denoise-single` |
| Two FASTQ per sample, clear R1/R2 or 1/2 marker | paired-end | `qiime dada2 denoise-paired` |
| One FASTQ per sample and read length is close to full amplicon | likely joined | `qiime dada2 denoise-single` |
| R1 and R2 files but already merged files also exist | use merged files only if merge method is documented | usually `denoise-single` |

## Decide primer trimming

| Status | Action |
| --- | --- |
| Primers known and present | Run `qiime cutadapt trim-single` or `trim-paired` |
| Primers known and absent | Do not trim again |
| Primers unknown and reads are raw | Stop and ask user |
| File names or sequencing report say trimmed | Verify first 20 bases against primers if known; usually skip |

Avoid double trimming. It can remove true biological sequence and distort ASV inference.

## Choose DADA2 truncation

Use `demux.qzv` and read-length summaries.

| Quality pattern | Suggested action |
| --- | --- |
| Quality stays high across read | `--p-trunc-len 0` for single-end; keep full read |
| Quality drops sharply near 3' tail | truncate before the drop |
| Paired-end overlap would become too short | use longer truncation or reconsider primer/merge strategy |
| Many reads have variable length after previous trimming | avoid aggressive truncation unless quality demands it |

For paired-end reads, ensure expected overlap after truncation is at least about 12 bp. DADA2 requires overlap to merge paired reads; too aggressive truncation can make paired-end denoising fail.

## Choose trim-left

| Situation | Suggested `trim-left` |
| --- | --- |
| Primers already removed | `0` |
| Primer not removed and using DADA2 directly | Do not do this; use cutadapt first |
| First few bases are low quality but not primer | Trim small value such as 5-15 only if quality plot supports it |

## Choose max-ee

| Result | Action |
| --- | --- |
| Good retention with `max-ee 2` | Keep default |
| Excessive loss at filtering but quality is otherwise good | Try `max-ee 3` and compare stats |
| Very poor reads | Do not just loosen filters; inspect sequencing quality and trimming |

## When to rerun

Rerun DADA2 when:

- Most samples retain less than about half the input reads
- A whole treatment group loses reads disproportionately
- Representative sequence lengths are implausible for the target region
- `denoise-paired` fails due to insufficient overlap
- You accidentally included primer/adaptor sequence

Do not rerun just because ASV count looks high or low before checking sequence lengths, chimeras, and retention.

## What to record

Every run should record:

| Item | Example |
| --- | --- |
| Import format | `SingleEndFastqManifestPhred33V2` |
| DADA2 mode | `denoise-single` |
| Trim values | `trim-left 0` |
| Truncation values | `trunc-len 0` |
| Expected error threshold | `max-ee 2` |
| Threads | `8` |
| Reason for chosen parameters | Quality plot high through full read |


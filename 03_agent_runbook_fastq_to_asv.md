# Agent runbook: FASTQ to ASV

_Operational instructions for Codex or another local coding agent to execute a QIIME 2 ASV workflow._

---

## Ground rules

1. Do not guess single-end versus paired-end; inspect file names and FASTQ structure.
2. Do not guess primers. If primers are needed and absent, ask the user.
3. Do not run on `/mnt/c` or `/mnt/d` for heavy work when WSL is available; copy data into the Linux filesystem first.
4. Do not claim completion until ASV table, representative sequences, and denoising stats are exported and verified.
5. Preserve raw FASTQ files. Never modify them in place.

## Phase 1: Read inputs

Read the completed questionnaire:

```bash
cat /path/to/01_user_questionnaire.md
```

Record:

- FASTQ path
- marker type
- region
- single-end, paired-end, joined, or unknown
- primer status
- desired output path
- taxonomy database choice

## Phase 2: Check environment

On Windows:

```powershell
wsl -l -v
```

In Ubuntu:

```bash
source ~/miniconda3/etc/profile.d/conda.sh
conda activate rachis-qiime2-2026.4
qiime info
qiime dada2 --help
qiime cutadapt --help
qiime vsearch --help
nproc
free -h
df -h ~
```

If `qiime info` fails, stop and fix installation before touching the data.

## Phase 3: Create project folders

Use a short project slug:

```bash
PROJECT=amplicon_asv_project
mkdir -p ~/${PROJECT}/rawdata
mkdir -p ~/${PROJECT}/metadata
mkdir -p ~/${PROJECT}/results
mkdir -p ~/${PROJECT}/exported
mkdir -p ~/${PROJECT}/logs
mkdir -p ~/${PROJECT}/qzv
cd ~/${PROJECT}
```

Copy FASTQ files:

```bash
cp /path/to/source_fastq_folder/*.{fastq.gz,fq.gz,fastq,fq} rawdata/ 2>/dev/null || true
find rawdata -type f | sort
```

If no files appear, check the source path and extension.

## Phase 4: Inspect FASTQ files

Use the provided script:

```bash
python /path/to/Amplicon_ASV_Codex_Workflow_Kit/scripts/inspect_fastq.py \
  --input rawdata \
  --out logs/fastq_inventory.tsv
```

Manual fallback:

```bash
find rawdata -type f \( -name "*.fastq.gz" -o -name "*.fq.gz" -o -name "*.fastq" -o -name "*.fq" \) | sort | wc -l
zcat rawdata/*.gz 2>/dev/null | head -8
```

Classify the data:

| Evidence | Treat as |
| --- | --- |
| One file per sample, no `R1/R2`, reads are already joined | single-end or joined |
| Two files per sample with `R1/R2`, `_1/_2`, or similar | paired-end |
| One multiplexed file plus barcode file | demultiplexing required before this runbook |
| No quality lines or FASTA only | not FASTQ; use a different import route |

## Phase 5: Optional primer trimming

Only run this when primer sequences are known and still present.

Single-end:

```bash
qiime cutadapt trim-single \
  --i-demultiplexed-sequences results/demux.qza \
  --p-front FORWARD_PRIMER \
  --p-error-rate 0.1 \
  --o-trimmed-sequences results/demux-trimmed.qza \
  --verbose
```

Paired-end:

```bash
qiime cutadapt trim-paired \
  --i-demultiplexed-sequences results/demux.qza \
  --p-front-f FORWARD_PRIMER \
  --p-front-r REVERSE_PRIMER \
  --p-error-rate 0.1 \
  --o-trimmed-sequences results/demux-trimmed.qza \
  --verbose
```

If files are named `trim.*` and read starts do not match primer sequences, document that trimming was skipped.

## Phase 6: Generate manifest

Single-end or joined reads:

```bash
python /path/to/Amplicon_ASV_Codex_Workflow_Kit/scripts/make_qiime_manifest.py \
  --input rawdata \
  --mode single \
  --out metadata/manifest.tsv
```

Paired-end reads:

```bash
python /path/to/Amplicon_ASV_Codex_Workflow_Kit/scripts/make_qiime_manifest.py \
  --input rawdata \
  --mode paired \
  --out metadata/manifest.tsv
```

Check the manifest:

```bash
head metadata/manifest.tsv
awk 'NR>1 {print $1}' metadata/manifest.tsv | sort | uniq -d
awk 'NR>1 {print $2}' metadata/manifest.tsv | while read f; do test -f "$f" || echo "missing $f"; done
```

## Phase 7: Import into QIIME 2

QIIME 2 supports manifest-based import for single-end and paired-end demultiplexed PHRED 33 reads.[^1]

Single-end:

```bash
qiime tools import \
  --type 'SampleData[SequencesWithQuality]' \
  --input-path metadata/manifest.tsv \
  --output-path results/demux.qza \
  --input-format SingleEndFastqManifestPhred33V2
```

Paired-end:

```bash
qiime tools import \
  --type 'SampleData[PairedEndSequencesWithQuality]' \
  --input-path metadata/manifest.tsv \
  --output-path results/demux.qza \
  --input-format PairedEndFastqManifestPhred33V2
```

Summarize:

```bash
qiime demux summarize \
  --i-data results/demux.qza \
  --o-visualization results/demux.qzv
```

Copy for viewing:

```bash
cp results/demux.qzv qzv/
```

Open at [QIIME 2 View](https://view.qiime2.org).

## Phase 8: Choose DADA2 mode

Use `denoise-single` for single-end or already joined reads:

```bash
qiime dada2 denoise-single \
  --i-demultiplexed-seqs results/demux.qza \
  --p-trim-left TRIM_LEFT \
  --p-trunc-len TRUNC_LEN \
  --p-max-ee 2 \
  --p-n-threads 8 \
  --o-table results/table.qza \
  --o-representative-sequences results/rep-seqs.qza \
  --o-denoising-stats results/denoising-stats.qza \
  --o-base-transition-stats results/base-transition-stats.qza \
  --verbose
```

Use `denoise-paired` for paired-end reads:

```bash
qiime dada2 denoise-paired \
  --i-demultiplexed-seqs results/demux.qza \
  --p-trim-left-f TRIM_LEFT_F \
  --p-trim-left-r TRIM_LEFT_R \
  --p-trunc-len-f TRUNC_LEN_F \
  --p-trunc-len-r TRUNC_LEN_R \
  --p-max-ee-f 2 \
  --p-max-ee-r 2 \
  --p-n-threads 8 \
  --o-table results/table.qza \
  --o-representative-sequences results/rep-seqs.qza \
  --o-denoising-stats results/denoising-stats.qza \
  --o-base-transition-stats results/base-transition-stats.qza \
  --verbose
```

Parameter placeholders must be resolved from the quality plot and primer status. See `04_qc_decision_guide.md`.

## Phase 9: Visualize and verify DADA2 outputs

```bash
qiime metadata tabulate \
  --m-input-file results/denoising-stats.qza \
  --o-visualization results/denoising-stats.qzv

qiime feature-table summarize \
  --i-table results/table.qza \
  --m-sample-metadata-file metadata/sample-metadata.tsv \
  --o-visualization results/table.qzv

qiime feature-table tabulate-seqs \
  --i-data results/rep-seqs.qza \
  --o-visualization results/rep-seqs.qzv
```

If no metadata exists, create a minimal metadata file:

```bash
printf "sample-id\n" > metadata/sample-metadata.tsv
qiime tools export --input-path results/table.qza --output-path logs/table_tmp
biom summarize-table -i logs/table_tmp/feature-table.biom | sed -n '/Sample IDs/,$p'
```

## Phase 10: Export ASV deliverables

```bash
mkdir -p exported/asv_table exported/rep_seqs exported/dada2_stats

qiime tools export \
  --input-path results/table.qza \
  --output-path exported/asv_table

biom convert \
  -i exported/asv_table/feature-table.biom \
  -o exported/asv_table/asv_table.tsv \
  --to-tsv

qiime tools export \
  --input-path results/rep-seqs.qza \
  --output-path exported/rep_seqs

cp exported/rep_seqs/dna-sequences.fasta exported/rep_seqs/asv_rep_seqs.fasta

qiime tools export \
  --input-path results/denoising-stats.qza \
  --output-path exported/dada2_stats
```

Verify:

```bash
test -s exported/asv_table/asv_table.tsv
test -s exported/rep_seqs/asv_rep_seqs.fasta
find exported/dada2_stats -type f -maxdepth 1 -print
grep -c '^>' exported/rep_seqs/asv_rep_seqs.fasta
```

## Phase 11: Optional taxonomy

For 16S, use a SILVA or Greengenes2 classifier. QIIME 2 data resources list pre-trained Greengenes2 and SILVA classifiers, including region-specific Greengenes2 2024.09 for 515F/806R.[^2]

```bash
qiime feature-classifier classify-sklearn \
  --i-classifier classifier/classifier.qza \
  --i-reads results/rep-seqs.qza \
  --o-classification results/taxonomy.qza \
  --p-n-jobs 8

qiime metadata tabulate \
  --m-input-file results/taxonomy.qza \
  --o-visualization results/taxonomy.qzv

qiime tools export \
  --input-path results/taxonomy.qza \
  --output-path exported/taxonomy
```

For ITS, use UNITE-derived references or a classifier matched to the QIIME 2/scikit-learn version.[^3]

## Phase 12: Write final report

Create `run_report.md` with:

- Input path and FASTQ count
- Single-end or paired-end decision and evidence
- Primer trimming decision
- QIIME 2 version
- DADA2 command and parameters
- Read retention summary
- ASV count
- Output paths
- Warnings or deviations

## References

[^1]: QIIME 2 Amplicon Docs. "How to import data for use with QIIME 2." https://amplicon-docs.qiime2.org/en/stable/how-to-guides/how-to-import/

[^2]: QIIME 2. "Taxonomic classifiers and data resources." https://library.qiime2.org/data-resources

[^3]: UNITE. "Resources." https://unite.ut.ee/repository.php


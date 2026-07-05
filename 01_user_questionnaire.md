# User questionnaire before running Codex

_Fill this before asking Codex to run FASTQ-to-ASV analysis. Unknown answers should be marked as `unknown`, not guessed._

---

## Project identity

| Question | Answer |
| --- | --- |
| Project name |  |
| Data owner |  |
| Computer operating system | Windows / macOS / Linux |
| FASTQ folder path |  |
| Desired output folder |  |
| Can Codex copy data into a Linux/WSL working folder? | yes / no |
| Any files Codex must not modify? |  |

## Amplicon target

| Question | Answer |
| --- | --- |
| Marker type | 16S / ITS / 18S / other |
| Target region | V3-V4 / V4 / ITS1 / ITS2 / other |
| Expected amplicon length after primer removal |  |
| Organism scope | bacteria / archaea / fungi / eukaryotes / mixed |
| Sequencing platform | Illumina MiSeq / NovaSeq / HiSeq / other |
| Read length and chemistry | 2x250 / 2x300 / 1x250 / other |

## Primer and adapter status

| Question | Answer |
| --- | --- |
| Are primer sequences still present in FASTQ reads? | yes / no / unknown |
| Forward primer sequence, 5' to 3' |  |
| Reverse primer sequence, 5' to 3' |  |
| Are adapters still present? | yes / no / unknown |
| Has any trimming already been done? | yes / no / unknown |
| If trimmed, what tool and parameters were used? |  |

## FASTQ structure

| Question | Answer |
| --- | --- |
| Are reads demultiplexed by sample? | yes / no / unknown |
| File layout | single-end / paired-end / already joined / unknown |
| Paired naming pattern | `R1/R2`, `_1/_2`, `forward/reverse`, other |
| File extension | `.fastq.gz` / `.fq.gz` / `.fastq` / `.fq` |
| Quality encoding | PHRED 33 / PHRED 64 / unknown |
| Is there a sample sheet or metadata file? | yes / no |
| Number of expected samples |  |
| Number of observed FASTQ files |  |

## Sample design

| Question | Answer |
| --- | --- |
| What does each sample ID encode? |  |
| Grouping variables | treatment, time, soil layer, genotype, etc. |
| Biological replicates per group |  |
| Technical replicates? | yes / no |
| Any samples to exclude before ASV generation? |  |

## Analysis goals

| Question | Answer |
| --- | --- |
| Main goal | ASV table only / taxonomy / diversity / all |
| Taxonomy database | SILVA / Greengenes2 / UNITE / custom / none |
| Need phylogenetic tree? | yes / no |
| Need 97% OTU table in addition to ASV? | yes / no |
| Need downstream diversity stats? | yes / no |
| Preferred rarefaction depth if known |  |

## Runtime constraints

| Question | Answer |
| --- | --- |
| Max run time allowed |  |
| Available RAM if known |  |
| Can Codex run long commands unattended? | yes / no |
| Should Codex pause after quality visualization before DADA2? | yes / no |
| Should Codex choose DADA2 parameters automatically? | yes / no |

## Required attachments

Attach or provide paths to:

- FASTQ folder
- Sample metadata file if available
- Primer/adaptor document if available
- Any sequencing company report if available
- Any previous trimming or merging report if available


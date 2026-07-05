# How to ask Codex to run the ASV workflow

_Copy-paste prompt templates for users who want Codex to run amplicon FASTQ data to ASV outputs._

---

## Before sending a prompt

Prepare these items:

1. Complete `01_user_questionnaire.md` or `templates/questionnaire_template.yml`.
2. Put all FASTQ files in one folder or a clearly named project folder.
3. If available, put sample metadata, primer sequences, and sequencing reports next to the FASTQ folder.
4. Decide whether Codex may run long commands without asking between steps.

## Fully autonomous prompt

Use this when Codex is allowed to inspect data, choose reasonable parameters, run QIIME 2, and export outputs.

```text
请使用 using-superpowers、get-available-resources、systematic-debugging 和 verification-before-completion。

我的扩增子分析问卷在：<填写问卷文件路径>
我的 FASTQ 数据在：<填写 FASTQ 文件夹路径>
我的目标是：从 FASTQ 得到 ASV feature table 和 representative sequences。优先使用 QIIME 2 + DADA2。

请你按以下原则运行：
1. 先读取问卷并检查 FASTQ 文件结构，不要假设单端/双端。
2. 检查本机是否有 WSL/conda/QIIME2；如果没有，先给出安装步骤，不要硬跑。
3. 如果数据是原始带引物 reads，先用 cutadapt；如果已 trim 或已 joined，说明依据后再跳过 trimming。
4. 自动生成 QIIME2 manifest 和 metadata 模板。
5. 导入数据，生成 demux qzv，检查质量，再选择 DADA2 参数。
6. 运行 DADA2 得到 ASV 表、代表序列和 denoising stats。
7. 导出 biom、tsv、fasta 和 stats，并写一个 run_report.md。
8. 只有在验证输出文件存在且非空后，才声明流程完成。
9. 如果缺少关键参数，例如引物或 paired-end 配对规则，请先用最小问题向我确认。
```

## Cautious prompt with pause after QC

Use this when the user wants Codex to stop after quality visualization, then ask before DADA2.

```text
请按 Amplicon_ASV_Codex_Workflow_Kit 的流程处理我的数据。

问卷文件：<路径>
FASTQ 文件夹：<路径>
输出目录：<路径>

请先完成环境检查、FASTQ 检查、manifest 生成、QIIME2 导入和 demux summarize。
生成 demux.qzv 后请暂停，报告每个样品 reads 数、读长范围、质量图应该怎么看，并建议 DADA2 trim/trunc 参数。
在我确认参数之前，不要运行 DADA2。
```

## Prompt for already trimmed single-end or joined data

```text
这些文件是已经拆样、已经 trim 或已经 joined 的扩增子 FASTQ。请不要默认按 paired-end R1/R2 处理。

请检查文件头、读长分布和质量分布；如果确认是 single-end 或 joined reads，请使用：
- SampleData[SequencesWithQuality]
- SingleEndFastqManifestPhred33V2
- qiime dada2 denoise-single

最终输出 ASV table TSV、rep-seqs FASTA、denoising stats、所有 qza/qzv 和 run_report.md。
```

## Prompt for raw paired-end reads

```text
这些是原始 paired-end 扩增子 FASTQ，文件名含 R1/R2。请先检查配对完整性。

已知信息：
- marker: <16S/ITS/18S>
- region: <例如 V3-V4>
- forward primer: <序列>
- reverse primer: <序列>
- primers still present: yes/no/unknown

请先生成 paired-end manifest；如果 primers still present 是 yes 或 unknown，请建议 cutadapt 命令并说明是否需要我确认引物。之后导入 QIIME2，生成 demux.qzv，基于质量图选择 DADA2 denoise-paired 参数。
```

## What Codex should report at the end

Ask Codex to include:

- Input FASTQ count and sample count
- Single-end or paired-end decision and evidence
- Import format used
- DADA2 parameters used
- Read retention summary
- ASV count
- Output file paths
- Any warnings, missing samples, or excluded files


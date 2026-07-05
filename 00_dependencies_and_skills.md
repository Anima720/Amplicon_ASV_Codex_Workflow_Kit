# Dependencies and Codex skills

_Software, reference data, and Codex skills needed for a reproducible amplicon ASV workflow. Last verified: 2026-07-03._

---

## Software dependency map

| Component | Required | Purpose | Install or download link |
| --- | --- | --- | --- |
| Windows Subsystem for Linux 2 | Windows users | Linux environment for QIIME 2 | [Microsoft WSL install guide](https://learn.microsoft.com/en-us/windows/wsl/install) |
| Ubuntu on WSL2 | Windows users | Linux distribution | Installed through `wsl --install -d Ubuntu` |
| Miniconda | Yes | Conda package and environment manager | [Anaconda Miniconda Linux installer](https://www.anaconda.com/docs/getting-started/miniconda/install/linux-install) |
| QIIME 2 amplicon distribution | Yes | Main amplicon framework | [QIIME 2 Library installation guide](https://library.qiime2.org/quickstart/qiime2) |
| DADA2 | Yes | ASV denoising | Included in the QIIME 2 amplicon distribution as `q2-dada2` |
| VSEARCH | Optional | OTU clustering or supplemental clustering | Included in QIIME 2 as `q2-vsearch`; command-line `vsearch` is also usually installed in the env |
| Cutadapt | Conditional | Primer and adapter trimming | Included in QIIME 2 as `q2-cutadapt` |
| BIOM tools | Yes | Export QIIME 2 feature table to TSV | Included in the QIIME 2 environment |
| SILVA classifier | Optional for 16S | Taxonomy annotation | [QIIME 2 data resources](https://library.qiime2.org/data-resources) or [SILVA QIIME 2 page](https://www.arb-silva.de/documentation/classifiers/qiime-2) |
| Greengenes2 classifier | Optional for 16S | Taxonomy annotation, often for Earth Microbiome style analyses | [QIIME 2 data resources](https://library.qiime2.org/data-resources) |
| UNITE data or classifier | Optional for ITS | Fungal ITS taxonomy | [UNITE repository](https://unite.ut.ee/repository.php) |

QIIME 2's current library page lists conda and docker installation routes, and the conda route installs a release-specific environment rather than modifying an existing environment.[^1] Miniconda's official Linux page provides the Linux x86 installer route used in most WSL setups.[^2] Microsoft states that new Linux distributions installed through `wsl --install` default to WSL 2.[^3]

## Codex skill checklist

Codex skills are local assistant capabilities, not normal command-line programs. Paths and availability vary by computer. The user should not assume every Codex installation has every skill.

| Skill | Required | Use in this workflow | If missing |
| --- | --- | --- | --- |
| `using-superpowers` | Recommended | Forces Codex to check relevant skills before acting | Continue with this runbook, but explicitly tell Codex to inspect files before running |
| `get-available-resources` | Recommended | Checks CPU, RAM, disk, and GPU before running DADA2 | Use shell commands: `nproc`, `free -h`, `df -h` |
| `systematic-debugging` | Recommended | Prevents random fixes if install/import/DADA2 fails | Ask Codex to identify root cause before retrying |
| `verification-before-completion` | Recommended | Ensures Codex verifies output files before claiming success | Manually check the output checklist in `05_outputs_and_handoff.md` |
| `biopython` | Optional | FASTQ inspection, sequence parsing, read counts | Use `scripts/inspect_fastq.py` instead |
| `scikit-bio` | Optional | BIOM/FASTA/Newick handling and downstream ecology | Use QIIME 2 exports first |
| `phylogenetics` | Optional | Tree building after ASVs | Use QIIME 2 `phylogeny align-to-tree-mafft-fasttree` |
| `statistical-analysis` | Optional | Alpha/beta diversity and group tests | Run only after ASV table is verified |
| `markdown-mermaid-writing` | Optional | Documentation and workflow diagrams | Plain Markdown is acceptable |

## Minimal installation commands for Windows users

Run these in Windows PowerShell first:

```powershell
wsl --install -d Ubuntu
wsl -l -v
```

Then open Ubuntu and install Miniconda:

```bash
mkdir -p ~/miniconda3
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh -O ~/miniconda3/miniconda.sh
bash ~/miniconda3/miniconda.sh -b -u -p ~/miniconda3
rm ~/miniconda3/miniconda.sh
~/miniconda3/bin/conda init bash
source ~/.bashrc
conda update -n base -c defaults conda -y
```

Install QIIME 2:

```bash
conda env create \
  --name rachis-qiime2-2026.4 \
  --file https://raw.githubusercontent.com/qiime2/distributions/refs/heads/dev/2026.4/qiime2/released/rachis-qiime2-linux-64-conda.yml
```

Verify:

```bash
conda activate rachis-qiime2-2026.4
qiime info
qiime dada2 --help
qiime vsearch --help
```

If WSL cannot access `raw.githubusercontent.com`, download the yml in Windows browser or PowerShell, copy it into Ubuntu, then run `conda env create --file local-file.yml`.

## Reference database choices

| Data type | Default recommendation | Notes |
| --- | --- | --- |
| 16S V4 515F/806R | Greengenes2 2024.09 regional classifier or SILVA regional classifier | Greengenes2 2024.09 regional classifier is listed in QIIME 2 data resources.[^4] |
| 16S other region | SILVA full-length classifier or train region-specific classifier | Region-specific training is usually better when primer sequences are known |
| ITS fungi | UNITE QIIME release or classifier trained from UNITE references | UNITE provides QIIME release files for fungal ITS references.[^5] |
| 18S or nonstandard marker | Train a custom classifier | Requires reference FASTA, taxonomy, and primer region decisions |

## References

[^1]: QIIME 2. "Installation Instructions." https://library.qiime2.org/quickstart/qiime2

[^2]: Anaconda. "Linux installer for Miniconda." https://www.anaconda.com/docs/getting-started/miniconda/install/linux-install

[^3]: Microsoft Learn. "Install WSL." https://learn.microsoft.com/en-us/windows/wsl/install

[^4]: QIIME 2. "Taxonomic classifiers and data resources." https://library.qiime2.org/data-resources

[^5]: UNITE. "Resources." https://unite.ut.ee/repository.php


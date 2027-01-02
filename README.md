# TransDecoder

TransDecoder predicts coding regions in transcript sequences and can project them onto a reference genome.

TransDecoder is developed by the [TransDecoder project](https://github.com/TransDecoder/TransDecoder/wiki). [TAFFISH](https://taffish.com) maintains this package and its container images.

> If you find TAFFISH useful in your research, please [cite our paper](https://doi.org/10.1093/bioinformatics/btag825).

**TAFFISH Tool** · `transdecoder` · `7.0.0-r1`

📖 **Documentation** — Find installation instructions and package help on [TAFFISH Hub](https://taffish.github.io/en/apps/transdecoder/7.0.0-r1/).\
📦 **Container images** — Available on [Docker Hub](https://hub.docker.com/r/taffish/transdecoder) and [GHCR](https://github.com/taffish/transdecoder/pkgs/container/transdecoder).

**[Installation](#installation) · [Quick Start](#quick-start) · [Usage](#usage) · [Inputs and Outputs](#inputs-and-outputs) · [Technical Details](#technical-details) · [Citation](#license-and-citation)**

## What's Included

**Perl TransDecoder 7.0.0** includes all seven release presets. Select `TransDecoder` after the launcher for the main program or name a separate script.

- **Prediction** includes `TransDecoder.LongOrfs` and `TransDecoder.Predict`.
- **Conversion and checks** include `gtf_genome_to_cdna_fasta.pl`, `gtf_to_alignment_gff3.pl`, `cdna_alignment_orf_to_genome_orf.pl` and `fasta_prot_checker.pl`.
- **Homology evidence** tools include `pfam_runner.pl`, `diamond`, `blastp`, `makeblastdb`, `hmmsearch`, `hmmpress` and `hmmscan`.

Production Pfam and Swiss-Prot datasets are separate. `transdecoder-resources` supports local files and explicit downloads. Use simple paths without spaces. The retained `plot_indiv_seq_likelihood_profile.py` source needs a separate environment with SAMtools, NumPy and Matplotlib. PyTransDecoder is a separate project.

## Installation

New to TAFFISH? [Install TAFFISH](https://github.com/taffish/taffish-docs/blob/main/en/quick-start.en.md#install-taffish) and prepare a supported container backend first.

Container platforms: `linux/amd64`, `linux/arm64`.

```sh
taf update
taf install transdecoder 7.0.0-r1
```

## Quick Start

Supply trusted `transcripts.fa` in a simply named directory. Start with a fresh `result/` path.

```sh
taf-transdecoder-v7.0.0-r1 -t transcripts.fa -O result
```

Check the predicted sequences and accompanying files under `result/`.

## Usage

### Installation and use

Run `taf update` and `taf install transdecoder`. From a writable working directory:

```sh
taf-transdecoder --help
taf-transdecoder -- --version
taf-transdecoder -- --help
taf-transdecoder -t transcripts.fa -O result
taf-transdecoder -t transcripts.fa --preset mammal --precise -O preset_result
taf-transdecoder --genome genome.fa --gtf genes.gtf -O genome_result
taf-transdecoder TransDecoder.LongOrfs -t transcripts.fa -O phased
taf-transdecoder TransDecoder.Predict -t transcripts.fa --sensitive --retain_multiple_orfs -O phased
taf-transdecoder fasta_prot_checker.pl result/transcripts.fa.transdecoder.pep
```

Supply advanced decoy settings such as `--decoy_shuffles` and `--decoy_seed` to **TransDecoder.Predict**. The top-level script does not forward every advanced phase option; check that phase's help. With short or mostly partial input, upstream recommends a suitable reference preset over training on that small dataset. Use the genetic code appropriate to your input; for the bundled ciliate preset the code is `-G Tetrahymena`.

#### Paths, outputs and checkpoints

Upstream Perl scripts interpolate paths into shell commands. Use trusted data, a simply named working directory and simple path components (letters, digits, dot, slash, underscore and hyphen). Quoting an upstream argument does **not** make whitespace or shell syntax in those paths safe. For a data file whose name contains spaces, use an alias before invoking TransDecoder, e.g. `ln -s 'sample reads.fa' tx.fa`, then `taf-transdecoder -t tx.fa -O result`. Do not evaluate filenames from untrusted users. TAFFISH command-mode helpers that take literal spaced arguments require preserving the inner quotes (e.g. `--catalog '"custom catalog.json"'`); the simple alias remains the recommended analysis route.

A compressed transcript input may be unpacked into the current working directory; upstream reuses an existing nonempty file of the same basename. Prefer an uncompressed input and separate fresh working/output paths. Intermediate sequences, scores, evidence hits and checkpoints are written under `<input>.transdecoder_dir/`. Final outputs are `.transdecoder.pep`, `.cds`, `.gff3` and `.bed` (all prefixed by the input name); genome/GTF mode also yields genome-coordinate GFF3 and BED. Without a transcript FASTA that mode first builds `<gtf-stem>.cDNA.fasta`. The container installation and shared resources need no write access for ordinary analysis; leave the working directory and per-run temporary space writable.

<details>
<summary>Presets, optional evidence and sharing</summary>

All seven release presets (mammal, insect, plant, fungus, apicomplexan, ciliate, green_alga) are small and shipped intact in `/opt/transdecoder/PerlLib/presets`. Their per-preset JSON and README identify training source/genetic code. No model download or per-account installation is needed. A compatible **custom** complete preset directory may be explicitly selected by path; it is input, is not chosen automatically and can be mounted read-only. Building new custom presets is a separate PyTransDecoder feature.

Protein/Swiss-Prot FASTA and Pfam HMM evidence are optional, independently versioned resources. No production Pfam or Swiss-Prot database is included. Pass `--blast_search_pep proteins.fa --blast_tool diamond` (or `blastp`); the search index is built in the job's writable output. Pass `--pfam-search-db Pfam-A.hmm` for HMM evidence. With four valid HMMER sidecars (`.h3f/.h3i/.h3m/.h3p`) beside the HMM this path is read-only. Without them upstream tries to press the database **beside** the HMM, so prepare it before a read-only mount. FASTA/GTF, custom presets and precomputed evidence hits remain explicit user inputs, not implicit downloads.

#### Installing selected evidence

`transdecoder-resources` installs **one named member at a time**. Its default catalog includes only two miniature, checksum-pinned test examples from this exact upstream source (not production databases). View the full JSON field values with `taf-transdecoder transdecoder-resources list`. To use a production release, provide your own trusted `--catalog catalog.json` with `schema: "taffish.transdecoder.evidence.v1"` and an array `members`. Each descriptor specifies a unique versioned `id`, `version`, `kind` (`protein` or `pfam`), `encoding` (`plain` or `gzip`), exact transferred `bytes`/`sha256`, exact `unpacked_bytes`/`unpacked_sha256`, fixed HTTPS `source`, and independent `license`/`license_url`. For a plain file the two identities must match. Obtain these values from the selected provider/trusted copy, not a moving latest URL. Download links: [Pfam release directory](https://ftp.ebi.ac.uk/pub/databases/Pfam/releases/), [UniProt downloads](https://www.uniprot.org/help/downloads). Review [Pfam](https://www.ebi.ac.uk/interpro/about/pfam/) or [UniProt terms](https://www.uniprot.org/help/license) for the exact data; the app's software license does not grant third-party data rights. Include attribution required by the provider. Reserved example identities cannot be replaced.

```sh
store="$HOME/.local/share/taffish/resources/transdecoder"
mkdir -p -m 0755 "$store"
TAFFISH_TRANSDECODER_RESOURCE_INSTALL_ROOT="$store" taf-transdecoder \
  transdecoder-resources install --member pfam-example-v7 --dry-run
TAFFISH_TRANSDECODER_RESOURCE_INSTALL_ROOT="$store" taf-transdecoder \
  transdecoder-resources install --member pfam-example-v7 --accept-license --allow-download
# Offline alternative: --local-file mini_Pfam-A.hmm.gz instead of --allow-download.
TAFFISH_TRANSDECODER_RESOURCE_ROOT="$store" taf-transdecoder transdecoder-resources verify
TAFFISH_TRANSDECODER_RESOURCE_ROOT="$store" taf-transdecoder -t transcripts.fa \
  --pfam-search-db /transdecoder-resources/pfam-example-v7/Pfam-A.hmm -O demo
```

Dry-run displays terms, source, destination, preparation, size and free-space estimate. There is no automatic transfer, installation or scientific selection. HTTPS download is opt-in; an installation retains the original compressed source when applicable, decoded evidence, pressed indexes for Pfam and a verified receipt. A repeated install validates and reuses an existing complete member. Interruption keeps a private partial; retry the same identity to resume. For a corrupt partial use explicit `--restart` to reset just that transfer; published members are never replaced. Unknown entries, broken stores or checksum mismatches cause failure. Use a fresh versioned member/root to replace an installed member. A persistent private lock file is normal; the kernel unlocks it when its owning process exits. Treat the evidence store as administrator/single-installer-writable, not a directory writable by other users.

#### Personal roots, administrator roots and three backends

The installer mounts only a pre-created, real, writable directory given by `TAFFISH_TRANSDECODER_RESOURCE_INSTALL_ROOT` at `/resource-install`. Set it whenever installing. An administrator can install once for ordinary users to reuse read-only (system-wide). With the administrator's configured runtime: use 0755 traversable public roots/directories and 0644 data (no group/other write); retain 0700 private partials. Do not change shared modes from ordinary analysis. The wrapper never calls sudo.

For reading: explicit `TAFFISH_TRANSDECODER_RESOURCE_ROOT` wins. Otherwise discovery tries the user's TAFFISH data home, then the TAFFISH system home (normally `/usr/local/share/taffish`), then `/opt/taffish/resources/transdecoder`. The first detected store must validate in full; a bad explicit or higher-priority store fails instead of silently falling through. Automatic discovery uses host Python 3 and mounts the resolved root read-only at `/transdecoder-resources`. Use `TAFFISH_TRANSDECODER_RESOURCE_AUTO_MOUNT=0` for manual setup or to opt out. Choose simply named physical mount roots. To mount an already verified store manually:

```sh
export TAFFISH_TRANSDECODER_RESOURCE_AUTO_MOUNT=0
TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS="-v $store:/transdecoder-resources:ro" taf-transdecoder transdecoder-resources verify
TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS="-v $store:/transdecoder-resources:ro" taf-transdecoder transdecoder-resources verify
TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_APPTAINER_RUN_ARGS="--bind $store:/transdecoder-resources:ro" taf-transdecoder transdecoder-resources verify
```

The same three mount syntaxes can bind an administrator-prepared custom model directory to e.g. `/custom:ro`; give `--preset /custom` explicitly. Docker and Podman run native OCI; Apptainer runs a real read-only SIF on Linux.

</details>

### TAFFISH help

```sh
taf-transdecoder-v7.0.0-r1 --help
```

See [this release on TAFFISH Hub](https://taffish.github.io/en/apps/transdecoder/7.0.0-r1/) for the original help and, where available, structured guides, parameters and command previews.

## Inputs and Outputs

Use a plain transcript FASTA in a fresh working directory. Final peptide, coding sequence, GFF3 and BED files share the input name as a prefix. The separate `.transdecoder_dir` directory holds intermediate files and checkpoints.

## Technical Details

Release: [v7.0.0-r1](https://github.com/taffish/transdecoder/tree/v7.0.0-r1) · [Package manifest](https://github.com/taffish/transdecoder/blob/b954e29dffecaea02bff3359b4ef8559315c941f/taffish.toml) · Image: `ghcr.io/taffish/transdecoder:7.0.0-r1`

<details>
<summary>Package overview</summary>

This TAFFISH tool packages the **Perl TransDecoder 7.0.0-r1 CLI**, not PyTransDecoder. It predicts candidate coding regions in transcript FASTA, optionally uses protein/HMM evidence, and projects predictions through a matching genome and GTF. Default command: `TransDecoder`; command mode also exposes the separate phases and utilities. Native Linux amd64 and arm64. No GPU, display or analysis-time network is required.

</details>

<details>
<summary>What changed from 6.0</summary>

The [official release](https://github.com/TransDecoder/TransDecoder/releases/tag/TransDecoder-v7.0.0) lowers the default minimum ORF length from 100 to 50 amino acids. Without homology, selection now uses target–decoy q-values (default 0.05); `--precise` (0.01) and `--sensitive` (0.2) are alternatives, not additive. The default is **one best ORF per transcript**; use `--retain_multiple_orfs` when you intend to retain all passing non-overlapping ORFs. Start refinement now uses the upstream deterministic coding/UTR and Kozak comparison, not the previous PWM procedure. Exact ties have a defined positional ordering.

Do not reuse v6 checkpoints, or reuse one working/output directory for different inputs or options. Work from the original input and use a fresh output for each run. Differences between versions are expected; the small package tests do not establish scientific equivalence. Record the input, resource release and checksum, genetic code, preset/parameters and TransDecoder version with results.

</details>

<details>
<summary>Distribution and optional plotting</summary>

Source: [TransDecoder-v7.0.0](https://github.com/TransDecoder/TransDecoder/releases/tag/TransDecoder-v7.0.0), commit `47cedc9ee71d92e6ca0be5f3e1243616309588ca`, archive SHA256 `f9448230f823395ebac7c70a728c79b48cebf14fdba7de7e58a4ac5c9c75a571`. The Perl code and seven preset trees are unchanged. The image contains Ubuntu runtime packages, Perl/URI, Python, DIAMOND, NCBI BLAST+, HMMER, ParaFly and ffindex. The old Pfam helper's path assumptions are handled by environment and compatibility links rather than patching the method. It does not provide a cluster MPI scheduler.

The main program does not generate an interactive script, open a window or require R/Matplotlib. The upstream exploratory script `util/misc/plot_indiv_seq_likelihood_profile.py` is retained as source. It separately reads an ORF from the CDS via samtools and displays a plot with NumPy/Matplotlib. If needed, run that original script in an independently equipped local environment with trusted input; it is **not** an offline HTML report. No desktop, browser server, noVNC or legacy PWM R plotting stack is provided. [PyTransDecoder](https://github.com/TransDecoder/PyTransDecoder) is a separate successor recommended upstream, not a silent replacement or dependency of this Perl package.

</details>

## License and Citation

TAFFISH packaging: `Apache-2.0`.

Upstream license information: BSD-3-Clause.

### License, citation and validation

TAFFISH packaging is Apache-2.0. The original Broad BSD-3-Clause-style notice, upstream README and model provenance are retained under `/opt/transdecoder`. Optional external data have separate terms. Cite Haas et al. (2013), Nature Protocols, [DOI 10.1038/nprot.2013.084](https://doi.org/10.1038/nprot.2013.084), PMID 23845962, and report version and reference sources. Validation uses synthetic or upstream miniature examples to check software behavior, not annotation quality, production resources or the full upstream suite. Image sizes and release-specific validation belong in the release notes.

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.

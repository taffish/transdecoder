# transdecoder

TAFFISH wrapper for [TransDecoder](https://github.com/TransDecoder/TransDecoder) 6.0.0, a command-line suite for identifying candidate protein-coding ORFs in transcript sequences and projecting predicted ORFs to genome coordinates when genome FASTA and GTF annotation are supplied.

Package identity:

- App: `transdecoder`
- Command: `taf-transdecoder`
- Kind: `tool`
- TAFFISH release: `6.0.0-r1`
- Container image: `ghcr.io/taffish/transdecoder:6.0.0-r1`
- Upstream: `TransDecoder/TransDecoder` tag `TransDecoder-v6.0.0`
- Runtime version banner: `TransDecoder 6.0.0`
- Native platforms: `linux/amd64`, `linux/arm64`

## Usage

Show TAFFISH wrapper help:

```sh
taf-transdecoder --help
```

Show upstream help or version:

```sh
taf-transdecoder -- --help
taf-transdecoder -- --version
```

Predict ORFs from transcript FASTA:

```sh
taf-transdecoder \
  -t transcripts.fa \
  -m 100 \
  -T 500 \
  --single_best_only \
  -O transdecoder-out
```

Run the two phase-specific commands explicitly:

```sh
taf-transdecoder TransDecoder.LongOrfs \
  -t transcripts.fa \
  -m 100 \
  -O transdecoder-out

taf-transdecoder TransDecoder.Predict \
  -t transcripts.fa \
  --single_best_only \
  -O transdecoder-out
```

Predict ORFs from genome FASTA plus GTF and propagate them back to genome coordinates:

```sh
taf-transdecoder \
  --genome genome.fa \
  --gtf transcripts.gtf \
  -O transdecoder-out
```

Use protein homology evidence with DIAMOND:

```sh
taf-transdecoder \
  -t transcripts.fa \
  --blast_search_pep reviewed_proteins.fa \
  --blast_tool diamond \
  --blast_threads 8 \
  -O transdecoder-out
```

Use BLAST+ instead of DIAMOND:

```sh
taf-transdecoder \
  -t transcripts.fa \
  --blast_search_pep reviewed_proteins.fa \
  --blast_tool blastp \
  --blast_threads 8 \
  -O transdecoder-out
```

Use Pfam/HMMER evidence:

```sh
taf-transdecoder \
  -t transcripts.fa \
  --pfam-search-db Pfam-A.hmm \
  -O transdecoder-out
```

## Packaged Commands

The default upstream command is:

- `TransDecoder`

TAFFISH command mode is enabled, so helper commands can be called as `taf-transdecoder <command> ...`. The image includes the upstream phase commands and common utilities, including:

- `TransDecoder.LongOrfs`
- `TransDecoder.Predict`
- `gtf_genome_to_cdna_fasta.pl`
- `gtf_to_alignment_gff3.pl`
- `cdna_alignment_orf_to_genome_orf.pl`
- `fasta_prot_checker.pl`
- `pfam_runner.pl`

The image also packages common optional runtime tools used by TransDecoder workflows:

- DIAMOND: `diamond`
- BLAST+: `makeblastdb`, `blastp`
- HMMER: `hmmsearch`, `hmmscan`, `hmmpress`
- ParaFly and ffindex helpers
- Perl, Python 3, bash, gzip, grep, and wc

## Inputs and Outputs

Transcript mode requires a transcript FASTA supplied with `-t` or `--transcripts`.

Upstream TransDecoder accepts `.gz` transcript FASTA, but `TransDecoder.LongOrfs` and `TransDecoder.Predict` uncompress it to a basename-matched FASTA in the current working directory before continuing. To keep runs tidy, either provide an uncompressed FASTA or run from a work directory where that temporary uncompressed FASTA is acceptable.

Genome mode requires both `--genome genome.fa` and `--gtf transcripts.gtf`. If `-t` is not supplied, TransDecoder derives a cDNA FASTA in the output directory from the GTF and genome FASTA.

Optional evidence inputs:

- `--blast_search_pep proteins.fa` for protein homology evidence.
- `--blast_tool diamond` or `--blast_tool blastp`.
- `--pfam-search-db Pfam-A.hmm` for Pfam/HMMER evidence. TransDecoder runs `hmmpress` automatically if pressed HMMER sidecar files are absent.

Typical final outputs in `-O/--output_dir`:

```text
<transcripts>.transdecoder.pep
<transcripts>.transdecoder.cds
<transcripts>.transdecoder.gff3
<transcripts>.transdecoder.bed
<transcripts>.transdecoder_dir/
```

Genome plus GTF mode also writes:

```text
<transcripts>.transdecoder.genome.gff3
```

Homology runs additionally write evidence outputs such as `blastp.outfmt6` and `pfam.domtblout` under `<transcripts>.transdecoder_dir/`.

## Platform

This app is built from the upstream `TransDecoder-v6.0.0` source tarball on Ubuntu 24.04 and declares native `linux/amd64` and `linux/arm64` container builds. It does not download databases or models at runtime.

## Boundaries

This is a tool app, not a TAFFISH flow. It exposes upstream TransDecoder and does not perform transcript assembly, read alignment, evidence database download, functional annotation, or downstream annotation curation.

The image does not bundle large biological databases such as Swiss-Prot, NR, Pfam-A, or organism-specific annotation resources. Provide these explicitly when using homology or Pfam evidence.

The upstream `util/PWM` and `util/misc` directories include R plotting and exploratory helper scripts. Core ORF prediction does not require those plots, and this TAFFISH image does not promise a complete R/Bioconductor plotting runtime. Use `--no_refine_starts` when start codon PWM refinement and its optional plot side effects are not desired.

Smoke tests check the version/help surfaces, core transcript-mode prediction, phase-specific `LongOrfs` and `Predict` commands, DIAMOND/Pfam-assisted genome-mode prediction, and the packaged external helpers. They do not validate every genetic code, every homology database, or biological suitability for a particular annotation project.

## Metadata

- Upstream repository: <https://github.com/TransDecoder/TransDecoder>
- Upstream documentation: <https://github.com/TransDecoder/TransDecoder/wiki>
- Upstream release: <https://github.com/TransDecoder/TransDecoder/releases/tag/TransDecoder-v6.0.0>
- Upstream license: BSD-3-Clause-style Broad Institute license
- Citation: Haas et al. 2013. `De novo transcript sequence reconstruction from RNA-seq using the Trinity platform for reference generation and analysis.`
- DOI: `10.1038/nprot.2013.084`
- PMID: `23845962`

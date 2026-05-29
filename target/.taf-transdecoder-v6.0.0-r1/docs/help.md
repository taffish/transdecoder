transdecoder 6.0.0-r1

Purpose:
  TAFFISH wrapper for TransDecoder 6.0.0. TransDecoder identifies likely
  protein-coding ORFs in transcript FASTA sequences and can project predicted
  ORFs from transcript coordinates back to genome coordinates when genome FASTA
  and GTF annotation are supplied.

Usage:
  taf-transdecoder [TRANSDECODER_ARGS...]
  taf-transdecoder -- [TRANSDECODER_ARGS...]
  taf-transdecoder -t transcripts.fa -O transdecoder-out
  taf-transdecoder --genome genome.fa --gtf transcripts.gtf -O transdecoder-out

Wrapper options:
  -h, --help       Show this TAFFISH help.
  -v, --version    Show the TAFFISH package version.
  --compile        Print generated shell code instead of running it.
  --               Pass following option-leading arguments to the default
                   upstream command, TransDecoder.

Default upstream command:
  TransDecoder

  Examples:
    taf-transdecoder -- --help
    taf-transdecoder -- --version
    taf-transdecoder -t transcripts.fa -m 100 -O td-out

Command mode:
  This app keeps TAFFISH command mode enabled. If the first argument is not an
  option, TAFFISH runs that executable inside the same TransDecoder container.

  Examples:
    taf-transdecoder TransDecoder --version
    taf-transdecoder TransDecoder.LongOrfs -t transcripts.fa -O td-out
    taf-transdecoder TransDecoder.Predict -t transcripts.fa -O td-out
    taf-transdecoder fasta_prot_checker.pl td-out/transcripts.fa.transdecoder.pep

Common workflows:
  Transcript FASTA ORF prediction:
    taf-transdecoder \
      -t transcripts.fa \
      -m 100 \
      -T 500 \
      --single_best_only \
      -O transdecoder-out

  Faster deterministic smoke-style run that skips start codon refinement:
    taf-transdecoder \
      -t transcripts.fa \
      -m 50 \
      -T 50 \
      --single_best_only \
      --no_refine_starts \
      -O transdecoder-out

  Genome plus GTF mode:
    taf-transdecoder \
      --genome genome.fa \
      --gtf transcripts.gtf \
      -O transdecoder-out

  Use DIAMOND homology support:
    taf-transdecoder \
      -t transcripts.fa \
      --blast_search_pep reviewed_proteins.fa \
      --blast_tool diamond \
      --blast_threads 8 \
      -O transdecoder-out

  Use BLAST+ instead of DIAMOND:
    taf-transdecoder \
      -t transcripts.fa \
      --blast_search_pep reviewed_proteins.fa \
      --blast_tool blastp \
      --blast_threads 8 \
      -O transdecoder-out

  Use Pfam/HMMER evidence:
    taf-transdecoder \
      -t transcripts.fa \
      --pfam-search-db Pfam-A.hmm \
      -O transdecoder-out

Packaged commands:
  TransDecoder, TransDecoder.LongOrfs, TransDecoder.Predict, common util/*.pl
  scripts, DIAMOND, BLAST+ makeblastdb/blastp, HMMER hmmsearch/hmmscan/hmmpress,
  ParaFly, ffindex tools, perl, python3, bash, gzip, grep, and wc.

Inputs:
  Transcript mode requires -t/--transcripts FASTA. Genome mode requires both
  --genome FASTA and --gtf GTF; the wrapper derives a cDNA FASTA in the output
  directory. Optional evidence inputs include a protein FASTA for
  --blast_search_pep and a pressed or unpressed HMM file for --pfam-search-db.

  Upstream TransDecoder accepts .gz transcript FASTA, but LongOrfs/Predict
  uncompress it to a basename-matched FASTA in the current working directory
  before continuing. To keep runs tidy, either provide an uncompressed FASTA or
  run from the directory where that temporary uncompressed FASTA is acceptable.

Outputs:
  TransDecoder writes into -O/--output_dir or the current directory if no output
  directory is supplied. Typical final outputs include:

    <transcripts>.transdecoder.pep
    <transcripts>.transdecoder.cds
    <transcripts>.transdecoder.gff3
    <transcripts>.transdecoder.bed
    <transcripts>.transdecoder_dir/

  Genome plus GTF mode also writes:

    <transcripts>.transdecoder.genome.gff3

  Homology runs additionally write files such as blastp.outfmt6 and
  pfam.domtblout inside the .transdecoder_dir working directory.

Platform:
  Native linux/amd64 and linux/arm64 container builds. The image is built from
  the upstream TransDecoder-v6.0.0 source tarball and does not require network
  access at runtime.

Boundaries:
  This app packages the TransDecoder command suite and its common optional
  homology/Pfam runtime dependencies. It does not bundle biological databases
  such as Swiss-Prot, NR, Pfam-A, or project-specific transcript/genome inputs;
  provide those files explicitly.

  The upstream util/PWM and util/misc directories include R plotting and
  exploratory helper scripts. Core ORF prediction does not require those plots,
  and this image does not promise a complete R/Bioconductor plotting runtime.
  Use --no_refine_starts for runs where start codon PWM refinement and its
  optional plot side effects are not desired.

  Smoke tests validate version/help surfaces, core transcript-mode prediction,
  explicit LongOrfs/Predict phase commands, DIAMOND/Pfam-assisted genome-mode
  prediction, and packaged external tools. They do not validate every genetic
  code, every homology database, or biological suitability for a specific
  annotation project.

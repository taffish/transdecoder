taf-transdecoder 7.0.0-r1 — predict coding ORFs in transcript sequences.

Run:
  taf-transdecoder --help                  This help
  taf-transdecoder -- --version            Upstream version
  taf-transdecoder -- --help               Upstream options
  taf-transdecoder -t transcripts.fa -O result
  taf-transdecoder --genome genome.fa --gtf genes.gtf -O genome_result

Choose a model only if appropriate for your input:
  taf-transdecoder -t transcripts.fa --preset mammal -O mammal_result
  Named presets: mammal, insect, plant, fungus, apicomplexan, ciliate,
  green_alga. They work offline. Match the genetic code; for ciliate use
  -G Tetrahymena. You may instead give --preset /path/to/a/complete/preset.
  For small or mostly partial datasets, consider a suitable preset before
  interpreting results. Without --preset the model is learned from the input.

Version 7 defaults:
  -m 50                      minimum ORF length in amino acids (v6: 100)
  --max_qvalue 0.05          target-decoy threshold without homology support
  --precise / --sensitive    alternatives to --max_qvalue: 0.01 / 0.2
  --retain_multiple_orfs     retain passing non-overlapping ORFs instead of
                             just the best per transcript
  Start refinement is deterministic; --no_refine_starts skips it.

Run the two phases separately (same FASTA and output directory):
  taf-transdecoder TransDecoder.LongOrfs -t transcripts.fa -O phased
  taf-transdecoder TransDecoder.Predict -t transcripts.fa -O phased
  taf-transdecoder TransDecoder.Predict -h
  Set --decoy_seed or --decoy_shuffles on Predict, not the top-level program.

Add optional evidence explicitly:
  taf-transdecoder -t transcripts.fa --blast_search_pep proteins.fa \
    --blast_tool diamond --blast_threads 4 -O homology
  taf-transdecoder -t transcripts.fa --pfam-search-db Pfam-A.hmm -O domains
  Protein input is FASTA (BLAST+ is available with --blast_tool blastp).
  A read-only Pfam HMM needs the matching .h3f, .h3i, .h3m and .h3p files.
  Without them upstream attempts to write beside the HMM. No automatic download.

Prepare/share optional evidence:
  taf-transdecoder transdecoder-resources list
  store="$HOME/.local/share/taffish/resources/transdecoder"
  mkdir -p -m 0755 "$store"                # a new store you own
  TAFFISH_TRANSDECODER_RESOURCE_INSTALL_ROOT="$store" taf-transdecoder \
    transdecoder-resources install --member pfam-example-v7 --dry-run
  Add --accept-license and either --local-file archive.gz or --allow-download.
  The included catalog entries are small examples, not production databases.
  For your selected release, use --catalog catalog.json --member MEMBER;
  see README for the descriptor and independent checksum requirements.
  An administrator can prepare the same layout once in the system root.
  To select a verified store explicitly:
    export TAFFISH_TRANSDECODER_RESOURCE_ROOT=/opt/taffish/resources/transdecoder
    taf-transdecoder transdecoder-resources verify
    taf-transdecoder -t transcripts.fa \
      --pfam-search-db /transdecoder-resources/pfam-example-v7/Pfam-A.hmm -O demo
  A discovered store is read-only; no resource is selected automatically.
  Set TAFFISH_TRANSDECODER_RESOURCE_AUTO_MOUNT=0 to disable discovery.

Backend selection and manual read-only mounts (when not using automatic mounts):
  export TAFFISH_TRANSDECODER_RESOURCE_AUTO_MOUNT=0
  Docker:    TAFFISH_CONTAINER_BACKEND=docker \
             TAFFISH_DOCKER_RUN_ARGS="-v $store:/transdecoder-resources:ro" taf-transdecoder transdecoder-resources verify
  Podman:    TAFFISH_CONTAINER_BACKEND=podman \
             TAFFISH_PODMAN_RUN_ARGS="-v $store:/transdecoder-resources:ro" taf-transdecoder transdecoder-resources verify
  Apptainer: TAFFISH_CONTAINER_BACKEND=apptainer \
             TAFFISH_APPTAINER_RUN_ARGS="--bind $store:/transdecoder-resources:ro" taf-transdecoder transdecoder-resources verify
  Apptainer needs native Linux. No display, port or GPU is needed.

Paths and outputs:
  Use a writable work directory and simple file names without shell characters.
  Upstream builds shell commands internally: wrapper quoting alone does not fix
  spaces. In a simply named working directory, make an alias for a spaced input:
    ln -s 'sample reads.fa' tx.fa
    taf-transdecoder -t tx.fa -O result
  Gzip input may unpack beside the current work; an existing same-name FASTA
  can be reused. Prefer plain FASTA and a fresh output per input/parameter set.
  Expect <input>.transdecoder.pep, .cds, .gff3 and .bed in -O. Genome mode adds
  .genome.gff3 and .genome.bed. The .transdecoder_dir holds checkpoints/models.
  Reuse a run directory only for a matching run; never mix v6/v7 checkpoints.

FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

ARG TRANSDECODER_VERSION=6.0.0
ARG TRANSDECODER_TAG=TransDecoder-v6.0.0
ARG TRANSDECODER_SHA256=53892ccedba4f8163adf4ffd0ceb2af1cf6685c6bae6f00491eeae74c3829799

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      bash \
      ca-certificates \
      curl \
      bzip2 \
      coreutils \
      diamond-aligner \
      diffutils \
      ffindex \
      file \
      findutils \
      gawk \
      grep \
      gzip \
      hmmer \
      make \
      ncbi-blast+ \
      parafly \
      perl \
      python3 \
      sed \
      tar \
      xz-utils \
      liburi-perl \
 && rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    curl -fsSL "https://github.com/TransDecoder/TransDecoder/archive/refs/tags/${TRANSDECODER_TAG}.tar.gz" -o /tmp/transdecoder.tar.gz; \
    echo "${TRANSDECODER_SHA256}  /tmp/transdecoder.tar.gz" | sha256sum -c -; \
    mkdir -p /opt/transdecoder; \
    tar -xzf /tmp/transdecoder.tar.gz -C /opt/transdecoder --strip-components=1; \
    rm -f /tmp/transdecoder.tar.gz; \
    mkdir -p /opt/transdecoder/util/bin; \
    ln -sf /usr/bin/ffindex_from_fasta /opt/transdecoder/util/bin/ffindex_from_fasta; \
    ln -sf /usr/bin/ffindex_apply_mpi /opt/transdecoder/util/bin/ffindex_apply_mpi; \
    sed -i 's#use lib ("$FindBin::RealBin/PerlLib");#use lib ("$FindBin::RealBin/../PerlLib");#' /opt/transdecoder/util/pfam_runner.pl; \
    sed -i 's#my $UTIL_DIR = "$FindBin::RealBin/util";#my $UTIL_DIR = "$FindBin::RealBin";#' /opt/transdecoder/util/pfam_runner.pl; \
    chmod -R a+rX /opt/transdecoder

ENV TRANSDECODER_HOME=/opt/transdecoder
ENV PERL5LIB=/opt/transdecoder/PerlLib
ENV PATH=/opt/transdecoder:/opt/transdecoder/util:/opt/transdecoder/util/bin:${PATH}
ENV LC_ALL=C.UTF-8

RUN set -eux; \
    TransDecoder --version | grep -Fx "TransDecoder ${TRANSDECODER_VERSION}" >/dev/null; \
    (TransDecoder --help 2>&1 || true) | grep -F "TransDecoder - full pipeline wrapper" >/dev/null; \
    (TransDecoder.LongOrfs -h 2>&1 || true) | grep -F "Transdecoder.LongOrfs" >/dev/null; \
    (TransDecoder.Predict -h 2>&1 || true) | grep -F "Transdecoder.LongOrfs" >/dev/null; \
    perl -MURI::Escape -e1; \
    diamond version 2>&1 | grep -F "diamond version" >/dev/null; \
    blastp -version 2>&1 | grep -F "blastp:" >/dev/null; \
    makeblastdb -version 2>&1 | grep -F "makeblastdb:" >/dev/null; \
    hmmsearch -h 2>&1 | grep -F "HMMER" >/dev/null; \
    hmmpress -h 2>&1 | grep -F "HMMER" >/dev/null; \
    hmmscan -h 2>&1 | grep -F "HMMER" >/dev/null; \
    ParaFly -h 2>&1 | grep -F "ParaFly" >/dev/null; \
    ffindex_from_fasta -h 2>&1 | grep -F "ffindex_from_fasta" >/dev/null; \
    pfam_runner.pl -h 2>&1 | grep -F "pfam_db" >/dev/null; \
    gtf_genome_to_cdna_fasta.pl 2>&1 | grep -F "usage:" >/dev/null; \
    fasta_prot_checker.pl 2>&1 | grep -F "usage:" >/dev/null

RUN set -eux; \
    tmp=/tmp/taf-transdecoder-build-smoke; \
    rm -rf "$tmp"; \
    mkdir -p "$tmp"; \
    gunzip -c /opt/transdecoder/sample_data/simple_transcriptome_target/Trinity.fasta.gz > "$tmp/Trinity.fasta"; \
    TransDecoder -t "$tmp/Trinity.fasta" -m 50 -T 50 --single_best_only --no_refine_starts -O "$tmp/out" > "$tmp/run.log" 2>&1; \
    test -s "$tmp/out/Trinity.fasta.transdecoder.pep"; \
    test -s "$tmp/out/Trinity.fasta.transdecoder.cds"; \
    test -s "$tmp/out/Trinity.fasta.transdecoder.gff3"; \
    fasta_prot_checker.pl "$tmp/out/Trinity.fasta.transdecoder.pep" > "$tmp/check.log" 2>&1; \
    rm -rf "$tmp"

WORKDIR /root

ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=transdecoder

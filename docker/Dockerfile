# The Ubuntu manifest and upstream source bytes are fixed for this release. Ubuntu
# archive packages can move: recheck the mirror, architecture and package index
# if a rebuild fails. Do not silently replace the verified upstream source.
FROM ubuntu:24.04@sha256:fe81560990fae86dc4743202b2cb4d3df98d0bcf949173cecef15ce1127ef852 AS runtime-deps
ARG DEBIAN_FRONTEND=noninteractive
RUN set -eu; \
    tries=0; until apt-get -o Acquire::Retries=3 update && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
        bash ca-certificates curl diamond-aligner ffindex gawk gzip hmmer liburi-perl ncbi-blast+ parafly perl python3; do \
        tries=$((tries+1)); test "$tries" -lt 3 || exit 1; sleep 2; done; \
    rm -rf /var/lib/apt/lists/*
FROM runtime-deps AS fetch
ARG TD_TAG=TransDecoder-v7.0.0
ARG TD_COMMIT=47cedc9ee71d92e6ca0be5f3e1243616309588ca
ARG TD_SHA256=f9448230f823395ebac7c70a728c79b48cebf14fdba7de7e58a4ac5c9c75a571
RUN set -eu; \
    curl -fLsS --retry 4 --retry-all-errors --connect-timeout 30 "https://codeload.github.com/TransDecoder/TransDecoder/tar.gz/refs/tags/${TD_TAG}" -o /tmp/transdecoder.tgz; \
    echo "${TD_SHA256}  /tmp/transdecoder.tgz" | sha256sum -c -; \
    mkdir -p /src /opt/transdecoder; tar xzf /tmp/transdecoder.tgz -C /src --strip-components=1; \
    cd /src; cp -a TransDecoder PerlLib util LICENSE.txt README.md Changelog.txt docs /opt/transdecoder/; \
    mkdir -p /opt/transdecoder/__testing; cp __testing/test_decoys.pl /opt/transdecoder/__testing/; \
    for path in sample_data/simple_transcriptome_target/Trinity.fasta.gz sample_data/cufflinks_example/mini_Pfam-A.hmm.gz sample_data/cufflinks_example/mini_sprot.db.pep.gz sample_data/cufflinks_example/test.genome.fasta.gz sample_data/cufflinks_example/transcripts.gtf.gz; do \
        cp --parents "$path" /opt/transdecoder/; done; \
    printf 'tag=%s\ncommit=%s\narchive_sha256=%s\n' "$TD_TAG" "$TD_COMMIT" "$TD_SHA256" > /opt/transdecoder/SOURCE; \
    find /opt/transdecoder -type d -exec chmod 0755 {} +; \
    chmod -R a+rX /opt/transdecoder; \
    mkdir -p /opt/transdecoder/util/util/bin; \
    for exe in ffindex_from_fasta ffindex_apply_mpi; do \
      ln -s "/usr/bin/$exe" "/opt/transdecoder/util/bin/$exe"; \
      ln -s "/usr/bin/$exe" "/opt/transdecoder/util/util/bin/$exe"; done
FROM runtime-deps
ARG BUILDARCH
ARG TARGETARCH
ENV LANG=C.UTF-8 LC_ALL=C.UTF-8 TAFFISH_ENV=TAFFISH TAFFISH_NAME=transdecoder TAFFISH_VERSION=7.0.0 TAFFISH_RELEASE=1
ENV TRANSDECODER_HOME=/opt/transdecoder PERL5LIB=/opt/transdecoder/PerlLib
ENV PATH=/opt/taffish/bin:/opt/transdecoder:/opt/transdecoder/util:/opt/transdecoder/util/bin:${PATH}
COPY --from=fetch /opt/transdecoder /opt/transdecoder
COPY --chmod=0755 docker/transdecoder-resources docker/transdecoder-smoke /opt/taffish/bin/
COPY --chmod=0644 src/resource_validation.py src/evidence_catalog.json /opt/taffish/bin/
RUN set -eu; chmod 0755 /opt /opt/taffish /opt/taffish/bin; \
    test -x /opt/transdecoder/TransDecoder; \
    if test -n "$BUILDARCH" && test "$BUILDARCH" = "$TARGETARCH"; then \
      actual=$(TransDecoder --version); test "$actual" = 'TransDecoder 7.0.0'; fi
WORKDIR /tmp

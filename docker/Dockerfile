ARG NGENOMESYN_VERSION=1.43
ARG NGENOMESYN_TAG_COMMIT=1a991c77aff59413fac8d89755d37c3520764bee
ARG MUMMER_VERSION=4.0.1
ARG MUMMER_SHA256=bc20ae2701a0b2e323e4e515b7cfa18a0f0cb34a4ff5844b289b2de0154e3d3e
ARG DEBIAN_MIRROR=http://deb.debian.org/debian
ARG DEBIAN_SECURITY_MIRROR=http://deb.debian.org/debian-security

FROM debian:12-slim AS builder

ARG NGENOMESYN_VERSION
ARG NGENOMESYN_TAG_COMMIT
ARG MUMMER_VERSION
ARG MUMMER_SHA256
ARG DEBIAN_MIRROR
ARG DEBIAN_SECURITY_MIRROR
ENV DEBIAN_FRONTEND=noninteractive

RUN set -eux; \
    sed -i \
      -e "s|http://deb.debian.org/debian-security|${DEBIAN_SECURITY_MIRROR}|g" \
      -e "s|http://deb.debian.org/debian|${DEBIAN_MIRROR}|g" \
      /etc/apt/sources.list.d/debian.sources; \
    for attempt in 1 2 3 4 5 6; do \
      if apt-get -o Acquire::Retries=3 update \
       && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
            ca-certificates \
            curl \
            g++ \
            gawk \
            git \
            make \
            perl; then \
        break; \
      fi; \
      if [ "$attempt" = "6" ]; then exit 1; fi; \
      sleep 5; \
    done; \
    apt-get clean; \
    rm -rf /var/lib/apt/lists/*

WORKDIR /tmp/build

RUN set -eux; \
    git clone --depth 1 --branch "v${NGENOMESYN_VERSION}" https://github.com/hewm2008/NGenomeSyn.git ngenomesyn; \
    cd ngenomesyn; \
    test "$(git rev-parse HEAD)" = "${NGENOMESYN_TAG_COMMIT}"; \
    rm -rf .git; \
    mkdir -p /opt/ngenomesyn; \
    cp -a . /opt/ngenomesyn/; \
    chmod -R a+rX /opt/ngenomesyn; \
    chmod 0755 /opt/ngenomesyn/bin/*; \
    sed -i \
      -e '/Para \[NoPng\]/{n;s/exit(1);/exit(0);/;}' \
      -e '/system (" \$convert/{n;s/exit(1);/exit(0);/;}' \
      /opt/ngenomesyn/bin/NGenomeSyn

RUN set -eux; \
    archive="mummer-${MUMMER_VERSION}.tar.gz"; \
    curl --fail --location --show-error --retry 5 --retry-delay 5 --retry-all-errors \
      -o "${archive}" \
      "https://github.com/mummer4/mummer/releases/download/v${MUMMER_VERSION}/${archive}"; \
    echo "${MUMMER_SHA256}  ${archive}" | sha256sum -c -; \
    tar -xzf "${archive}"; \
    cd "mummer-${MUMMER_VERSION}"; \
    ./configure --prefix=/opt/mummer; \
    make -j"$(nproc)"; \
    make install; \
    /opt/mummer/bin/nucmer -V | grep -F "${MUMMER_VERSION}" >/dev/null

FROM debian:12-slim

LABEL maintainer="taffish@163.com"

ARG NGENOMESYN_VERSION
ARG MUMMER_VERSION
ARG DEBIAN_MIRROR
ARG DEBIAN_SECURITY_MIRROR
ENV DEBIAN_FRONTEND=noninteractive

COPY --from=builder /opt/ngenomesyn /opt/ngenomesyn
COPY --from=builder /opt/mummer /opt/mummer

RUN set -eux; \
    sed -i \
      -e "s|http://deb.debian.org/debian-security|${DEBIAN_SECURITY_MIRROR}|g" \
      -e "s|http://deb.debian.org/debian|${DEBIAN_MIRROR}|g" \
      /etc/apt/sources.list.d/debian.sources; \
    for attempt in 1 2 3 4 5 6; do \
      if apt-get -o Acquire::Retries=3 update \
       && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
            bash \
            ca-certificates \
            coreutils \
            fonts-dejavu-core \
            gawk \
            gzip \
            imagemagick \
            libstdc++6 \
            libsvg-perl \
            libswitch-perl \
            librsvg2-bin \
            minimap2 \
            perl \
            sed \
            zlib1g; then \
        break; \
      fi; \
      if [ "$attempt" = "6" ]; then exit 1; fi; \
      sleep 5; \
    done; \
    apt-get clean; \
    rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    ln -sf /opt/ngenomesyn/bin/NGenomeSyn /usr/local/bin/NGenomeSyn; \
    ln -sf /opt/ngenomesyn/bin/GetTwoGenomeSyn.pl /usr/local/bin/GetTwoGenomeSyn.pl; \
    ln -sf /opt/ngenomesyn/bin/GetTwoGenomeSyn.pl /usr/local/bin/GetTwoGenomeSyn

ENV NGENOMESYN_HOME=/opt/ngenomesyn
ENV MUMMER_HOME=/opt/mummer
ENV PATH=/opt/ngenomesyn/bin:/opt/mummer/bin:${PATH}

RUN set -eux; \
    command -v NGenomeSyn >/dev/null; \
    command -v GetTwoGenomeSyn.pl >/dev/null; \
    command -v GetTwoGenomeSyn >/dev/null; \
    command -v perl >/dev/null; \
    command -v convert >/dev/null; \
    command -v rsvg-convert >/dev/null; \
    command -v minimap2 >/dev/null; \
    command -v nucmer >/dev/null; \
    command -v delta-filter >/dev/null; \
    command -v show-coords >/dev/null; \
    command -v gzip >/dev/null; \
    NGenomeSyn -help 2>&1 | grep -F "Version:${NGENOMESYN_VERSION}" >/dev/null; \
    GetTwoGenomeSyn -help 2>&1 | grep -F "Version:${NGENOMESYN_VERSION}" >/dev/null; \
    perl -MSVG -MSwitch -e 1; \
    convert -version | grep -F "ImageMagick" >/dev/null; \
    rsvg-convert --version >/dev/null; \
    minimap2 --version >/dev/null; \
    nucmer -V | grep -F "${MUMMER_VERSION}" >/dev/null; \
    mkdir -p /tmp/ngenomesyn-check; \
    cd /tmp/ngenomesyn-check; \
    printf 'chr1\t1\t1000\nchr2\t1\t800\n' > a.len; \
    printf 'chrA\t1\t900\nchrB\t1\t700\n' > b.len; \
    printf 'chr1\t100\t350\tchrA\t120\t360\tfill=#66c2a5\nchr2\t80\t260\tchrB\t90\t240\tfill=#fc8d62\n' > ab.link; \
    printf 'SetParaFor = global\nGenomeInfoFile1=a.len\nGenomeInfoFile2=b.len\nLinkFileRef1VsRef2=ab.link\nSetParaFor = Genome1\nGenomeName=A\nSetParaFor = Genome2\nGenomeName=B\n' > in.conf; \
    NGenomeSyn -InConf in.conf -OutPut out >/tmp/ngenomesyn-check.log 2>&1; \
    test -s out.svg; \
    test -s out.png; \
    grep -F "<svg" out.svg >/dev/null; \
    printf 'q1\t1000\t10\t120\t+\tt1\t2000\t20\t130\t110\t110\t60\n' > toy.paf; \
    GetTwoGenomeSyn Paf2Link toy.paf 50 toy.link; \
    grep -F "q1" toy.link >/dev/null; \
    rm -rf /tmp/ngenomesyn-check /tmp/ngenomesyn-check.log

WORKDIR /root

ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=ngenomesyn

ARG BASE=debian:12-slim@sha256:3783cc01769c7b2b1b83a5c5ad96c815348e28ed7da68e2e3687004faa906251
FROM ${BASE} AS builder
ARG NGENOMESYN_VERSION=1.50B
ARG NGENOMESYN_SHA256=10879a709f70b9d8acd81b37de73a7620b87c06b5fb9e0d8d1f19cd272146e97
ARG MUMMER_VERSION=4.0.1
ARG MUMMER_SHA256=bc20ae2701a0b2e323e4e515b7cfa18a0f0cb34a4ff5844b289b2de0154e3d3e
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get -o Acquire::Retries=3 update && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
    ca-certificates curl g++ gawk make perl python3-venv && rm -rf /var/lib/apt/lists/*
WORKDIR /tmp/build
COPY docker/requirements-gui.txt docker/patch-upstream.py ./
RUN set -eux; \
    curl -fL --retry 5 --retry-all-errors "https://codeload.github.com/hewm2008/NGenomeSyn/tar.gz/refs/tags/v${NGENOMESYN_VERSION}" -o ngs.tar.gz; \
    echo "${NGENOMESYN_SHA256}  ngs.tar.gz" | sha256sum -c -; \
    mkdir /opt/ngenomesyn; tar -xzf ngs.tar.gz --strip-components=1 -C /opt/ngenomesyn; \
    python3 patch-upstream.py /opt/ngenomesyn; \
    chmod -R a+rX /opt/ngenomesyn; chmod 0755 /opt/ngenomesyn/bin/NGenomeSyn /opt/ngenomesyn/bin/GetTwoGenomeSyn.pl; \
    printf '%s\n' "upstream=v${NGENOMESYN_VERSION}" 'commit=43a4cb3d206ff9e9b96c2144dba327ee06dff39b' "archive_sha256=${NGENOMESYN_SHA256}" > /opt/ngenomesyn/TAFFISH-SOURCE.txt
RUN set -eux; \
    curl -fL --retry 5 --retry-all-errors "https://github.com/mummer4/mummer/releases/download/v${MUMMER_VERSION}/mummer-${MUMMER_VERSION}.tar.gz" -o mummer.tar.gz; \
    echo "${MUMMER_SHA256}  mummer.tar.gz" | sha256sum -c -; \
    tar -xzf mummer.tar.gz; cd "mummer-${MUMMER_VERSION}"; \
    ./configure --prefix=/opt/mummer; make -j2; make install; \
    rm -rf /opt/mummer/include /opt/mummer/share/man /opt/mummer/lib/pkgconfig; \
    find /opt/mummer -type f \( -name '*.a' -o -name '*.la' \) -delete
RUN python3 -m venv /opt/gui && /opt/gui/bin/pip install --no-cache-dir --require-hashes -r requirements-gui.txt \
    && /opt/gui/bin/pip freeze > /opt/gui/installed-packages.txt \
    && rm -rf /opt/gui/lib/python3.11/site-packages/PySide6/include \
       /opt/gui/lib/python3.11/site-packages/PySide6/typesystems \
       /opt/gui/lib/python3.11/site-packages/PySide6/glue \
       /opt/gui/lib/python3.11/site-packages/PySide6/Qt/metatypes \
    && rm -f /opt/gui/lib/python3.11/site-packages/PySide6/lupdate \
       /opt/gui/lib/python3.11/site-packages/PySide6/linguist \
       /opt/gui/lib/python3.11/site-packages/PySide6/assistant \
       /opt/gui/lib/python3.11/site-packages/PySide6/qmlformat \
       /opt/gui/lib/python3.11/site-packages/PySide6/qmlls \
    && find /opt/gui -type d -name __pycache__ -prune -exec rm -rf '{}' +

FROM ${BASE}
LABEL maintainer="taffish@163.com"
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get -o Acquire::Retries=3 update && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
    bash ca-certificates coreutils curl gawk gzip imagemagick librsvg2-bin libsvg-perl libswitch-perl \
    libstdc++6 libgomp1 zlib1g minimap2 perl sed debianutils gnuplot-nox \
    python3 libegl1 libopengl0 libgl1 libdbus-1-3 libxkbcommon-x11-0 \
    libxcb-cursor0 libxcb-icccm4 libxcb-keysyms1 libxcb-shape0 libxcb-xinerama0 \
    libxcb-randr0 libxcb-render-util0 libxcb-xfixes0 libxcb-sync1 \
    xvfb x11-utils openbox x11vnc novnc python3-websockify xdotool dbus-x11 \
    fonts-dejavu-core fonts-wqy-zenhei mupdf xdg-utils \
    && apt-get clean && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*
COPY --from=builder /opt/ngenomesyn /opt/ngenomesyn
COPY --from=builder /opt/mummer /opt/mummer
COPY docker/licenses /opt/mummer/licenses
COPY --from=builder /opt/gui /opt/gui
COPY docker/ngenomesyn-gui docker/ngenomesyn-smoke /usr/local/bin/
COPY docker/ngenomesyn-desktop.py docker/rfb-probe.py docker/gui-test.py /usr/local/libexec/ngenomesyn/
COPY docker/fixtures /usr/share/ngenomesyn-testdata/
COPY docker/mimeapps.list /etc/xdg/mimeapps.list
ENV NGENOMESYN_HOME=/opt/ngenomesyn MUMMER_HOME=/opt/mummer
ENV PATH=/opt/gui/bin:/opt/ngenomesyn/bin:/opt/mummer/bin:${PATH}
ENV PYTHONDONTWRITEBYTECODE=1 QT_X11_NO_MITSHM=1 LIBGL_ALWAYS_SOFTWARE=1
RUN ln -s GetTwoGenomeSyn.pl /opt/ngenomesyn/bin/GetTwoGenomeSyn \
    && chmod 0755 /usr/local/bin/ngenomesyn-gui /usr/local/bin/ngenomesyn-smoke \
    && dpkg-query -W > /opt/ngenomesyn/TAFFISH-DEBIAN-PACKAGES.txt \
    && ngenomesyn-smoke identity && ngenomesyn-smoke imports \
    && ngenomesyn-gui --help >/dev/null
WORKDIR /tmp
ENV TAFFISH_ENV=TAFFISH TAFFISH_NAME=ngenomesyn

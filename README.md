# taf-ngenomesyn

TAFFISH wrapper for [NGenomeSyn](https://github.com/hewm2008/NGenomeSyn), an
easy-to-use toolkit for drawing publication-ready syntenic relationships across
multiple genomes.

This repository packages upstream NGenomeSyn `v1.43` as a TAFFISH tool app. The
default command is `NGenomeSyn`; the same image also exposes the upstream
`GetTwoGenomeSyn.pl` helper, its `GetTwoGenomeSyn` alias, Minimap2, and MUMmer4
commands used by the helper's pairwise link-preparation workflow.

## Installation

Install from the public TAFFISH Hub index:

```sh
taf update
taf install ngenomesyn
```

Install the exact release:

```sh
taf install ngenomesyn 1.43-r1
```

For local testing before the app is published to the public index:

```sh
taf install --from .
```

## Usage

Show TAFFISH app help:

```sh
taf-ngenomesyn --help
```

Show the TAFFISH package version:

```sh
taf-ngenomesyn --version
```

Show upstream `NGenomeSyn` help:

```sh
taf-ngenomesyn -help
taf-ngenomesyn NGenomeSyn -help
```

Draw a synteny figure from an NGenomeSyn configuration:

```sh
taf-ngenomesyn -InConf in.conf -OutPut out
taf-ngenomesyn NGenomeSyn -InConf in.conf -OutPut out.svg
```

`NGenomeSyn` writes `out.svg` and, when ImageMagick conversion succeeds,
`out.png`. Use the upstream `-NoPng` option or `NoPng=1` in the global config
when only SVG output is wanted.

Convert existing alignment outputs to NGenomeSyn link files:

```sh
taf-ngenomesyn GetTwoGenomeSyn Paf2Link alignments.paf 5000 links.tsv
taf-ngenomesyn GetTwoGenomeSyn Coords2Link alignments.coords 5000 links.tsv
taf-ngenomesyn GetTwoGenomeSyn Syri2Link syri.out 5000 links.tsv
```

Run the pairwise helper from two FASTA files:

```sh
taf-ngenomesyn GetTwoGenomeSyn \
  -InGenomeA refA.fa \
  -InGenomeB refB.fa \
  -OutPrefix pair \
  -MappingBin minimap2 \
  -NumThreads 4
```

Because this is a command-mode TAFFISH tool, the first non-option argument is
the in-container command. For the default `NGenomeSyn` command, option-leading
calls such as `taf-ngenomesyn -InConf in.conf -OutPut out` are forwarded to the
default command. For helper commands, name the helper explicitly.

## Minimal Config

NGenomeSyn configuration files reference genome length files and link files:

```text
SetParaFor = global
GenomeInfoFile1=genomeA.len
GenomeInfoFile2=genomeB.len
LinkFileRef1VsRef2=links.tsv

SetParaFor = Genome1
GenomeName=GenomeA

SetParaFor = Genome2
GenomeName=GenomeB
```

Genome length rows use `chromosome start end`. Link rows use
`chrA startA endA chrB startB endB`, with optional style attributes such as
`fill=#66c2a5` or `stroke-opacity=0.7` after the six required columns.

Relative paths in config files are resolved from the current working directory
inside the container, so keep input and output files under the directory where
you run `taf-ngenomesyn`, or use absolute paths visible to the container
backend.

## Package

```text
name: ngenomesyn
command: taf-ngenomesyn
version: 1.43-r1
kind: tool
image: ghcr.io/taffish/ngenomesyn:1.43-r1
```

## Container

The container image is built from `docker/Dockerfile`. It starts from
`debian:12-slim`, checks out upstream NGenomeSyn tag `v1.43`, verifies the
expected tag commit, installs the upstream distribution under
`/opt/ngenomesyn`, and builds MUMmer `4.0.1` under `/opt/mummer`.

The image includes these user-facing commands:

```text
NGenomeSyn
GetTwoGenomeSyn.pl
GetTwoGenomeSyn
minimap2
nucmer
delta-filter
show-coords
convert
rsvg-convert
```

Runtime support includes Perl, the Perl `SVG` and `Switch` modules, ImageMagick,
librsvg, gzip, Minimap2, and MUMmer4. Minimap2 and MUMmer4 are included because
`GetTwoGenomeSyn.pl` can generate pairwise links by shelling out to those
alignment tools.

The image is built and validated for:

```text
linux/amd64
linux/arm64
```

The full upstream NGenomeSyn distribution, including manuals and examples, is
kept under `/opt/ngenomesyn`. The TAFFISH app does not bundle MCScanX, SyRI, or
other optional upstream data-preparation tools; use their TAFFISH apps or
external installations and pass the resulting PAF, coords, SyRI, MCScanX, or
custom link tables to NGenomeSyn.

Upstream NGenomeSyn `v1.43` exits with status 1 after successful SVG-only and
SVG-to-PNG output paths. The image applies a minimal exit-status patch so
successful render paths return 0. Error paths and user-facing command behavior
are otherwise left as upstream.

The TAFFISH metadata declares a Docker smoke check:

```text
exist: NGenomeSyn, GetTwoGenomeSyn.pl, GetTwoGenomeSyn, perl, convert,
       rsvg-convert, minimap2, nucmer, delta-filter, show-coords, gzip
test:  upstream help reports Version:1.43 and required Perl modules load
test:  a tiny two-genome config produces non-empty SVG and PNG outputs
test:  GetTwoGenomeSyn Paf2Link converts a tiny PAF file into a link file
test:  ImageMagick, librsvg, Minimap2, and MUMmer4 runtime commands start
```

During TAFFISH Hub indexing, this smoke metadata verifies that the published
image exposes the expected command surface, renders a minimal local figure, and
can run representative helper conversion logic. The checks are intentionally
small and deterministic; they do not validate scientific correctness for
production synteny analyses.

Each smoke command is self-contained because the public index runs every
`[smoke].test` entry in a fresh temporary container. No smoke entry depends on
files created by an earlier entry.

## Upstream

- Project: NGenomeSyn
- Source: <https://github.com/hewm2008/NGenomeSyn>
- Packaged tag: <https://github.com/hewm2008/NGenomeSyn/releases/tag/v1.43>
- Upstream license: MIT
- Citation: He et al. 2023, doi:10.1093/bioinformatics/btad121, PMID:36883694

## Maintainer Notes

Useful checks before publishing:

```sh
taf check
taf compile -InConf in.conf -OutPut out
taf publish --release --dry-run
docker build -t ghcr.io/taffish/ngenomesyn:1.43-r1 -f docker/Dockerfile .
docker build --platform linux/amd64 -t ghcr.io/taffish/ngenomesyn:1.43-r1-amd64-test -f docker/Dockerfile .
docker build --platform linux/arm64 -t ghcr.io/taffish/ngenomesyn:1.43-r1-arm64-test -f docker/Dockerfile .
docker run --rm ghcr.io/taffish/ngenomesyn:1.43-r1 NGenomeSyn -help
docker run --rm ghcr.io/taffish/ngenomesyn:1.43-r1 GetTwoGenomeSyn -help
```

The repository wrapper files are licensed under Apache-2.0. Upstream NGenomeSyn
is distributed under its own upstream license.

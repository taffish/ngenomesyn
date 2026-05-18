taf-ngenomesyn 1.43-r1

TAFFISH wrapper for NGenomeSyn, an easy-to-use toolkit for drawing
publication-ready syntenic relationships across multiple genomes.

Usage:
  taf-ngenomesyn [TAF-APP-OPTION]
  taf-ngenomesyn [NGENOMESYN-OPTION] [NGENOMESYN-ARGS...]
  taf-ngenomesyn [COMMAND] [ARGS...]

TAF app options:
  -h, --help       Show this help text
  -v, --version    Show package and command version
  --compile        Print generated shell code instead of running it
  --               Stop parsing TAFFISH wrapper options

Wrapper-aware calls:
  taf-ngenomesyn -help
  taf-ngenomesyn -InConf in.conf -OutPut out

Upstream commands:
  taf-ngenomesyn NGenomeSyn -help
  taf-ngenomesyn NGenomeSyn -InConf in.conf -OutPut out
  taf-ngenomesyn GetTwoGenomeSyn -help
  taf-ngenomesyn GetTwoGenomeSyn Paf2Link in.paf 5000 links.tsv
  taf-ngenomesyn GetTwoGenomeSyn Coords2Link in.coords 5000 links.tsv
  taf-ngenomesyn GetTwoGenomeSyn Syri2Link syri.out 5000 links.tsv
  taf-ngenomesyn minimap2 --version
  taf-ngenomesyn nucmer -V

Recommended examples:
  taf-ngenomesyn -InConf in.conf -OutPut out
  taf-ngenomesyn -InConf in.conf -OutPut out.svg -NoPng
  taf-ngenomesyn GetTwoGenomeSyn Paf2Link alignments.paf 5000 links.tsv
  taf-ngenomesyn GetTwoGenomeSyn -InGenomeA refA.fa -InGenomeB refB.fa -OutPrefix pair -MappingBin minimap2 -NumThreads 4

Core NGenomeSyn config keys:
  SetParaFor = global
  GenomeInfoFile1=genomeA.len
  GenomeInfoFile2=genomeB.len
  LinkFileRef1VsRef2=links.tsv

Input formats:
  genome length rows: chromosome start end
  link rows:          chrA startA endA chrB startB endB [style=value ...]

Outputs:
  OUT.svg             SVG plot
  OUT.png             PNG plot when convert succeeds

Bundled upstream distribution:
  /opt/ngenomesyn

Bundled helper runtime:
  Perl SVG and Switch modules
  ImageMagick convert
  librsvg rsvg-convert
  Minimap2
  MUMmer4 nucmer, delta-filter, show-coords
  gzip

Notes:
  - taf-ngenomesyn --help and taf-ngenomesyn --version are handled by the
    TAFFISH command wrapper. Use taf-ngenomesyn -help or taf-ngenomesyn
    NGenomeSyn -help for upstream NGenomeSyn help.
  - Option-leading calls are forwarded to the default NGenomeSyn command, so
    taf-ngenomesyn -InConf in.conf -OutPut out is the concise normal form.
  - For helper commands, name the helper explicitly, such as
    taf-ngenomesyn GetTwoGenomeSyn Paf2Link alignments.paf 5000 links.tsv.
  - NGenomeSyn configuration files often use relative paths. Keep input files
    under the current working directory, or use absolute paths visible inside
    the container backend.
  - NGenomeSyn writes SVG and PNG by default. Use -NoPng or NoPng=1 in the
    global config when only SVG output is wanted.
  - The image bundles Minimap2 and MUMmer4 for GetTwoGenomeSyn.pl. It does not
    bundle MCScanX, SyRI, or other optional upstream preparation tools.
  - Upstream v1.43 returns status 1 after successful render paths; this image
    applies a minimal exit-status patch so completed SVG/PNG writes return 0.

Container:
  image: ghcr.io/taffish/ngenomesyn:1.43-r1
  supported backends: apptainer, podman, docker
  supported platforms: linux/amd64, linux/arm64

Upstream:
  project: NGenomeSyn
  source: https://github.com/hewm2008/NGenomeSyn
  release: https://github.com/hewm2008/NGenomeSyn/releases/tag/v1.43
  citation: He et al. 2023, doi:10.1093/bioinformatics/btad121

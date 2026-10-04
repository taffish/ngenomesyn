ngenomesyn 1.50-r1

Purpose:
  Draw genome synteny from chromosome lengths and links, or edit the figure
  interactively with the official NGenomeSyn desktop in your browser.

Usage:
  taf-ngenomesyn -InConf in.conf -OutPut figure
  taf-ngenomesyn -InConf in.conf -OutPut figure -NoPng
  taf-ngenomesyn NGenomeSyn -help
  taf-ngenomesyn GetTwoGenomeSyn -help
  taf-ngenomesyn ngenomesyn-gui --help

Prepare links:
  taf-ngenomesyn GetTwoGenomeSyn Paf2Link alignments.paf 5000 links.tsv
  taf-ngenomesyn GetTwoGenomeSyn Coords2Link alignments.coords 5000 links.tsv
  taf-ngenomesyn GetTwoGenomeSyn -InGenomeA A.fa -InGenomeB B.fa \
    -OutPrefix pair -MappingBin minimap2 -NumThreads 4
  Use -MappingBin mummer for the bundled MUMmer4 route.
  For small genomes, set -MinLenA/-MinLenB below their chromosome lengths.

Inputs and outputs:
  in.conf names genome length files (chromosome start end) and link files
  (chrA startA endA chrB startB endB, optional style fields).
  CLI relative paths are relative to your current working directory.
  Outputs: figure.svg and figure.png; -NoPng creates only SVG.
  GUI: open a config, choose output directory, Run, then export SVG/PNG/PDF.
  Keep input and output paths under your mounted working directory.

GUI with Docker:
  TAFFISH_CONTAINER_BACKEND=docker \
  TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:8765:5800" \
    taf-ngenomesyn ngenomesyn-gui --conf in.conf --outdir results --host-port 8765

GUI with Podman:
  TAFFISH_CONTAINER_BACKEND=podman \
  TAFFISH_PODMAN_RUN_ARGS="-p 127.0.0.1:8765:5800" \
    taf-ngenomesyn ngenomesyn-gui --conf in.conf --outdir results --host-port 8765

GUI with Apptainer (native Linux):
  TAFFISH_CONTAINER_BACKEND=apptainer \
    taf-ngenomesyn ngenomesyn-gui --conf in.conf --outdir results \
      --bind-address 127.0.0.1 --port 8765 --host-port 8765
  No port mapping: Apptainer shares host networking.
  If another session uses the ports/display, select unused --vnc-port 5902,
  --display :2 and --port; never delete someone else's X lock/socket.

GUI tasks and stopping:
  Wait for "ngenomesyn-gui: ready", then open the printed host URL.
  Omit --conf to start with an empty project. --geometry 1440x900 sets desktop
  size (minimum 1200x768); smaller browsers can use resize=scale. Browser
  scaling does not change the virtual desktop or application layout.
  Ctrl-C stops all session components; logs are in the printed private /tmp
  directory (ephemeral in Docker/Podman). Save figures/configs to --outdir.
  Sessions use fresh preferences/cache; saved configs and figures persist.
  SSH access: ssh -N -L 8765:127.0.0.1:8765 user@server
  Open http://127.0.0.1:8765/vnc.html?autoconnect=1&resize=scale locally.
  There is no password or TLS. Bind host access to loopback; use SSH remotely.

Immediate notes:
  Wrapper arguments containing spaces may require literal inner quotes:
    taf-ngenomesyn ngenomesyn-gui --outdir '"results with spaces"'
  Use simple paths for the upstream pairwise/gzip shell helpers.
  PNG failure is reported as nonzero; inspect SVG and logs if conversion fails.
  No reference/model download is required. Supply your own scientifically
  appropriate genomes and alignments. No GPU is required.
  Upstream preparation formats do not imply bundled SyRI or MCScanX executables.

Wrapper options:
  taf-ngenomesyn --help       This task-oriented manual.
  taf-ngenomesyn --version    Package identity (not a separate engine flag).
  taf-ngenomesyn --compile    Generated shell.
  taf-ngenomesyn -- -help     Forward option-leading help to NGenomeSyn.

More help:
  taf-ngenomesyn ngenomesyn-gui --help
  https://github.com/taffish/ngenomesyn

ngenomesyn 1.50B-r1

Purpose:
  Draw synteny figures from a config and local tables on the command line,
  or open the NGenomeSyn desktop in a browser to edit, preview and export.

Quick start: draw a figure
  taf-ngenomesyn -InConf in.conf -OutPut figure
  taf-ngenomesyn -InConf in.conf -OutPut figure -NoPng
  in.conf names length tables (chromosome start end) and link tables
  (chrA startA endA chrB startB endB). Supply all files in the mounted tree.
  CLI paths are relative to the working directory; the desktop resolves
  references from the config directory. No database download is needed.
  Look for figure.svg and figure.png. Use -NoPng for SVG alone. A NoPng
  setting in the config can also suppress PNG. Check the new files.

Prepare links:
  taf-ngenomesyn GetTwoGenomeSyn Paf2Link alignments.paf 5000 links.tsv
  taf-ngenomesyn GetTwoGenomeSyn Coords2Link alignments.coords 5000 links.tsv
  taf-ngenomesyn GetTwoGenomeSyn Syri2Link syri.out 5000 links.tsv
  The third argument after GetTwoGenomeSyn is a length cutoff in bases.
  Use - instead of links.tsv for stdout. Filtering may leave an empty table.
  To prepare links from FASTA, use simple, trusted filenames and a new prefix:
  taf-ngenomesyn GetTwoGenomeSyn -InGenomeA A.fa -InGenomeB B.fa \
    -OutPrefix pair -MappingBin minimap2 -NumThreads 4
  Use -MappingBin mummer for MUMmer. Set -MinLenA and -MinLenB below
  the sequence lengths for small inputs. Check pair.link and pair.conf.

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
  Use unused ports and display; add --vnc-port 5902 --display :2 if needed.

Open and stop:
  Wait for "ngenomesyn-gui: ready", then open the printed URL:
  http://127.0.0.1:8765/vnc.html?autoconnect=1&resize=scale
  No password or TLS. Keep access on loopback. For a remote host use:
  ssh -N -L 8765:127.0.0.1:8765 user@server
  Omit --conf for a blank project. Choose a fresh output directory:
  loading a config runs the plot and can replace or remove previous files.
  Edit, run and export SVG/PNG/PDF. Save your project before Ctrl-C.
  For a smaller desktop try --geometry 1200x768. Closing the browser tab
  does not stop the session. See the printed log path if startup fails.

Immediate notes:
  Use trusted configs and simple paths for mapping or compressed plot inputs.
  Keep outputs separate from inputs. For spaces, pass literal inner quotes:
  taf-ngenomesyn -InConf in.conf -OutPut '"plot with space"' -NoPng

More help:
  taf-ngenomesyn NGenomeSyn -help
  taf-ngenomesyn GetTwoGenomeSyn -help
  taf-ngenomesyn ngenomesyn-gui --help
  https://github.com/taffish/ngenomesyn

Wrapper options:
  taf-ngenomesyn --help       Show this manual.
  taf-ngenomesyn --version    Show the package version.
  taf-ngenomesyn --compile    Print the generated shell.
  taf-ngenomesyn -- -help     Forward help to NGenomeSyn (exits 1).

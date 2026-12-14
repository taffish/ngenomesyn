# ngenomesyn

Draw synteny figures from local tables, or edit the same project in a browser desktop.

Package identity:

- name: `ngenomesyn`; command: `taf-ngenomesyn`; kind: `tool`
- version: `1.50B-r1`; packaging license: Apache-2.0
- upstream: [NGenomeSyn v1.50B](https://github.com/hewm2008/NGenomeSyn/releases/tag/v1.50B), MIT

## What This App Packages

The NGenomeSyn synteny plotting CLI, pairwise-link helper and official v1.50B
PySide6 desktop, including the View menu theme choices. The default command remains the upstream Perl CLI.
`ngenomesyn-gui` provides only container session/display, optional initial
config, output directory, readiness, and cleanup; it does not replace the
upstream editor or scientific plotting logic.

## Scope

Supports multi-genome SVG/PNG plots, PAF/MUMmer/SyRI-format link conversion,
Minimap2/MUMmer pairwise preparation, the official parameter/configuration
editor, SVG preview and PNG/PDF export. Bundled official examples and manuals
remain available under `/opt/ngenomesyn`.

Does not bundle SyRI/MCScanX executables, a general web browser, LibreOffice,
GPU computation, shared accounts, authentication, or a public desktop service.
The GUI's external web links should be opened on your host; bundled PDF manuals
can be viewed with MuPDF. DOCX editing requires a host office application.

## Container Contents

- Upstream v1.50B commit `43a4cb3d206ff9e9b96c2144dba327ee06dff39b`.
- Source tar SHA256 `10879a709f70b9d8acd81b37de73a7620b87c06b5fb9e0d8d1f19cd272146e97`.
- Debian 12, Perl SVG/Switch, ImageMagick, librsvg, Minimap2, MUMmer 4.0.1,
  gnuplot, gzip and ordinary shell utilities.
- PySide6-Essentials/shiboken6 6.7.3, hash-locked native wheels; no Qt Addons.
  Xvfb, Openbox, x11vnc, noVNC/websockify, CJK fonts and MuPDF.
- `TAFFISH-SOURCE.txt`, Debian package inventory and GUI pip inventory in image.
- GUI-only `QT_XCB_NO_XI2=1` uses X11 core mouse events for x11vnc compatibility;
  upstream menus, actions, animations and scientific code are unchanged.

### Local I/O changes

[The patch script](docker/patch-upstream.py) checks the two original Perl files
before changing them. The upstream coordinate, filtering and drawing routines
are unchanged.

- As in the previous package, successful draws return 0. The PNG converter
  receives separate arguments and a conversion failure returns nonzero.
- Paf2Link, Coords2Link and Syri2Link now check opening, reading, decompression,
  writes and close. Named output is staged beside its destination, then renamed
  only after success. This can replace the **entire file**, including its inode
  and permissions (the new file is private). A valid empty table also replaces
  the old file. Symlink and non-regular destinations are rejected except for the
  explicit stdout spelling. An interrupted stream may contain incomplete rows.
- A missing required length or link table now fails instead of reporting success.
- Only a literal final `.svg` counts as the suffix. `mapsvg` produces
  `mapsvg.svg`; it no longer overwrites `ma.svg`.

## Usage

Run these commands from a mounted project directory. For a small worked
example, use the files in [docker/fixtures](docker/fixtures) together.
Choose fresh names for each run.

```sh
taf-ngenomesyn -InConf in.conf -OutPut figure
taf-ngenomesyn -InConf in.conf -OutPut vector -NoPng
taf-ngenomesyn GetTwoGenomeSyn Paf2Link alignments.paf 5000 links.tsv
taf-ngenomesyn GetTwoGenomeSyn Coords2Link alignments.coords 5000 coords.tsv
taf-ngenomesyn GetTwoGenomeSyn Syri2Link syri.out 5000 syri.tsv
taf-ngenomesyn GetTwoGenomeSyn -InGenomeA A.fa -InGenomeB B.fa \
  -OutPrefix pair -MappingBin minimap2 -NumThreads 4
taf-ngenomesyn ngenomesyn-gui --help
```

Use the GUI to open/edit a config, select output, run, inspect the SVG preview,
then export PNG/PDF. Passing `--conf` loads and runs it automatically; relative
input paths are resolved against the config's directory. The CLI instead
resolves relative paths against its working directory.

## Backend Usage and Capability Matrix

| Capability | Docker | Podman | Apptainer |
| --- | --- | --- | --- |
| CLI | `TAFFISH_CONTAINER_BACKEND=docker taf-ngenomesyn -InConf in.conf -OutPut figure` | `TAFFISH_CONTAINER_BACKEND=podman taf-ngenomesyn -InConf in.conf -OutPut figure` | `TAFFISH_CONTAINER_BACKEND=apptainer taf-ngenomesyn -InConf in.conf -OutPut figure` |
| GUI networking | Optional loopback port mapping below | Optional loopback port mapping below | Native Linux, host network; bind loopback directly |
| Persistent results | Current working directory bind | Current working directory bind | Working directory bind; image remains read-only |

```sh
TAFFISH_CONTAINER_BACKEND=docker \
TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:8765:5800" \
  taf-ngenomesyn ngenomesyn-gui --conf in.conf --outdir results --host-port 8765

TAFFISH_CONTAINER_BACKEND=podman \
TAFFISH_PODMAN_RUN_ARGS="-p 127.0.0.1:8765:5800" \
  taf-ngenomesyn ngenomesyn-gui --conf in.conf --outdir results --host-port 8765

TAFFISH_CONTAINER_BACKEND=apptainer \
  taf-ngenomesyn ngenomesyn-gui --conf in.conf --outdir results \
    --bind-address 127.0.0.1 --port 8765 --host-port 8765
```

Omit `--conf in.conf` to start with a blank project. Wait for
`ngenomesyn-gui: ready`, then open
`http://127.0.0.1:8765/vnc.html?autoconnect=1&resize=scale`.
Closing a browser tab disconnects the viewer, not the session. Save before Ctrl-C.

Docker/Podman `--init` is app-intrinsic and already encoded in the manifest's
source entry. Port mapping remains a user/site choice. On Apptainer select an
unused HTTP port, `--vnc-port` and `--display`; no `-p` is needed.
Native image platforms: `linux/amd64`, `linux/arm64`. Apptainer requires Linux;
macOS uses Docker/Podman Linux VMs. No emulation is claimed as native evidence.

### GUI session, safety and write map

The starting card prints host URL, SSH, Ctrl-C and private log path before
starting children. Ready requires all five components (Xvfb, Openbox, x11vnc,
websockify, official GUI), child-owned listeners, real RFB handshake, a unique
session HTTP response and a visible, desktop-fitted main window. Critical
components remain supervised after ready. Startup failure is nonzero.

By default HTTP listens on 0.0.0.0:5800 inside the runtime and VNC on
loopback port 5901, with display :1. `--host-port` and `--url-host` change
only the printed address. Specify `--port` and `--bind-address` for the actual
listener. Use distinct HTTP/VNC ports from 1024 to 65535 and a free display.
The startup timeout defaults to 60 seconds (range 1 to 300).
In a help-v1 form, enter decimal seconds such as `30.0` or `90.5` for
automatic argument generation. The CLI also accepts whole seconds.

Default virtual desktop is 1440x900; the main window leaves a safe top margin
for noVNC chrome. `resize=scale` preserves aspect ratio, so browser letterboxing
is normal. Desktop geometry can be explicitly changed within width 1200..3840
and height 768..2160. A smaller browser can scale this desktop; an unsupported
virtual desktop size is rejected immediately, before a session starts.
Normal HTTP TIME_WAIT after stopping does not block immediate same-port restart;
an active listener still does. No authentication
or TLS is provided: map HTTP only to host loopback, keep VNC internal, and use
`ssh -N -L 8765:127.0.0.1:8765 user@server` for remote access.

| Write destination | Content / lifetime |
| --- | --- |
| Private 0700 `/tmp/ngenomesyn-gui-*` | HOME, Qt settings, gzip cache, XDG runtime, logs, process/geometry records; scratch cleared; private logs retained while the runtime exists |
| Own `/tmp/.XN-lock` and `/tmp/.X11-unix/XN` | Xvfb only; ownership-checked cleanup, existing endpoints rejected |
| Explicit `--outdir` / mounted work directory | Saved configs, generated engine config, SVG/PNG/PDF; persistent |
| `/opt/ngenomesyn`, `/opt/gui`, `/usr` | Immutable runtime/code/examples; no runtime installation |

Foreground Ctrl-C exits 130; TERM to the attached runtime or a terminal hangup returns 143; shutdown terminates tracked process groups and
removes only owned endpoints. Logs in disposable containers disappear at exit;
capture foreground output if needed. Closing the main GUI normally exits 0.
Settings/cache intentionally do not persist across sessions; save a project
config and reopen it instead. Sessions never auto-install Python dependencies.

## Command Mode

The default route runs `NGenomeSyn`. Explicitly name `GetTwoGenomeSyn`
(or `GetTwoGenomeSyn.pl`) or `ngenomesyn-gui` for the other routes.
`taf-ngenomesyn --help` and `--version` refer to the package;
`taf-ngenomesyn --compile` prints a shell preview, not an analysis.
The two Perl commands print their own `-help` to stderr and return 1.
Their original banners read 1.50 and 1.43 respectively; neither is a reliable
package version check. Use `taf-ngenomesyn -- -help` to forward help to the
default program. [The packaged interface](docs/interface.cwl) describes
these routes, representative previews and the desktop. It is not a complete
catalog of dependency tools or arbitrary shell arguments.

## Inputs

| Input | Meaning | Notes |
| --- | --- | --- |
| Config | Genome/link files and appearance | GUI resolves relative paths against config |
| Genome length file | chromosome, start, end | Not a downloadable reference database |
| Link file | chrA startA endA chrB startB endB, style fields | User-selected scientific inputs |
| FASTA/PAF/coords/SyRI output | Optional pairwise preparation/conversion | Input source/license remains user's responsibility |

### Pairwise preparation and conversion

- The mapper defaults to MUMmer (`mummer` or `nucmer`); explicitly select
  `minimap2` for PAF. Check the spelling: the helper can fall back to
  Minimap2 rather than rejecting an unrecognized name. The default is six threads.
- `-MinLenA` and `-MinLenB` default to 5,000,000 bases. Use small positive
  values for short inputs. Zero restores the default. Omitted or zero
  `-MinAlnLen` selects 5,000 bases, or 50,000 if the retained B sequences
  total more than 100,000,000 bases.
- Paf2Link compares field 10 (matches), reversing target endpoints on the
  minus strand. Coords2Link skips five header lines, requires whitespace
  field 7 to be at least 90 and applies the cutoff to either endpoint
  difference. Syri2Link skips NOTAL and missing partners and enforces a
  minimum cutoff of 50 bases. Check the input layout before conversion.
- For these three converters, use a plain or gzip-compressed (`.gz`) file
  and a new link filename, or use `-` as the **destination** for stdout.
  Check exit status before using a stream; a late gzip error may follow
  valid-looking rows.

## Output Notes

- The CLI writes `figure.svg` and normally `figure.png`. Use `-NoPng` for
  SVG alone. The presence of global `NoPng` in the config also disables
  PNG, even when set to zero. Old PNGs are not removed. Check freshness.
- With prefix `pair`, look for `pair.A.fa`, `pair.B.fa`, their
  `.A.chr.len` and `.B.chr.len` tables, `pair.mapping.sh`, mapper output
  (PAF or delta and filtered coordinates), `pair.link`, `pair.conf` and
  the drawings. Some upstream steps can return zero after a failure.
  Inspect the logs and check each output before reuse.
- The desktop writes `ngs_gui_run.conf` and removes the previous
  `<project>.svg` **before** rendering. Use an empty mounted `--outdir`
  even for the first preview. Export SVG, PNG or PDF to a new name and
  save edited configurations separately.

## Resources, Databases, and Platform

FASTA, lengths, alignment/link files and configs
are project-specific inputs, not a mechanically selectable fixed model/database
family. Small schema, palettes, examples and manuals are version-bound bundled
runtime resources. No external database/model download is needed or implicit.
Shared immutable project references can still be mounted read-only through each backend's
ordinary bind flags; outputs/cache must be elsewhere. GUI gzip expansion is a
temporary session cache, not a model installation. NGenomeSyn is MIT-licensed. Rights to project data are separate;
other bundled dependencies retain their own licenses.

## Boundaries

Use trusted configs and assemblies. The mapping helper creates and executes
a shell script. Keep its paths and prefixes simple (no spaces or shell
metacharacters); treat `-MappingPara` as shell code and `-BinDir` as trusted
executable content. Use simple paths for compressed plot inputs as well.
For an ordinary plot name or GUI output directory with spaces the wrapper
needs literal inner quotes, for example `-OutPut '"plot with space"'`
or `--outdir '"results with spaces"'`. The loopback viewer is for one trusted
user; other users of the same host may be able to connect.

## Troubleshooting

- No ready: inspect the printed per-component log and error tail.
- Occupied display/port: choose unused values; do not delete another session.
- GUI not reachable: verify host mapping versus `--host-port`; use SSH tunneling.
- If rootless Podman stops at `pasta` with a network namespace permission
  error before the GUI starts, and `slirp4netns` is installed, try the same
  Podman command with this per-run setting instead:
  `TAFFISH_PODMAN_RUN_ARGS="--network=slirp4netns -p 127.0.0.1:8765:5800"`.
  Keep the host port and `--host-port` in sync.
- Long paths can appear shortened, and the refresh icon may render as a
  square. Check the selected path and the exported files.
- A missing `package.json` on Debian's bundled noVNC hides the viewer's
  version label. Check the session and desktop separately.
- Missing links: check coordinate conventions and helper minimum lengths.
- PNG failure: retain SVG, inspect ImageMagick errors and writable output path.

## Testing

For installed use, run `taf-ngenomesyn` as above. In a source checkout a
short `taf run` plot worked with TAFFISH 0.13.0 on ARM64 Podman. The same
development command buffered GUI output and returned 1 on Ctrl-C with a
container still running. **Use the generated wrapper for desktop sessions.**
From a checkout, build first. Start just one of the following
sessions at a time, in a directory where you can write `results`:

```sh
taf build
TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:8765:5800" \
  ./target/taf-ngenomesyn-v1.50B-r1 ngenomesyn-gui --outdir results --host-port 8765
TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS="-p 127.0.0.1:8765:5800" \
  ./target/taf-ngenomesyn-v1.50B-r1 ngenomesyn-gui --outdir results --host-port 8765
TAFFISH_CONTAINER_BACKEND=apptainer \
  ./target/taf-ngenomesyn-v1.50B-r1 ngenomesyn-gui --outdir results \
    --bind-address 127.0.0.1 --port 8765 --host-port 8765
```

The [smoke commands](taffish.toml) cover program discovery, plotting,
mapping, conversion failures, Qt rendering and export, supervised startup,
interruption, port and display conflicts, and restart. The image build
itself checks program identity, imports and launcher help, not a live desktop.
The wrappers also need independent checks of mounts, interactive shutdown
and actual browser access. Small synthetic fixtures check I/O, not accuracy
on production data.

| Native platform | Runtime checks on this image | Generated wrapper |
| --- | --- | --- |
| Linux ARM64 | Docker (rootless) and Podman: 47 checks each on normal and read-only roots | 52 checks on each; browser and file exports checked on Docker |
| Linux amd64 | Docker and Podman: 47 checks each on normal and read-only roots; Apptainer: 47 on a read-only SIF | 52 checks per backend; Podman GUI with slirp4netns; browser and file exports checked on Docker over SSH |

The same TAFFISH 0.13.0-generated wrapper ran with Core 0.13.0 on macOS
and the public Linux Core 0.12.0 on amd64. Checks included early and ready
interrupts, termination, port conflicts and reuse, and a smaller desktop.
These checks do not test an installation from a published release or
certify scientific results.

## License and Citation

TAFFISH packaging: Apache-2.0. NGenomeSyn: MIT. Qt/PySide6, noVNC, MUMmer,
Minimap2 and Debian components retain their distributed licenses.
Cite He et al. (2023), [doi:10.1093/bioinformatics/btad121](https://doi.org/10.1093/bioinformatics/btad121).

# ngenomesyn

`ngenomesyn` packages NGenomeSyn for TAFFISH.

Package identity:

- name: `ngenomesyn`; command: `taf-ngenomesyn`; kind: `tool`
- version: `1.50-r1`; packaging license: Apache-2.0
- upstream: [NGenomeSyn v1.50](https://github.com/hewm2008/NGenomeSyn/releases/tag/v1.50), MIT

## What This App Packages

The NGenomeSyn synteny plotting CLI, pairwise-link helper and **official v1.50
PySide6 desktop GUI**. The default command remains the upstream Perl CLI.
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

- Upstream v1.50 commit `130fd7a373b6cba3225f2206888ebc9d7461ffc8`.
- Source tar SHA256 `7c8018851d1e00b7675ccb9cfa8283dcb3a309ff051e37b3ee07cf487e47a7ab`.
- Debian 12, Perl SVG/Switch, ImageMagick, librsvg, Minimap2, MUMmer 4.0.1,
  gnuplot, gzip and ordinary shell utilities.
- PySide6-Essentials/shiboken6 6.7.3, hash-locked native wheels; no Qt Addons.
  Xvfb, Openbox, x11vnc, noVNC/websockify, CJK fonts and MuPDF.
- `TAFFISH-SOURCE.txt`, Debian package inventory and GUI pip inventory in image.
- Narrow exit-status patch: upstream successful SVG/PNG paths exit 1. This
  package returns 0 only for those success paths and propagates failed PNG
  conversion; list-form PNG invocation preserves spaces. Other upstream
  semantics, including some validation paths returning 0, are unchanged.
- GUI-only `QT_XCB_NO_XI2=1` uses X11 core mouse events for x11vnc compatibility;
  upstream menus, actions, animations and scientific code are unchanged.

## Usage

```sh
taf-ngenomesyn -InConf in.conf -OutPut figure
taf-ngenomesyn -InConf in.conf -OutPut figure -NoPng
taf-ngenomesyn NGenomeSyn -help
taf-ngenomesyn GetTwoGenomeSyn Paf2Link alignments.paf 5000 links.tsv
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
  taf-ngenomesyn ngenomesyn-gui --outdir results --host-port 8765

TAFFISH_CONTAINER_BACKEND=podman \
TAFFISH_PODMAN_RUN_ARGS="-p 127.0.0.1:8765:5800" \
  taf-ngenomesyn ngenomesyn-gui --outdir results --host-port 8765

TAFFISH_CONTAINER_BACKEND=apptainer \
  taf-ngenomesyn ngenomesyn-gui --outdir results \
    --bind-address 127.0.0.1 --port 8765 --host-port 8765
```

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

Default virtual desktop is 1440x900; the main window leaves a safe top margin
for noVNC chrome. `resize=scale` preserves aspect ratio, so browser letterboxing
is normal. Desktop geometry can be explicitly changed within width 1200..3840
and height 768..2160. A smaller browser can scale this desktop; an unsupported
virtual desktop size is rejected immediately, before a session starts.
Normal HTTP TIME_WAIT after stopping does not block immediate same-port restart;
an active listener still does. No public authentication
or TLS is provided: map HTTP only to host loopback, keep VNC internal, and use
`ssh -N -L 8765:127.0.0.1:8765 user@server` for remote access.

| Write destination | Content / lifetime |
| --- | --- |
| Private 0700 `/tmp/ngenomesyn-gui-*` | HOME, Qt settings, gzip cache, XDG runtime, logs, process/geometry records; ephemeral |
| Own `/tmp/.XN-lock` and `/tmp/.X11-unix/XN` | Xvfb only; ownership-checked cleanup, existing endpoints rejected |
| Explicit `--outdir` / mounted work directory | Saved configs, generated engine config, SVG/PNG/PDF; persistent |
| `/opt/ngenomesyn`, `/opt/gui`, `/usr` | Immutable runtime/code/examples; no runtime installation |

Ctrl-C exits 130, TERM (including terminal hangup cleanup) 143; shutdown terminates tracked process groups and
removes only owned endpoints. Logs in disposable containers disappear at exit;
capture foreground output if needed. Closing the main GUI normally exits 0.
Settings/cache intentionally do not persist across sessions; save a project
config and reopen it instead. Sessions never auto-install Python dependencies.

## Command Mode

The wrapper keeps automatic command mode: explicitly name
`GetTwoGenomeSyn`, `minimap2`, `nucmer` or `ngenomesyn-gui`.
`taf-ngenomesyn --help` is wrapper help; `taf-ngenomesyn NGenomeSyn -help`
is upstream help. NGenomeSyn has no independent conventional `--version`;
the help banner binds its identity. The helper's own banner remains 1.43 in
upstream v1.50 and is intentionally not rewritten.

## Inputs

| Input | Meaning | Notes |
| --- | --- | --- |
| Config | Genome/link files and appearance | GUI resolves relative paths against config |
| Genome length file | chromosome, start, end | Not a downloadable reference database |
| Link file | chrA startA endA chrB startB endB, style fields | User-selected scientific inputs |
| FASTA/PAF/coords/SyRI output | Optional pairwise preparation/conversion | Input source/license remains user's responsibility |

## Output Notes

CLI generates SVG and PNG, or only SVG with `-NoPng`. GUI previews SVG and
exports SVG/PNG/PDF to user-selected destinations. Upstream output files may
be overwritten; choose a fresh output name/directory to preserve prior results.
The GUI has its own validation but this package does not promise scientific
correctness or repair all upstream parameter/format edge cases.

## Resources, Databases, and Platform

Resource gate classification: FASTA, lengths, alignment/link files and configs
are project-specific inputs, not a mechanically selectable fixed model/database
family. Small schema, palettes, examples and manuals are version-bound bundled
runtime resources. No external database/model download is needed or implicit.
Thus personal/system-wide resource installers, automatic resource discovery,
resource override/disable and shared model inventory are **N/A**, not omitted
because a resource accepts a directory. Administrator-once shared immutable
project references can still be mounted read-only through each backend's
ordinary bind flags; outputs/cache must be elsewhere. GUI gzip expansion is a
temporary session cache, not a model installation. Upstream code/data is MIT;
other bundled dependencies retain their own licenses.

## Boundaries

The Perl helper uses shell-based commands for some gzip/mapping paths: prefer
simple paths without whitespace/shell metacharacters there. GUI config paths
and output paths are separate from this upstream limitation. Wrapper shell
interpolation can require literal inner quotes for whitespace arguments, e.g.
`--outdir '"results with spaces"'`; exact behavior is covered by wrapper tests.
No full-production genome comparison or scientific benchmark is implied.

## Troubleshooting

- No ready: inspect the printed per-component log and error tail.
- Occupied display/port: choose unused values; do not delete another session.
- GUI not reachable: verify host mapping versus `--host-port`; use SSH tunneling.
- Missing links: check coordinate conventions and helper minimum lengths.
- PNG failure: retain SVG, inspect ImageMagick errors and writable output path.

## Testing

### Maintainer checkout versus installed wrapper

With TAFFISH 0.11.0 on this host, long-running `taf run -b docker --
ngenomesyn-gui ...` buffered the starting/ready output and Ctrl-C returned 1,
leaving its test container running until explicit cleanup.
This development entry is **not recommended for GUI sessions**. It is not
equivalent to the verified installed-wrapper lifecycle. From this app checkout,
build first and use the actual target wrapper (ordinary users use
`taf-ngenomesyn` as shown above):

```sh
taf build
TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:8765:5800" \
  ./target/taf-ngenomesyn-v1.50-r1 ngenomesyn-gui --outdir results --host-port 8765
TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS="-p 127.0.0.1:8765:5800" \
  ./target/taf-ngenomesyn-v1.50-r1 ngenomesyn-gui --outdir results --host-port 8765
TAFFISH_CONTAINER_BACKEND=apptainer \
  ./target/taf-ngenomesyn-v1.50-r1 ngenomesyn-gui --outdir results \
    --bind-address 127.0.0.1 --port 8765 --host-port 8765
```

### Candidate evidence

The repaired 2026-10-03 candidate passed **329/329 exact direct probes**. Direct smoke
uses 24 existence probes plus the combined existence command and 22 independent
tests: identity/import, real plot, failed-PNG negative, link conversion,
Minimap2/MUMmer mapping, helper help, Qt PNG/PDF export, GUI readiness/lifecycle,
early INT/TERM, pre/post-ready WM failure, occupied endpoint/port refusal,
forced Xvfb shutdown, terminal hangup, GUI input environment, incomplete-RFB-handshake
rejection, actual HTTP TIME_WAIT same-port restart, the minimum 1200x768 desktop
and immediate invalid-desktop rejection.
Every direct test uses fresh private scratch and can run without network.

Native ARM64/AMD64 builds used the canonical repository-root context. The seven
47-probe runs cover ARM64 Docker normal/read-only and AMD64 Docker/Podman
normal/read-only plus a real read-only Apptainer SIF from the same candidate OCI.
All four corresponding wrapper axes passed 20 checks each (**80/80**), including
actual output binds, early/ready Ctrl-C, TERM, occupied-port refusal, immediate
same-port restart and valid/invalid desktop-size boundaries.
Browser pointer menus passed on both native image architectures; PNG/PDF export,
the bundled PDF viewer, desktop fit and 1280x720/1024x768 browser scaling were checked.
The repaired candidate additionally passed real browser pointer menus at the
minimum virtual desktop on both native architectures, narrow browser scaling on
ARM64 and PNG export on AMD64. Unchanged GUI/assets retain the earlier PDF/manual
browser evidence; current independent Qt PNG/PDF smoke passed on every tested axis.
ARM64 Podman/Apptainer combinations are **not separately validated**; they are
not claimed as combination PASS. No current-release backend exception is used.

Size profiling retains the required Qt runtime/plugins and upstream examples:
GUI venv is 197 MiB on ARM64 / 203 MiB on AMD64; MUMmer 16 MiB, upstream 26 MiB.
Compiler/build trees, Qt development headers/tools and Python bytecode caches
are absent from the final stage. The remaining `/var/cache` is approximately
2.1 MiB of runtime/system cache, not a large package-download cache.
Publish dry-run and strict target cleanup are maintainer handoff gates, not
evidence of a real GitHub/GHCR publication. These tests do not replace full
scientific validation on production datasets.

## License and Citation

TAFFISH packaging: Apache-2.0. NGenomeSyn: MIT. Qt/PySide6, noVNC, MUMmer,
Minimap2 and Debian components retain their distributed licenses.
Cite He et al. (2023), [doi:10.1093/bioinformatics/btad121](https://doi.org/10.1093/bioinformatics/btad121).

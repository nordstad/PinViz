# Illustrated devices and local libraries

PinViz can mix generic boxes and detailed vector illustrations in the same
diagram. Devices are reusable JSON packages: electrical definitions, optional
artwork, optional physical footprints, references and unresolved questions.

## Try it locally

From the repository root:

```bash
uv sync --dev
uv run pinviz library list
uv run pinviz render examples/illustrated_devices.yaml -o out/illustrated.svg
uv run pinviz render examples/illustrated_breadboard.yaml -o out/breadboard.svg
uv run pinviz library preview examples/device_packages/sensor_draft.json -o out/draft.svg
```

Open the SVG files in a browser. The stepstick package reuses the existing
TMC2209 pinout and seating. Its surface components are simplified artwork.
The sensor example is intentionally an unidentified draft, not a verified
BME280 definition, and cannot be used for electrical wiring.

These are rendering examples, not complete operating circuits.

![New wiring-guide design with illustrated and generic drivers and a status LED](../assets/illustrated-devices/04-mixed-devices.png)

See the [new-design screenshot gallery](../guide/examples-illustrated.md) for
four complete previews and the commands to reproduce them.

For a compact wiring-guide design study, run:

```bash
uv run python examples/clean_wiring_guide_python.py
```

This writes `out/visual-check/clean-wiring-guide.svg`: the same two-driver
signal example with tighter spacing and a connection key derived from its
electrical model. The key is specific to this example, not an automatic renderer
feature. Schematic rendering subdues unused board pins and uses thinner wires
and lighter generic-device label backgrounds.

For four additional review compositions (single sensor, shared I²C sensors,
Pico LED, and mixed drivers with a status LED), run:

```bash
uv run python examples/wiring_guide_review_python.py
```

Open `out/wiring-guide-review/index.html` to compare them. Each diagram links to
its full SVG. Shared I²C pins intentionally connect to both sensors.

## Choose simple, detailed or mixed

```yaml
title: Mixed appearances
board: raspberry_pi_5
appearance: illustrated
devices:
  - package: tmc2209_btt
    name: Detailed driver
  - package: tmc2209_btt
    name: Simple driver
    appearance: generic
connections:
  - {board_pin: 36, device: Detailed driver, device_pin: STEP}
  - {board_pin: 37, device: Simple driver, device_pin: STEP}
```

The diagram-wide default is `generic`. Each device can override it.
`illustrated` falls back to generic when no artwork exists. Incomplete artwork
does not silently become confirmed artwork: either resolve its blockers or
choose generic appearance.

`layout: schematic` and `layout: breadboard` are independent of appearance.
Breadboard placement additionally requires a confirmed, compatible footprint.
Existing `type: bme280` and inline devices continue to work.

## Illustrate a cable peripheral

For USB, CSI, HDMI or Ethernet on a Pi 4 or Pi 5 schematic, give the package
one or more named sockets in `illustration.connectors`. Each specifies a
`kind`, the artwork `edge` it faces, and a `position` on that edge. For example,
a top-facing USB plug at the middle of a 100-unit-wide illustration:

```json
{
  "usb": {"kind": "usb", "edge": "top", "position": {"x": 50, "y": 0}}
}
```

In the diagram, reference the package and its socket in `cables`:

```yaml
cables:
  - board_port: usb3_1
    device: USB Camera
    package: ./device_packages/usb_camera_demo.json
    device_port: usb
```

PinViz rotates the artwork to face the cable and draws the plug at the socket.
The package can omit `pins` for cable-only hardware. Check `cable_ready` when
validating it; `schematic_ready` still refers to GPIO pin wiring. A package
preview labels the sockets so you can verify their positions. Cable entries
without a package still appear as labeled boxes.

Try both illustrated cameras alongside a GPIO device:

```bash
uv run pinviz render examples/illustrated_cables.yaml -o illustrated-cables.svg
```

## Photo workflow with an AI assistant

Device packages and MCP tools are provider-independent. Use an image-capable
Claude, OpenAI or other model through a client that supports MCP tools and image
attachments. Photo interpretation happens in the assistant, not inside PinViz.

Follow the [MCP installation guide](../mcp-server/installation.md) to install
PinViz and connect your client to `pinviz-mcp`.

### Install the optional `illustrate-device` skill

The skill gives your assistant a reusable workflow for turning a module photo
into an illustrated PinViz device. Install it separately from the MCP server:
`uv tool install pinviz` does not install agent skills.

The repository keeps the shared skill at
`.agents/skills/illustrate-device/SKILL.md`.

With Node.js 22.20 or later, run the [skills CLI](https://www.npmjs.com/package/skills)
from the project where you want to use the skill:

```bash
npx skills add nordstad/PinViz --skill illustrate-device
```

The installer fetches the PinViz repository for you. `--skill illustrate-device`
selects just the illustration skill. Choose the clients you want when prompted.
This is a project-local install; add `-g` to make the skill available across
projects.

In your client, attach a clear module photo, ideally with a product link or
pinout, and ask:

> Use illustrate-device to create a PinViz illustration of this module.
> Match this board variant, preview it, and save it to this project's library.

### OpenCode setup for a source checkout

If you are working from a PinViz checkout in OpenCode v2, you can create
`.opencode/opencode.json` locally to run the server from source. This file is
gitignored.

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "pinviz": {
        "type": "local",
        "command": ["uv", "run", "pinviz-mcp"],
        "cwd": "."
      }
    }
  }
}
```

OpenCode discovers the skill bundled with the checkout automatically. Use
`/reload` if necessary and `/mcps` to check the connection.

The model interprets the photo and assembles structured vector elements.
PinViz generates the SVG deterministically; it has no image-generation service,
API key or image-upload backend. More complex artwork may need several preview
and correction rounds.

For several modules, provide individual photos or identify them in a group
photo. Each distinct board gets its own package; repeated instances reuse it.

### Walkthrough: add your own illustrated device

If you're running from a PinViz checkout, prefix the `pinviz` commands below
with `uv run`.

1. **Identify the exact board.** Gather a clear top-view photo, readable pin
   labels, a product link or datasheet, and the board variant. Add dimensions and
   header pitch if you want breadboard placement.

2. **Check for an existing package.** Run `pinviz library list`, or ask
   the assistant to use `list_device_packages`. Reuse the exact variant when
   available; do not overwrite a different board with a similar name.

3. **Create a draft.** In your MCP client, attach the photo and ask:

   > Create an illustrated PinViz package for this exact board. Read the device
   > package schema first. Keep uncertain pin roles unconfirmed, record missing
   > information as questions, and show me a draft preview before saving.

   The assistant uses `get_device_package_schema`, assembles the electrical
   definition and vector artwork, then calls `validate_device_package` and
   `preview_device_package`. Photos are interpreted by the assistant; the MCP
   server renders structured data.

4. **Review and resolve questions.** Compare pin order, labels, orientation,
   mounting holes and connector positions with the actual board. Supply the
   missing evidence. Set `electrical_confirmed` and each pin's `confirmed`
   only after checking the pinout; add an artwork anchor for every pin.
   `illustrated_ready` must be true before using the illustration in a diagram.

5. **Save for reuse.** Ask the assistant to call `save_device_package` with
   `scope: project` or `scope: user`. For a JSON file authored manually:

   ```bash
   pinviz library validate ./my_sensor.json
   pinviz library preview ./my_sensor.json -o out/my_sensor.svg
   pinviz library add ./my_sensor.json
   ```

   Project scope saves the package under `.pinviz/devices/`. User scope shares
   it across projects on your machine. Use a unique package `id`, such as
   `my_sensor_v1`, rather than the display name.

6. **Wire and inspect it.** Reference that ID with `package: my_sensor_v1` and
   `appearance: illustrated` in your diagram, using its exact pin names.
   Render with `pinviz render`, or MCP `render_package_diagram`. Run
   `check_diagram_visuals` on both the device preview and the assembled diagram,
   then inspect the full PNGs. See [visual quality checks](#visual-quality-checks)
   for browser setup.

7. **Optionally contribute it.** Add references, license, attribution and the
   exact variant, then export the package. Follow
   [Contribute a device](#contribute-a-device) to submit the definition and
   preview. Local use does not require a merged PR.

   ```bash
   pinviz library export my_sensor_v1 -o out/contributions
   ```

**Without an AI assistant:** use `examples/device_packages/sensor_draft.json`
as an incomplete structural example and
`src/pinviz/device_configs/packages/tmc2209_btt.json` as a completed example.
Get the authoritative field definitions with `uv run pinviz library schema`.
Replace the example's identity, electrical data and geometry with your device's
data; copying confirmation flags does not verify a new board.

### Incomplete images

The assistant should preserve usable information and ask for the specific
missing detail. Drafts can be saved and visually previewed, with questions
printed beneath the illustration. Unknown electrical roles remain null.

Readiness is reported separately:

| Result | Meaning |
| --- | --- |
| `preview_ready` | An illustration exists, even if incomplete |
| `schematic_ready` | Pins and operating voltage are author-confirmed |
| `illustrated_ready` | Schematic-ready with complete illustration anchors |
| `breadboard_ready` | Schematic-ready with a confirmed compatible footprint |

Confirmation records the author's assertion; validation cannot prove a pinout.
Electrical drafts are rejected by diagram loading, including generic appearance.

## Where packages live

Lookup by `package: device_id` uses:

1. Project `.pinviz/devices/<id>.json`.
2. Personal platform data directory, `pinviz/devices/<id>.json`.
3. Built-in `src/pinviz/device_configs/packages/<id>.json`.

Set `PINVIZ_DEVICE_LIBRARY` to override the personal directory.
The nearest enclosing `.pinviz` directory or Git root defines the project.
Use explicit paths for portable examples:

```yaml
devices:
  - package: ./devices/my_sensor.json
```

Paths are relative to the diagram file. Python dictionary callers can pass
`base_dir` to `ConfigLoader`; MCP callers can pass `project_dir`.
CLI and MCP use the same package storage and schema. Older MCP user definitions
and renderer templates remain readable through their existing interfaces;
they are not automatically migrated or assigned artwork.

## Authoring tools

```bash
uv run pinviz library schema
uv run pinviz library validate ./device.json
uv run pinviz library add ./device.json
uv run pinviz library add ./device.json --scope user
uv run pinviz library preview my_sensor -o out/my_sensor.svg
uv run pinviz library export my_sensor -o out/contributions
```

Adding saves drafts too. Existing files require `--overwrite`.
`validate` reports readiness; an incomplete but structurally valid draft is
not a schema error. Invalid package files are reported by `library list`.

MCP provides equivalent operations:

- `get_device_package_schema`
- `list_device_packages` and `get_device_package`
- `validate_device_package`
- `save_device_package`
- `preview_device_package`
- `render_package_diagram`
- `check_diagram_visuals`
- `export_device_package`

Use `render_package_diagram` for precise package references and appearance
choices. The legacy `generate_diagram` natural-language tool still targets its
older device database.

## Visual quality checks

Schematic device tiers are compact stacks centered beside the board when they
fit, with connection order determining their order. Taller stacks extend
downwards with consistent spacing. Invalid overlap or canvas limits fail the
render rather than silently cropping content.

For browser-based clipping and text-overlap checks, install the optional tools:

```bash
uv sync --dev --group visual
uv run --group visual playwright install chromium
uv run --group visual python scripts/check_svg_visuals.py out/illustrated.svg
```

The checker writes a full, aspect-correct PNG and `report.json` under
`out/visual-check/`. It exits nonzero for content outside the canvas, overlapping
device bodies, overlapping labels, or device titles crossing device bodies.
Inspect the PNG as well: geometry checks cannot judge all aspects of readability
and composition. OS thumbnails may crop tall or wide SVGs and are not suitable
for this review.

Every MCP client can invoke `check_diagram_visuals` with SVG and PNG paths.
Start the server with `uv run --group visual pinviz-mcp` to enable the optional
browser dependency in a source checkout. The check is independent of the model
provider. A missing dependency is reported as an error, never a successful check.

CI runs the browser tests and uploads complete diagram previews as artifacts.
To run the same checks locally:

```bash
PINVIZ_VISUAL_TESTS=1 uv run --group visual pytest tests/visual -q
```

## Illustration and footprint format

Run `library schema` for the complete JSON schema. The drawing vocabulary is
`rect`, `circle`, `polygon` and `text`. Artwork is data, not embedded arbitrary
SVG. Pin anchors and optional label positions are separate from decoration.
Use gold circles for mounting rings, light circles for holes, dark rectangles
for chips, and silver rectangles for sensor packages.

The built-in stepstick package is a complete example; the sensor draft shows
how to retain unresolved pin identities. For Python:

```python
from pinviz.device_library import DeviceLibrary

package = DeviceLibrary().load("tmc2209_btt")
device = package.to_device("illustrated")
```

Footprints use a 2.54 mm grid, with pin seats in columns b-i and row offsets.
Columns a and j remain available for jumper connections. A footprint cannot
put distinct pins on the same connected strip. Body bounds use grid units
relative to column b and the module's first row. Illustration aspect ratio and
anchors must agree with those bounds; artwork is never stretched to fit.

This first version supports upright single-row and dual-row plug-in headers.
Other pitches, arbitrary device rotation and off-board package placement are
not yet supported by the breadboard renderer; use schematic layout for those.

## Contribute a device

Local use does not depend on acceptance into the shared library.
When a package is ready, `library export` produces a folder containing:

- `<id>.json`: the portable definition.
- `preview.svg`: a reviewable rendering.
- `review.json`: readiness, references and the suggested repository destination.

Contributions require references, license and attribution. Illustrated packages
also require an explicit board variant. Included artwork and footprints must
be complete; generic-only contributions are welcome.

Copy the JSON into `src/pinviz/device_configs/packages/`, add a usage example,
run `uv run pinviz validate-devices`, and open a GitHub PR with the preview.
The export operation itself neither commits nor opens a PR.

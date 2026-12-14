# Illustrated devices: advanced

Start with the [illustrated devices quick start](illustrated-devices.md) if
you want to use an existing illustration or create one from a photo.

## Mix appearances and layouts

Set `appearance: illustrated` at the diagram level to use artwork when
available. Use `appearance: generic` on any device that should be a simple
box. The diagram default is `generic`. Devices without artwork can still
render as generic boxes, but incomplete artwork and unconfirmed pin
definitions must be resolved before they can be used as illustrated devices.

```yaml
appearance: illustrated
devices:
  - package: tmc2209_btt
    name: Detailed driver
  - package: tmc2209_btt
    name: Simple driver
    appearance: generic
```

`layout: schematic` or `layout: breadboard` is independent of appearance.
Breadboard placement additionally requires a confirmed, compatible footprint.
See the [example gallery](../guide/examples-illustrated.md) for complete
diagrams and reproduction commands.

## Author a cable socket

On Pi 4 and Pi 5 schematics, USB, CSI, HDMI, and Ethernet cables can attach to
named sockets on device artwork. Add each socket under
`illustration.connectors`. Its position must be on the specified artwork edge.
For example, the middle of the top edge of a 100-unit-wide illustration:

```json
{
  "connectors": {
    "usb": {"kind": "usb", "edge": "top", "position": {"x": 50, "y": 0}}
  }
}
```

PinViz rotates the artwork so the socket faces the cable. A cable-only
package can omit electrical pins. Check `cable_ready` before using it, and
preview the package to see its numbered socket anchors. The
[cable example](illustrated-devices.md#illustrate-a-cable-peripheral) shows how
to reference that socket in a diagram.

## Author and validate a package

For manual authoring, inspect the schema, edit your JSON package, and run:

```bash
pinviz library schema
pinviz library validate ./my_sensor.json
pinviz library preview ./my_sensor.json -o out/my_sensor.svg
pinviz library add ./my_sensor.json
```

Prefix `pinviz` with `uv run` when running from a PinViz checkout. In the
repository, `examples/device_packages/sensor_draft.json` is an incomplete
example and `src/pinviz/device_configs/packages/tmc2209_btt.json` is a complete
one. Use a unique `id` and verify the exact hardware before confirming it.

Artwork uses `rect`, `circle`, `polygon`, and `text` elements. Pin anchors
and optional label positions are separate from decorative elements. If a
photo is unclear, record the missing evidence in `questions`, leave unknown
roles as `null`, and preview the draft.

| Result | Meaning |
| --- | --- |
| `preview_ready` | An illustration exists, even if incomplete |
| `schematic_ready` | Electrical pins and supply are confirmed by the author |
| `illustrated_ready` | Schematic-ready with complete pin anchors and artwork |
| `cable_ready` | Socket artwork is ready and its questions are resolved |
| `breadboard_ready` | Schematic-ready with a confirmed compatible footprint |

Validation checks the package structure. It cannot verify a physical pinout;
compare it with the manufacturer's reference or inspect the actual hardware
before marking pins confirmed. Drafts can be saved and previewed, but PinViz
rejects unconfirmed electrical definitions for pin wiring.

The MCP equivalents include `get_device_package_schema`,
`validate_device_package`, `preview_device_package`, and `save_device_package`.
Use `render_package_diagram` to render exact package IDs and appearances.
The older `generate_diagram` tool uses a separate device database.

## Library paths and scopes

PinViz looks up `package: device_id` in this order:

1. The project library: `.pinviz/devices/<id>.json`.
2. The personal library: `pinviz/devices/` in your platform's user data folder.
3. The built-in library distributed with PinViz.

The nearest enclosing `.pinviz` directory or Git root defines the project.
Use `pinviz library add ./my_sensor.json --scope user` to save a package for
use across projects. Set `PINVIZ_DEVICE_LIBRARY` to override the personal
directory. Replacing a file requires `--overwrite`.

For portable diagrams, use a `package` path such as `./devices/my_sensor.json`
relative to the diagram file. Python dictionary callers can set `base_dir` on
`ConfigLoader`; MCP callers can pass `project_dir`.

To load an illustrated package directly in Python:

```python
from pinviz.device_library import DeviceLibrary

package = DeviceLibrary().load("tmc2209_btt")
device = package.to_device("illustrated")
```

## Breadboard footprints

The breadboard renderer supports upright single- and dual-row plug-in
headers on a 2.54 mm grid. Define pin seats in columns b–i and use body bounds
relative to column b and the module's first row. Distinct pins cannot share a
connected strip. The illustration's aspect ratio and anchors must align with
the footprint; PinViz does not stretch artwork to fit.

For other pitches, arbitrary device rotation, or off-board placement, use a
schematic diagram.

## Visual quality checks

From a checkout, install browser tools and check a rendered SVG:

```bash
uv sync --dev --group visual
uv run --group visual playwright install chromium
uv run --group visual python scripts/check_svg_visuals.py birdbox.svg
```

The checker writes an uncropped PNG and `report.json` under
`out/visual-check/`. It checks for clipping, overlapping devices or labels,
and device titles crossing other device bodies. Open the PNG to judge
readability and layout as well.

To use the MCP equivalent, start the source server with
`uv run --group visual pinviz-mcp` and call `check_diagram_visuals`.
To run the same browser tests as CI:

```bash
PINVIZ_VISUAL_TESTS=1 uv run --group visual pytest tests/visual -q
```

## Contribute a device

Add references, license, attribution, and the exact hardware variant, then
export the package:

```bash
pinviz library export my_sensor -o out/contributions
```

The export contains the package JSON, `preview.svg`, and a `review.json`
readiness report. Copy the JSON into `src/pinviz/device_configs/packages/`, add
a usage example, run `uv run pinviz validate-devices`, and attach the preview
to the PR. You can already use the package from your local library.

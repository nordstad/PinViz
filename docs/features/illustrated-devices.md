# Illustrated devices and local libraries

Use ready-made device illustrations in your wiring diagram, or create one
from a photo with an AI assistant.

## Try an example

From a PinViz checkout, run this and open the SVG in your browser:

```bash
uv run pinviz render examples/birdbox.yaml -o birdbox.svg
```

![BirdBox wiring diagram with an illustrated waterproof probe and USB camera](../assets/board-connectors/03-birdbox-probe-and-camera.png)

The [example gallery](../guide/examples-illustrated.md) has more diagrams
and commands, including mixed appearances and a [breadboard example][breadboard].

[breadboard]: ../features/breadboard-layout.md

## Use an illustration in your diagram

Run `pinviz library list` to find the package ID for your exact board variant.
Use that ID under `package` and set `appearance: illustrated`:

```yaml
title: "BH1750 light sensor"
board: rpi5
appearance: illustrated
devices:
  - package: adafruit_bh1750_4681
    name: Light Sensor
connections:
  - {board_pin: 1, device: Light Sensor, device_pin: VIN}
  - {board_pin: 6, device: Light Sensor, device_pin: GND}
  - {board_pin: 3, device: Light Sensor, device_pin: SDA}
  - {board_pin: 5, device: Light Sensor, device_pin: SCL}
```

Save it as `light-sensor.yaml`, then run:

```bash
pinviz render light-sensor.yaml -o light-sensor.svg
```

If you're working from a checkout, prefix `pinviz` commands with `uv run`.

## Create an illustration from a photo

Connect an MCP client that can read image attachments. The
[MCP installation guide](../mcp-server/installation.md#configuration-for-mcp-clients)
has setup examples for Claude Code, Claude Desktop, Codex, OpenCode, and
GitHub Copilot, including how to run PinViz from a checkout. Your assistant
interprets the photo; PinViz turns the resulting device package into an SVG.

### Install the optional `illustrate-device` skill

The skill gives your assistant a reusable authoring workflow. Install it
separately from the MCP server. With Node.js 22.20 or newer, run this in your
project and select your client when prompted:

```bash
npx skills add nordstad/PinViz --skill illustrate-device
```

### Walkthrough: add your own illustrated device

Attach a clear, top-down photo with readable pin or socket labels. Paste this
prompt and replace the bracketed details. Without the skill, omit its name
and use the rest of the prompt.

```text
Use illustrate-device to create a PinViz illustration of my
[manufacturer, model, and board revision] from the attached photo.
Product page or datasheet: [link, if available].

Check whether this exact variant is already in the PinViz library.
Match the visible layout, ask about any unclear pins or sockets,
and show me an SVG preview before saving. Once I approve it,
save it to this project's library and give me its package ID.
```

Compare the preview and pinout with your hardware before approving it.
Then use the returned package ID in your YAML as shown above.

## Illustrate a cable peripheral

On Pi 4 and Pi 5 schematics, use `package` and `device_port` to connect a
USB, CSI, HDMI, or Ethernet cable to a socket on an illustration:

```yaml
cables:
  - board_port: usb3_1
    device: USB Camera
    package: ./device_packages/usb_camera_demo.json
    device_port: usb
```

Try the complete `examples/illustrated_cables.yaml` diagram. Run `pinviz list`
to find the supported board ports. See [Author a cable socket][cable-socket]
to add sockets to your own artwork.

[cable-socket]: illustrated-devices-advanced.md#author-a-cable-socket

## Advanced

The [Advanced guide](illustrated-devices-advanced.md) covers manual JSON
authoring, library paths, breadboard footprints, browser checks, and
contributing a device.

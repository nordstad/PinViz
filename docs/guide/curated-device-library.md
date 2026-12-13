# Curated illustrated library

This starter collection contains 20 Adafruit and five SparkFun module variants.
It focuses on I²C sensors and one RTC, rather than claiming a measured popularity
ranking. Each package includes manufacturer references, pinned artwork provenance,
header pin anchors and a simplified top-view illustration rotated clockwise.

## Supported connections

These are **schematic-only, 3.3 V I²C profiles**. Match the physical revision
in the package's `variant` field before wiring. Header pins are selectable;
the depicted STEMMA QT/Qwiic sockets are visual landmarks, not selectable
cable-connection endpoints.
Breadboard footprints have not been verified. Consequently, standalone previews
show a footprint-only `DRAFT` notice even when schematic wiring is ready.

Power Adafruit modules through **VIN**, and SparkFun modules through **3V3**.
Adafruit **3Vo is a regulator output**, not an alternative supply input.
The current role model does not enforce power direction, open-drain pull-ups or
per-pin voltage limits; consult the package description and manufacturer guide
before using auxiliary pins. SPI multiplexing is not modeled by these I²C profiles.
Use explicit connections as shown below: automatic assignment of every package
pin can incorrectly power regulator outputs or drive pins that should float.
Do not connect two fixed-address modules to the same bus without a multiplexer.

## Catalog

Product numbers identify the manufacturer product; the package variant further
distinguishes revisions. Addresses below are seven-bit factory defaults.

| Package ID | Module / variant | Address |
| --- | --- | --- |
| `adafruit_bme280_2652` | BME280, STEMMA QT | `0x77` |
| `adafruit_bmp280_2651` | BMP280, STEMMA QT | `0x77` |
| `adafruit_sht31d_2857` | SHT31-D, STEMMA QT | `0x44` |
| `adafruit_sht40_4885` | SHT40, STEMMA QT | `0x44` |
| `adafruit_bh1750_4681` | BH1750, STEMMA QT | `0x23` |
| `adafruit_vl53l0x_3317` | VL53L0X, six-pin STEMMA QT revision | `0x29` |
| `adafruit_vl53l1x_3967` | VL53L1X, STEMMA QT | `0x29` |
| `adafruit_mcp9808_5027` | MCP9808, STEMMA QT with A0 header pin | `0x18` |
| `adafruit_tmp117_4821` | TMP117, STEMMA QT | `0x48` |
| `adafruit_scd40_5187` | SCD40, STEMMA QT | `0x62` |
| `adafruit_sgp40_4829` | SGP40, STEMMA QT | `0x59` |
| `adafruit_veml7700_5378` | VEML7700, right-angle STEMMA QT | `0x10` |
| `adafruit_tsl2591_1980` | TSL2591, STEMMA QT | `0x29`¹ |
| `adafruit_aht20_4566` | AHT20, STEMMA QT | `0x38` |
| `adafruit_apds9960_3595` | APDS9960, STEMMA QT | `0x39` |
| `adafruit_adxl345_1231` | ADXL345, dual-header STEMMA QT | `0x53` |
| `adafruit_ds3231_5188` | DS3231 RTC, STEMMA QT | `0x68` |
| `adafruit_htu21df_1899` | HTU21D-F, STEMMA QT | `0x40` |
| `adafruit_ltr390_4831` | LTR390, STEMMA QT | `0x53` |
| `adafruit_tcs34725_1334` | TCS34725, blue header-only breakout | `0x29` |
| `sparkfun_bme280_15440` | BME280, Qwiic | `0x77` |
| `sparkfun_tmp117_15805` | TMP117, Qwiic | `0x48` |
| `sparkfun_tmp102_16304` | TMP102, Qwiic | `0x48` |
| `sparkfun_vcnl4040_15177` | VCNL4040, Qwiic | `0x60` |
| `sparkfun_veml6030_15436` | VEML6030, Qwiic | `0x48` |

¹ TSL2591 also acknowledges `0x28`; the model stores its primary address only.

## Use a package

```yaml
title: Adafruit BME280 — I2C
board: raspberry_pi_5
appearance: illustrated
devices:
  - package: adafruit_bme280_2652
connections:
  - {board_pin: 1, device: Adafruit BME280, device_pin: VIN}
  - {board_pin: 6, device: Adafruit BME280, device_pin: GND}
  - {board_pin: 3, device: Adafruit BME280, device_pin: SDI}
  - {board_pin: 5, device: Adafruit BME280, device_pin: SCK}
```

Set a device's `appearance: generic` to use the same electrical definition without
its illustration. These packages also work through the MCP package tools.

![Adafruit BME280 four-wire example](../assets/illustrated-devices/curated-bme280.png)

![SparkFun TMP117 four-wire example](../assets/illustrated-devices/curated-tmp117.png)

## Reproduce the previews

From the repository root:

```bash
uv run python examples/curated_library_python.py
uv run --group visual playwright install chromium
uv run --group visual python scripts/check_svg_visuals.py \
  out/curated-library/*.svg --output-dir out/curated-library/png
```

The example renders a device preview and a complete four-wire Pi diagram for each
package. Browser checks cover SVG clipping and label geometry. They do not prove
electrical correctness or physical breadboard fit.

## Sources and artwork licenses

Electrical references are manufacturer guides linked in each JSON package.
Illustrations are simplified adaptations, with header coordinates taken from
the corresponding Fritzing part. Logos, traces and small surface components are
omitted. Each package's `references`, `attribution` and `license` fields retain
the source file, commit and adaptation notice.

- **Adafruit:** [Fritzing Library](https://github.com/adafruit/Fritzing-Library),
  commit `177b43989c4e827ac2f1cb4581ed4ea3efc07ac6`;
  [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
- **SparkFun:** [Fritzing Parts](https://github.com/sparkfun/Fritzing_Parts),
  commit `71b17bbea66f92123f0a39dcf6f8c9ae566e31d1`;
  adaptations use [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
  based on that repository's hardware license. The repository distinguishes
  hardware from MIT-licensed code but does not explicitly classify Fritzing
  artwork; individual assets have no separate license declaration. This
  interpretation has not been separately confirmed by SparkFun.

Original part authors are credited in each package: Adafruit, kattni, bs,
SparkFun, and Ho Yun “Bobby” Chan.

These artwork licenses also apply to the adapted artwork in the previews; the
repository's MIT code license does not replace them. No PinoutDB artwork is used.
See the [authoring guide](../features/illustrated-devices.md) to contribute another
documented physical variant.

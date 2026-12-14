"""Portable device definitions, illustration geometry and readiness checks.

Packages contain data only. AI clients interpret photographs; this module never
infers pin identities or executes SVG supplied by a client.
"""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .model import ConnectorKind, Device, DevicePin, PinRole, Point

Number = Annotated[float, Field(allow_inf_nan=False)]
Positive = Annotated[float, Field(gt=0, allow_inf_nan=False)]
Color = Annotated[str, Field(pattern=r"^(#[0-9a-fA-F]{6}|none)$")]
Identifier = Annotated[str, Field(pattern=r"^[a-z0-9][a-z0-9_-]{0,79}$")]


class PackageModel(BaseModel):
    """Reject misspelled fields rather than silently dropping client input."""

    model_config = ConfigDict(extra="forbid")


class Coordinate(PackageModel):
    x: Number
    y: Number


class Rectangle(PackageModel):
    kind: Literal["rect"] = "rect"
    x: Number
    y: Number
    width: Positive
    height: Positive
    radius: Annotated[float, Field(ge=0, allow_inf_nan=False)] = 0
    fill: Color = "#333333"
    stroke: Color = "#222222"


class Circle(PackageModel):
    kind: Literal["circle"] = "circle"
    x: Number
    y: Number
    radius: Positive
    fill: Color = "#C8C8C8"
    stroke: Color = "#222222"


class Polygon(PackageModel):
    kind: Literal["polygon"] = "polygon"
    points: Annotated[list[Coordinate], Field(min_length=3, max_length=100)]
    fill: Color = "#333333"
    stroke: Color = "#222222"


class Marking(PackageModel):
    kind: Literal["text"] = "text"
    x: Number
    y: Number
    text: Annotated[str, Field(min_length=1, max_length=80)]
    size: Annotated[float, Field(ge=3, le=40, allow_inf_nan=False)] = 8
    fill: Color = "#FFFFFF"


Primitive = Annotated[Rectangle | Circle | Polygon | Marking, Field(discriminator="kind")]


class IllustratedConnector(PackageModel):
    """A named socket's cable entry point on the edge of the artwork."""

    kind: ConnectorKind
    edge: Literal["top", "right", "bottom", "left"]
    position: Coordinate


class Illustration(PackageModel):
    """Coordinates are local SVG units; pin labels are drawn separately."""

    width: Positive
    height: Positive
    elements: Annotated[list[Primitive], Field(min_length=1, max_length=500)]
    anchors: dict[str, Coordinate] = Field(default_factory=dict)
    label_positions: dict[str, Coordinate] = Field(default_factory=dict)
    connectors: dict[Identifier, IllustratedConnector] = Field(default_factory=dict)

    @model_validator(mode="after")
    def check_bounds(self) -> Illustration:
        anchors = [(point.x, point.y) for point in self.anchors.values()]
        if len(set(anchors)) != len(anchors):
            raise ValueError("Distinct pins must have distinct illustration anchors")
        points = list(self.anchors.values()) + list(self.label_positions.values())
        edges = {"top": 0, "right": self.width, "bottom": self.height, "left": 0}
        for name, connector in self.connectors.items():
            point = connector.position
            coordinate = point.x if connector.edge in ("left", "right") else point.y
            if coordinate != edges[connector.edge]:
                raise ValueError(f"Connector '{name}' must be on the {connector.edge} edge")
            points.append(point)
        for element in self.elements:
            if isinstance(element, Rectangle):
                points.extend(
                    [
                        Coordinate(x=element.x, y=element.y),
                        Coordinate(x=element.x + element.width, y=element.y + element.height),
                    ]
                )
            elif isinstance(element, Circle):
                points.extend(
                    [
                        Coordinate(x=element.x - element.radius, y=element.y - element.radius),
                        Coordinate(x=element.x + element.radius, y=element.y + element.radius),
                    ]
                )
            elif isinstance(element, Polygon):
                points.extend(element.points)
            else:
                points.append(Coordinate(x=element.x, y=element.y))
        if any(not (0 <= p.x <= self.width and 0 <= p.y <= self.height) for p in points):
            raise ValueError("Illustration geometry and anchors must be within width/height")
        return self


class PackagePin(PackageModel):
    name: Annotated[str, Field(min_length=1, max_length=50)]
    role: PinRole | None = None
    confirmed: bool = False


class FootprintPin(PackageModel):
    column: Literal["b", "c", "d", "e", "f", "g", "h", "i"]
    row: Annotated[int, Field(ge=0, le=62)]


class Footprint(PackageModel):
    """Top-down seating on a 2.54 mm breadboard grid.

    Body bounds use grid units relative to column b / the first device row.
    Illustration coordinates map uniformly to those physical body bounds.
    """

    confirmed: bool = False
    pitch_mm: Literal[2.54] = 2.54
    pins: dict[str, FootprintPin]
    body_x: Number = -0.5
    body_y: Number = -0.5
    body_width: Positive
    body_height: Positive

    @model_validator(mode="after")
    def check_seats(self) -> Footprint:
        if not self.pins:
            raise ValueError("Footprint requires pin seats")
        seats = [(p.column, p.row) for p in self.pins.values()]
        if len(set(seats)) != len(seats):
            raise ValueError("Two pins cannot occupy the same breadboard hole")
        # a-e and f-j are connected internally on each row.
        strips = [("left" if col < "f" else "right", row) for col, row in seats]
        if len(set(strips)) != len(strips):
            raise ValueError("Footprint shorts distinct pins on the same breadboard strip")
        if self.body_y < -1 or self.body_x < -1 or self.body_x + self.body_width > 11:
            raise ValueError("Footprint body extends beyond the supported breadboard area")
        for pin in self.pins.values():
            x = footprint_column_offset(pin.column)
            if not (
                self.body_x <= x <= self.body_x + self.body_width
                and self.body_y <= pin.row <= self.body_y + self.body_height
            ):
                raise ValueError("Footprint pin seats must be inside the body bounds")
        return self


def footprint_column_offset(column: str) -> int:
    """Column distance from b, including the two extra trench pitches."""
    return ord(column) - ord("b") + (2 if column >= "f" else 0)


class Question(PackageModel):
    area: Literal["appearance", "electrical", "footprint", "connector"]
    question: Annotated[str, Field(min_length=1)]


class DevicePackage(PackageModel):
    format_version: Literal[1] = 1
    id: Identifier
    name: Annotated[str, Field(min_length=1, max_length=100)]
    category: str = "sensors"
    description: str = ""
    manufacturer: str | None = None
    variant: str | None = None
    datasheet_url: str | None = None
    references: list[str] = Field(default_factory=list)
    attribution: str | None = None
    license: str | None = None
    pins: list[PackagePin] = Field(default_factory=list)
    electrical_confirmed: bool = False
    voltage: str | None = None
    protocols: list[str] = Field(default_factory=list)
    i2c_address: Annotated[int, Field(ge=0, le=127)] | None = None
    color: Color = "#28734A"
    illustration: Illustration | None = None
    footprint: Footprint | None = None
    questions: list[Question] = Field(default_factory=list)

    @model_validator(mode="after")
    def check_pin_names(self) -> DevicePackage:
        names = {p.name for p in self.pins}
        if len(names) != len(self.pins):
            raise ValueError("Pin names must be unique; use distinct IDs for repeated GND pins")
        mappings = []
        if self.illustration:
            mappings.extend([self.illustration.anchors, self.illustration.label_positions])
        if self.footprint:
            mappings.append(self.footprint.pins)
        if any(set(mapping) - names for mapping in mappings):
            raise ValueError("Anchors, labels and footprint seats must refer to defined pins")
        return self

    def readiness(self) -> dict:
        """Report independent blockers, without mistaking validation for verification."""
        electrical = []
        appearance = []
        footprint = []
        if not self.pins:
            electrical.append("Identify the device pins")
        for pin in self.pins:
            if pin.role is None or not pin.confirmed:
                electrical.append(f"Confirm identity and role of pin {pin.name}")
        if not self.electrical_confirmed or not self.voltage:
            electrical.append("Confirm electrical specifications and operating voltage")
        if not self.illustration:
            appearance.append("Add an illustration")
        else:
            missing = {p.name for p in self.pins} - self.illustration.anchors.keys()
            appearance.extend(f"Locate connection point for {name}" for name in sorted(missing))
        if not self.footprint or not self.footprint.confirmed:
            footprint.append("Confirm a physical breadboard footprint")
        if self.footprint:
            missing = {p.name for p in self.pins} - self.footprint.pins.keys()
            footprint.extend(f"Locate breadboard seat for {name}" for name in sorted(missing))
            if self.illustration and not appearance:
                fp, art = self.footprint, self.illustration
                sx, sy = fp.body_width / art.width, fp.body_height / art.height
                if abs(sx - sy) > 0.001:
                    footprint.append("Illustration aspect ratio must match physical body bounds")
                for name, anchor in art.anchors.items():
                    seat = fp.pins.get(name)
                    if seat and (
                        abs(fp.body_x + anchor.x * sx - footprint_column_offset(seat.column)) > 0.02
                        or abs(fp.body_y + anchor.y * sy - seat.row) > 0.02
                    ):
                        footprint.append(f"Illustrated anchor for {name} does not match its seat")
        groups = {"electrical": electrical, "appearance": appearance, "footprint": footprint}
        for question in self.questions:
            groups.setdefault(question.area, []).append(question.question)
        return {
            "preview_ready": self.illustration is not None,
            "schematic_ready": not electrical,
            "illustrated_ready": not electrical and not appearance,
            "breadboard_ready": not electrical and not footprint,
            "cable_ready": bool(
                self.illustration
                and self.illustration.connectors
                and not groups.get("connector")
                and not any(q.area == "appearance" for q in self.questions)
            ),
            "blockers": groups,
        }

    def cable_connector(self, name: str) -> IllustratedConnector:
        """Resolve an illustrated socket without applying GPIO pin readiness checks."""
        if not self.illustration or name not in self.illustration.connectors:
            ports = ", ".join(self.illustration.connectors) if self.illustration else ""
            raise ValueError(
                f"Unknown device port '{name}' on package '{self.id}'. "
                f"Available ports: {ports or 'none'}"
            )
        if not self.readiness()["cable_ready"]:
            raise ValueError(f"Resolve cable illustration questions for package '{self.id}'")
        return self.illustration.connectors[name]

    def to_device(self, appearance: str = "generic", *, preview: bool = False) -> Device:
        if appearance not in ("generic", "illustrated"):
            raise ValueError("appearance must be generic or illustrated")
        ready = self.readiness()
        if not preview and not ready["schematic_ready"]:
            raise ValueError(f"Device {self.id} is a draft: {ready['blockers']['electrical']}")
        art = self.illustration if appearance == "illustrated" else None
        if art and not preview and ready["blockers"]["appearance"]:
            raise ValueError(f"Illustration incomplete: {ready['blockers']['appearance']}")
        generic_positions = {}
        banks = {"left": 0, "right": 0}
        for pin in self.pins:
            seat = self.footprint.pins.get(pin.name) if self.footprint else None
            side = "right" if seat and seat.column >= "f" else "left"
            generic_positions[pin.name] = Point(
                115 if side == "right" else 5, 15 + banks[side] * 14
            )
            banks[side] += 1
        pins = [
            DevicePin(
                name=pin.name,
                role=pin.role or PinRole.GPIO,
                position=(
                    Point(art.anchors[pin.name].x, art.anchors[pin.name].y)
                    if art and pin.name in art.anchors
                    else generic_positions[pin.name]
                ),
            )
            for pin in self.pins
            if not art or pin.name in art.anchors
        ]
        return Device(
            name=self.name,
            pins=pins,
            width=art.width if art else 120,
            height=art.height if art else max(50, max(banks.values()) * 14 + 15),
            color=self.color,
            type_id=self.id,
            description=self.description,
            category=self.category,
            url=self.datasheet_url,
            i2c_address=self.i2c_address,
            illustration=art,
            device_package=self,
        )

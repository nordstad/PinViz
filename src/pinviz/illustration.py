"""Render the restricted device illustration vocabulary as ordinary SVG."""

import drawsvg as draw

from .device_package import Circle, Illustration, Marking, Polygon, Rectangle


def draw_illustration(
    canvas: draw.Drawing | draw.Group,
    art: Illustration,
    x: float = 0,
    y: float = 0,
    scale: float = 1,
    *,
    device_name: str | None = None,
) -> None:
    group = draw.Group(
        transform=f"translate({x} {y}) scale({scale})",
        data_pinviz_role="device-body",
        data_device=device_name,
    )
    for element in art.elements:
        if isinstance(element, Rectangle):
            shape = draw.Rectangle(
                element.x,
                element.y,
                element.width,
                element.height,
                rx=element.radius,
                fill=element.fill,
                stroke=element.stroke,
                stroke_width=1,
            )
        elif isinstance(element, Circle):
            shape = draw.Circle(
                element.x,
                element.y,
                element.radius,
                fill=element.fill,
                stroke=element.stroke,
                stroke_width=1,
            )
        elif isinstance(element, Polygon):
            shape = draw.Lines(
                *[v for p in element.points for v in (p.x, p.y)],
                close=True,
                fill=element.fill,
                stroke=element.stroke,
                stroke_width=1,
            )
        elif isinstance(element, Marking):
            shape = draw.Text(
                element.text,
                element.size,
                element.x,
                element.y,
                font_family="Arial, sans-serif",
                fill=element.fill,
                text_anchor="middle",
            )
        group.append(shape)
    canvas.append(group)

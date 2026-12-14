"""Draw schematic socket connections independently of GPIO wires."""

import drawsvg as draw

from .illustration import draw_illustration
from .layout.types import RoutedCable
from .model import ConnectorEdge, ConnectorKind
from .theme import ColorScheme

CABLE_COLORS = {
    ConnectorKind.USB: "#337cc0",
    ConnectorKind.CSI: "#b77924",
    ConnectorKind.HDMI: "#8a67bd",
    ConnectorKind.ETHERNET: "#228474",
}


def draw_cable(dwg: draw.Drawing, cable: RoutedCable, colors: ColorScheme) -> None:
    """Draw a cable, its two plugs, and the labeled peripheral."""
    color = CABLE_COLORS[cable.port.kind]
    ribbon = cable.port.kind == ConnectorKind.CSI
    bottom = cable.port.edge == ConnectorEdge.BOTTOM
    start, end = cable.start, cable.end
    group = draw.Group(
        data_pinviz_role="cable",
        data_board_port=cable.connection.board_port,
        data_device_port=cable.connection.device_port,
    )
    path = draw.Path(fill="none", stroke=color, stroke_width=11 if ribbon else 5)
    path.M(start.x, start.y)
    if bottom:
        bend_y = (cable.bend_start_y + end.y) / 2
        path.V(cable.bend_start_y).C(start.x, bend_y, end.x, bend_y, end.x, end.y)
    else:
        bend_x = (start.x + end.x) / 2
        path.C(bend_x, start.y, bend_x, end.y, end.x, end.y)
    group.append(path)
    if ribbon:
        group.append(draw.Path(d=path.args["d"], fill="none", stroke="#f8d690", stroke_width=5))

    art = cable.artwork
    if art:
        artwork_group = draw.Group(
            transform=(
                f"translate({cable.card.x + art.origin.x} {cable.card.y + art.origin.y}) "
                f"rotate({art.rotation})"
            )
        )
        draw_illustration(artwork_group, art.illustration, device_name=cable.connection.device)
        group.append(artwork_group)
    else:
        group.append(
            draw.Rectangle(
                cable.card.x,
                cable.card.y,
                cable.width,
                cable.height,
                rx=7,
                fill=colors.table_background,
                stroke=color,
                stroke_width=1.5,
            )
        )
    plug_width, plug_height = (16, 11) if bottom else (11, 16 if ribbon else 12)
    for point in (start, end):
        group.append(
            draw.Rectangle(
                point.x - plug_width / 2,
                point.y - plug_height / 2,
                plug_width,
                plug_height,
                rx=2,
                fill=color,
                stroke=colors.canvas_background,
                stroke_width=1,
            )
        )
    group.append(
        draw.Text(
            cable.connection.device,
            13,
            cable.card.x + (cable.width / 2 if art else 12),
            cable.card.y + cable.height - 27,
            fill=colors.text_primary,
            font_family="Arial, sans-serif",
            font_weight="bold",
            text_anchor="middle" if art else None,
        )
    )
    group.append(
        draw.Text(
            cable.port.label,
            11,
            cable.card.x + (cable.width / 2 if art else 12),
            cable.card.y + cable.height - 11,
            fill=colors.text_secondary,
            font_family="Arial, sans-serif",
            text_anchor="middle" if art else None,
        )
    )
    dwg.append(group)

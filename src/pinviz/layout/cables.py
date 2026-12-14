"""Position cable peripherals around a board without using the GPIO lanes."""

from collections import Counter
from dataclasses import dataclass

from ..model import BoardConnector, CableConnection, ConnectorEdge, Point
from .types import CableArtwork, RoutedCable

CARD_HEIGHT = 48.0
CARD_GAP = 12.0
SIDE_CLEARANCE = 64.0
BOTTOM_STEM = 22.0
BOTTOM_FAN = 52.0
ART_LABEL_HEIGHT = 42.0
ART_EDGES = ("top", "right", "bottom", "left")


@dataclass
class CablePeripheral:
    width: float
    height: float
    anchor: Point
    artwork: CableArtwork | None = None


def cable_peripheral(cable: CableConnection, port: BoardConnector) -> CablePeripheral:
    # Allow for wide characters in a 13px bold name or an 11px port label.
    width = max(120.0, len(cable.device) * 9.0, len(port.label) * 8.0) + 24.0
    bottom = port.edge == ConnectorEdge.BOTTOM
    if cable.package is None:
        anchor = Point(width / 2, 0) if bottom else Point(width, CARD_HEIGHT / 2)
        return CablePeripheral(width, CARD_HEIGHT, anchor)

    art = cable.package.illustration
    connector = cable.resolve_device_port()
    assert art is not None and connector is not None  # resolved when diagram ports are validated
    target_edge = "top" if bottom else "right"
    turns = (ART_EDGES.index(target_edge) - ART_EDGES.index(connector.edge)) % 4
    x, y = connector.position.x, connector.position.y
    art_width, art_height = (art.height, art.width) if turns % 2 else (art.width, art.height)
    # Rotate clockwise and move the rotated bounds back into positive coordinates.
    anchor = (
        Point(x, y),
        Point(art.height - y, x),
        Point(art.width - x, art.height - y),
        Point(y, art.width - x),
    )[turns]
    origin = (Point(0, 0), Point(art.height, 0), Point(art.width, art.height), Point(0, art.width))[
        turns
    ]
    width = max(width, art_width)
    art_left = (width - art_width) / 2
    return CablePeripheral(
        width,
        art_height + ART_LABEL_HEIGHT,
        Point(art_left + anchor.x, anchor.y),
        CableArtwork(art, Point(art_left + origin.x, origin.y), turns * 90),
    )


def route_cables(
    cables: list[CableConnection],
    ports: dict[str, BoardConnector],
    peripherals: dict[str, CablePeripheral],
    board_position: Point,
    gpio_bottom: float,
    left_margin: float,
) -> list[RoutedCable]:
    routed: list[RoutedCable] = []
    bottom_ports: list[CableConnection] = []
    card_bottom = board_position.y - CARD_GAP

    for cable in sorted(cables, key=lambda cable: ports[cable.board_port].position.y):
        port = ports[cable.board_port]
        if port.edge == ConnectorEdge.BOTTOM:
            bottom_ports.append(cable)
            continue

        start = Point(board_position.x + port.position.x, board_position.y + port.position.y)
        peripheral = peripherals[cable.board_port]
        y = max(start.y - peripheral.anchor.y, card_bottom + CARD_GAP)
        x = board_position.x - SIDE_CLEARANCE - peripheral.width
        end = Point(x + peripheral.anchor.x, y + peripheral.anchor.y)
        routed.append(
            RoutedCable(
                cable,
                port,
                start,
                end,
                Point(x, y),
                peripheral.width,
                peripheral.height,
                y,
                peripheral.artwork,
            )
        )
        card_bottom = y + peripheral.height

    if bottom_ports:
        housing_use = Counter(ports[cable.board_port].housing_center_x for cable in bottom_ports)
        anchors = {}
        for cable in bottom_ports:
            port = ports[cable.board_port]
            center = port.housing_center_x
            anchors[cable.board_port] = (
                center if center is not None and housing_use[center] == 1 else port.position.x
            )
        bottom_ports.sort(key=lambda cable: anchors[cable.board_port])
        widths = [peripherals[cable.board_port].width for cable in bottom_ports]
        group_width = sum(widths) + CARD_GAP * (len(widths) - 1)
        first_x = anchors[bottom_ports[0].board_port]
        last_x = anchors[bottom_ports[-1].board_port]
        x = max(left_margin, board_position.x + (first_x + last_x - group_width) / 2)
        bend_y = max(gpio_bottom, card_bottom) + BOTTOM_STEM
        y = bend_y + BOTTOM_FAN
        for cable, width in zip(bottom_ports, widths, strict=True):
            port = ports[cable.board_port]
            peripheral = peripherals[cable.board_port]
            start = Point(
                board_position.x + anchors[cable.board_port], board_position.y + port.position.y
            )
            end = Point(x + peripheral.anchor.x, y)
            routed.append(
                RoutedCable(
                    cable,
                    port,
                    start,
                    end,
                    Point(x, y),
                    width,
                    peripheral.height,
                    bend_y,
                    peripheral.artwork,
                )
            )
            x += width + CARD_GAP

    return routed

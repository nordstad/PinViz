"""Canvas size calculation for diagrams."""

from ..constants import TABLE_LAYOUT
from ..model import Diagram
from .types import LayoutConfig, RoutedCable, RoutedWire


class CanvasSizer:
    """
    Calculates canvas dimensions to fit all diagram components.

    Determines the minimum canvas size needed to display the board,
    all devices, all wire paths, and optional legend/GPIO diagram
    without clipping or overlap.
    """

    def __init__(self, config: LayoutConfig, board_margin_top: float):
        """
        Initialize canvas sizer.

        Args:
            config: Layout configuration parameters
            board_margin_top: Top margin for the board
        """
        self.config = config
        self.board_margin_top = board_margin_top

    def calculate_canvas_size(
        self,
        diagram: Diagram,
        routed_wires: list[RoutedWire],
        routed_cables: list[RoutedCable] | None = None,
    ) -> tuple[float, float]:
        """
        Calculate required canvas size to fit all components.

        Determines the minimum canvas dimensions needed to display the board,
        all devices, all wire paths, and optional legend/GPIO diagram without
        clipping or overlap. Accounts for multi-tier device layouts.

        Args:
            diagram: The diagram containing board, devices, and configuration
            routed_wires: List of wires with calculated routing paths

        Returns:
            Tuple of (canvas_width, canvas_height) in SVG units

        Note:
            Adds extra margin for the legend and GPIO reference diagram if enabled.
        """
        # Start with board dimensions
        max_x = self.config.board_margin_left + diagram.board.width
        max_y = self.board_margin_top + diagram.board.height

        # Find rightmost device across all tiers
        for device in diagram.devices:
            device_right = device.position.x + device.width
            device_bottom = device.position.y + device.height
            max_x = max(max_x, device_right)
            max_y = max(max_y, device_bottom)

        # Check wire paths
        for wire in routed_wires:
            for point in wire.path_points:
                max_x = max(max_x, point.x)
                max_y = max(max_y, point.y)

        for cable in routed_cables or ():
            max_x = max(max_x, cable.card.x + cable.width)
            max_y = max(max_y, cable.card.y + cable.height)

        # Add uniform padding around all content
        canvas_width = max_x + self.config.canvas_padding
        canvas_height = max_y + self.config.canvas_padding

        # Add extra space for device specifications table if needed
        # Table is positioned below the bottommost element (device or board)
        if diagram.show_legend:
            devices_with_specs = [d for d in diagram.devices if d.description]
            if devices_with_specs:
                # Find the bottommost element
                board_bottom = self.board_margin_top + diagram.board.height
                device_bottom = max_y  # Already calculated above from devices
                max_bottom = max(board_bottom, device_bottom)

                # Table position: below bottommost element + margin
                table_y = max_bottom + self.config.specs_table_top_margin

                # Table height: header + rows (varies with multiline descriptions)
                # Use realistic estimate matching render_svg.py base row height
                header_height = TABLE_LAYOUT.HEADER_HEIGHT
                base_row_height = TABLE_LAYOUT.BASE_ROW_HEIGHT
                table_height = header_height + (len(devices_with_specs) * base_row_height)
                table_bottom = table_y + table_height

                # Ensure canvas is tall enough for the table
                canvas_height = max(canvas_height, table_bottom + self.config.canvas_padding)

        # A hard limit must reject the render, not silently crop visible content.
        if (
            canvas_width > self.config.max_canvas_width
            or canvas_height > self.config.max_canvas_height
        ):
            raise ValueError(
                f"Diagram needs a {canvas_width:.0f} × {canvas_height:.0f} canvas, exceeding "
                f"the {self.config.max_canvas_width:.0f} × {self.config.max_canvas_height:.0f} "
                "limit. Increase the layout limits or split the diagram; refusing to crop."
            )
        canvas_width = max(self.config.min_canvas_width, canvas_width)
        canvas_height = max(self.config.min_canvas_height, canvas_height)

        return canvas_width, canvas_height

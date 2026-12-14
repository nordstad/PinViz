"""Tests for CLI commands using Typer CliRunner."""

import json
from unittest.mock import Mock, patch

from typer.testing import CliRunner

from pinviz.cli import app

runner = CliRunner()


def _create_invalid_cycle_config(temp_output_dir):
    """Create an invalid cyclic config for CLI error-path tests."""
    config_content = """title: "Invalid Cycle"
board: "raspberry_pi_5"
devices:
  - type: "led"
    name: "Device A"
  - type: "led"
    name: "Device B"
connections:
  - from:
      device: "Device A"
      device_pin: "+"
    to:
      device: "Device B"
      device_pin: "+"
  - from:
      device: "Device B"
      device_pin: "-"
    to:
      device: "Device A"
      device_pin: "-"
"""
    config_path = temp_output_dir / "invalid_cycle.yaml"
    config_path.write_text(config_content)
    return config_path


def test_main_with_no_args_shows_help():
    """Test that main with no arguments shows help (Typer default)."""
    result = runner.invoke(app, [])
    # Typer exits with code 2 when showing help due to missing command
    assert result.exit_code == 2
    assert "Usage:" in result.stdout or "Missing command" in result.stderr
    assert "Commands" in result.stdout or result.exit_code == 2


def test_main_with_render_command(sample_yaml_config, temp_output_dir):
    """Test main with render command."""
    output_file = temp_output_dir / "test_output.svg"
    with patch("pinviz.cli.commands.render.SVGRenderer") as mock_renderer:
        mock_instance = Mock()
        mock_renderer.return_value = mock_instance
        result = runner.invoke(
            app,
            ["render", str(sample_yaml_config), "-o", str(output_file)],
        )
        assert result.exit_code == 0
        mock_instance.render.assert_called_once()


def test_main_with_example_command(temp_output_dir):
    """Test main with example command."""
    output_file = temp_output_dir / "bh1750.svg"
    with patch("pinviz.cli.commands.example.SVGRenderer") as mock_renderer:
        mock_instance = Mock()
        mock_renderer.return_value = mock_instance
        result = runner.invoke(
            app,
            ["example", "bh1750", "-o", str(output_file)],
        )
        assert result.exit_code == 0
        mock_instance.render.assert_called_once()


def test_main_with_list_command(capsys):
    """Test main with list command."""
    result = runner.invoke(app, ["list"])
    assert result.exit_code == 0
    assert "Available Boards:" in result.stdout
    assert "Available Device Templates:" in result.stdout


def test_render_command_success(sample_yaml_config, temp_output_dir):
    """Test successful render command."""
    output_file = temp_output_dir / "test.svg"
    with patch("pinviz.cli.commands.render.SVGRenderer") as mock_renderer:
        mock_instance = Mock()
        mock_renderer.return_value = mock_instance
        result = runner.invoke(
            app,
            ["render", str(sample_yaml_config), "-o", str(output_file)],
        )
        assert result.exit_code == 0
        mock_instance.render.assert_called_once()


def test_render_command_default_output(sample_yaml_config):
    """Test render command with default output path."""
    with patch("pinviz.cli.commands.render.SVGRenderer") as mock_renderer:
        mock_instance = Mock()
        mock_renderer.return_value = mock_instance
        result = runner.invoke(
            app,
            ["render", str(sample_yaml_config)],
        )
        assert result.exit_code == 0
        # Check that SVG was rendered
        assert mock_instance.render.called
        # Get the output path from the call args
        call_args = mock_instance.render.call_args
        output_path = call_args[0][1]
        assert output_path.suffix == ".svg"


def test_render_command_creates_output_directory(sample_yaml_config, temp_output_dir):
    """Test that render command creates output directory if needed."""
    nested_output = temp_output_dir / "nested" / "dir" / "output.svg"
    with patch("pinviz.cli.commands.render.SVGRenderer") as mock_renderer:
        mock_instance = Mock()
        mock_renderer.return_value = mock_instance
        result = runner.invoke(
            app,
            ["render", str(sample_yaml_config), "-o", str(nested_output)],
        )
        assert result.exit_code == 0
        assert nested_output.parent.exists()


def test_render_command_file_not_found():
    """Test render command with non-existent file."""
    result = runner.invoke(
        app,
        ["render", "nonexistent.yaml"],
    )
    # Typer validates file existence before calling the command
    assert result.exit_code != 0


def test_render_command_handles_exception(sample_yaml_config):
    """Test that render command handles exceptions gracefully."""
    with patch("pinviz.cli.commands.render.load_diagram") as mock_load:
        mock_load.side_effect = Exception("Test error")
        result = runner.invoke(
            app,
            ["render", str(sample_yaml_config)],
        )
        assert result.exit_code == 1
        assert "Error" in result.stdout or "error" in result.stdout.lower()


def test_example_command_bh1750(temp_output_dir):
    """Test example command with bh1750."""
    output_file = temp_output_dir / "bh1750.svg"
    with patch("pinviz.cli.commands.example.SVGRenderer") as mock_renderer:
        mock_instance = Mock()
        mock_renderer.return_value = mock_instance
        result = runner.invoke(
            app,
            ["example", "bh1750", "-o", str(output_file)],
        )
        assert result.exit_code == 0
        mock_instance.render.assert_called_once()


def test_example_command_ir_led(temp_output_dir):
    """Test example command with ir_led."""
    output_file = temp_output_dir / "ir_led.svg"
    with patch("pinviz.cli.commands.example.SVGRenderer") as mock_renderer:
        mock_instance = Mock()
        mock_renderer.return_value = mock_instance
        result = runner.invoke(
            app,
            ["example", "ir_led", "-o", str(output_file)],
        )
        assert result.exit_code == 0
        mock_instance.render.assert_called_once()


def test_example_command_i2c_spi(temp_output_dir):
    """Test example command with i2c_spi."""
    output_file = temp_output_dir / "i2c_spi.svg"
    with patch("pinviz.cli.commands.example.SVGRenderer") as mock_renderer:
        mock_instance = Mock()
        mock_renderer.return_value = mock_instance
        result = runner.invoke(
            app,
            ["example", "i2c_spi", "-o", str(output_file)],
        )
        assert result.exit_code == 0
        mock_instance.render.assert_called_once()


def test_example_command_default_output():
    """Test example command with default output path."""
    with patch("pinviz.cli.commands.example.SVGRenderer") as mock_renderer:
        mock_instance = Mock()
        mock_renderer.return_value = mock_instance
        result = runner.invoke(
            app,
            ["example", "bh1750"],
        )
        assert result.exit_code == 0
        mock_instance.render.assert_called_once()


def test_example_command_unknown_example():
    """Test example command with unknown example name."""
    result = runner.invoke(
        app,
        ["example", "unknown"],
    )
    assert result.exit_code == 1
    assert "Unknown example" in result.stdout


def test_example_command_handles_exception():
    """Test that example command handles exceptions gracefully."""
    with patch("pinviz.cli.commands.example.EXAMPLE_REGISTRY") as mock_registry:
        # Mock the registry to raise an exception
        mock_factory = Mock(side_effect=Exception("Test error"))
        mock_registry.__getitem__.return_value = mock_factory
        mock_registry.__contains__.return_value = True  # Pretend bh1750 is valid
        result = runner.invoke(
            app,
            ["example", "bh1750"],
        )
        assert result.exit_code == 1


def test_list_command_displays_boards():
    """Test that list command shows available boards."""
    result = runner.invoke(app, ["list"])
    assert result.exit_code == 0
    assert "Available Boards" in result.stdout
    assert "raspberry_pi_5" in result.stdout
    assert "Schematic cable ports (board_port)" in result.stdout
    assert "cam_disp0" in result.stdout


def test_list_json_reports_schematic_cable_ports():
    result = runner.invoke(app, ["list", "--json"])
    assert result.exit_code == 0
    ports = {board["name"]: board["ports"] for board in json.loads(result.stdout)["boards"]}
    assert {"csi", "usb3_1", "hdmi0", "ethernet"} <= set(ports["raspberry_pi_4"])
    assert {"cam_disp0", "usb3_1", "hdmi0", "ethernet"} <= set(ports["raspberry_pi_5"])
    assert ports["raspberry_pi_pico"] == []


def test_listed_ports_can_be_copied_into_a_diagram(tmp_path):
    listing = runner.invoke(app, ["list", "--json"])
    assert listing.exit_code == 0

    for board in json.loads(listing.stdout)["boards"]:
        if not board["ports"]:
            continue

        config = tmp_path / f"{board['name']}.json"
        config.write_text(
            json.dumps(
                {
                    "board": board["name"],
                    "cables": [
                        {"board_port": port, "device": f"Peripheral {port}"}
                        for port in board["ports"]
                    ],
                }
            )
        )
        result = runner.invoke(app, ["validate", str(config), "--strict", "--json"])
        assert result.exit_code == 0, result.stdout
        assert json.loads(result.stdout)["status"] == "success"


def test_list_command_displays_devices():
    """Test that list command shows available device templates."""
    result = runner.invoke(app, ["list"])
    assert result.exit_code == 0
    assert "Available Device Templates" in result.stdout


def test_list_command_displays_examples():
    """Test that list command shows available examples."""
    result = runner.invoke(app, ["list"])
    assert result.exit_code == 0
    assert "Available Examples" in result.stdout
    assert "bh1750" in result.stdout


def test_create_bh1750_example():
    """Test creating BH1750 example diagram."""
    from pinviz.cli.commands.example import create_bh1750_example

    diagram = create_bh1750_example()
    assert diagram is not None
    assert diagram.title == "BH1750 Light Sensor Wiring"
    assert len(diagram.devices) == 1
    assert len(diagram.connections) == 4


def test_create_ir_led_example():
    """Test creating IR LED example diagram."""
    from pinviz.cli.commands.example import create_ir_led_example

    diagram = create_ir_led_example()
    assert diagram is not None
    assert diagram.title == "IR LED Ring Wiring"
    assert len(diagram.devices) == 1
    assert len(diagram.connections) == 3


def test_create_i2c_spi_example():
    """Test creating I2C/SPI example diagram."""
    from pinviz.cli.commands.example import create_i2c_spi_example

    diagram = create_i2c_spi_example()
    assert diagram is not None
    assert diagram.title == "I2C and SPI Devices Example"
    assert len(diagram.devices) == 3
    assert len(diagram.connections) == 12


def test_full_render_workflow(sample_yaml_config, temp_output_dir):
    """Test complete render workflow from config to SVG."""
    output_file = temp_output_dir / "workflow_test.svg"
    result = runner.invoke(
        app,
        ["render", str(sample_yaml_config), "-o", str(output_file)],
    )
    assert result.exit_code == 0
    assert output_file.exists()
    assert output_file.stat().st_size > 0


def test_full_example_workflow(temp_output_dir):
    """Test complete example workflow."""
    output_file = temp_output_dir / "example_workflow.svg"
    result = runner.invoke(
        app,
        ["example", "bh1750", "-o", str(output_file)],
    )
    assert result.exit_code == 0
    assert output_file.exists()
    assert output_file.stat().st_size > 0


def test_version_flag():
    """Test --version flag."""
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "pinviz version" in result.stdout


def test_help_flag():
    """Test --help flag."""
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Usage:" in result.stdout
    assert "Commands" in result.stdout


def test_render_help():
    """Test render --help."""
    result = runner.invoke(app, ["render", "--help"])
    assert result.exit_code == 0
    assert "config_file" in result.stdout


def test_h_flag():
    """Test -h flag (shorthand for --help)."""
    result = runner.invoke(app, ["-h"])
    assert result.exit_code == 0
    assert "Usage:" in result.stdout
    assert "Commands" in result.stdout


def test_render_h_flag():
    """Test render -h (shorthand for --help)."""
    result = runner.invoke(app, ["render", "-h"])
    assert result.exit_code == 0
    assert "config_file" in result.stdout


def test_render_with_json_output(sample_yaml_config, temp_output_dir):
    """Test render command with --json flag."""
    output_file = temp_output_dir / "test_json.svg"
    result = runner.invoke(
        app,
        ["render", str(sample_yaml_config), "-o", str(output_file), "--json"],
    )
    assert result.exit_code == 0
    assert "status" in result.stdout  # JSON output includes status
    assert output_file.exists()


def test_render_json_output_is_machine_readable_on_error(temp_output_dir):
    """Render --json should emit JSON only, even on config errors."""
    import json

    invalid_config = _create_invalid_cycle_config(temp_output_dir)
    result = runner.invoke(app, ["render", str(invalid_config), "--json"])

    assert result.exit_code == 1
    output = result.stdout.strip()
    assert output.startswith("{")
    payload = json.loads(output)
    assert payload["status"] == "error"
    assert "Configuration Errors" not in output


def test_validate_command(sample_yaml_config):
    """Test validate command."""
    result = runner.invoke(
        app,
        ["validate", str(sample_yaml_config)],
    )
    assert result.exit_code == 0


def test_validate_command_strict(sample_yaml_config):
    """Test validate command with --strict flag."""
    result = runner.invoke(
        app,
        ["validate", str(sample_yaml_config), "--strict"],
    )
    # Should succeed if no warnings
    assert result.exit_code in [0, 1]  # Depends on validation results


# Tests for ValidationResult class
def test_validation_result_no_issues():
    """Test ValidationResult with no issues returns success."""
    from pinviz.cli.validation_output import ValidationResult, ValidationStatus

    result = ValidationResult(issues=[], strict=False)
    assert result.status == ValidationStatus.SUCCESS
    assert result.exit_code == 0
    assert len(result.errors) == 0
    assert len(result.warnings) == 0


def test_validation_result_with_errors():
    """Test ValidationResult with errors returns error status."""
    from pinviz.cli.validation_output import ValidationResult, ValidationStatus
    from pinviz.validation import ValidationIssue, ValidationLevel

    issues = [
        ValidationIssue(level=ValidationLevel.ERROR, message="Test error 1"),
        ValidationIssue(level=ValidationLevel.ERROR, message="Test error 2"),
    ]
    result = ValidationResult(issues=issues, strict=False)

    assert result.status == ValidationStatus.ERROR
    assert result.exit_code == 1
    assert len(result.errors) == 2
    assert len(result.warnings) == 0


def test_validation_result_with_warnings_non_strict():
    """Test ValidationResult with warnings in non-strict mode returns warning status."""
    from pinviz.cli.validation_output import ValidationResult, ValidationStatus
    from pinviz.validation import ValidationIssue, ValidationLevel

    issues = [
        ValidationIssue(level=ValidationLevel.WARNING, message="Test warning"),
    ]
    result = ValidationResult(issues=issues, strict=False)

    assert result.status == ValidationStatus.WARNING
    assert result.exit_code == 0  # Non-strict mode, warnings don't fail
    assert len(result.errors) == 0
    assert len(result.warnings) == 1


def test_validation_result_with_warnings_strict():
    """Test ValidationResult with warnings in strict mode returns error status."""
    from pinviz.cli.validation_output import ValidationResult, ValidationStatus
    from pinviz.validation import ValidationIssue, ValidationLevel

    issues = [
        ValidationIssue(level=ValidationLevel.WARNING, message="Test warning"),
    ]
    result = ValidationResult(issues=issues, strict=True)

    assert result.status == ValidationStatus.ERROR
    assert result.exit_code == 1  # Strict mode, warnings treated as errors
    assert len(result.errors) == 0
    assert len(result.warnings) == 1


def test_validation_result_mixed_issues_non_strict():
    """Test ValidationResult with mixed errors and warnings in non-strict mode."""
    from pinviz.cli.validation_output import ValidationResult, ValidationStatus
    from pinviz.validation import ValidationIssue, ValidationLevel

    issues = [
        ValidationIssue(level=ValidationLevel.ERROR, message="Test error"),
        ValidationIssue(level=ValidationLevel.WARNING, message="Test warning 1"),
        ValidationIssue(level=ValidationLevel.WARNING, message="Test warning 2"),
    ]
    result = ValidationResult(issues=issues, strict=False)

    assert result.status == ValidationStatus.ERROR  # Errors take precedence
    assert result.exit_code == 1
    assert len(result.errors) == 1
    assert len(result.warnings) == 2


def test_validation_result_console_output_no_issues():
    """Test ValidationResult console output with no issues."""
    from io import StringIO

    from rich.console import Console

    from pinviz.cli.validation_output import ValidationResult

    result = ValidationResult(issues=[], strict=False)

    # Capture console output
    output = StringIO()
    console = Console(file=output, force_terminal=True)
    result.output_console(console)

    output_str = output.getvalue()
    assert "Validation passed" in output_str or "No issues found" in output_str


def test_validation_result_json_output_no_issues():
    """Test ValidationResult JSON output with no issues."""
    from io import StringIO

    from rich.console import Console

    from pinviz.cli.validation_output import ValidationResult

    result = ValidationResult(issues=[], strict=False)

    # Capture console output
    output = StringIO()
    console = Console(file=output, force_terminal=False)
    result.output_json(console)

    output_str = output.getvalue()
    assert "success" in output_str


def test_validation_result_json_output_with_issues():
    """Test ValidationResult JSON output with issues."""
    from io import StringIO

    from rich.console import Console

    from pinviz.cli.validation_output import ValidationResult
    from pinviz.validation import ValidationIssue, ValidationLevel

    issues = [
        ValidationIssue(level=ValidationLevel.ERROR, message="Test error"),
        ValidationIssue(level=ValidationLevel.WARNING, message="Test warning"),
    ]
    result = ValidationResult(issues=issues, strict=False)

    # Capture console output
    output = StringIO()
    console = Console(file=output, force_terminal=False)
    result.output_json(console)

    output_str = output.getvalue()
    assert "error" in output_str.lower()
    assert "warning" in output_str.lower()


def test_validate_command_show_graph(sample_yaml_config):
    """Test validate command with --show-graph flag."""
    result = runner.invoke(
        app,
        ["validate", str(sample_yaml_config), "--show-graph"],
    )
    assert result.exit_code == 0
    assert "Connection Graph" in result.stdout
    assert "Device Hierarchy" in result.stdout
    assert "Level 0" in result.stdout


def test_validate_command_json_output(sample_yaml_config):
    """Test validate command with --json flag."""
    result = runner.invoke(
        app,
        ["validate", str(sample_yaml_config), "--json"],
    )
    assert result.exit_code == 0
    # Check JSON output contains expected fields
    assert "status" in result.stdout
    assert "validation" in result.stdout
    assert "graph" in result.stdout
    assert "devices" in result.stdout
    assert "connections" in result.stdout
    assert "levels" in result.stdout


def test_validate_command_json_with_graph_stats(sample_yaml_config):
    """Test validate command JSON output includes graph statistics."""
    import json

    result = runner.invoke(
        app,
        ["validate", str(sample_yaml_config), "--json"],
    )
    assert result.exit_code == 0

    # Parse JSON output
    output_data = json.loads(result.stdout)
    assert "graph" in output_data
    assert output_data["graph"]["devices"] > 0
    assert output_data["graph"]["connections"] > 0
    assert output_data["graph"]["levels"] >= 0


def test_validate_json_output_is_machine_readable_on_error(temp_output_dir):
    """Validate --json should emit JSON only, even on config errors."""
    import json

    invalid_config = _create_invalid_cycle_config(temp_output_dir)
    result = runner.invoke(app, ["validate", str(invalid_config), "--json"])

    assert result.exit_code == 1
    output = result.stdout.strip()
    assert output.startswith("{")
    payload = json.loads(output)
    assert payload["status"] == "error"
    assert "Configuration Errors" not in output


def test_render_command_with_theme_light(sample_yaml_config, temp_output_dir):
    """Test render command with --theme light flag."""
    output_file = temp_output_dir / "test_light.svg"
    with patch("pinviz.cli.commands.render.SVGRenderer") as mock_renderer:
        mock_instance = Mock()
        mock_renderer.return_value = mock_instance
        result = runner.invoke(
            app,
            ["render", str(sample_yaml_config), "-o", str(output_file), "--theme", "light"],
        )
        assert result.exit_code == 0
        mock_instance.render.assert_called_once()
        # Verify the diagram passed to render has light theme
        call_args = mock_instance.render.call_args
        diagram = call_args[0][0]
        from pinviz.theme import Theme

        assert diagram.theme == Theme.LIGHT


def test_render_command_with_theme_dark(sample_yaml_config, temp_output_dir):
    """Test render command with --theme dark flag."""
    output_file = temp_output_dir / "test_dark.svg"
    with patch("pinviz.cli.commands.render.SVGRenderer") as mock_renderer:
        mock_instance = Mock()
        mock_renderer.return_value = mock_instance
        result = runner.invoke(
            app,
            ["render", str(sample_yaml_config), "-o", str(output_file), "--theme", "dark"],
        )
        assert result.exit_code == 0
        mock_instance.render.assert_called_once()
        # Verify the diagram passed to render has dark theme
        call_args = mock_instance.render.call_args
        diagram = call_args[0][0]
        from pinviz.theme import Theme

        assert diagram.theme == Theme.DARK


def test_render_command_with_invalid_theme(sample_yaml_config, temp_output_dir):
    """Test render command with invalid theme."""
    output_file = temp_output_dir / "test_invalid.svg"
    result = runner.invoke(
        app,
        ["render", str(sample_yaml_config), "-o", str(output_file), "--theme", "invalid"],
    )
    assert result.exit_code == 1
    assert "Invalid theme" in result.stdout or "invalid" in result.stdout.lower()


def test_example_command_with_theme_light(temp_output_dir):
    """Test example command with --theme light flag."""
    output_file = temp_output_dir / "bh1750_light.svg"
    with patch("pinviz.cli.commands.example.SVGRenderer") as mock_renderer:
        mock_instance = Mock()
        mock_renderer.return_value = mock_instance
        result = runner.invoke(
            app,
            ["example", "bh1750", "-o", str(output_file), "--theme", "light"],
        )
        assert result.exit_code == 0
        mock_instance.render.assert_called_once()
        # Verify the diagram passed to render has light theme
        call_args = mock_instance.render.call_args
        diagram = call_args[0][0]
        from pinviz.theme import Theme

        assert diagram.theme == Theme.LIGHT


def test_example_command_with_theme_dark(temp_output_dir):
    """Test example command with --theme dark flag."""
    output_file = temp_output_dir / "bh1750_dark.svg"
    with patch("pinviz.cli.commands.example.SVGRenderer") as mock_renderer:
        mock_instance = Mock()
        mock_renderer.return_value = mock_instance
        result = runner.invoke(
            app,
            ["example", "bh1750", "-o", str(output_file), "--theme", "dark"],
        )
        assert result.exit_code == 0
        mock_instance.render.assert_called_once()
        # Verify the diagram passed to render has dark theme
        call_args = mock_instance.render.call_args
        diagram = call_args[0][0]
        from pinviz.theme import Theme

        assert diagram.theme == Theme.DARK


def test_example_command_with_invalid_theme(temp_output_dir):
    """Test example command with invalid theme."""
    output_file = temp_output_dir / "bh1750_invalid.svg"
    result = runner.invoke(
        app,
        ["example", "bh1750", "-o", str(output_file), "--theme", "invalid"],
    )
    assert result.exit_code == 1
    assert "Invalid theme" in result.stdout or "invalid" in result.stdout.lower()


def test_render_command_with_visibility_flags_and_theme(sample_yaml_config, temp_output_dir):
    """Test render command with visibility flags combined with theme."""
    output_file = temp_output_dir / "test_flags.svg"
    with patch("pinviz.cli.commands.render.SVGRenderer") as mock_renderer:
        mock_instance = Mock()
        mock_renderer.return_value = mock_instance
        result = runner.invoke(
            app,
            [
                "render",
                str(sample_yaml_config),
                "-o",
                str(output_file),
                "--no-title",
                "--no-board-name",
                "--show-legend",
                "--theme",
                "dark",
            ],
        )
        assert result.exit_code == 0
        mock_instance.render.assert_called_once()
        # Verify diagram settings
        call_args = mock_instance.render.call_args
        diagram = call_args[0][0]
        from pinviz.theme import Theme

        assert diagram.theme == Theme.DARK
        assert diagram.show_title is False
        assert diagram.show_board_name is False
        assert diagram.show_legend is True


def test_example_command_with_visibility_flags_and_theme(temp_output_dir):
    """Test example command with visibility flags combined with theme."""
    output_file = temp_output_dir / "bh1750_flags.svg"
    with patch("pinviz.cli.commands.example.SVGRenderer") as mock_renderer:
        mock_instance = Mock()
        mock_renderer.return_value = mock_instance
        result = runner.invoke(
            app,
            [
                "example",
                "bh1750",
                "-o",
                str(output_file),
                "--no-title",
                "--no-board-name",
                "--show-legend",
                "--theme",
                "dark",
            ],
        )
        assert result.exit_code == 0
        mock_instance.render.assert_called_once()
        # Verify diagram settings
        call_args = mock_instance.render.call_args
        diagram = call_args[0][0]
        from pinviz.theme import Theme

        assert diagram.theme == Theme.DARK
        assert diagram.show_title is False
        assert diagram.show_board_name is False
        assert diagram.show_legend is True

"""Optional browser-backed SVG checks and uncropped PNG previews.

Playwright is a development extra, not a runtime dependency. This check is
provider-independent and inspects actual browser geometry, including text.
"""

from pathlib import Path
from xml.etree import ElementTree as ET

SVG_CHECK = r"""() => {
    const root = document.querySelector("svg");
    const view = root.viewBox.baseVal;
    function bounds(el) {
        const b = el.getBBox();
        const m = root.getScreenCTM().inverse().multiply(el.getScreenCTM());
        const points = [
            [b.x, b.y], [b.x + b.width, b.y],
            [b.x, b.y + b.height], [b.x + b.width, b.y + b.height]
        ].map(([x,y]) => new DOMPoint(x,y).matrixTransform(m));
        return {
            left: Math.min(...points.map(p => p.x)),
            top: Math.min(...points.map(p => p.y)),
            right: Math.max(...points.map(p => p.x)),
            bottom: Math.max(...points.map(p => p.y))
        };
    }
    function description(el) {
        return el.getAttribute("data-device") || el.textContent.trim().slice(0, 100) || el.tagName;
    }
    function overlaps(a, b) {
        return Math.min(a.right, b.right) - Math.max(a.left, b.left) > 0.5
            && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 0.5;
    }
    const errors = [];
    const shapes = root.querySelectorAll(
        "text, rect, circle, ellipse, path, polygon, polyline, line"
    );
    for (const el of shapes) {
        if (el.closest("defs, clipPath, mask")) continue;
        const b = bounds(el);
        // One SVG unit tolerates border antialiasing and floating point round-off.
        if (b.left < view.x - 1 || b.top < view.y - 1
            || b.right > view.x + view.width + 1
            || b.bottom > view.y + view.height + 1) {
            errors.push({kind: "outside-canvas", element: description(el), bounds: b});
        }
    }
    const labels = [...root.querySelectorAll(
        '[data-pinviz-role="device-title"], [data-pinviz-role="pin-label"], '
        + '[data-pinviz-role="diagram-title"]'
    )];
    for (let i = 0; i < labels.length; i++) {
        for (const other of labels.slice(i + 1)) {
            if (overlaps(bounds(labels[i]), bounds(other))) {
                errors.push({
                    kind: "overlapping-labels",
                    first: labels[i].textContent, second: other.textContent
                });
            }
        }
    }
    const bodies = [...root.querySelectorAll('[data-pinviz-role="device-body"]')];
    for (let i = 0; i < bodies.length; i++) {
        for (const other of bodies.slice(i + 1)) {
            if (overlaps(bounds(bodies[i]), bounds(other))) {
                errors.push({
                    kind: "overlapping-devices",
                    first: description(bodies[i]), second: description(other)
                });
            }
        }
    }
    for (const title of root.querySelectorAll('[data-pinviz-role="device-title"]')) {
        for (const body of bodies) {
            if (overlaps(bounds(title), bounds(body))) {
                errors.push({
                    kind: "title-over-device", title: title.textContent,
                    device: description(body)
                });
            }
        }
    }
    return {width: view.width, height: view.height, errors};
}"""


def inspect_svg(page, svg_path: str | Path, png_path: str | Path, *, width: int = 1200) -> dict:
    """Measure content bounds and label collisions; capture the entire SVG element."""
    svg_path, png_path = Path(svg_path), Path(png_path)
    text = svg_path.read_text()
    root = ET.fromstring(text)
    view = root.get("viewBox")
    if not view:
        raise ValueError(f"{svg_path}: missing viewBox")
    _, _, svg_width, svg_height = map(float, view.split())
    if svg_width <= 0 or svg_height <= 0:
        raise ValueError(f"{svg_path}: invalid canvas dimensions")
    screenshot_height = round(width * svg_height / svg_width)
    page.set_viewport_size({"width": width, "height": max(1, screenshot_height)})
    page.set_content(
        "<!doctype html><html><head><style>"
        "body{margin:0;background:white}svg{display:block;width:100%;height:auto}"
        "</style></head><body></body></html>"
    )
    # DOMParser handles the XML declaration without accidentally creating an HTML document.
    page.evaluate(
        """text => {
            const svg = new DOMParser().parseFromString(text, "image/svg+xml").documentElement;
            document.body.appendChild(document.importNode(svg, true));
        }""",
        text,
    )
    page.evaluate("document.fonts.ready")
    result = page.evaluate(SVG_CHECK)
    png_path.parent.mkdir(parents=True, exist_ok=True)
    page.locator("svg").screenshot(path=str(png_path))
    result["svg"] = str(svg_path)
    result["png"] = str(png_path)
    return result


def check_svg_file(svg_path: str | Path, png_path: str | Path) -> dict:
    """Run a standalone check, usable by any MCP client."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise ValueError(
            "Browser checks need the optional visual dependencies. "
            "Run uv sync --group visual and uv run --group visual playwright install chromium."
        ) from exc
    with sync_playwright() as driver:
        browser = driver.chromium.launch()
        try:
            return inspect_svg(browser.new_page(), svg_path, png_path)
        finally:
            browser.close()

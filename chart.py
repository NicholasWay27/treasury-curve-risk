"""Write a self-contained figure from the rebuilt analysis."""
from html import escape

INK, TEAL, RUST, GRAY = "#162f46", "#006e69", "#b04c19", "#486175"


def figure(data):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="940" height="470" '
           'viewBox="0 0 940 470" role="img" aria-labelledby="title">',
           '<rect width="940" height="470" rx="14" fill="#f5f8fa"/>']

    def label(x, y, text, size=18, color=INK, weight=400, anchor="start"):
        svg.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Arial,sans-serif" '
                   f'font-size="{size}" fill="{color}" font-weight="{weight}" '
                   f'text-anchor="{anchor}">{escape(text)}</text>')

    def line(x, y, x2, y2, color="#cedae2", width=1):
        svg.append(f'<line x1="{x:.1f}" x2="{x2:.1f}" y1="{y:.1f}" y2="{y2:.1f}" '
                   f'stroke="{color}" stroke-width="{width}"/>')

    def dot(x, y, color):
        svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="{color}" '
                   'stroke="#fff" stroke-width="2"/>')

    svg.append('<title id="title">Monthly Treasury curve reconstruction error in basis points</title>')
    label(36, 46, "A single parallel move missed the April spike", 29, INK, 700)
    label(36, 79, "2025 monthly reconstruction RMSE in basis points   /   Lower is better", 19, GRAY)
    for x, name, color in [(44, "Parallel shift", RUST), (290, "Two factors", GRAY),
                           (518, "Three factors", TEAL)]:
        dot(x, 114, color)
        label(x+17, 120, name, 18, color, 700)
    for value in range(5):
        y = 396 - value*55
        label(62, y+6, str(value), 17, GRAY, anchor="end")
        line(82, y, 875, y)
    for i, month in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()):
        label(82+i*72, 432, month, 17, GRAY, anchor="middle")
    for key, color in [("parallel", RUST), ("two", GRAY), ("three", TEAL)]:
        values = data[key]["monthly_rmse_bp"]
        points = [(82+72*i, 396-55*v) for i, v in enumerate(values)]
        for a, b in zip(points, points[1:]):
            line(*a, *b, color, 3)
        dot(*points[3], color)
    label(319, 162, f"{data['parallel']['monthly_rmse_bp'][3]:.2f} bp", 18, RUST, 700)
    svg.append("</svg>")
    return "\n".join(svg) + "\n"

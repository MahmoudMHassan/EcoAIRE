"""Check Gu et al. (2014) Figures 3–5 against manually read marker centers.

See docs/gu-figures.md for image extraction, calibration and interpretation.
The digitized points are approximate and never enter the explorer's dataset.
"""
from math import isclose, log
from statistics import correlation, linear_regression

# These are the visible marker centers in the original embedded rasters.
PIXELS = {
    3: [(130,82), (212,169), (443,332), (484,352), (593,408.5)],
    4: [(190.5,101), (204,73), (204,179), (258.5,96), (272,169), (299.5,374),
        (313,185), (408,327.5), (421.5,345), (435.5,320), (462.5,332),
        (503.5,363), (503.5,445), (530.5,382.5), (544,369), (585,468)],
    5: [(195,146), (208.5,127.5), (208.5,389), (262,176), (275.5,359.5),
        (302,446), (315.5,369), (409.5,412), (423,434), (436.5,434.5),
        (463,435.5), (503.5,408), (503.5,431.5), (530,412), (543.5,386),
        (584,434)],
}
PUBLISHED = {3: .988, 4: .798, 5: .458}


def plotted_points(fig, pixels):
    # Linear calibrations from two ticks per axis. Inverting image y restores
    # the sign. Any such linear unit conversion preserves squared correlation.
    left, right, low_x, zero_y, end_y, end_value = {
        3: (62, 606, 20, 32, 462, -5),
        4: (68, 612, 10, 41, 471, -5),
        5: (74, 610.5, 10, 461, 31, 40),
    }[fig]
    return [(low_x + 40 * (x-left)/(right-left),
             end_value * (y-zero_y)/(end_y-zero_y)) for x,y in pixels]


def mean_catch_diagnostic():
    # 07p5 and 07p6 in the printed order of Meihua, Huazhou, Shaoguan,
    # Huizhou and Zhaoqing. This is only ONE possible aggregation.
    richness = [59, 51, 48, 32, 25]
    tilapia = [28.93, 8.26, 2.21, 4.68, 4.08]
    total = [51.50, 40.50, 72.48, 192.77, 325.93]
    return [(x, log(t/a)) for x,t,a in zip(richness,tilapia,total)]


def fit(points):
    x, y = zip(*points)
    return linear_regression(x, y).slope, correlation(x, y)**2


def check_figure(fig, pixels):
    expected = 5 if fig == 3 else 16
    if len(pixels) != expected or len(set(pixels)) != expected:
        raise ValueError(f"Gu Figure {fig}: expected {expected} distinct markers")
    points = plotted_points(fig, pixels)
    slope, r2 = fit(points)
    if not slope < 0:
        raise ValueError(f"Gu Figure {fig}: expected a negative slope")
    # Absolute tolerance for manual marker readings and printed rounding.
    if not isclose(r2, PUBLISHED[fig], rel_tol=0, abs_tol=0.001):
        raise ValueError(f"Gu Figure {fig}: digitized R² {r2:.5f} differs from {PUBLISHED[fig]}")
    for i in range(len(points)):
        if not fit(points[:i] + points[i+1:])[0] < 0:
            raise ValueError(f"Gu Figure {fig}: direction changes without marker {i+1}")
    return slope, r2


def audit():
    lines = []
    for fig in (4, 5, 3):
        slope, r2 = check_figure(fig, PIXELS[fig])
        lines.append(f"Figure {fig} | n={len(PIXELS[fig])} | slope={slope:+.5f} | "
                     f"digitized R²={r2:.5f} | published R²={PUBLISHED[fig]}")
    # Figures 4 and 5 describe the same surveys. Compare richness distributions
    # without inferring which observations belong to the same site.
    def richness(fig):
        return sorted(round(x) for x, _ in plotted_points(fig, PIXELS[fig]))

    if richness(4) != richness(5):
        raise ValueError("Gu Figures 4–5: survey richness values disagree")
    slope, r2 = fit(mean_catch_diagnostic())
    if not slope > 0 or round(r2, 6) != .800214:
        raise ValueError("Gu 07p5–6: revisit the discrepancy in the printed site means")
    lines.append(f"Site means only | n=5 | slope={slope:+.5f} | R²={r2:.5f}")
    lines.append("The five-site aggregation remains unresolved. Only Figures 4–5 inform the survey verdict.")
    return lines


if __name__ == "__main__":
    print(*audit(), sep="\n")

"""Original forward-leaning Benita script and tapered speed lines, in mm."""

import numpy as np
from shapely import LineString, Point, Polygon, affinity, unary_union


def lettering():
    ink = []

    def stroke(start, *segments, width=2.2):
        points = [start]
        for segment in segments:
            if len(segment) == 2:
                points.append(segment)
            else:
                a, b, c, d = np.array([points[-1], *np.reshape(segment, (3, 2))])
                for t in np.linspace(0, 1, 21)[1:]:
                    u = 1 - t
                    points.append(u**3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t**3 * d)
        ink.append(LineString(points).buffer(width / 2))

    # Capital with a looped entry and open lower flourish.
    stroke((0, 0), (0, 12.4), width=2.7)
    stroke(
        (-5, 8),
        (-8, 13, 11, 17, 10, 11),
        (9.5, 8, 5, 7.4, 3, 7.3),
        (15, 8, 12, -1, 0, 0.1),
        width=2.1,
    )
    # e and n
    stroke((14, 3.9), (21, 4.1, 21.4, 9, 17.6, 8.6), (12, 8.2, 11, -5, 22.4, 2.6))
    stroke((22.7, 8), (22.7, 0.3), width=2.5)
    stroke((22.7, 3), (25.5, 10, 30.2, 10.5, 29.4, 5.4), (28, -0.6, 30.6, -0.8, 33.4, 2.5))
    # i and t
    stroke((33.6, 8.2), (32.5, -2.2, 35, -1, 39, 3))
    ink.append(Point(33.6, 12.2).buffer(1.5))
    stroke((39.2, 12.7), (38.7, 1), (38.7, -0.6, 41, -0.4, 43.3, 2.1))
    stroke((36.8, 8.6), (42.5, 8.8), width=1.85)
    # a and exit
    stroke((50.9, 6), (49.5, 11, 43.2, 8.2, 43.6, 3.2), (43.7, -1.4, 48, -0.8, 50.8, 4))
    stroke((51, 8.2), (50.4, -1.8, 52, -1.5, 56.8, 3.1))
    stroke((3, -4), (16, -2.8, 36, -2.5, 53, -3.1), width=1.5)

    word = affinity.affine_transform(unary_union(ink), [1.25, 0.32, 0.025, 1.08, -33, -7])
    for sign in [-1, 1]:
        for x, y, length in [(47, 0, 34), (51, -5, 20)]:
            ink_line = [
                (x, y - 1.4),
                (x + length, y - 0.6),
                (x + length + 1, y + 0.6),
                (x + 1.5, y + 1.4),
            ]
            word = word.union(Polygon([(sign * u, v) for u, v in ink_line]))
    return word.simplify(0.045)

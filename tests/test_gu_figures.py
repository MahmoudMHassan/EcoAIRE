import unittest

from scripts.gu_figures import PIXELS, audit, check_figure, fit, mean_catch_diagnostic


class GuFigureTests(unittest.TestCase):
    def test_published_fits(self):
        for fig, expected in [(3, .988), (4, .798), (5, .458)]:
            with self.subTest(figure=fig):
                slope, r2 = check_figure(fig, PIXELS[fig])
                self.assertLess(slope, 0)
                self.assertAlmostEqual(r2, expected, delta=.001)
        audit()

    def test_direction_independent_of_squared_correlation(self):
        reflected = [(x, 500-y) for x, y in PIXELS[4]]
        with self.assertRaisesRegex(ValueError, "negative slope"):
            check_figure(4, reflected)

    def test_missing_duplicate_and_misread_markers(self):
        points = PIXELS[5]
        for bad in (points[:-1], points[:-1] + points[:1]):
            with self.assertRaisesRegex(ValueError, "16 distinct"):
                check_figure(5, bad)
        with self.assertRaisesRegex(ValueError, "digitized R²"):
            check_figure(5, [(195, 220)] + points[1:])

    def test_site_means_give_a_different_trend(self):
        slope, r2 = fit(mean_catch_diagnostic())
        self.assertAlmostEqual(slope, .101713, places=6)
        self.assertAlmostEqual(r2, .800214, places=6)
        self.assertLess(check_figure(3, PIXELS[3])[0], 0)

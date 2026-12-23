import math
import unittest
from main import analyze, detect, spectrum, synthesize


class SignalTests(unittest.TestCase):
    def test_clean_frequency(self):
        samples = synthesize(1000, tones=((123, 0.8),), noise=0)
        self.assertEqual(detect(samples, 1000, range(115, 131)), 123)
        self.assertAlmostEqual(spectrum(samples, 1000, [123])[0].amplitude, .8, places=3)

    def test_dominant_tone_under_seeded_noise(self):
        for seed in range(5):
            best, ratio, _ = analyze(synthesize(seed=seed), 1000)
            self.assertLessEqual(abs(best.frequency_hz - 120), 1)
            self.assertGreater(ratio, 10)

    def test_constant_signal(self):
        self.assertEqual(spectrum([4] * 100, 1000, [120])[0].amplitude, 0)

    def test_invalid_inputs(self):
        for frequencies in [[], [0], [500], [600]]:
            with self.assertRaises(ValueError):
                spectrum([0, 1, 0], 1000, frequencies)
        with self.assertRaises(ValueError):
            spectrum([0, math.nan, 0], 1000, [120])


if __name__ == "__main__":
    unittest.main()

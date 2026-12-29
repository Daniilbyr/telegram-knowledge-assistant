import unittest

from assistant_bot.booking import parse_start


class BookingTimeTests(unittest.TestCase):
    def test_normalizes_to_utc(self):
        self.assertEqual(parse_start("2030-06-10T12:00:00+03:00"), "2030-06-10T09:00:00+00:00")

    def test_timezone_required(self):
        with self.assertRaises(ValueError):
            parse_start("2030-06-10T12:00:00")

    def test_invalid_date(self):
        with self.assertRaises(ValueError):
            parse_start("tomorrow")

import unittest
from io import StringIO
from analyse import analyse


def check(*rows, **options):
    return analyse(StringIO("timestamp,ip,result\n" + "\n".join(rows)), **options)


class LoginTests(unittest.TestCase):
    def test_sample(self):
        with open("sample.csv") as stream:
            report = analyse(stream)
        self.assertEqual((report["failures"], report["successes"]), (4, 1))
        self.assertEqual(report["findings"][0]["peak"], 3)

    def test_unsorted_inclusive_boundary(self):
        data = check("2026-01-01T10:05:00+01:00,::1,failure",
                     "2026-01-01T09:00:00Z,::1,failure", threshold=2)
        self.assertEqual(data["findings"][0]["peak"], 2)

    def test_separate_sources_and_expiry(self):
        data = check("2026-01-01T09:00:00Z,::1,failure",
                     "2026-01-01T09:01:00Z,::2,failure",
                     "2026-01-01T09:05:01Z,::1,failure", threshold=2)
        self.assertFalse(data["findings"])

    def test_invalid(self):
        self.assertEqual(check("bad", "2026-01-01T09:00:00,::1,failure",
                               "2026-01-01T09:00:00Z,bad,failure")["invalid_rows"], 3)

    def test_options(self):
        with self.assertRaises(ValueError):
            check(threshold=0)

    def test_headers(self):
        with self.assertRaises(ValueError):
            analyse(StringIO("a,b,c"))

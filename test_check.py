import datetime as dt
import unittest

from check import FIELDS, check

GOOD = "2027-01-26,,Republic Day,IN-TN,public,confirmed,https://example.gov.in/a.pdf,2026-12-29"


def errors(*lines, header=",".join(FIELDS)):
    return check("\n".join([header, *lines]) + "\n", "IN-TN", "2027", dt.date(2026, 12, 29))[1]


class CheckTest(unittest.TestCase):
    def test_good_row(self):
        self.assertEqual(errors(GOOD), [])

    def test_each_mistake_is_caught(self):
        for old, new in [
            ("2027-01-26", "2027-02-30"),
            ("2027-01-26", "2026-01-26"),
            ("2027-01-26", "20270126"),
            ("Republic Day", ""),
            ("Republic Day", " Republic Day"),
            ("IN-TN", "IN-KL"),
            (",public,", ",holiday,"),
            ("confirmed", "maybe"),
            ("https://", "http://"),
            ("2026-12-29", "2027-06-01"),
            (",2026-12-29", ""),
            (",,", ","),
        ]:
            with self.subTest(new=new):
                self.assertTrue(errors(GOOD.replace(old, new, 1)))

    def test_file_level_mistakes(self):
        self.assertTrue(errors(GOOD, GOOD))
        self.assertTrue(errors(GOOD, GOOD.replace("2027-01-26", "2027-01-01")))
        self.assertTrue(errors())
        self.assertTrue(errors(GOOD, header="date,name"))


if __name__ == "__main__":
    unittest.main()

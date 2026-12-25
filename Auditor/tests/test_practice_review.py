import unittest
from app.practice_records import update_review


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.plan = {}

    def answer(self, at, correct, choices=(1,)):
        update_review(self.plan, '2026-1', dict(at=at, correct=correct, choices=choices))

    def test_spacing(self):
        self.answer(1, False)
        self.answer(2, True)
        self.answer(3, True)
        self.assertEqual(self.plan['2026-1']['due'], 86402)
        self.answer(86402, True)
        self.assertEqual(self.plan['2026-1']['due'], 345602)
        self.answer(345602, True)
        self.assertFalse(self.plan)

    def test_reset_and_blank(self):
        self.answer(1, False, ())
        self.assertFalse(self.plan)
        self.answer(2, False)
        self.answer(3, True)
        self.answer(4, False)
        self.answer(5, False, ())
        self.assertEqual(self.plan['2026-1'], dict(misses=2, due=4, step=0))


if __name__ == '__main__':
    unittest.main()

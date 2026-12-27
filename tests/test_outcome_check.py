import io
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts/lib'))
from outcome_check import check, Unavailable


class OutcomeCheckTests(unittest.TestCase):
    def run_cases(self, cases, expected, observe):
        output = io.StringIO()
        code = check(cases, expected, observe, stream=output)
        return code, list(map(json.loads, output.getvalue().splitlines()))

    def test_copy_and_compare(self):
        source = {'items': [7]}
        code, rows = self.run_cases([('a', source)], lambda d: d['items'][0],
                                    lambda d: d['items'].pop())
        self.assertEqual(source['items'], [7])
        self.assertEqual(code, 0)
        self.assertEqual(rows[-1]['counts']['match'], 1)

    def test_bool_is_not_an_integer_measurement(self):
        code, rows = self.run_cases([('zero', 0)], lambda x: x, lambda _: False)
        self.assertEqual(code, 1)
        self.assertEqual(rows[0]['status'], 'mismatch')

    def test_missing_access_does_not_erase_mismatch_or_reveal_reason(self):
        def observe(x):
            if x == 0:
                raise Unavailable('sensitive operational detail')
            return 1
        code, rows = self.run_cases(list(zip('abc', range(3))), lambda x: x, observe)
        self.assertEqual(code, 2)
        self.assertEqual(rows[-1]['counts'], dict(match=1, mismatch=1, unavailable=1))
        self.assertNotIn('sensitive', str(rows))

    def test_inventory_rejected_before_observing(self):
        for cases in [[], [(' ', 1)], [('x', 1), ('x', 2)], [('x', {1: 'a'})],
                      [('x', float('inf'))], [('x', (1, 2))]]:
            with self.subTest(cases=cases), self.assertRaises((ValueError, TypeError)):
                self.run_cases(cases, lambda x: x, lambda _: self.fail())

    def test_driver_errors_propagate(self):
        with self.assertRaises(ZeroDivisionError):
            self.run_cases([('x', 0)], lambda x: x, lambda x: 1/x)
        with self.assertRaises(Unavailable):
            self.run_cases([('x', 0)], lambda x: (_ for _ in ()).throw(Unavailable()), lambda x: x)

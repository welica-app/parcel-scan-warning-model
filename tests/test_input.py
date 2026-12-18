import unittest

from parcel import validate_input


def row(gap, observed):
    return {'parcel_id': 'case', 'scan_gap_min': gap, 'observed_at_min': observed}


class InputContractTest(unittest.TestCase):
    def test_known_before_review(self):
        self.assertEqual(validate_input(row('8', '-1')).observed_at_min, -1)

    def test_known_at_review(self):
        self.assertEqual(validate_input(row('8', '0')).observed_at_min, 0)

    def test_blank_time_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_input(row('8', ''))

    def test_negative_gap_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_input(row('-1', '-2'))

    @unittest.skip('Complete your own late-input assertion before asking for a draft')
    def test_late_input_regression(self):
        example = row('8', '+1')
        # TODO: Add your expected outcome for this case and remove the skip.
        raise NotImplementedError(example)

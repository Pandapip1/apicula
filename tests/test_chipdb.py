import types
import unittest

from apycula import chipdb


class FseWireDelaysTests(unittest.TestCase):
    # Wire indices 0-31 are A0-D7, 32-39 are F0-F7: F0 is a LUT output like F1-F7.
    def test_f0_is_lut_out_on_every_wire_table(self):
        for dev in ('GW1N-1', 'GW5A-25A', 'GW5AT-60B', 'GW5AST-138C'):
            with self.subTest(dev=dev):
                db = types.SimpleNamespace(wire_delay={})
                chipdb.fse_wire_delays(db, dev)
                for lut in 'ABCD':
                    for i in range(8):
                        self.assertEqual(db.wire_delay[f'{lut}{i}'], 'LUT_IN')
                for i in range(8):
                    self.assertEqual(db.wire_delay[f'F{i}'], 'LUT_OUT')

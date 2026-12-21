import types
import unittest

from apycula import chipdb


class FseWireDelaysTests(unittest.TestCase):
    # IDE 1.9.11.03 SDF: eight LUT4s in one CFU (R5C10[0..3][A/B], outputs F0-F7),
    # each F driving I0 of the LUT4 in the same slot one CFU to the east. F0-F3
    # take the same route shape (F, an X1 wire, a LUT input) and the IDE gives
    # them the same delay, so it times F0 as a LUT output like F1-F3:
    #   GW1NZ-1 C6/I5      0.256:0.358:0.461
    #   GW5A-25A C1/I0     0.108:0.151:0.195
    #   GW5AST-138C C1/I0  0.108:0.159:0.210
    def test_f0_is_a_lut_output(self):
        for dev in ('GW1NZ-1', 'GW5A-25A', 'GW5AST-138C'):
            with self.subTest(dev=dev):
                db = types.SimpleNamespace(wire_delay={})
                chipdb.fse_wire_delays(db, dev)
                self.assertEqual({db.wire_delay[f'F{i}'] for i in range(4)}, {'LUT_OUT'})

import unittest
from pathlib import Path

from apycula import chipdb

ROOT = Path(__file__).resolve().parent.parent
CHIPDB = ROOT / 'apycula' / 'GW1NZ-1.msgpack.xz'


class GW1NZ1PllOutputTests(unittest.TestCase):
    """ Which global wire carries each rPLL output.

    IDE 1.9.11.03 bitstreams for GW1NZ-LV1QN48C6/I5, one rPLL output clocking
    14 DFFs on a primary clock: the SPINE24 mux of R6C11 selects TRPLL0CLK0 for
    CLKOUT, TRPLL0CLK1 for CLKOUTP, TRPLL0CLK2 for CLKOUTD and TRPLL0CLK3 for
    CLKOUTD3. On a Tang Nano 1K, CLKOUT 36 MHz with CLKOUTD 6 MHz measures
    36 MHz on TRPLL0CLK1 and 6 MHz on TRPLL0CLK2. """

    def setUp(self):
        if not CHIPDB.exists():
            self.skipTest(f'{CHIPDB.name} not built')

    def test_output_order(self):
        db = chipdb.load_chipdb(str(CHIPDB))
        portmap = db[0, 17].bels['RPLLA'].portmap
        for idx, port in enumerate(('CLKOUT', 'CLKOUTP', 'CLKOUTD', 'CLKOUTD3')):
            with self.subTest(port=port):
                self.assertIn((0, 17, portmap[port]), db.nodes[f'TRPLL0CLK{idx}'][1])


if __name__ == '__main__':
    unittest.main()

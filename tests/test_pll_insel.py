import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from apycula import bslib, chipdb

ROOT = Path(__file__).resolve().parent.parent
CHIPDB = ROOT / 'apycula' / 'GW1NZ-1.msgpack.xz'
INSEL_BITS = {(0, 24), (0, 31), (0, 32)}


def pack_pll(pips):
    """ Pack a GW1NZ-1 netlist with the rPLL at R1C18 and its CLKIN net routed
    through PIPS, and return the INSEL bits set in the rPLL tile. """
    routing = ''.join(f"{pip.rsplit('/', 1)[0]};{pip};5;" for pip in pips)
    netlist = {'modules': {'top': {
        'settings': {'packer.chipdb': 'GW1NZ-1'},
        'netnames': {
            '$PACKER_GND': {'bits': [2], 'attributes': {'ROUTING': ''}},
            '$PACKER_VCC': {'bits': [3], 'attributes': {'ROUTING': ''}},
            'clkin': {'bits': [4], 'attributes': {'ROUTING': routing}},
        },
        'cells': {
            'pll': {'type': 'rPLL', 'parameters': {}, 'attributes': {'NEXTPNR_BEL': 'X17Y0/PLL'},
                    'connections': {'CLKIN': [4]}},
        },
    }}}
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, 'pnr.json'), 'w') as f:
            json.dump(netlist, f)
        subprocess.run([sys.executable, '-m', 'apycula.gowin_pack', '-d', 'GW1NZ-1', '-o', 'top.fs', 'pnr.json'],
                       cwd=tmp, check=True, capture_output=True, env={**os.environ, 'PYTHONPATH': str(ROOT)})
        bm, _, _, _ = bslib.read_bitstream(os.path.join(tmp, 'top.fs'))
    tile = chipdb.tile_bitmap(chipdb.load_chipdb(str(CHIPDB)), bm, empty=True)[(0, 17)]
    return {(r, c) for r, c in INSEL_BITS if tile[r][c]}


class GW1NZ1PllClkinSelectTests(unittest.TestCase):
    """ The rPLL CLKIN source is selected by the INSEL bits of the rPLL tile, so
    each source reaches CLKIN through a pip that carries its INSEL bits.

    IDE 1.9.11.03 bitstreams for GW1NZ-LV1QN48C6/I5, an rPLL fed from pin 47:
    through a DFF in the fabric sets (0,24) (INSEL CLKIN1); through a CLKDIV2 on
    the top HCLK (banks 0/1, HCLK0 section 1) sets (0,31) (CLKIN3); from the pad
    through the right HCLK (banks 2/3, HCLK0 section 0) sets (0,32) (CLKIN4).
    An rPLL fed from pin 33, its dedicated pad IOR5A, sets (0,24) and (0,32)
    (CLKIN0). """

    def setUp(self):
        if not CHIPDB.exists():
            self.skipTest(f'{CHIPDB.name} not built')

    def test_fabric(self):
        self.assertEqual(pack_pll(['X17Y0/PLL_CLKIN/CLK0']), {(0, 24)})

    def test_top_hclk(self):
        self.assertEqual(pack_pll(['X17Y0/PLL_CLKIN/HCLK_OUT1']), {(0, 31)})

    def test_dedicated_pad(self):
        self.assertEqual(pack_pll(['X17Y0/PLL_CLKIN/PAD_IOR5A']), {(0, 24), (0, 32)})

    def test_right_hclk(self):
        self.assertEqual(pack_pll(['X17Y0/PLL_CLKIN/RHCLK_OUT0']), {(0, 32)})


if __name__ == '__main__':
    unittest.main()

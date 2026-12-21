import unittest
from pathlib import Path

from apycula import chipdb

ROOT = Path(__file__).resolve().parent.parent


class IologicFclkTests(unittest.TestCase):
    # The IDE's tables give the I/O logic FCLK input no wire; the HCLK pips of
    # the tile drive FCLKA and FCLKB instead, so those must be the FCLK pins.
    def test_fclk_pin_is_the_hclk_pip_destination(self):
        paths = sorted((ROOT / 'apycula').glob('*.msgpack.xz'))
        if not paths:
            self.skipTest('no chipdb built')
        for path in paths:
            with self.subTest(device=path.name):
                db = chipdb.load_chipdb(str(path))
                checked = 0
                for (row, col), pips in db.hclk_pips.items():
                    for name, bel in db[row, col].bels.items():
                        if name in {'IOLOGICA', 'IOLOGICB'}:
                            wire = f'FCLK{name[-1]}'
                        elif name in {'OSER16', 'IDES16'}:
                            wire = 'FCLKA'
                        else:
                            continue
                        if 'FCLK' not in bel.portmap or wire not in pips:
                            continue
                        self.assertEqual(bel.portmap['FCLK'], wire, f'{name} at R{row + 1}C{col + 1}')
                        checked += 1
                if any(dest in {'FCLKA', 'FCLKB'} for pips in db.hclk_pips.values() for dest in pips):
                    self.assertGreater(checked, 0)

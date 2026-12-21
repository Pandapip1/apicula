import unittest
from pathlib import Path

from apycula import chipdb, gowin_pack

ROOT = Path(__file__).resolve().parent.parent


class SpinePipFusesTests(unittest.TestCase):
    # A sink can have both general pips and clock pips. A pip that is not one of
    # the clock pips of its sink takes the fuses of the general pip.
    @staticmethod
    def device(tile):
        class Chipdb:
            def get_tiledata(self, x, y):
                return tile

            def get_hclk_pips_by_xy(self, x, y):
                return {}

            def get_clock_pips(self, tiledata):
                return tiledata.clock_pips

            def get_pips(self, tiledata):
                return tiledata.pips

            def get_alonenode(self, tiledata):
                return {}

        dev = object.__new__(gowin_pack.Device)
        dev.chipdb = Chipdb()
        return dev

    def test_general_and_clock_pip_on_one_sink(self):
        tile = chipdb.Tile(1, 1, 0)
        tile.pips = {'D': {'A': {(1, 2)}}}
        tile.clock_pips = {'D': {'C': {(3, 4)}}}
        dev = self.device(tile)
        fuses = dev.get_all_pips_fuses([gowin_pack.PipDesc(0, 0, 'A', 'D'),
                                        gowin_pack.PipDesc(0, 0, 'C', 'D')])
        self.assertEqual([(f.x, f.y, set(f.bits)) for f in fuses],
                         [(0, 0, {(1, 2)}), (0, 0, {(3, 4)})])

    def test_gw1nz1_lwspine_general_pips(self):
        # LWSPINE sinks of tile types 91 and 92 have both kinds of pips; the
        # fuses are the ones in the GW1NZ-1 chipdb.
        path = ROOT / 'apycula' / 'GW1NZ-1.msgpack.xz'
        if not path.exists():
            self.skipTest(f'{path.name} not built')
        db = chipdb.load_chipdb(str(path))
        wrapper = gowin_pack.ChipDB.__new__(gowin_pack.ChipDB)
        wrapper.db = db
        dev = object.__new__(gowin_pack.Device)
        dev.chipdb = wrapper
        for x, y, src, dest, bits in ((9, 0, 'LWSPINETL0', 'LWSPINETR0', {(24, 58)}),
                                      (9, 10, 'LWSPINEBL0', 'LWSPINEBR0', {(20, 58)})):
            tile = db[y, x]
            self.assertIn(dest, tile.clock_pips)
            self.assertNotIn(src, tile.clock_pips[dest])
            fuses = dev.get_all_pips_fuses([gowin_pack.PipDesc(x, y, src, dest)])
            self.assertEqual([(f.x, f.y, set(f.bits)) for f in fuses], [(x, y, bits)])

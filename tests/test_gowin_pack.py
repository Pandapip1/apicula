import unittest

from apycula import gowin_pack


class InterHclkFusesTests(unittest.TestCase):
    # Inter-HCLK pips are not supported: both kinds must raise the intended
    # Exception("HCLK"), not fail on the way there.
    def test_hclk_to_ihclk_raises_hclk(self):
        with self.assertRaisesRegex(Exception, '^HCLK$'):
            gowin_pack.Device.get_inter_hclk_fuses(None, 1, 2, 'HCLK0_SECT0_IN', 'HCLK_TO_IHCLK0')

    def test_hclk_bank_out_raises_hclk(self):
        with self.assertRaisesRegex(Exception, '^HCLK$'):
            gowin_pack.Device.get_inter_hclk_fuses(None, 1, 2, 'HCLK0_SECT0_IN', 'HCLK_BANK_OUT0')

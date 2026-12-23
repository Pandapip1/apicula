import os
import tempfile
import unittest

from apycula import chipdb


def device(order):
    """ A Device whose dicts and sets get the same content in the given order """
    dev = chipdb.Device()
    for name in order:
        dev.nodes[name] = ('HCLK', set())
        for row, col in order[name]:
            dev.nodes[name][1].add((row, col, name))
            dev.hclk_pips.setdefault((row, col), {}).setdefault(name, {})['VCC'] = {(row, col)}
    return dev


class SaveChipdbTests(unittest.TestCase):
    # The same database is written as the same bytes, whatever order the
    # builder filled its dicts and sets in.
    def test_same_content_same_bytes(self):
        wires = {f'W{i}': [(i % 7, j) for j in range(i % 5 + 1)] for i in range(40)}
        reverse = {name: list(reversed(locs)) for name, locs in reversed(list(wires.items()))}
        with tempfile.TemporaryDirectory() as tmp:
            paths = [os.path.join(tmp, f'{i}.msgpack.xz') for i in range(2)]
            chipdb.save_chipdb(device(wires), paths[0])
            chipdb.save_chipdb(device(reverse), paths[1])
            blobs = [open(path, 'rb').read() for path in paths]
        self.assertEqual(blobs[0], blobs[1])


if __name__ == '__main__':
    unittest.main()

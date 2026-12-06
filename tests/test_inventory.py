import pathlib, re, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
class InventoryTests(unittest.TestCase):
 def test_all_24_system_inputs_exist(self):
  for temp in (400,600,800):
   for c in range(1,9):
    p=ROOT/f'BC{temp}'/f'c{c}'
    for name in ('system.top','topol.tpr','mdout.mdp','eq_sys.gro'): self.assertTrue((p/name).is_file(),p/name)
 def test_gro_atom_count_matches_coordinate_records(self):
  for temp in (400,600,800):
   for c in range(1,9):
    lines=(ROOT/f'BC{temp}'/f'c{c}'/'eq_sys.gro').read_text().splitlines(); n=int(lines[1]); self.assertEqual(len(lines)-3,n)
if __name__=='__main__': unittest.main()

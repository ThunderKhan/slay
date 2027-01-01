import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).parent))
import study


class Study(unittest.TestCase):
    def test_schedule(self):
        full=list(study.schedule())
        self.assertEqual(len(full),120)
        self.assertEqual(full,list(study.schedule()))
        self.assertNotEqual(full,list(study.schedule(1)))
        for s in study.SIZES:
            for m in study.MODES_USED:
                rows=[(p,o) for shape,mode,p,o in full if (shape,mode)==(s,m)]
                self.assertEqual(sorted(p for p,_ in rows), list(range(20)))
                self.assertEqual(sum(o[0]=="slay" for _,o in rows),10)
        with self.assertRaises(ValueError):
            list(study.schedule(pairs=5))

    def test_known_paired_effect(self):
        both=[("slay",1,3),("npkill",1,3)]*2
        e=study.paired(both,42,100)
        self.assertEqual(e["npkill_minus_slay_ms"], {"median":2,"interval_95":[2,2]})
        self.assertEqual(e["npkill_over_slay"]["median"],3)
        with self.assertRaises(ValueError):
            study.paired(both[1:],42,100)

    def test_fixtures(self):
        with tempfile.TemporaryDirectory() as p:
            for s in study.SIZES:
                for m in study.MODES_USED:
                    root=Path(p)/f"{s}-{m}"
                    manifest=study.make_tree(root,s,m)
                    self.assertEqual(len(manifest),study.SIZES[s])
                    for path, row in manifest.items():
                        target=root/path
                        self.assertTrue(target.is_dir())
                        self.assertEqual(row["size"],sum(x.stat().st_blocks*512 for x in target.iterdir()) if m=="full" else None)
                        marker=target.parent/"package.json"
                        self.assertEqual(row["projectModificationTime"],marker.stat().st_mtime_ns//1_000_000 if m=="full" else None)

    def test_reject_incomplete_report(self):
        with self.assertRaises(ValueError):
            study.summarize([])


if __name__=="__main__": unittest.main()

from pathlib import Path
import platform
import tempfile
import unittest
from unittest.mock import patch
from collections import Counter
import cold_cache as c


class Protocol(unittest.TestCase):
    def test_reject_all_other_runners(self):
        env=dict(GITHUB_ACTIONS="true",GITHUB_REPOSITORY="ThunderKhan/slay",
                 GITHUB_EVENT_NAME="push",GITHUB_REF="refs/heads/"+c.HEAD,
                 RUNNER_ENVIRONMENT="github-hosted",RUNNER_OS="Linux")
        self.assertTrue(c.eligible(env,"Linux",1000))
        self.assertFalse(c.eligible(env,"Linux",0))
        self.assertFalse(c.eligible(env,"Darwin",1000))
        for key in env:
            self.assertFalse(c.eligible({**env,key:"unexpected"},"Linux",1000))
        with patch.object(c,"eligible",return_value=False), patch.object(c,"run") as calls:
            with self.assertRaises(RuntimeError): c.guard()
            calls.assert_not_called()

    def test_schedule(self):
        schedule=list(c.plan())
        self.assertEqual(len(schedule),80)
        self.assertEqual(schedule,list(c.plan()))
        counts=Counter((s,m,o[0]) for s,m,_,o in schedule)
        self.assertEqual(len(counts),8)
        self.assertEqual(set(counts.values()),{10})
        self.assertEqual(len({(s,m,p) for s,m,p,_ in schedule}),80)

    def test_cache_gate_rejects_uncontrolled_reads(self):
        self.assertTrue(c.cache_gate(256,0))
        self.assertTrue(c.cache_gate(256,64))
        self.assertFalse(c.cache_gate(256,65))
        self.assertFalse(c.cache_gate(0,0))
        self.assertFalse(c.cache_gate(256,-1))

    def test_counter_checks(self):
        a=[0]*17
        b=a.copy(); b[2]=64
        self.assertEqual(c.assert_delta(a,b),64)
        for k in (6,8,13):
            wrong=b.copy(); wrong[k]=1
            with self.assertRaises(ValueError): c.assert_delta(a,wrong)
        with self.assertRaises(ValueError): c.assert_delta(b,a)
        with self.assertRaises(ValueError): c.assert_delta(a,a,reading_witness=True)

    @unittest.skipUnless(platform.system()=="Linux","Linux mincore")
    def test_residency_warm_and_nofollow(self):
        with tempfile.TemporaryDirectory() as root:
            f=Path(root)/"witness"
            f.write_bytes(b"x"*c.WITNESS_SIZE)
            self.assertEqual(len(f.read_bytes()),c.WITNESS_SIZE)
            self.assertEqual(c.resident_bytes(f),c.WITNESS_SIZE)
            link=Path(root)/"symlink"
            link.symlink_to(f)
            with self.assertRaises(OSError): c.resident_bytes(link)

    def test_no_detach_without_matching_identity(self):
        v=c.Volume.__new__(c.Volume)
        v.loop="/dev/loop999"; v.mounted=False; v.image=Path("/tmp/unused-test")
        with patch.object(v,"backing_matches",return_value=False),patch.object(c,"run") as calls:
            with self.assertRaises(RuntimeError): v.detach()
            calls.assert_not_called()


if __name__=="__main__": unittest.main()

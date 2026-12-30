"""Audits on frozen source and selected traces. No new external queries."""
import hashlib
import unittest
from analyze import compare,summarize
from runner import *
from show import counts
from compact import convert
import rehearse

class Evidence(unittest.TestCase):
    def test_manifest(self):
        for line in (base/'FROZEN.sha256').read_text().splitlines():
            sig,file=line.split()
            self.assertEqual(hashlib.sha256((base/file).read_bytes()).hexdigest(),sig)
        self.assertEqual(len(convert()),332)
        self.assertEqual(mj.__version__,'3.15.0')
        self.assertEqual(np.__version__,'2.2.6')
    def test_scores(self):
        public=compare(128,845230)
        extra=compare(256,179201)
        for batch in [public,extra]:
            s=summarize(batch)
            self.assertEqual(s['original']+s['rescues']-s['losses'],s['challenger'])
        self.assertEqual((summarize(public)['original'],summarize(public)['challenger']),(111,114))
        self.assertTrue(set(r['seed'] for r in public).isdisjoint(r['seed'] for r in extra))
    def test_two_trajectories(self):
        public=compare(128,845230)
        m,d,f=model(False)
        for seed in [845231,845241]:
            row=public[seed-845230]
            with np.load(base/f'{seed}.npz') as x:
                e=ev['drop'](m,d,seed)
                np.testing.assert_array_equal(x['eye'],e)
                np.testing.assert_array_equal(x['old'][0],x['new'][0])
                np.testing.assert_array_equal(x['old'][0],d.qpos)
                for name,outcome in [('old','original'),('new','challenger')]:
                    z=x[name]
                    self.assertEqual(z.shape,(12001,m.nq))
                    self.assertTrue(np.isfinite(z).all())
                    v,stop=counts(m,z)
                    self.assertAlmostEqual(row[outcome+'_turns'],v[-1],places=9)
                    self.assertEqual(row[outcome],int(stop==12001 and v[-1]>=10))
    def test_one_read_isolated(self):
        # Reuse the identical measured vector twice with an unrelated query between.
        a,b=[np.load(base/f'{s}.npz')['eye'] for s in (845241,845231)]
        intro,loop=rehearse.play(a)
        rehearse.play(b)
        self.assertEqual(rehearse.play(a),(intro,loop))
        self.assertEqual(np.array(intro+loop).shape,(78,22))
        self.assertTrue(np.isfinite(np.array(intro+loop)).all())
        self.assertEqual(len(loop),48)
if __name__=='__main__':unittest.main()

import unittest
from simulator import run_router
from policies import round_robin,least_backlog,student_router
REQ=[{'id':f'test_{i}','arrival_ms':i*10,'prompt_tokens':128,
       'output_tokens':2,'prefix':f'sys{i%2}','prefix_tokens':64} for i in range(8)]
class Tests(unittest.TestCase):
    def test_baselines(self):
        for policy in (round_robin,least_backlog,student_router):
            r=run_router(REQ,policy)
            self.assertEqual(r['completed'],8)
            self.assertGreater(r['p95_ttft_ms'],0)
    def test_bad_policy(self):
        with self.assertRaises(ValueError):run_router(REQ,lambda r,s:99)
    def test_single_replica(self):
        r=run_router(REQ,least_backlog,replicas=1)
        self.assertEqual(r['completed'],8)
if __name__=='__main__':unittest.main()

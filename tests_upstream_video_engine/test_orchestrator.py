import tempfile,unittest
from video_engine.orchestrator import TaskRunner,TaskError
class RunnerTests(unittest.TestCase):
    def test_dependency_order_and_resume(self):
        calls=[]
        def handle(task,root): calls.append(task["id"]); return {"ok":True}
        with tempfile.TemporaryDirectory() as d:
            runner=TaskRunner(d,{"mock":handle})
            tasks=[{"id":"b","kind":"mock","depends_on":["a"]},{"id":"a","kind":"mock"}]
            runner.run(tasks); runner.run(tasks)
            self.assertEqual(calls,["a","b"])
    def test_cycle_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            runner=TaskRunner(d,{"mock":lambda t,r:{}})
            with self.assertRaises(TaskError): runner.run([{"id":"a","kind":"mock","depends_on":["b"]},{"id":"b","kind":"mock","depends_on":["a"]}])
if __name__=="__main__": unittest.main()

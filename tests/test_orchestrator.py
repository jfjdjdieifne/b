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


class InputDriftTests(unittest.TestCase):
    """Receipts must not survive a change to a declared input or a lost output."""

    def test_changed_input_forces_rerun(self):
        from pathlib import Path
        import tempfile
        calls = []
        with tempfile.TemporaryDirectory() as d:
            source = Path(d) / "shot.json"
            source.write_text('{"v": 1}')
            runner = TaskRunner(d, {"mock": lambda t, r: calls.append(t["id"]) or {"ok": True}})
            task = {"id": "render", "kind": "mock", "inputs": ["shot.json"]}
            runner.run([task])
            runner.run([task])
            self.assertEqual(calls, ["render"])
            source.write_text('{"v": 2}')
            runner.run([task])
            self.assertEqual(calls, ["render", "render"])

    def test_deleted_output_forces_rerun(self):
        from pathlib import Path
        import tempfile
        calls = []

        def handler(task, root):
            calls.append(task["id"])
            (Path(root) / "frame.mp4").write_bytes(b"x")
            return {"ok": True}

        with tempfile.TemporaryDirectory() as d:
            runner = TaskRunner(d, {"mock": handler})
            task = {"id": "render", "kind": "mock", "outputs": ["frame.mp4"]}
            runner.run([task])
            (Path(d) / "frame.mp4").unlink()
            runner.run([task])
            self.assertEqual(calls, ["render", "render"])

    def test_missing_declared_input_is_an_error(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            runner = TaskRunner(d, {"mock": lambda t, r: {}})
            with self.assertRaises(TaskError):
                runner.run([{"id": "render", "kind": "mock", "inputs": ["nope.json"]}])

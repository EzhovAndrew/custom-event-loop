import shutil
import unittest
from datetime import datetime, timedelta
from inspect import getgeneratorstate
from pathlib import Path
from time import sleep

from job import Job
from manager import StoreManager
from pipeline import files, get_demo_pipeline
from scheduler import Scheduler
from utils import JobStatus, SchedulerErrorMessages, SchedulerStatus


class SchedulerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.scheduler = Scheduler()

    def test_init(self) -> None:
        for pool_size in [0, -5]:
            with self.assertRaises(RuntimeError) as context:
                Scheduler(pool_size)
            self.assertTrue(
                SchedulerErrorMessages.NOT_POSITIVE_POOL_SIZE in str(context.exception)
            )
        self.assertEqual(self.scheduler.status, SchedulerStatus.CREATED)
        self.assertEqual(self.scheduler._pool_size, 10)
        self.assertIsNotNone(self.scheduler._manager)
        self.assertIsInstance(self.scheduler._manager, StoreManager)

    def test_extend_pool(self) -> None:
        with self.assertRaises(RuntimeError) as context:
            self.scheduler.extend_pool(0)
        self.assertTrue(
            SchedulerErrorMessages.LESS_SIZE_NUMBER in str(context.exception)
        )
        self.scheduler.extend_pool(10)
        self.assertEqual(self.scheduler._pool_size, 20)

    def test_get_all_dependencies(self) -> None:
        job: Job = get_demo_pipeline()
        dependencies: list[Job] = self.scheduler._get_all_dependencies(job)
        self.assertEqual(len(dependencies), 2)

    def test_schedule(self) -> None:
        job: Job = get_demo_pipeline()
        self.scheduler.schedule(job)
        self.assertEqual(len(self.scheduler._jobs), 3)
        popped_job = self.scheduler._jobs.pop(-1)
        self.assertIs(job, popped_job)

    def test_run(self) -> None:
        job: Job = Job(files)
        self.scheduler.schedule(job)
        self.scheduler.run()
        self.assertTrue(Path("files").exists())
        self.assertTrue(Path("files/file_1.txt").exists())

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree("files")


class JobTests(unittest.TestCase):
    def setUp(self) -> None:
        self.job: Job = Job(
            files,
            start_at=(datetime.now() + timedelta(seconds=2)),
            max_working_time=timedelta(seconds=30),
            tries=10,
        )

    def test_creating_and_attributes(self) -> None:
        self.assertTrue(self.job.status == JobStatus.CREATED)
        self.assertFalse(self.job.completed)
        self.assertFalse(self.job.stopped)
        self.assertFalse(self.job.ready_to_start)
        self.assertEqual(self.job._coroutine_args, [])
        self.assertEqual(self.job._coroutine_kwargs, {})
        self.assertEqual(self.job._max_retries, 10)
        self.assertEqual(self.job._max_duration, timedelta(seconds=30))
        self.assertTrue(self.job._check_dependencies())
        self.assertIsNotNone(self.job._coroutine)
        self.assertEqual(getgeneratorstate(self.job._coroutine), "GEN_CREATED")
        sleep(2)
        self.assertTrue(self.job.ready_to_start)

    def test_reset_coroutine(self) -> None:
        self.job.reset_coroutine()
        self.assertIsNone(self.job._coroutine)

    def test_run(self) -> None:
        self.job.run()
        self.assertEqual(getgeneratorstate(self.job._coroutine), "GEN_SUSPENDED")
        self.job.run()
        self.assertEqual(self.job.result, "flag")
        self.assertTrue(self.job.completed)
        self.assertIsNone(self.job._coroutine)

    def test_stop(self) -> None:
        self.job.run()
        self.job.stop()
        self.assertTrue(self.job.stopped)
        self.assertEqual(getgeneratorstate(self.job._coroutine), "GEN_CLOSED")

    def test_restart(self) -> None:
        self.job.run()
        retries: int = self.job._retries
        self.job.restart()
        self.assertEqual(self.job._retries, retries + 1)
        self.assertTrue(self.job._retries <= self.job._max_retries)
        self.assertEqual(getgeneratorstate(self.job._coroutine), "GEN_CREATED")

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree("files")


if __name__ == "__main__":
    unittest.main()

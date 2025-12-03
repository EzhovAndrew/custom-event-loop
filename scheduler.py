import logging
from datetime import datetime
from typing import Optional
from uuid import uuid4

from job import Job
from manager import StoreManager
from utils import (
    LogFiles,
    SchedulerErrorMessages,
    SchedulerLogMessages,
    SchedulerStatus,
)

logger = logging.getLogger(__name__)
handler = logging.FileHandler(LogFiles.SCHEDULER)
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
handler.setFormatter(formatter)
handler.setLevel(logging.DEBUG)
logger.addHandler(handler)
logger.setLevel(logging.DEBUG)


class Scheduler:
    def __init__(self, pool_size: int = 10, manager: Optional["StoreManager"] = None):
        self._pool_size: int = pool_size
        if self._pool_size < 1:
            raise RuntimeError(SchedulerErrorMessages.NOT_POSITIVE_POOL_SIZE)
        self._jobs: list["Job"] = []
        self._current_job: Optional["Job"] = None
        self._manager = manager if manager else StoreManager()
        self._id = str(uuid4())
        self.status = SchedulerStatus.CREATED

    def schedule(self, task: Job):
        dependencies = self._get_all_dependencies(task)
        if len(dependencies) + 1 > self._pool_size - len(self._jobs):
            logger.warning(SchedulerLogMessages.NOT_ENOUGH_POOL_SIZE_TO_SCHEDULE)
            return

        self._jobs.extend(dependencies)
        self._jobs.append(task)

    def run(self):
        logger.info(SchedulerLogMessages.START.format(id=self._id, time=datetime.now()))
        self.status = SchedulerStatus.RUNNING
        restored_jobs: list["Job"] = self._manager.load_jobs()
        for job in restored_jobs:
            self.schedule(job)

        self._run_until_complete()

    def restart(self) -> None:
        for job in self._jobs:
            job.restart()

    def stop(self) -> None:
        if self._current_job:
            self._jobs.append(self._current_job)
        for job in self._jobs:
            if job.running:
                job.stop()
                self._manager.save_job(job)
        logger.info(SchedulerLogMessages.STOP.format(id=self._id, time=datetime.now()))

    def extend_pool(self, new_size: int):
        if new_size <= 0:
            raise RuntimeError(SchedulerErrorMessages.LESS_SIZE_NUMBER)

        self._pool_size += new_size

    def _get_all_dependencies(self, task: Job) -> list["Job"]:
        if len(task.dependencies) == 0:
            return []

        result: list["Job"] = []
        for dependency in task.dependencies:
            result.extend(self._get_all_dependencies(dependency))
        result.extend(task.dependencies)
        return result

    def _run_until_complete(self) -> None:
        while self._jobs:
            job = self._jobs.pop(0)
            if not job.ready_to_start:
                self._jobs.append(job)
                continue

            self._current_job = job
            job.run()
            if not (job.completed or job.stopped):
                self._jobs.append(job)
            self._current_job = None

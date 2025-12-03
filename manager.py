import pickle
from pathlib import Path

from job import Job
from utils import StoreManagerConfig


class StoreManager:
    def __init__(self) -> None:
        self._dir = Path(StoreManagerConfig.dir_to_save_jobs)
        self._dir.mkdir(parents=True, exist_ok=True)

    def load_jobs(self) -> list["Job"]:
        jobs = []
        for file in self._dir.glob("*"):
            with open(file, "rb") as f:
                jobs.append(pickle.load(f))
        return jobs

    def save_job(self, job: Job) -> None:
        self._reset_dependent_coroutines(job)
        job.reset_coroutine()
        with open(self._dir / job.id, "wb") as f:
            pickle.dump(job, f)

    def _reset_dependent_coroutines(self, job: Job) -> None:
        for dependency in job.dependencies:
            self._reset_dependent_coroutines(dependency)
            dependency.reset_coroutine()

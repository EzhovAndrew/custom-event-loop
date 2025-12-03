import logging
from datetime import datetime, timedelta
from typing import Any, Callable, Generator, Optional
from uuid import uuid4

from utils import JobLogMessages, JobStatus, LogFiles

logger = logging.getLogger(__name__)
handler = logging.FileHandler(LogFiles.JOBS)
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
handler.setFormatter(formatter)
handler.setLevel(logging.DEBUG)
logger.addHandler(handler)
logger.setLevel(logging.DEBUG)


class Job:
    def __init__(
        self,
        generator_task: Callable,
        generator_task_args: Optional[list] = None,
        generator_task_kwargs: Optional[dict] = None,
        start_at: Optional[datetime] = None,
        max_working_time: Optional[timedelta] = None,
        tries: int = 0,
        dependencies: Optional[list["Job"]] = None,
    ) -> None:
        self.id = str(uuid4())
        self._created_at: datetime = datetime.now()
        self._planned_at: Optional[datetime] = start_at
        self._started_at: Optional[datetime] = None
        self._max_retries: int = tries
        self._retries = 0
        self._max_duration: Optional[timedelta] = max_working_time
        self._task: Callable = generator_task
        self._coroutine_args: list = generator_task_args if generator_task_args else []
        self._coroutine_kwargs: dict = (
            generator_task_kwargs if generator_task_kwargs else {}
        )
        self._coroutine: Optional[Generator] = self._init_coroutine()
        self.status: JobStatus = JobStatus.CREATED
        self.dependencies: list["Job"] = dependencies if dependencies else []
        self.result: Optional[Any] = None
        logger.info(JobLogMessages.CREATED.format(id=self.id, time=datetime.now()))

    def run(self):
        self._started_at = self._started_at if self._started_at else datetime.now()
        self.status = JobStatus.RUNNING
        logger.info(JobLogMessages.RUNNING.format(id=self.id))
        if not self._coroutine:
            self._post_restore_actions()
        try:
            if self._max_duration and self._running_time >= self._max_duration:
                self.stop()
                return
            self._coroutine.send(None)

        except StopIteration as res:
            self.result = res.value
            self.status = JobStatus.COMPLETED
            self.reset_coroutine()
            logger.info(
                JobLogMessages.COMPLETED.format(id=self.id, time=datetime.now())
            )
        except Exception as err:
            self.result = None
            logger.error(JobLogMessages.ERROR_IN_RUN.format(id=self.id, err=str(err)))
            self.restart()

    def reset_coroutine(self) -> None:
        self._coroutine = None

    def stop(self):
        if self.stopped or self.completed:
            return
        self._coroutine.close()
        self.status = JobStatus.STOPPED
        logger.info(JobLogMessages.STOPPED.format(id=self.id, time=datetime.now()))

    def restart(self) -> None:
        if self._retries >= self._max_retries:
            self.stop()
            return

        self._coroutine.close()
        self._coroutine = self._init_coroutine()
        self._retries += 1
        logger.info(
            JobLogMessages.RESTARTED.format(
                id=self.id, awailable_retries=(self._max_retries - self._retries)
            )
        )

    def _post_restore_actions(self) -> None:
        self._coroutine = self._init_coroutine()

    def _init_coroutine(self) -> Generator:
        return self._task(*self._coroutine_args, **self._coroutine_kwargs)

    def _check_start_time(self) -> bool:
        return self._planned_at is None or datetime.now() >= self._planned_at

    def _check_dependencies(self) -> bool:
        return (
            len(
                list(
                    filter(lambda x: x.status != JobStatus.COMPLETED, self.dependencies)
                )
            )
            == 0
        )

    @property
    def _running_time(self) -> timedelta:
        return (
            (datetime.now() - self._started_at)
            if self._started_at
            else timedelta(seconds=0)
        )

    @property
    def ready_to_start(self) -> bool:
        return self._check_start_time() and self._check_dependencies()

    @property
    def running(self) -> bool:
        return self.status == JobStatus.RUNNING

    @property
    def completed(self) -> bool:
        return self.status == JobStatus.COMPLETED

    @property
    def stopped(self) -> bool:
        return self.status == JobStatus.STOPPED

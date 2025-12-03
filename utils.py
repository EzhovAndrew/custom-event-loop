from enum import Enum


class StoreManagerConfig:
    dir_to_save_jobs = "jobs_store"


class LogFiles(str, Enum):
    SCHEDULER = "scheduler_logs.log"
    JOBS = "jobs_logs.log"


class SchedulerErrorMessages:
    NOT_POSITIVE_POOL_SIZE = "Not positive values of pool size aren't correct."
    LESS_SIZE_NUMBER = (
        "When changing the pool size, the addition size must be greater than zero."
    )


class SchedulerLogMessages(str, Enum):
    START = "Scheduler with id {id} was started at {time}."
    STOP = "Scheduler with id {id} was stopped at {time}."
    NOT_ENOUGH_POOL_SIZE_TO_SCHEDULE = (
        "the pool size is insufficient to accommodate the task and its dependencies."
    )


class JobLogMessages(str, Enum):
    CREATED = "Job with id {id} was created at {time}."
    RUNNING = "Job with id {id} executing."
    PAUSED = "Job with id {id} was paused at {time}."
    STOPPED = "Job with id {id} was stopped at {time}."
    COMPLETED = "Job with id {id} was completed at {time}."
    RESTARTED = (
        "Job with id {id} was restarted. Awailable retries: {awailable_retries}."
    )

    ERROR_IN_RUN = "Error in job with id {id} occured during running: {err}."


class SchedulerStatus(str, Enum):
    CREATED = "created"
    RUNNING = "running"


class JobStatus(str, Enum):
    CREATED = "created"
    RUNNING = "running"
    PAUSED = "paused"
    STOPPED = "stopped"
    COMPLETED = "completed"

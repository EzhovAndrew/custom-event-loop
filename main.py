from job import Job
from pipeline import get_demo_pipeline
from scheduler import Scheduler
from server_example import start_server


def main() -> None:
    job_with_dependencies: Job = get_demo_pipeline()
    server_job_1: Job = Job(start_server, generator_task_args=[5001])
    server_job_2: Job = Job(start_server, generator_task_args=[5002])
    scheduler = Scheduler()
    try:
        scheduler.schedule(job_with_dependencies)
        scheduler.schedule(server_job_1)
        scheduler.run()
    except KeyboardInterrupt:
        scheduler.stop()

    scheduler.schedule(server_job_2)
    scheduler.run()


if __name__ == "__main__":
    main()

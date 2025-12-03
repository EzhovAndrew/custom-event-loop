import shutil
from pathlib import Path
from typing import Generator

import job


def create_directory() -> Generator:
    dir_name: str = yield
    Path(dir_name).mkdir(parents=True, exist_ok=True)
    return dir_name


def create_files() -> Generator:
    dir_coro = create_directory()
    dir_coro.send(None)
    try:
        dir_coro.send("files")
    except StopIteration as res:
        dir_name = res.value
    counter = 0
    while counter < 2:
        counter: int = yield
        filename = f"file_{counter}.txt"
        Path(f"{dir_name}/{filename}").touch()

    return "flag"


def files() -> Generator:
    creator: Generator = create_files()
    creator.send(None)
    yield
    try:
        creator.send(1)
        creator.send(2)
    except StopIteration as res:
        return res.value


def write_to_file() -> Generator:
    counter = 0
    with open("files/file_1.txt", "w") as f:
        while counter < 3:
            yield
            line = "line"
            counter += 1
            f.write(f"{line}\n")


def print_and_delete() -> Generator:
    with open("files/file_1.txt", "r") as f:
        for line in f:
            yield line
            print(line)

    shutil.rmtree(Path("files"))


def get_demo_pipeline() -> job.Job:
    create_files = job.Job(files)
    write_file = job.Job(write_to_file, dependencies=[create_files])
    read_and_delete = job.Job(print_and_delete, dependencies=[write_file])
    return read_and_delete

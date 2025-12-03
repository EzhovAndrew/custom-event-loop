# Custom Event Loop

A simple Python implementation of an event loop demonstrating core async programming concepts without using asyncio.

## Overview

This repository contains a minimal event loop implementation that illustrates how async frameworks work under the hood. The implementation uses generators and the select system call to handle concurrent operations.

## Core Components

- **Scheduler** - Event loop implementation that manages and executes jobs
- **Job** - Task abstraction similar to asyncio.Task, wraps generator-based coroutines
- **Manager** - Persistence layer for job state management
- **Pipeline** - Job dependency chain example

## Features

- Job scheduling with dependencies
- Configurable retry logic and timeout support
- Job state persistence and restoration
- TCP server implementation using select syscall
- Non-blocking I/O operations

## TCP Server Example

The `server_example.py` demonstrates handling multiple concurrent TCP connections using:
- `select.select()` for I/O multiplexing
- Generator-based coroutines for async operations
- Manual event loop coordination

## Usage

Run the main example:

```bash
python main.py
```

Run tests:

```bash
python tests.py
```

## Project Structure

- `scheduler.py` - Event loop implementation
- `job.py` - Task/coroutine wrapper
- `manager.py` - Job persistence
- `pipeline.py` - Example job pipeline
- `server_example.py` - Async TCP server using select
- `utils.py` - Shared constants and utilities
- `tests.py` - Test suite
- `main.py` - Demo entry point


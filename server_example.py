import select
import socket
from typing import Generator


def server(port, tasks) -> Generator:
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind(("localhost", port))
    server_socket.listen()

    while True:

        yield ("read", server_socket)
        client_socket, addr = server_socket.accept()
        print("Connection from: ", addr)

        tasks.append(client(client_socket))


def client(client_socket) -> Generator:
    while True:

        yield ("read", client_socket)
        data = client_socket.recv(4096)

        if not data:
            break
        else:
            response = data
            yield ("write", client_socket)
            client_socket.send(response)

    client_socket.close()


def start_server(port) -> Generator:
    tasks = []
    tasks.append(server(port, tasks))
    to_read = {}
    to_write = {}

    while any([tasks, to_read, to_write]):
        yield
        while not tasks:
            yield
            ready_to_read, ready_to_write, _ = select.select(to_read, to_write, [], 0.01)

            for sock in ready_to_read:
                tasks.append(to_read.pop(sock))

            for sock in ready_to_write:
                tasks.append(to_write.pop(sock))

        try:
            task = tasks.pop()
            reason, sock = next(task)

            if reason == "read":
                to_read[sock] = task
            if reason == "write":
                to_write[sock] = task
        except StopIteration:
            pass

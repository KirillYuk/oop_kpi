import json
import socket
import socketserver
import sys
from concurrent.futures import Future
from queue import Empty, Queue
from threading import Event, Thread
from tkinter import TclError

HOST = "127.0.0.1"
PORTS = {"Object2": 49262, "Object3": 49263}
MESSAGE_LIMIT = 4096


class RemoteError(Exception):
    pass


def read_message(stream):
    line = stream.readline(MESSAGE_LIMIT + 1)
    if not line.endswith(b"\n") or len(line) > MESSAGE_LIMIT:
        raise ValueError("Некоректний розмір повідомлення.")
    message = json.loads(line)
    if isinstance(message, dict):
        return message
    raise ValueError("Очікується об'єкт JSON.")


def encode_message(message):
    return (json.dumps(message) + "\n").encode("utf-8")


def request(role, command, **params):
    with socket.create_connection((HOST, PORTS[role]), timeout=2) as connection:
        connection.sendall(encode_message({"command": command, **params}))
        with connection.makefile("rb") as stream:
            response = read_message(stream)
    if response.get("role") != role:
        raise ValueError(f"Неочікувана відповідь на порту {PORTS[role]}.")
    if "error" in response:
        raise RemoteError(f"{role}: {response['error']}")
    return response


class MessageHandler(socketserver.StreamRequestHandler):
    def handle(self):
        server = self.server
        if not isinstance(server, WorkerServer):
            raise TypeError("MessageHandler requires a WorkerServer.")
        self.connection.settimeout(2)
        try:
            message = read_message(self.rfile)
            if server.stopping.is_set():
                response = {"state": "stopping"}
            else:
                result = Future()
                server.inbox.put((message, result))
                response = result.result(timeout=2)
        except (ValueError, TimeoutError) as error:
            response = {"error": str(error) or "Час очікування вичерпано."}
        try:
            self.wfile.write(encode_message({"role": server.role, **response}))
        except OSError:
            pass


class WorkerServer(socketserver.TCPServer):
    allow_reuse_address = True

    def __init__(self, role: str):
        self.role = role
        self.inbox = Queue()
        self.stopping = Event()
        super().__init__((HOST, PORTS[role]), MessageHandler)


def serve(root, role, action):
    if "--hidden" in sys.argv[1:]:
        root.withdraw()

    with WorkerServer(role) as server:
        thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05})
        thread.start()

        def dispatch():
            try:
                message, result = server.inbox.get_nowait()
            except Empty:
                root.after(20, dispatch)
                return

            try:
                command = message["command"]
                if command == "stop":
                    server.stopping.set()
                    result.set_result({"state": "stopping"})
                    root.after_idle(root.destroy)
                    return
                response = {"state": "ready"} if command == "ping" else action(message)
                result.set_result(response)
            except (ValueError, KeyError, TypeError, OSError, TclError) as error:
                result.set_result({"error": str(error)})
            root.after(20, dispatch)

        root.protocol("WM_DELETE_WINDOW", root.withdraw)
        root.after(20, dispatch)
        try:
            root.mainloop()
        finally:
            server.shutdown()
            thread.join()


def present(root, geometry):
    root.geometry(geometry)
    root.deiconify()
    root.lift()

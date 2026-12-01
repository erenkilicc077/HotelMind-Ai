"""Windows-friendly entry point: choose a free loopback port and open the UI."""
import argparse
import socket
import sys
import threading
import webbrowser
import uvicorn

HOST = '127.0.0.1'


def bind_free_port(start, attempts=11):
    """Bind and keep the socket, so no other process can take the port before
    uvicorn starts serving (no probe-then-release race)."""
    for port in range(start, start + attempts):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        if sys.platform == 'win32':
            # Without this, Windows may let us bind a port another server already uses.
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        try:
            sock.bind((HOST, port))
        except OSError:
            sock.close()
            continue
        sock.listen(2048)
        return sock, port
    raise RuntimeError('No free port in the requested range. Close a previous HotelMind server.')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--no-browser', action='store_true')
    args = parser.parse_args()
    sock, port = bind_free_port(args.port)
    url = f'http://{HOST}:{port}/'
    print(f'HotelMind AI v0.2: {url}\nKeep this terminal open. Press Ctrl+C to stop.', flush=True)
    if not args.no_browser:
        timer = threading.Timer(1.5, lambda: webbrowser.open(url))
        timer.daemon = True
        timer.start()
    server = uvicorn.Server(uvicorn.Config('hotelmind.api:app', host=HOST, port=port))
    server.run(sockets=[sock])


if __name__ == '__main__':
    main()

"""Serve the current set of generated architecture pages to the dashboard's browser."""
from collections.abc import Iterator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from .architecture import PORT, Architecture


@contextmanager
def serve(architecture: Architecture, port: int = PORT) -> Iterator[int]:
    class Handler(BaseHTTPRequestHandler):
        def _send(self, *, head: bool = False) -> None:
            page = architecture.pages.get(self.path)
            if page is None:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-inline'; "
                             "style-src 'unsafe-inline'; img-src data: blob:; font-src data:; "
                             "base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
            self.end_headers()
            if not head:
                self.wfile.write(page)

        def do_GET(self) -> None:
            self._send()

        def do_HEAD(self) -> None:
            self._send(head=True)

    with ThreadingHTTPServer(("0.0.0.0", port), Handler) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            yield server.server_port
        finally:
            server.shutdown()
            worker.join()

import logging
import os
from http.server import HTTPServer, BaseHTTPRequestHandler

logging.basicConfig(level=logging.INFO, format="%(asctime)s — %(message)s")

TEMPLATE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")

ROUTES = {
    "/": "index.html",
    "/category/": "category.html",
    "/catalog/": "catalog.html",
    "/contacts/": "contacts.html",
}


class MyHandler(BaseHTTPRequestHandler):
    """Обработчик GET и POST запросов учебного веб-приложения."""

    def send_html(self, status_code: int, html: str) -> None:
        self.send_response(status_code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

    def read_template(self, filename: str) -> str:
        with open(os.path.join(TEMPLATE_DIR, filename), encoding="utf-8") as file:
            return file.read()

    def do_GET(self) -> None:
        if self.path in ROUTES:
            try:
                self.send_html(200, self.read_template(ROUTES[self.path]))
            except Exception as error:
                logging.error("Ошибка сервера: %s", error)
                self.send_html(500, self.read_template("500.html"))
        else:
            self.send_html(404, self.read_template("404.html"))

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", 0))
        data = self.rfile.read(length).decode("utf-8")
        logging.info("Получен POST-запрос: %s", data)
        self.send_html(200, self.read_template("contacts.html"))


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), MyHandler)
    logging.info("Сервер запущен на http://127.0.0.1:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
        logging.info("Сервер остановлен")

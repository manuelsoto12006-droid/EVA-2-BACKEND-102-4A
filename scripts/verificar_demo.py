from decimal import Decimal
from http.cookiejar import CookieJar
from os import environ
from secrets import token_hex
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, Request, build_opener
import json

import MySQLdb


BASE = environ.get("EVA03_URL", "http://127.0.0.1:8003").rstrip("/")
opener = build_opener(HTTPCookieProcessor(CookieJar()))
credentials = {"username": environ["EVA03_USERNAME"], "password": environ["EVA03_PASSWORD"]}


def request(method, path, expected, label, payload=None, token=None, form=False):
    headers = {}
    body = None
    if payload is not None:
        if form:
            body = urlencode(payload).encode()
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            body = json.dumps(payload).encode()
            headers["Content-Type"] = "application/json"
    if token is not None:
        headers["Authorization"] = "Token " + token
    try:
        response = opener.open(Request(BASE + path, data=body, headers=headers, method=method), timeout=8)
    except HTTPError as error:
        response = error
    with response:
        code, final_url, raw = response.status, response.url, response.read()
    if code != expected:
        raise AssertionError(f"{label}: HTTP {code}, se esperaba {expected}")
    print(f"OK {label} - HTTP {code}")
    return raw, final_url


def csrf_cookie():
    return next(cookie.value for handler in opener.handlers if isinstance(handler, HTTPCookieProcessor)
                for cookie in handler.cookiejar if cookie.name == "eva03_csrftoken")


def sql_row(pk):
    # Una conexión independiente en cada lectura observa solo cambios confirmados.
    with MySQLdb.connect(
        host=environ.get("DB_HOST", "127.0.0.1"),
        port=int(environ.get("DB_PORT", "3308")),
        user=environ.get("DB_USER", "eva03"),
        passwd=environ["DB_PASSWORD"],
        db=environ.get("DB_NAME", "pedidos_eva03"),
        charset="utf8mb4",
    ) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT cliente, estado, total FROM pedidos_pedido WHERE id = %s", (pk,))
            return cursor.fetchone()


def main():
    html, final = request("GET", "/", 200, "Redirección de visitante")
    assert "/login/" in final and b"Iniciar sesi" in html
    request("POST", "/login/", 200, "Login web inválido", {
        **credentials, "password": "intencionalmente-incorrecta", "csrfmiddlewaretoken": csrf_cookie(),
    }, form=True)
    _, final = request("POST", "/login/", 200, "Login web correcto", {
        **credentials, "csrfmiddlewaretoken": csrf_cookie(),
    }, form=True)
    assert final == BASE + "/"
    css, _ = request("GET", "/static/pedidos/delivery.css", 200, "CSS local")
    assert b".table-responsive" in css

    path = "/api/pedidos/"
    request("GET", path, 401, "API sin token")
    request("GET", path, 401, "API con token inválido", token="invalido")
    raw, _ = request("POST", "/api/login/", 200, "Generación de token", credentials)
    token = json.loads(raw)["token"]
    data = {
        "cliente": "Demostración " + token_hex(4), "direccion": "Av. Central 120",
        "telefono": "+56912345678", "descripcion_productos": "Pizza de prueba",
        "total": "14500.50",
    }
    detail = None
    try:
        request("POST", path, 400, "POST con teléfono inválido", dict(data, telefono="ABC"), token)
        raw, _ = request("POST", path, 201, "POST crea pedido", data, token)
        pk = json.loads(raw)["id"]
        detail = f"{path}{pk}/"
        assert sql_row(pk) == (data["cliente"], "Pendiente", Decimal("14500.50"))
        print("OK SQL independiente verifica el alta en pedidos_pedido")
        raw, _ = request("GET", path, 200, "GET lista", token=token)
        assert any(row["id"] == pk for row in json.loads(raw))
        raw, _ = request("GET", detail, 200, "GET por ID", token=token)
        assert json.loads(raw)["id"] == pk
        request("PUT", detail, 400, "PUT incompleto", {"estado": "Entregado"}, token)
        request("PUT", detail, 200, "PUT cambia estado", dict(data, estado="Entregado"), token)
        assert sql_row(pk) == (data["cliente"], "Entregado", Decimal("14500.50"))
        html, _ = request("GET", "/", 200, "La interfaz refleja el cambio")
        assert data["cliente"].encode() in html and b"Entregado" in html
        print("OK MySQL y la web comparten el pedido actualizado")
        request("DELETE", detail, 204, "DELETE elimina pedido", token=token)
        request("GET", detail, 404, "GET después de eliminar", token=token)
        assert sql_row(pk) is None
        detail = None
        print("OK SQL independiente confirma ausencia del pedido eliminado")
    finally:
        if detail:
            request("DELETE", detail, 204, "Limpieza del pedido de prueba", token=token)
        request("POST", "/api/logout/", 204, "Revocar token", token=token)
    request("GET", path, 401, "Token revocado")
    _, final = request("POST", "/logout/", 200, "Cerrar sesión web", {
        "csrfmiddlewaretoken": csrf_cookie(),
    }, form=True)
    assert "/login/" in final


if __name__ == "__main__":
    main()

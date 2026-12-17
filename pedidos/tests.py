from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import Pedido


class EvaluacionPedidos(APITestCase):
    password = "Demo-pruebas-A03!"
    datos = {
        "cliente": "Cliente EVA03",
        "direccion": "Av. Central 120",
        "telefono": "+56912345678",
        "descripcion_productos": "Dos pizzas y una bebida",
        "total": "14990.50",
    }

    def setUp(self):
        self.usuario = get_user_model().objects.create_user("eva03_test", password=self.password)
        self.lista = reverse("api_pedidos")
        self.login = reverse("api_login")

    def autenticar_api(self):
        respuesta = self.client.post(
            self.login, {"username": self.usuario.username, "password": self.password}, format="json"
        )
        self.assertEqual(respuesta.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + respuesta.data["token"])

    def sesion_web(self):
        web = Client(enforce_csrf_checks=True)
        respuesta = web.get(reverse("login"))
        self.assertEqual(respuesta.status_code, 200)
        token = web.cookies["eva03_csrftoken"].value
        respuesta = web.post(reverse("login"), {
            "username": self.usuario.username, "password": self.password,
            "csrfmiddlewaretoken": token,
        })
        self.assertRedirects(respuesta, reverse("listar_pedidos"))
        return web

    def test_token_ausente_invalido_y_credenciales_incorrectas(self):
        self.assertEqual(self.client.get(self.lista).status_code, 401)
        self.client.credentials(HTTP_AUTHORIZATION="Token invalido")
        self.assertEqual(self.client.get(self.lista).status_code, 401)
        self.assertEqual(self.client.post(self.login, {
            "username": self.usuario.username, "password": "incorrecta",
        }, format="json").status_code, 401)
        self.assertEqual(self.client.post(self.login, {"username": 42}, format="json").status_code, 400)

    def test_crud_api_visible_en_web_y_persistido(self):
        self.autenticar_api()
        web = self.sesion_web()
        creado = self.client.post(self.lista, self.datos, format="json")
        self.assertEqual(creado.status_code, 201)
        pk = creado.data["id"]
        url = reverse("api_pedido", args=[pk])
        self.assertEqual(Pedido.objects.get(pk=pk).total, Decimal("14990.50"))
        self.assertEqual(creado.data["estado"], "Pendiente")
        self.assertEqual(self.client.get(self.lista).data[0]["id"], pk)
        self.assertEqual(self.client.get(url).data["id"], pk)
        self.assertContains(web.get(reverse("listar_pedidos")), "Cliente EVA03")
        cambio = dict(self.datos, estado="Entregado", cliente="Cliente actualizado")
        respuesta = self.client.put(url, cambio, format="json")
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        self.assertEqual(Pedido.objects.get(pk=pk).estado, "Entregado")
        self.assertContains(web.get(reverse("listar_pedidos")), "Cliente actualizado")
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(Pedido.objects.filter(pk=pk).exists())
        self.assertNotContains(web.get(reverse("listar_pedidos")), "Cliente actualizado")
        for metodo in ("get", "put", "delete"):
            self.assertEqual(getattr(self.client, metodo)(url).status_code, 404)

    def test_validaciones_y_put_incompleto_no_modifican_la_bd(self):
        self.autenticar_api()
        casos = {
            "cliente": ["  ", 123, "a" * 121],
            "telefono": ["ABC12345", 56912345678],
            "descripcion_productos": ["x" * 2001, []],
            "total": ["0.99", "12.345", "texto", True],
            "estado": ["En tránsito"],
        }
        for campo, valores in casos.items():
            for valor in valores:
                with self.subTest(campo=campo, valor=str(valor)[:24]):
                    respuesta = self.client.post(self.lista, {**self.datos, campo: valor}, format="json")
                    self.assertEqual(respuesta.status_code, 400)
                    self.assertIn(campo, respuesta.data)
        self.assertEqual(Pedido.objects.count(), 0)
        pk = self.client.post(self.lista, self.datos, format="json").data["id"]
        url = reverse("api_pedido", args=[pk])
        self.assertEqual(self.client.put(url, self.datos, format="json").status_code, 400)
        self.assertEqual(Pedido.objects.get(pk=pk).estado, "Pendiente")

    def test_revocacion_api(self):
        self.autenticar_api()
        self.assertEqual(self.client.post(reverse("api_logout")).status_code, 204)
        self.assertEqual(self.client.get(self.lista).status_code, 401)

    def test_login_web_restriccion_validacion_crud_y_logout(self):
        url_lista = reverse("listar_pedidos")
        url_crear = reverse("crear_pedido")
        self.assertRedirects(self.client.get(url_crear), reverse("login") + "?next=" + url_crear)
        fallo = self.client.post(reverse("login"), {
            "username": self.usuario.username, "password": "incorrecta",
        })
        self.assertTrue(fallo.context["form"].errors)
        web = self.sesion_web()
        csrf = web.cookies["eva03_csrftoken"].value
        self.assertEqual(web.post(url_crear, self.datos).status_code, 403)
        error = web.post(url_crear, dict(self.datos, telefono="ABC", csrfmiddlewaretoken=csrf))
        self.assertIn("telefono", error.context["form"].errors)
        self.assertEqual(Pedido.objects.count(), 0)
        self.assertRedirects(web.post(url_crear, dict(self.datos, csrfmiddlewaretoken=csrf)), url_lista)
        pedido = Pedido.objects.get()
        edit = reverse("editar_pedido", args=[pedido.pk])
        self.assertRedirects(web.post(edit, dict(
            self.datos, estado="En camino", csrfmiddlewaretoken=csrf,
        )), url_lista)
        pedido.refresh_from_db()
        self.assertEqual(pedido.estado, "En camino")
        eliminar = reverse("eliminar_pedido", args=[pedido.pk])
        self.assertEqual(web.get(eliminar).status_code, 200)
        self.assertTrue(Pedido.objects.filter(pk=pedido.pk).exists())
        self.assertRedirects(web.post(eliminar, {"csrfmiddlewaretoken": csrf}), url_lista)
        self.assertFalse(Pedido.objects.filter(pk=pedido.pk).exists())
        self.assertEqual(web.get(reverse("logout")).status_code, 405)
        self.assertRedirects(web.post(reverse("logout"), {"csrfmiddlewaretoken": csrf}), reverse("login"))
        self.assertRedirects(web.get(url_lista), reverse("login") + "?next=/")

from django.urls import path

from . import api, views

urlpatterns = [
    path("", views.listar_pedidos, name="listar_pedidos"),
    path("pedidos/crear/", views.crear_pedido, name="crear_pedido"),
    path("pedidos/<int:pk>/editar/", views.editar_pedido, name="editar_pedido"),
    path("pedidos/<int:pk>/eliminar/", views.eliminar_pedido, name="eliminar_pedido"),
    path("api/login/", api.Login.as_view(), name="api_login"),
    path("api/logout/", api.Logout.as_view(), name="api_logout"),
    path("api/pedidos/", api.Pedidos.as_view(), name="api_pedidos"),
    path("api/pedidos/<int:pk>/", api.PedidoDetalle.as_view(), name="api_pedido"),
]

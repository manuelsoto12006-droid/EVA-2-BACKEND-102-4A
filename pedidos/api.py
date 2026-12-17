from django.contrib.auth import authenticate
from rest_framework import generics, serializers, status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Pedido
from .serializers import PedidoSerializer, PedidoActualizarSerializer, TextoEstricto


class Credenciales(serializers.Serializer):
    username = TextoEstricto(max_length=150)
    password = TextoEstricto(trim_whitespace=False, max_length=4096, write_only=True)


class Login(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        credenciales = Credenciales(data=request.data)
        credenciales.is_valid(raise_exception=True)
        usuario = authenticate(request, **credenciales.validated_data)
        if usuario is None:
            return Response(
                {"detail": "Usuario o contraseña incorrectos."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        token, _ = Token.objects.get_or_create(user=usuario)
        return Response({"usuario": usuario.get_username(), "token": token.key})


class Logout(APIView):
    def post(self, request):
        request.auth.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class Pedidos(generics.ListCreateAPIView):
    queryset = Pedido.objects.order_by("-fecha_pedido", "-id")
    serializer_class = PedidoSerializer


class PedidoDetalle(generics.RetrieveUpdateDestroyAPIView):
    queryset = Pedido.objects.all()
    http_method_names = ["get", "put", "delete", "head", "options"]

    def get_serializer_class(self):
        if self.request.method == "PUT":
            return PedidoActualizarSerializer
        return PedidoSerializer

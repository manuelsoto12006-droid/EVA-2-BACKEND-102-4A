from django.db import models
from rest_framework import serializers

from .models import Pedido


class TextoEstricto(serializers.CharField):
    def to_internal_value(self, data):
        if not isinstance(data, str):
            self.fail("invalid")
        return super().to_internal_value(data)


class PedidoSerializer(serializers.ModelSerializer):
    serializer_field_mapping = {
        **serializers.ModelSerializer.serializer_field_mapping,
        models.CharField: TextoEstricto,
        models.TextField: TextoEstricto,
    }

    class Meta:
        model = Pedido
        fields = (
            "id", "cliente", "direccion", "telefono", "descripcion_productos",
            "total", "estado", "fecha_pedido",
        )
        read_only_fields = ("id", "fecha_pedido")


class PedidoActualizarSerializer(PedidoSerializer):
    class Meta(PedidoSerializer.Meta):
        extra_kwargs = {"estado": {"required": True}}

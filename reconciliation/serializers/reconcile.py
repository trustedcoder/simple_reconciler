from rest_framework import serializers

class ReconcileSerializer(serializers.Serializer):
    source = serializers.FileField()
    target = serializers.FileField()
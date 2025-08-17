from rest_framework import serializers

class ReconcileSerializer(serializers.Serializer):
    """Serializer for the reconcile API that validates the uploaded files."""
    source = serializers.FileField()
    target = serializers.FileField()
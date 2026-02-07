from rest_framework import serializers
from .models import ShortURL

class ShortURLSerializer(serializers.ModelSerializer):

    class Meta:
        model = ShortURL
        fields = ['id', 'original_url', 'short_code', 'clicks', 'created_at']

class ShortURLCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = ShortURL
        fields = ['original_url']

    def create(self, validated_data):
        user = self.context['request'].user
        return ShortURL.objects.create(user=user, **validated_data)

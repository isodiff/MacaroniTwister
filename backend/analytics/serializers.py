from rest_framework import serializers


class AnalyticsHealthSerializer(serializers.Serializer):
    status = serializers.CharField()
    module = serializers.CharField()
    database_ready = serializers.BooleanField()


class RecommendationItemSerializer(serializers.Serializer):
    track_id = serializers.IntegerField()
    title = serializers.CharField()
    artist = serializers.CharField()
    genre = serializers.CharField()
    similarity_score = serializers.FloatField()
    reason = serializers.CharField()

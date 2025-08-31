# app/chatbot/serializers.py
from rest_framework import serializers


class StartChatSerializer(serializers.Serializer):
    session_id = serializers.UUIDField(read_only=True)
    message = serializers.CharField(read_only=True)

class UserMessageSerializer(serializers.Serializer):
    session_id = serializers.UUIDField()
    message = serializers.CharField()

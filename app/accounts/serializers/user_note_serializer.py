from rest_framework import serializers
from django.utils.timesince import timesince
from app.accounts.models import UserNote

class UserNoteSerializer(serializers.ModelSerializer):
    created_at = serializers.SerializerMethodField()

    def get_created_at(self, obj):
        return timesince(obj.created_at) + " ago"

    class Meta:
        model = UserNote
        fields = ['note_date', 'note', 'created_at']

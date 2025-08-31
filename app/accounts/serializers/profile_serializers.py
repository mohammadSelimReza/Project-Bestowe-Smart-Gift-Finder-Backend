from rest_framework import serializers

from app.accounts.models import UserProfile


class UserProfileSerializer(serializers.ModelSerializer):
    status = serializers.CharField(read_only=True)
    email = serializers.SerializerMethodField()
    full_name = serializers.SerializerMethodField()

    def get_full_name(self, obj):
        return obj.user.full_name if obj.user else None

    def get_email(self, obj):
        return obj.user.email if obj.user else None
    def get_image(self, obj):
        if obj.image:
            request = self.context.get('request') 
            return request.build_absolute_uri(obj.image.url)  
        return None
    class Meta:
        model = UserProfile
        fields = ["image", "full_name", "email", "address", "age", "status"]

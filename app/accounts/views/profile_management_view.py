from drf_yasg.utils import swagger_auto_schema
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.accounts.serializers.profile_serializers import UserProfileSerializer


class ProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    @swagger_auto_schema(
        operation_summary="Get user profile",
        responses={200: UserProfileSerializer()}
    )
    def get(self, request):
        profile = request.user.profile
        serializer = UserProfileSerializer(profile,context={'request': request})
        return Response(serializer.data)
    
    @swagger_auto_schema(
        operation_summary="Update user profile",
        request_body=UserProfileSerializer,
        responses={200: UserProfileSerializer()}
    )
    def patch(self, request):
        profile = request.user.profile
        serializer = UserProfileSerializer(profile, data=request.data, partial=True,context={'request': request})
        if serializer.is_valid():
            serializer.save()
             # Update user fields if provided
            user_data = {}
            if 'email' in request.data:
                user_data['email'] = request.data['email']
            if 'full_name' in request.data:
                user_data['full_name'] = request.data['full_name']

            if user_data:
                user = request.user
                for attr, value in user_data.items():
                    setattr(user, attr, value)
                user.save()

            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
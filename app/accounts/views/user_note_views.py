from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from app.accounts.models import UserNote
from app.accounts.serializers.user_note_serializer import UserNoteSerializer
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from rest_framework.exceptions import ValidationError 


class UserNoteCreateView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserNoteSerializer

    def get_object(self, user, note_date):
        try:
            return UserNote.objects.get(user=user, note_date=note_date)
        except UserNote.DoesNotExist:
            return None

    def post(self, request):
        note_date = request.data.get('note_date')
        note = request.data.get('note')

        # Validate if both note_date and note are provided
        if not note_date or not note:
            return Response({"error": "Both date and note are required."}, status=status.HTTP_400_BAD_REQUEST)

        # Retrieve or create the UserNote instance
        note_obj = self.get_object(request.user, note_date)
        if note_obj:
            # If note exists for the date, update it
            note_obj.note = note
            note_obj.save()
            return Response({"message": "Note updated successfully."}, status=status.HTTP_200_OK)
        else:
            # If no note exists for the date, create a new one
            new_note = UserNote.objects.create(user=request.user, note_date=note_date, note=note)
            return Response({"message": "Note created successfully."}, status=status.HTTP_201_CREATED)


class UserNoteRetrieveView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserNoteSerializer

    def get_queryset(self):
        # Fetch all notes for the current user
        return UserNote.objects.filter(user=self.request.user)
    
    
    
    
    
class UpcomingNotesView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserNoteSerializer

    def get_queryset(self):
        # Get today's date
        today = timezone.now().date()

        # Retrieve upcoming notes for the authenticated user
        return UserNote.objects.filter(user=self.request.user, note_date__gte=today).order_by('note_date')
from datetime import timedelta

from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone

from .misc.managers import CustomUserManager


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=255)
    mobile = models.CharField(max_length=20)
    username = models.CharField(max_length=30, blank=True, null=True, unique=True)
    
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    def save(self, *args, **kwargs):
        if not self.username:
            if self.email and "@" in self.email:
                self.username = self.email.split("@")[0]
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.full_name} - {self.email}"
    

class UserProfile(models.Model):
    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Suspended', 'Suspended'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    image = models.ImageField(upload_to='photo/profile_images/', blank=True, null=True)
    address = models.CharField(max_length=500, blank=True, null=True)
    age = models.PositiveIntegerField(blank=True, null=True)
    stripe_account_id = models.CharField(max_length=255, null=True, blank=True)
    stripe_email=models.CharField(null=True,blank=True,max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Active')
    
    def __str__(self):
        return f"Profile of {self.user.full_name} ({self.user.email})"


class PasswordResetOTP(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    otp = models.CharField(max_length=4)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    def is_valid(self):
        return not self.is_used and timezone.now() < self.created_at + timedelta(minutes=10)

    def __str__(self):
        return f"{self.user.email} - OTP: {self.otp}"
    
    
    
class UserNote(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notes")
    note_date = models.DateField()  # Date for the note
    note = models.TextField()  # The note content
    created_at = models.DateTimeField(auto_now_add=True)  # Timestamp for when the note was created or updated

    class Meta:
        unique_together = ('user', 'note_date')  # Ensure only one note per user and date

    def __str__(self):
        return f"Note for {self.note_date} by {self.user.email}"
import uuid
from django.db import models
from datetime import timedelta
from django.utils.timezone import now
from django.contrib.auth.models import User


class SharedFile(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)

    sender_name = models.CharField(max_length=100, blank=True, null=True)
    sender_email = models.EmailField(null=True, blank=True)

    
    file = models.FileField(upload_to='shared_files/')
    file_name = models.CharField(max_length=255, blank=True)

    unique_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    uploaded_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.file_name:
            self.file_name = self.file.name

        if not self.expires_at:
            self.expires_at = now() + timedelta(hours=24)

        super().save(*args, **kwargs)

    def __str__(self):
        return self.file_name

class UserProfile(models.Model):
    ROLE_CHOICES = (
        ('sender', 'Sender'),
        ('receiver', 'Receiver'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)

    def __str__(self):
        return f"{self.user.username} - {self.role}"




class ChatMessage(models.Model):
    file = models.ForeignKey(SharedFile, on_delete=models.CASCADE, related_name="messages")

    sender = models.CharField(max_length=100)   # name of sender/receiver
    sender_email = models.EmailField()

    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender} - {self.file.file_name}"

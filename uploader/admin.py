from django.contrib import admin

from .models import SharedFile, UserProfile

# Register your models here.
class sharedFileAdmin(admin.ModelAdmin):
    list_display = ('file_name', 'sender_email', 'uploaded_at', 'expires_at')
    search_fields = ('file_name', 'sender_email')
admin.site.register(SharedFile, sharedFileAdmin)
admin.site.register(UserProfile)
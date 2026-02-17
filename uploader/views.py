from django.http import FileResponse
from django.shortcuts import get_object_or_404, render
from .models import SharedFile
from django.utils.timezone import now
from django.http import  HttpResponse
import os
from .models import UserProfile

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required

from django.db.models import Q

# Create your views here.
def home(request):
    return render(request, 'home.html')




@login_required
def all_files(request):
    files = SharedFile.objects.all().order_by('-uploaded_at')
    return render(request, 'all_files.html', {'files': files})



def send_files(request):

    file_url = None
    file_name = None
    error = None
    lookup_files = None

    # ---------- UPLOAD ----------
    if request.method == 'POST' and 'file' in request.FILES:

        sender_name = request.POST.get('sender_name')
        sender_email = request.POST.get('sender_email')
        display_name = request.POST.get('display_name')

        uploaded_file = request.FILES['file']

        if not sender_email:
            error = "Email is required."
        else:
            file_obj = SharedFile.objects.create(
                user=request.user if request.user.is_authenticated else None,
                sender_name=sender_name,
                sender_email=sender_email,
                file=uploaded_file,
                file_name=display_name

            )

            file_url = request.build_absolute_uri(
                f"/download/{file_obj.unique_id}/"
            )
            file_name = file_obj.file_name

    # ---------- LOOKUP ----------
    if request.method == 'POST' and request.POST.get('lookup_email'):
        email = request.POST.get('lookup_email')
        lookup_files = SharedFile.objects.filter(sender_email=email).order_by('-uploaded_at')

    return render(request, 'send_files.html', {
        'file_url': file_url,
        'file_name': file_name,
        'error': error,
        'lookup_files': lookup_files
    })

# ---------------- DOWNLOAD ----------------
def download_file(request, file_id):
    file_obj = get_object_or_404(SharedFile, unique_id=file_id)

    if file_obj.expires_at and now() > file_obj.expires_at:
        file_obj.delete()
        return HttpResponse("This file link has expired.")

    return FileResponse(file_obj.file.open(), as_attachment=True)

#auto delete the expired files after 24 hours
def delete_expired_files():
    expired_files = SharedFile.objects.filter(expires_at__lt=now())

    for file in expired_files:
        # Delete file from storage
        if file.file and os.path.isfile(file.file.path):
            os.remove(file.file.path)

        # Delete record from DB
        file.delete()



# authenticatiion views


def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        role = request.POST['role']

        user = User.objects.create_user(username=username, password=password)
        UserProfile.objects.create(user=user, role=role)

        return redirect('login')

    return render(request, 'register.html')


def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)

            profile = UserProfile.objects.get(user=user)

            if profile.role == 'sender':
                return redirect('send_files')   # Sender → Upload page
            else:
                return redirect('receiver_files')  # Receiver → Files page

    return render(request, 'login.html')



def user_logout(request):
    logout(request)
    return redirect('login')

@login_required
def my_files(request):
    files = SharedFile.objects.filter(user=request.user).order_by('-uploaded_at')
    return render(request, 'myfiles.html', {'files': files})



# only user can delete the files
@login_required
def delete_file(request, file_id):
    file = get_object_or_404(SharedFile, id=file_id, user=request.user)

    if file.file:
        file.file.delete()

    file.delete()
    return redirect('my_files')


@login_required
def receiver_files(request):

    query = request.GET.get('q')
    files = SharedFile.objects.all().order_by('-uploaded_at')

    if query:
        files = SharedFile.objects.filter(
            Q(sender_name__icontains=query) |
            Q(sender_email__icontains=query) |
            Q(file_name__icontains=query)
        ).order_by('-uploaded_at')

    return render(request, 'receiver.html', {'files': files})


def file_preview(request, file_id):
    file_obj = get_object_or_404(SharedFile, unique_id=file_id)

    # Check expiry
    if file_obj.expires_at and now() > file_obj.expires_at:
        file_obj.delete()
        return HttpResponse("This file link has expired.")

    return render(request, 'preview.html', {'file': file_obj})




# emall sender view
from django.core.mail import send_mail
from django.conf import settings
from django.http import HttpResponse

def contact_sender(request, file_id):

    file_obj = get_object_or_404(SharedFile, unique_id=file_id)

    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        message = request.POST.get("message")

        full_message = f"""
Someone contacted you regarding your shared file.

File: {file_obj.file_name}

From: {name}
Email: {email}

Message:
{message}
"""

        send_mail(
            subject="New message about your shared file",
            message=full_message,
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[file_obj.sender_email],
        )

        return HttpResponse("Message sent successfully!")

    return HttpResponse("Invalid request")



# messages views
from .models import ChatMessage

def chat_view(request, file_id):
    file_obj = get_object_or_404(SharedFile, unique_id=file_id)
    messages = ChatMessage.objects.filter(file=file_obj).order_by("timestamp")

    return render(request, "chat.html", {
        "file": file_obj,
        "messages": messages
    })


def send_message(request, file_id):
    file_obj = get_object_or_404(SharedFile, unique_id=file_id)

    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        message = request.POST.get("message")

        ChatMessage.objects.create(
            file=file_obj,
            sender=name,
            sender_email=email,
            message=message
        )

    return redirect("chat", file_id=file_id)
from .models import ChatMessage

from django.contrib.auth.decorators import login_required

@login_required
def sender_chats(request):
    files = SharedFile.objects.filter(user=request.user)
    return render(request, "sender_chats.html", {"files": files})

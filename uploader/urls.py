from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # path('upload/', views.upload_file, name='upload_file'),
    path('download/<uuid:file_id>/', views.download_file, name='download_file'),

    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('register/', views.register, name='register'),

    path('receiver/', views.receiver_files, name='receiver_files'),

    path('send/', views.send_files, name='send_files'),
    path('files/', views.all_files, name='all_files'),
    path('file/<uuid:file_id>/', views.file_preview, name='file_preview'),
    path('contact/<uuid:file_id>/', views.contact_sender, name='contact_sender'),

    #chat amodel 
    path('chat/<uuid:file_id>/', views.chat_view, name='chat'),
    path('chat/send/<uuid:file_id>/', views.send_message, name='send_message'),
    path('chats/', views.sender_chats, name='sender_chats'),



    path('myfiles/', views.my_files, name='my_files'),
    path('delete/<int:file_id>/', views.delete_file, name='delete_file'),
]

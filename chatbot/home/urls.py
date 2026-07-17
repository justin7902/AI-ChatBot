from django.urls import path
import home.views as views

urlpatterns = [
    path('', views.home, name='home'),
    path('new-chat/', views.new_chat, name='new_chat'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('send-message/', views.send_message, name='send_message'),
    path("conversation/<int:conversation_id>/",views.load_conversation,name="load_conversation")
]
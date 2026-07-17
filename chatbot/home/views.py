from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from home.models import *
from home.services.gemini_service import GeminiService
import json
from django.http import JsonResponse, StreamingHttpResponse


# ===========================
# HOME
# ===========================

@login_required(login_url="login")
def home(request):

    conversations = Conversation.objects.filter(
        user=request.user
    ).order_by("-updated_at")

    return render(
        request,
        "chatbot/home.html",
        {
            "conversations": conversations
        }
    )


# ===========================
# NEW CHAT
# ===========================

@login_required(login_url="login")
@require_POST
def new_chat(request):

    conversation = Conversation.objects.create(
        user=request.user,
        title="New Chat"
    )

    return JsonResponse({
        "id": conversation.id,
        "title": conversation.title
    })


# ===========================
# REGISTER
# ===========================

def register_view(request):

    if request.method == "POST":

        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect("register")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect("register")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect("register")

        User.objects.create_user(
            first_name=first_name,
            last_name=last_name,
            username=username,
            email=email,
            password=password
        )

        messages.success(
            request,
            "Registration successful. Please login."
        )

        return redirect("login")

    return render(request, "register.html")


# ===========================
# LOGIN
# ===========================

def login_view(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect("home")

        messages.error(request, "Invalid username or password.")

    return render(request, "login.html")


# ===========================
# LOGOUT
# ===========================

@login_required(login_url="login")
def logout_view(request):

    logout(request)

    return redirect("login")


# ===========================
# SEND MESSAGE
# ===========================

@login_required(login_url="login")
@require_POST
def send_message(request):

    print("========== SEND MESSAGE ==========")

    try:

        data = json.loads(request.body)
        print("Request Data:", data)

        conversation_id = data.get("conversation_id")
        user_input = data.get("message", "").strip()

        print("Conversation ID:", conversation_id)
        print("User Input:", user_input)

        conversation = Conversation.objects.get(
            id=conversation_id,
            user=request.user
        )

        print("Conversation Found:", conversation.id)

        user_message = Message.objects.create(
            conversation=conversation,
            sender="user",
            content=user_input
        )

        print("User Message Saved")

        if conversation.title == "New Chat":

            conversation.title = GeminiService.generate_title(
                user_input
            )

            conversation.save()

            print("Conversation Renamed")

        print("Calling Gemini...")

        assistant_reply = GeminiService.generate_reply(
            conversation,
            user_input
        )

        print("Gemini Reply:", assistant_reply)

        assistant_message = Message.objects.create(
            conversation=conversation,
            sender="assistant",
            content=assistant_reply
        )

        print("Assistant Message Saved")

        conversation.save()

        print("Returning Response")

        return JsonResponse({

            "success": True,

            "conversation_id": conversation.id,

            "conversation_title": conversation.title,

            "user_message": {
                "id": user_message.id,
                "sender": user_message.sender,
                "content": user_message.content
            },

            "assistant_message": {
                "id": assistant_message.id,
                "sender": assistant_message.sender,
                "content": assistant_message.content
            }

        })

    except Exception as e:

        import traceback

        print("========== ERROR ==========")
        traceback.print_exc()

        return JsonResponse({
            "success": False,
            "error": str(e)
        }, status=500)

# ===========================
# LOAD CONVERSATION
# ===========================

@login_required(login_url="login")
def load_conversation(request, conversation_id):

    try:

        conversation = Conversation.objects.get(
            id=conversation_id,
            user=request.user
        )

    except Conversation.DoesNotExist:

        return JsonResponse(
            {
                "error": "Conversation not found."
            },
            status=404
        )

    messages = Message.objects.filter(
        conversation=conversation
    ).order_by("created_at")

    message_list = []

    for msg in messages:

        message_list.append({

            "id": msg.id,
            "sender": msg.sender,
            "content": msg.content

        })

    return JsonResponse({

        "conversation_id": conversation.id,
        "conversation_title": conversation.title,
        "messages": message_list

    })
from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status


# Create your views here.
@api_view(["GET", "POST"])
def api_user_login(request):
    username: str = request.data.get("username")
    password: str = request.data.get("password")

    if not username or not password:
        return Response(
            {
                "error": True,
                "message": "Username and password are required."
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    return Response({"data": "Login Successfully"})

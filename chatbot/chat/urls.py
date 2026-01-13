from django.urls import path
from . import views

app_name = "chat"

urlpatterns = [
    path("", views.index, name="index"),
    path("api/reply/", views.api_reply, name="api_reply"),
]
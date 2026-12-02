from django.urls import path

from . import views

app_name = "presentation"
urlpatterns = [path("apresentacao/", views.index, name="index")]

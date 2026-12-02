from django.urls import path

from . import views

app_name = "projects"
urlpatterns = [
    path("projetos/", views.project_list, name="list"),
    path("projetos/<slug:slug>/", views.project_detail, name="detail"),
    path("sistemas/", views.systems, name="systems"),
]

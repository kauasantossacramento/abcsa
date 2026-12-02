from django.urls import path

from . import views

app_name = "transparency"
urlpatterns = [
    path("transparencia/", views.index, name="index"),
    path("transparencia/documentacao/", views.documents, name="documents"),
    path("transparencia/editais/", views.notices, name="notices"),
]

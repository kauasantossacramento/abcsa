from django.urls import path

from . import views

app_name = "news"
urlpatterns = [
    path("noticias/", views.post_list, name="list"),
    path("noticias/categoria/<slug:category>/", views.post_list, name="category"),
    path("noticias/<slug:slug>/", views.post_detail, name="detail"),
]

from django.urls import include, path

from homepage import views

urlpatterns = [
    path("", views.home, name="home"),
    path("works/", include("catalogue.urls")),
]

handler404 = "homepage.views.not_found"

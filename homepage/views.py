from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.generic import TemplateView

from config.mixins import DataMixin


class HomeView(DataMixin, TemplateView):
    template_name = "homepage/home.html"
    page_title = "Сервис плановых работ"


def not_found(request: HttpRequest, exception: Exception) -> HttpResponse:
    return render(request, "404.html", status=404)

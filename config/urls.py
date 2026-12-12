from django.conf import settings
from django.contrib import admin
from django.urls import include, path

from homepage import views

admin.site.site_header = "Сервис плановых работ"
admin.site.site_title = "Управление сервисом"
admin.site.index_title = "Управление"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.HomeView.as_view(), name="home"),
    path("works/", include("catalogue.urls")),
    path("accounts/", include("users.urls")),
]

handler404 = "homepage.views.not_found"


if settings.DEBUG_TOOLBAR:
    from debug_toolbar.toolbar import debug_toolbar_urls

    urlpatterns += debug_toolbar_urls()

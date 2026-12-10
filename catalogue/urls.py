from django.urls import path

from . import views

app_name = "works"
urlpatterns = [
    path("", views.work_list, name="list"),
    path("availability/", views.availability, name="availability"),
    path("statistics/", views.statistics, name="statistics"),
    path("<int:pk>/", views.work_detail, name="detail"),
    path("<int:pk>/approval/", views.approval_detail, name="approval"),
]

from django.urls import path

from . import views

app_name = "works"
urlpatterns = [
    path("", views.WorkListView.as_view(), name="list"),
    path(
        "history/",
        views.WorkListView.as_view(
            page_title="История работ", is_history=True,
        ),
        name="history",
    ),
    path("availability/", views.availability, name="availability"),
    path("statistics/", views.statistics, name="statistics"),
    path("new/", views.WorkCreateView.as_view(), name="create"),
    path("<int:pk>/edit/", views.WorkUpdateView.as_view(), name="edit"),
    path("<int:pk>/cancel/", views.WorkCancelView.as_view(), name="cancel"),
    path("<int:pk>/", views.work_detail_by_id, name="by_id"),
    path("card/<str:slug>/", views.WorkDetailView.as_view(), name="detail"),
    path(
        "<int:pk>/approval/", views.ApprovalDetailView.as_view(),
        name="approval",
    ),
]

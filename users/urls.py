from django.contrib.auth import views as auth
from django.urls import path, reverse_lazy
from django.views.generic import TemplateView

from .views import ProfileView, RegisterView


def form_view(view, title, submit, **kwargs):
    return view.as_view(
        template_name="users/form.html",
        extra_context={"page_title": title, "submit": submit},
        **kwargs,
    )


app_name = "users"
urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path(
        "registered/",
        TemplateView.as_view(template_name="users/registered.html"),
        name="registered",
    ),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("login/", form_view(auth.LoginView, "Вход", "Войти"), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path(
        "password/change/",
        form_view(
            auth.PasswordChangeView, "Смена пароля", "Сохранить пароль",
            success_url=reverse_lazy("users:password_change_done"),
        ),
        name="password_change",
    ),
    path(
        "password/change/done/",
        auth.PasswordChangeDoneView.as_view(
            template_name="users/password_change_done.html",
        ),
        name="password_change_done",
    ),
    path(
        "password/reset/",
        form_view(
            auth.PasswordResetView, "Восстановление пароля",
            "Отправить ссылку",
            email_template_name="users/password_reset_email.txt",
            subject_template_name="users/password_reset_subject.txt",
            success_url=reverse_lazy("users:password_reset_done"),
        ),
        name="password_reset",
    ),
    path(
        "password/reset/done/",
        auth.PasswordResetDoneView.as_view(
            template_name="users/password_reset_done.html",
        ),
        name="password_reset_done",
    ),
    path(
        "password/reset/<uidb64>/<token>/",
        form_view(
            auth.PasswordResetConfirmView, "Новый пароль", "Сохранить пароль",
            success_url=reverse_lazy("users:password_reset_complete"),
        ),
        name="password_reset_confirm",
    ),
    path(
        "password/reset/complete/",
        auth.PasswordResetCompleteView.as_view(
            template_name="users/password_reset_complete.html",
        ),
        name="password_reset_complete",
    ),
]

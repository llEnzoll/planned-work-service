from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView

from .forms import ProfileForm, RegisterForm


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = "users/form.html"
    extra_context = {
        "page_title": "Регистрация", "submit": "Зарегистрироваться",
    }
    success_url = reverse_lazy("users:registered")


class ProfileView(LoginRequiredMixin, UpdateView):
    form_class = ProfileForm
    template_name = "users/form.html"
    extra_context = {"page_title": "Профиль", "submit": "Сохранить"}
    success_url = reverse_lazy("users:profile")

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Профиль сохранён.")
        return response

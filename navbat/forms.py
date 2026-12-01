from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Queue


class RegistrationForm(UserCreationForm):
    organization = forms.CharField(max_length=100, label="Organization name")

    class Meta:
        model = User
        fields = ["organization", "username"]


class QueueForm(forms.ModelForm):
    category = forms.CharField(max_length=80, label="Service category")

    class Meta:
        model = Queue
        fields = ["name", "category", "details", "minutes"]
        labels = {"name": "Queue name", "details": "Visitor instructions", "minutes": "Minutes per visitor"}
        help_texts = {"minutes": "Used to estimate the wait for each visitor."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial["category"] = self.instance.service.name

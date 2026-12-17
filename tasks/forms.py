from django import forms

from .models import Task


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ["title", "priority", "due_date"]
        widgets = {
            "title": forms.TextInput(attrs={"id": "task-input", "placeholder": "Add a task...", "required": True}),
            "priority": forms.Select(attrs={"id": "priority-select"}),
            "due_date": forms.DateInput(attrs={"type": "date"}),
        }

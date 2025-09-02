from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView
)
from .models import Note
from .forms import NoteForm

class NoteListView(LoginRequiredMixin, ListView):
    model = Note
    template_name = "notes/note_list.html"
    context_object_name = "notes"
    paginate_by = 10

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:
            # admin sees all notes
            return Note.objects.all()
        # normal users see only their notes
        return Note.objects.filter(owner=user)

class NoteDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Note
    template_name = "notes/note_detail.html"

    def test_func(self):
        note = self.get_object()
        # owner or superuser allowed
        return self.request.user == note.owner or self.request.user.is_superuser

class NoteCreateView(LoginRequiredMixin, CreateView):
    model = Note
    form_class = NoteForm
    template_name = "notes/note_form.html"

    def form_valid(self, form):
        # set owner before saving
        form.instance.owner = self.request.user
        return super().form_valid(form)

class NoteUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Note
    form_class = NoteForm
    template_name = "notes/note_form.html"

    def test_func(self):
        note = self.get_object()
        return self.request.user == note.owner or self.request.user.is_superuser

class NoteDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Note
    template_name = "notes/note_confirm_delete.html"
    success_url = reverse_lazy("notes:note-list")

    def test_func(self):
        note = self.get_object()
        return self.request.user == note.owner or self.request.user.is_superuser

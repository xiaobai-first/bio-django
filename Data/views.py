from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render
from django.views.generic import TemplateView

from .forms import DNAForm, PeptideForm, RNAForm
from .models import DNASeq, PeptideSeq, RNASeq


def db(request):
    return render(
        request,
        "db.html",
        {
            "DNASeqs": DNASeq.objects.all(),
            "RNASeqs": RNASeq.objects.all(),
            "PeptideSeqs": PeptideSeq.objects.all(),
        },
    )


class DNAView(LoginRequiredMixin, TemplateView):
    template_name = "data/dnaupload.html"

    def get(self, request):
        return render(
            request,
            self.template_name,
            {"form": DNAForm(), "posts": DNASeq.objects.all()},
        )

    def post(self, request):
        form = DNAForm(request.POST)
        text = ""
        if form.is_valid():
            form.save()
            text = form.cleaned_data["name"]
            form = DNAForm()
        return render(
            request,
            self.template_name,
            {"form": form, "text": text, "posts": DNASeq.objects.all()},
        )


class RNAView(LoginRequiredMixin, TemplateView):
    template_name = "data/rnaupload.html"

    def get(self, request):
        return render(
            request,
            self.template_name,
            {"form": RNAForm(), "posts": RNASeq.objects.all()},
        )

    def post(self, request):
        form = RNAForm(request.POST)
        text = ""
        if form.is_valid():
            form.save()
            text = form.cleaned_data["name"]
            form = RNAForm()
        return render(
            request,
            self.template_name,
            {"form": form, "text": text, "posts": RNASeq.objects.all()},
        )


class PeptideView(LoginRequiredMixin, TemplateView):
    template_name = "data/peptideupload.html"

    def get(self, request):
        return render(
            request,
            self.template_name,
            {"form": PeptideForm(), "posts": PeptideSeq.objects.all()},
        )

    def post(self, request):
        form = PeptideForm(request.POST)
        text = ""
        if form.is_valid():
            form.save()
            text = form.cleaned_data["name"]
            form = PeptideForm()
        return render(
            request,
            self.template_name,
            {"form": form, "text": text, "posts": PeptideSeq.objects.all()},
        )

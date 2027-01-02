from django.shortcuts import render
from django.views.generic import TemplateView

from .forms import HomeForm
from .process import decode_fastq_bytes, filter_fastq


def _fastq_text_from_request(form, uploaded):
    if uploaded:
        if uploaded.size > 2_000_000:
            raise ValueError("FASTQ input is too large. Limit is 2 MB.")
        return decode_fastq_bytes(uploaded.read(), uploaded.name)
    return form.cleaned_data.get("post") or ""


class HomeView(TemplateView):
    template_name = "FastqFilter/form.html"

    def get(self, request):
        return render(request, self.template_name, {"form": HomeForm()})

    def post(self, request):
        form = HomeForm(request.POST, request.FILES)
        posted = ""
        min_length = ""
        min_quality = ""
        result = None
        error = ""
        if form.is_valid():
            posted = form.cleaned_data.get("post") or ""
            min_length = form.cleaned_data["min_length"]
            min_quality = form.cleaned_data["min_quality"]
            try:
                text = _fastq_text_from_request(form, request.FILES.get("fastq_file"))
                result = filter_fastq(text, min_length, min_quality)
            except ValueError as exc:
                error = str(exc)
        else:
            error = "Enter FASTQ data, a minimum length, and a minimum mean quality."
            min_length = request.POST.get("min_length", "")
            min_quality = request.POST.get("min_quality", "")
            posted = request.POST.get("post", "")
        return render(
            request,
            self.template_name,
            {
                "form": form,
                "posted": posted,
                "min_length": min_length,
                "min_quality": min_quality,
                "result": result,
                "error": error,
            },
        )

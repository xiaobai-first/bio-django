from django.shortcuts import render
from django.views.generic import TemplateView

from .forms import HomeForm
from .process import DEFAULT_MIN_QUALITY, decode_fastq_bytes, run_qc


def _fastq_text_from_request(form, uploaded):
    if uploaded:
        if uploaded.size > 2_000_000:
            raise ValueError("FASTQ input is too large. Limit is 2 MB.")
        return decode_fastq_bytes(uploaded.read(), uploaded.name)
    return form.cleaned_data.get("post") or ""


class HomeView(TemplateView):
    template_name = "NanoQC/form.html"

    def get(self, request):
        return render(
            request,
            self.template_name,
            {"form": HomeForm(), "min_quality": DEFAULT_MIN_QUALITY},
        )

    def post(self, request):
        form = HomeForm(request.POST, request.FILES)
        posted = ""
        min_quality = request.POST.get("min_quality", str(DEFAULT_MIN_QUALITY))
        result = None
        error = ""
        if form.is_valid():
            posted = form.cleaned_data.get("post") or ""
            min_quality = form.cleaned_data.get("min_quality") or DEFAULT_MIN_QUALITY
            try:
                text = _fastq_text_from_request(form, request.FILES.get("fastq_file"))
                result = run_qc(text, min_quality)
            except ValueError as exc:
                error = str(exc)
        else:
            error = "Paste FASTQ text or upload a FASTQ file."
            posted = request.POST.get("post", "")
        return render(
            request,
            self.template_name,
            {
                "form": form,
                "posted": posted,
                "min_quality": min_quality,
                "result": result,
                "error": error,
            },
        )

from django.shortcuts import render
from django.views.generic import TemplateView

from .forms import HomeForm
from .process import decode_fastq_bytes, summarize_fastq


def _fastq_text_from_request(form, uploaded):
    if uploaded:
        if uploaded.size > 2_000_000:
            raise ValueError("FASTQ input is too large. Limit is 2 MB.")
        return decode_fastq_bytes(uploaded.read(), uploaded.name)
    return form.cleaned_data.get("post") or ""


class HomeView(TemplateView):
    template_name = "FastqSummary/form.html"

    def get(self, request):
        return render(request, self.template_name, {"form": HomeForm()})

    def post(self, request):
        form = HomeForm(request.POST, request.FILES)
        posted = ""
        result = None
        error = ""
        if form.is_valid():
            posted = form.cleaned_data.get("post") or ""
            try:
                text = _fastq_text_from_request(form, request.FILES.get("fastq_file"))
                if not request.FILES.get("fastq_file"):
                    posted = text
                result = summarize_fastq(text)
            except ValueError as exc:
                error = str(exc)
        else:
            error = "Paste FASTQ text or upload a FASTQ file."
        return render(
            request,
            self.template_name,
            {"form": form, "posted": posted, "result": result, "error": error},
        )

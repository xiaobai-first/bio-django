from django.shortcuts import render
from django.views.generic import TemplateView

from .forms import HomeForm
from .process import consensusSequence


class HomeView(TemplateView):
    template_name = "ConsensusSequence/form.html"

    def get(self, request):
        return render(request, self.template_name, {"form": HomeForm()})

    def post(self, request):
        form = HomeForm(request.POST)
        posted = ""
        result = ""
        error = ""
        if form.is_valid():
            posted = form.cleaned_data["post"]
            try:
                result = consensusSequence(posted)
            except ValueError as exc:
                error = str(exc)
        else:
            error = "Enter comma-separated sequences."
        return render(
            request,
            self.template_name,
            {"form": form, "posted": posted, "result": result, "error": error},
        )

from django.shortcuts import render
from django.views.generic import TemplateView

from .forms import HomeForm
from .process import hammingDistance


class HomeView(TemplateView):
    template_name = "HammingDistance/form.html"

    def get(self, request):
        return render(request, self.template_name, {"form": HomeForm()})

    def post(self, request):
        form = HomeForm(request.POST)
        posted = ""
        against = ""
        result = ""
        error = ""
        if form.is_valid():
            posted = form.cleaned_data["post"]
            against = form.cleaned_data["against"]
            try:
                result = hammingDistance(posted, against)
            except ValueError as exc:
                error = str(exc)
        else:
            error = "Enter two sequences of equal length."
        return render(
            request,
            self.template_name,
            {
                "form": form,
                "posted": posted,
                "against": against,
                "result": result,
                "error": error,
            },
        )

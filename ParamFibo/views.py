from django.shortcuts import render
from django.views.generic import TemplateView

from .forms import HomeForm
from .process import population


class HomeView(TemplateView):
    template_name = "ParamFibo/form.html"

    def get(self, request):
        return render(request, self.template_name, {"form": HomeForm()})

    def post(self, request):
        form = HomeForm(request.POST)
        posted = ""
        against = ""
        result = ""
        error = ""
        outputLabel = [
            "Population size after ",
            " generations with ",
            " offspring per generation:",
        ]
        if form.is_valid():
            posted = form.cleaned_data["post"]
            against = form.cleaned_data["against"]
            try:
                result = population(posted, against)
            except ValueError as exc:
                error = str(exc)
        else:
            error = "Enter integer values for n and k."
        return render(
            request,
            self.template_name,
            {
                "form": form,
                "posted": posted,
                "against": against,
                "result": result,
                "outputLabel": outputLabel,
                "error": error,
            },
        )

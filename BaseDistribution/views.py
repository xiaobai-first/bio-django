from django.shortcuts import render
from django.views.generic import TemplateView

from .forms import HomeForm
from .process import baseDistribution


class HomeView(TemplateView):
    template_name = "BaseDistribution/form.html"

    def get(self, request):
        return render(request, self.template_name, {"form": HomeForm()})

    def post(self, request):
        form = HomeForm(request.POST)
        posted = ""
        result = []
        distribution = []
        error = ""
        if form.is_valid():
            posted = form.cleaned_data["post"]
            try:
                result = baseDistribution(posted)
                total = sum(result)
                distribution = [f"{count / total:.6f}" for count in result]
            except ValueError as exc:
                error = str(exc)
        else:
            error = "Enter a DNA or RNA sequence."
        return render(
            request,
            self.template_name,
            {
                "form": form,
                "posted": posted,
                "result": result,
                "distribution": distribution,
                "error": error,
            },
        )

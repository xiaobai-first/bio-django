from django.shortcuts import render
from django.views.generic import TemplateView

from .forms import HomeForm
from .process import probabilityDom


class HomeView(TemplateView):
    template_name = "ProbabilityDom/form.html"

    def get(self, request):
        return render(request, self.template_name, {"form": HomeForm()})

    def post(self, request):
        form = HomeForm(request.POST)
        k = ""
        m = ""
        n = ""
        result = ""
        error = ""
        if form.is_valid():
            k = form.cleaned_data["k"]
            m = form.cleaned_data["m"]
            n = form.cleaned_data["n"]
            try:
                result = f"{probabilityDom(k, m, n):.5f}"
            except ValueError as exc:
                error = str(exc)
        else:
            error = "Enter values for k, m, and n."
        return render(
            request,
            self.template_name,
            {
                "form": form,
                "k": k,
                "m": m,
                "n": n,
                "result": result,
                "error": error,
            },
        )

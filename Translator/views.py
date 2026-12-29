from django.shortcuts import render
from django.views.generic import TemplateView

from .forms import HomeForm
from .process import translate


class HomeView(TemplateView):
    template_name = "Translator/form.html"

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
                result = translate(posted)
            except ValueError as exc:
                error = str(exc)
        else:
            error = "Enter a DNA or RNA coding sequence."
        return render(
            request,
            self.template_name,
            {"form": form, "posted": posted, "result": result, "error": error},
        )

from django import forms


class HomeForm(forms.Form):
    post = forms.CharField(required=False, widget=forms.Textarea)
    fastq_file = forms.FileField(required=False)
    min_length = forms.CharField()
    min_quality = forms.CharField()

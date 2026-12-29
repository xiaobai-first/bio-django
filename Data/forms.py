from django import forms

from .models import DNASeq, PeptideSeq, RNASeq


class DNAForm(forms.ModelForm):
    name = forms.CharField(max_length=500)
    sequence = forms.CharField(max_length=2000)

    class Meta:
        model = DNASeq
        fields = ("name", "sequence")


class RNAForm(forms.ModelForm):
    name = forms.CharField(max_length=500)
    sequence = forms.CharField(max_length=2000)

    class Meta:
        model = RNASeq
        fields = ("name", "sequence")


class PeptideForm(forms.ModelForm):
    name = forms.CharField(max_length=500)
    sequence = forms.CharField(max_length=2000)

    class Meta:
        model = PeptideSeq
        fields = ("name", "sequence")

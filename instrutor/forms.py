from django import forms
from .models import Instrutor


class InstrutorForm(forms.ModelForm):
    class Meta:
        model = Instrutor

        fields = [
            'usuario',
            'nome',
            'cpf',
            'especialidade',
            'cref',
            'ativo'
        ]

        widgets = {
            'usuario': forms.Select(attrs={'class': 'form-select'}),
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nome completo do instrutor'}),
            'cpf': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '000.000.000-00'}),
            'especialidade': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Musculação, Funcional, Crossfit'}),
            'cref': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '000000-G/UF'}),
            'ativo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

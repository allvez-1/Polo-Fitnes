from django import forms
from .models import Plano


class PlanoForm(forms.ModelForm):
    class Meta:
        model = Plano

        fields = [
            'nome',
            'valor',
            'duracao_dias',
            'ativo',
        ]

        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Mensal, Trimestral, Anual'}),
            'valor': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'duracao_dias': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 30, 90, 365'}),
            'ativo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
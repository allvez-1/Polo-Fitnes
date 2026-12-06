from django import forms
from .models import Exercicio


class ExercicioForm(forms.ModelForm):
    class Meta:
        model = Exercicio

        fields = [
            'nome',
            'grupo_muscular',
            'equipamento',
            'ativo'
        ]

        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Supino reto, Agachamento livre'}),
            'grupo_muscular': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Peitoral, Quadríceps, Costas'}),
            'equipamento': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Barra, Halteres, Máquina, Peso corporal'}),
            'ativo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
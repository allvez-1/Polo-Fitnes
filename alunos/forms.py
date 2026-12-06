from django import forms
from .models import Aluno


class AlunoForm(forms.ModelForm):
    class Meta:
        model = Aluno

        fields = [
            'usuario',
            'nome',
            'cpf',
            'data_matricula',
            'data_vencimento',
            'ativo',
            'plano'
        ]

        widgets = {
            'usuario': forms.Select(attrs={'class': 'form-select'}),
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nome completo do aluno'}),
            'cpf': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '000.000.000-00'}),
            'data_matricula': forms.DateInput(
                attrs={'type': 'date', 'class': 'form-control'}
            ),
            'data_vencimento': forms.DateInput(
                attrs={'type': 'date', 'class': 'form-control'}
            ),
            'plano': forms.Select(attrs={'class': 'form-select'}),
            'ativo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

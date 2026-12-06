from django import forms

from .models import Treino, AlunoTreino, TreinoExercicio


class TreinoForm(forms.ModelForm):
    class Meta:
        model = Treino
        fields = [
            'nome',
            'objetivo',
            'instrutor'
        ]
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Treino A - Peito e Tríceps'}),
            'objetivo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Hipertrofia, Emagrecimento, Condicionamento'}),
            'instrutor': forms.Select(attrs={'class': 'form-select'}),
        }


class AlunoTreinoForm(forms.ModelForm):
    class Meta:
        model = AlunoTreino
        fields = [
            'aluno',
            'treino',
            'data_inicio',
            'data_fim',
            'ativo'
        ]
        widgets = {
            'aluno': forms.Select(attrs={'class': 'form-select'}),
            'treino': forms.Select(attrs={'class': 'form-select'}),
            'data_inicio': forms.DateInput(
                attrs={'type': 'date', 'class': 'form-control'}
            ),
            'data_fim': forms.DateInput(
                attrs={'type': 'date', 'class': 'form-control'}
            ),
            'ativo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class TreinoExercicioForm(forms.ModelForm):
    class Meta:
        model = TreinoExercicio
        fields = [
            'treino',
            'exercicio',
            'ordem',
            'series',
            'repeticoes',
            'carga_kg',
            'descanso_segundos',
            'observacao'
        ]
        widgets = {
            'treino': forms.Select(attrs={'class': 'form-select'}),
            'exercicio': forms.Select(attrs={'class': 'form-select'}),
            'ordem': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '1'}),
            'series': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '3'}),
            'repeticoes': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 10-12 ou 12'}),
            'carga_kg': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5', 'placeholder': '0.0'}),
            'descanso_segundos': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '60'}),
            'observacao': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Observações sobre execução ou cadência'}),
        }
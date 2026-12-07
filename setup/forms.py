from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from planos.models import Plano

from .models import SolicitacaoAcesso


class PublicSignUpForm(UserCreationForm):
    email = forms.EmailField(required=True, label='E-mail')
    perfil = forms.ChoiceField(choices=SolicitacaoAcesso.Perfil.choices, label='Quero me cadastrar como')
    nome = forms.CharField(max_length=150, required=False, label='Nome completo')
    cpf = forms.CharField(max_length=14, required=False, label='CPF')
    plano = forms.ModelChoiceField(
        queryset=Plano.objects.none(), required=False, label='Plano desejado'
    )
    especialidade = forms.CharField(max_length=100, required=False, label='Especialidade')
    cref = forms.CharField(max_length=30, required=False, label='CREF')

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ('username', 'email')
        labels = {'username': 'Usuário'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['plano'].queryset = Plano.objects.filter(ativo=True).order_by('nome')
        self.order_fields([
            'perfil', 'nome', 'cpf', 'plano', 'especialidade', 'cref',
            'email', 'username', 'password1', 'password2',
        ])
        for nome, campo in self.fields.items():
            campo.widget.attrs['class'] = (
                'form-select' if isinstance(campo.widget, forms.Select) else 'form-control'
            )
            if nome == 'username':
                campo.widget.attrs.update({'autocomplete': 'username', 'placeholder': 'Escolha um usuário'})
            elif nome == 'email':
                campo.widget.attrs.update({'autocomplete': 'email', 'placeholder': 'voce@exemplo.com'})
            elif nome.startswith('password'):
                campo.widget.attrs.update({'autocomplete': 'new-password', 'placeholder': 'Crie uma senha'})
            elif nome == 'cpf':
                campo.widget.attrs.update({'autocomplete': 'off', 'placeholder': '000.000.000-00'})
            elif nome == 'nome':
                campo.widget.attrs.update({'autocomplete': 'name', 'placeholder': 'Seu nome completo'})
            elif nome == 'especialidade':
                campo.widget.attrs.update({'placeholder': 'Ex.: Musculação'})
            elif nome == 'cref':
                campo.widget.attrs.update({'placeholder': 'Registro profissional'})

    def clean(self):
        dados = super().clean()
        perfil = dados.get('perfil')
        campos_por_perfil = {
            SolicitacaoAcesso.Perfil.ALUNO: ('nome', 'cpf', 'plano'),
            SolicitacaoAcesso.Perfil.INSTRUTOR: ('nome', 'cpf', 'especialidade', 'cref'),
        }

        for campo in campos_por_perfil.get(perfil, ()):
            if not dados.get(campo):
                self.add_error(campo, 'Este campo é obrigatório para o perfil escolhido.')

        return dados

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from .models import SolicitacaoAcesso


class PublicSignUpForm(UserCreationForm):
    email = forms.EmailField(required=True, label='E-mail')
    perfil = forms.ChoiceField(choices=SolicitacaoAcesso.Perfil.choices, label='Quero me cadastrar como')

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ('username', 'email')
        labels = {'username': 'Usuário'}

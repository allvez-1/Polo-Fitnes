from django.contrib.admin.sites import AdminSite
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .admin import SolicitacaoAcessoAdmin
from .models import SolicitacaoAcesso


class CadastroComAprovacaoTests(TestCase):
    def test_cadastro_registra_perfil_e_exige_aprovacao(self):
        resposta = self.client.post(reverse('cadastro'), {
            'username': 'novo_instrutor',
            'email': 'instrutor@example.com',
            'password1': 'SenhaForte123!',
            'password2': 'SenhaForte123!',
            'perfil': 'instrutor',
        })
        self.assertRedirects(resposta, reverse('cadastro_pendente'))
        usuario = get_user_model().objects.get(username='novo_instrutor')
        self.assertFalse(usuario.is_active)
        self.assertEqual(usuario.solicitacao_acesso.perfil, 'instrutor')
        self.assertFalse(usuario.solicitacao_acesso.aprovada)

        admin = SolicitacaoAcessoAdmin(SolicitacaoAcesso, AdminSite())
        superusuario = get_user_model().objects.create_superuser('admin_teste', 'admin@example.com', 'SenhaForte123!')
        self.assertTrue(admin.has_change_permission(type('Request', (), {'user': superusuario})()))
        self.assertFalse(admin.has_change_permission(type('Request', (), {'user': usuario})()))

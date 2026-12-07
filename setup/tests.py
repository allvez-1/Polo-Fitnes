from django.contrib.admin.sites import AdminSite
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from alunos.models import Aluno
from exercicios.models import Exercicio
from instrutor.models import Instrutor
from planos.models import Plano
from treinos.models import AlunoTreino, Treino, TreinoExercicio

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
            'nome': 'Instrutor Novo',
            'cpf': '90123456789',
            'especialidade': 'Musculação',
            'cref': 'CREF-NOVO-1',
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

    def test_aprovacao_cria_aluno_e_exibe_no_crud(self):
        plano = Plano.objects.create(nome='Plano de entrada', valor='89.90', duracao_dias=30)
        resposta = self.client.post(reverse('cadastro'), {
            'username': 'novo_aluno',
            'email': 'aluno@example.com',
            'password1': 'SenhaForte123!',
            'password2': 'SenhaForte123!',
            'perfil': 'aluno',
            'nome': 'Aluno Novo',
            'cpf': '90123456788',
            'plano': plano.pk,
        })
        self.assertRedirects(resposta, reverse('cadastro_pendente'))
        usuario = get_user_model().objects.get(username='novo_aluno')
        solicitacao = usuario.solicitacao_acesso

        superusuario = get_user_model().objects.create_superuser(
            'admin_aprovacao', 'admin-aprovacao@example.com', 'SenhaForte123!'
        )
        self.client.force_login(superusuario)
        resposta = self.client.post(reverse('admin:setup_solicitacaoacesso_changelist'), {
            'action': 'aprovar_contas',
            '_selected_action': [solicitacao.pk],
        }, follow=True)

        self.assertEqual(resposta.status_code, 200)
        usuario.refresh_from_db()
        solicitacao.refresh_from_db()
        self.assertTrue(usuario.is_active)
        self.assertTrue(solicitacao.aprovada)
        self.assertEqual(usuario.aluno.nome, 'Aluno Novo')
        self.assertEqual(usuario.aluno.cpf, '90123456788')
        self.assertEqual(usuario.aluno.plano, plano)
        self.assertContains(self.client.get(reverse('alunos:lista')), 'Aluno Novo')

    def test_perfil_pode_ser_vinculado_a_solicitacao_ja_aprovada(self):
        plano = Plano.objects.create(nome='Plano legado', valor='89.90', duracao_dias=30)
        usuario = get_user_model().objects.create_user(
            'aluno_legado', 'aluno-legado@example.com', 'SenhaForte123!', is_active=True
        )
        solicitacao = SolicitacaoAcesso.objects.create(
            usuario=usuario,
            perfil=SolicitacaoAcesso.Perfil.ALUNO,
            aprovada=True,
            nome='Aluno legado',
            cpf='90123456787',
            plano=plano,
        )
        superusuario = get_user_model().objects.create_superuser(
            'admin_legado', 'admin-legado@example.com', 'SenhaForte123!'
        )
        self.client.force_login(superusuario)

        resposta = self.client.post(reverse('admin:setup_solicitacaoacesso_changelist'), {
            'action': 'aprovar_contas',
            '_selected_action': [solicitacao.pk],
        }, follow=True)

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(usuario.aluno.nome, 'Aluno legado')
        self.assertContains(self.client.get(reverse('alunos:lista')), 'Aluno legado')


class CRUDPrincipalTests(TestCase):
    def setUp(self):
        usuario = get_user_model().objects.create_superuser(
            'crud_admin', 'crud@example.com', 'SenhaForte123!'
        )
        self.client.force_login(usuario)

    def validar_fluxo_crud(self, modelo, namespace, dados_criacao, dados_edicao, nome_inicial, nome_editado):
        resposta = self.client.post(reverse(f'{namespace}:criar'), dados_criacao)
        self.assertRedirects(resposta, reverse(f'{namespace}:lista'))

        objeto = modelo.objects.get(nome=nome_inicial)
        self.assertContains(self.client.get(reverse(f'{namespace}:lista')), nome_inicial)
        self.assertEqual(
            self.client.get(reverse(f'{namespace}:detalhes', args=[objeto.pk])).status_code,
            200,
        )

        resposta = self.client.post(
            reverse(f'{namespace}:editar', args=[objeto.pk]), dados_edicao
        )
        self.assertRedirects(resposta, reverse(f'{namespace}:lista'))
        objeto.refresh_from_db()
        self.assertEqual(objeto.nome, nome_editado)

        self.assertEqual(
            self.client.get(reverse(f'{namespace}:excluir', args=[objeto.pk])).status_code,
            200,
        )
        resposta = self.client.post(reverse(f'{namespace}:excluir', args=[objeto.pk]))
        self.assertRedirects(resposta, reverse(f'{namespace}:lista'))
        self.assertFalse(modelo.objects.filter(pk=objeto.pk).exists())

    def test_crud_de_planos(self):
        self.validar_fluxo_crud(
            Plano, 'planos',
            {'nome': 'Plano inicial', 'valor': '99.90', 'duracao_dias': '30', 'ativo': 'on'},
            {'nome': 'Plano atualizado', 'valor': '129.90', 'duracao_dias': '30', 'ativo': 'on'},
            'Plano inicial', 'Plano atualizado',
        )

    def test_crud_de_alunos(self):
        plano = Plano.objects.create(nome='Plano aluno', valor='99.90', duracao_dias=30)
        self.validar_fluxo_crud(
            Aluno, 'alunos',
            {
                'usuario': '', 'nome': 'Aluno inicial', 'cpf': '11111111111',
                'data_matricula': '2026-01-01', 'data_vencimento': '',
                'ativo': 'on', 'plano': plano.pk,
            },
            {
                'usuario': '', 'nome': 'Aluno atualizado', 'cpf': '22222222222',
                'data_matricula': '2026-01-01', 'data_vencimento': '',
                'ativo': 'on', 'plano': plano.pk,
            },
            'Aluno inicial', 'Aluno atualizado',
        )

    def test_crud_de_instrutores(self):
        self.validar_fluxo_crud(
            Instrutor, 'instrutor',
            {
                'usuario': '', 'nome': 'Instrutor inicial', 'cpf': '33333333333',
                'especialidade': 'Musculação', 'cref': 'TESTE100', 'ativo': 'on',
            },
            {
                'usuario': '', 'nome': 'Instrutor atualizado', 'cpf': '44444444444',
                'especialidade': 'Funcional', 'cref': 'TESTE101', 'ativo': 'on',
            },
            'Instrutor inicial', 'Instrutor atualizado',
        )

    def test_crud_de_exercicios(self):
        self.validar_fluxo_crud(
            Exercicio, 'exercicios',
            {
                'nome': 'Exercício inicial', 'grupo_muscular': 'Peito',
                'equipamento': 'Barra', 'ativo': 'on',
            },
            {
                'nome': 'Exercício atualizado', 'grupo_muscular': 'Costas',
                'equipamento': 'Halteres', 'ativo': 'on',
            },
            'Exercício inicial', 'Exercício atualizado',
        )

    def test_crud_de_treinos(self):
        instrutor = Instrutor.objects.create(
            nome='Instrutor do treino', cpf='55555555555',
            especialidade='Musculação', cref='TESTE102',
        )
        self.validar_fluxo_crud(
            Treino, 'treinos',
            {'nome': 'Treino inicial', 'objetivo': 'Força', 'instrutor': instrutor.pk},
            {'nome': 'Treino atualizado', 'objetivo': 'Resistência', 'instrutor': instrutor.pk},
            'Treino inicial', 'Treino atualizado',
        )

    def test_crud_de_atribuicoes_de_treino(self):
        plano = Plano.objects.create(nome='Plano vínculo', valor='99.90', duracao_dias=30)
        aluno = Aluno.objects.create(nome='Aluno vínculo', cpf='66666666666', plano=plano)
        instrutor = Instrutor.objects.create(
            nome='Instrutor vínculo', cpf='77777777777',
            especialidade='Musculação', cref='TESTE103',
        )
        treino = Treino.objects.create(
            nome='Treino vínculo', objetivo='Força', instrutor=instrutor,
        )
        dados = {
            'aluno': aluno.pk, 'treino': treino.pk,
            'data_inicio': '2026-01-01', 'data_fim': '', 'ativo': 'on',
        }

        resposta = self.client.post(reverse('treinos:criar_aluno_treino'), dados)
        self.assertRedirects(resposta, reverse('treinos:lista_aluno_treino'))
        relacao = AlunoTreino.objects.get(aluno=aluno, treino=treino)
        self.assertContains(self.client.get(reverse('treinos:lista_aluno_treino')), str(relacao))
        self.assertEqual(
            self.client.get(reverse('treinos:detalhes_aluno_treino', args=[relacao.pk])).status_code,
            200,
        )

        dados['data_inicio'] = '2026-02-01'
        resposta = self.client.post(
            reverse('treinos:editar_aluno_treino', args=[relacao.pk]), dados
        )
        self.assertRedirects(resposta, reverse('treinos:lista_aluno_treino'))
        relacao.refresh_from_db()
        self.assertEqual(str(relacao.data_inicio), '2026-02-01')
        self.assertEqual(
            self.client.get(reverse('treinos:excluir_aluno_treino', args=[relacao.pk])).status_code,
            200,
        )
        resposta = self.client.post(reverse('treinos:excluir_aluno_treino', args=[relacao.pk]))
        self.assertRedirects(resposta, reverse('treinos:lista_aluno_treino'))
        self.assertFalse(AlunoTreino.objects.filter(pk=relacao.pk).exists())

    def test_crud_de_exercicios_dos_treinos(self):
        instrutor = Instrutor.objects.create(
            nome='Instrutor exercício', cpf='88888888888',
            especialidade='Musculação', cref='TESTE104',
        )
        treino = Treino.objects.create(
            nome='Treino exercício', objetivo='Força', instrutor=instrutor,
        )
        exercicio = Exercicio.objects.create(nome='Agachamento CRUD', grupo_muscular='Pernas')
        dados = {
            'treino': treino.pk, 'exercicio': exercicio.pk, 'ordem': '1',
            'series': '3', 'repeticoes': '10', 'carga_kg': '20.00',
            'descanso_segundos': '60', 'observacao': 'Execução controlada',
        }

        resposta = self.client.post(reverse('treinos:criar_treino_exercicio'), dados)
        self.assertRedirects(resposta, reverse('treinos:lista_treino_exercicio'))
        relacao = TreinoExercicio.objects.get(treino=treino, exercicio=exercicio)
        self.assertContains(
            self.client.get(reverse('treinos:lista_treino_exercicio')), str(relacao)
        )
        self.assertEqual(
            self.client.get(reverse('treinos:detalhes_treino_exercicio', args=[relacao.pk])).status_code,
            200,
        )

        dados['series'] = '4'
        resposta = self.client.post(
            reverse('treinos:editar_treino_exercicio', args=[relacao.pk]), dados
        )
        self.assertRedirects(resposta, reverse('treinos:lista_treino_exercicio'))
        relacao.refresh_from_db()
        self.assertEqual(relacao.series, 4)
        self.assertEqual(
            self.client.get(reverse('treinos:excluir_treino_exercicio', args=[relacao.pk])).status_code,
            200,
        )
        resposta = self.client.post(reverse('treinos:excluir_treino_exercicio', args=[relacao.pk]))
        self.assertRedirects(resposta, reverse('treinos:lista_treino_exercicio'))
        self.assertFalse(TreinoExercicio.objects.filter(pk=relacao.pk).exists())

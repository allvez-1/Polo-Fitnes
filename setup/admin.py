from django.contrib import admin, messages
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin
from django.db import transaction

from alunos.models import Aluno
from instrutor.models import Instrutor

from .models import SolicitacaoAcesso


Usuario = get_user_model()
admin.site.unregister(Usuario)


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = (*UserAdmin.list_display, 'perfil_solicitado')

    @admin.display(description='Perfil solicitado')
    def perfil_solicitado(self, obj):
        solicitacao = getattr(obj, 'solicitacao_acesso', None)
        return solicitacao.get_perfil_display() if solicitacao else '—'

    def get_readonly_fields(self, request, obj=None):
        campos = super().get_readonly_fields(request, obj)
        if not request.user.is_superuser:
            return (*campos, 'is_active', 'is_staff', 'is_superuser')
        return campos

    def save_model(self, request, obj, form, change):
        if change and not request.user.is_superuser:
            anterior = Usuario.objects.get(pk=obj.pk)
            obj.is_active = anterior.is_active
            obj.is_staff = anterior.is_staff
            obj.is_superuser = anterior.is_superuser
        super().save_model(request, obj, form, change)


@admin.register(SolicitacaoAcesso)
class SolicitacaoAcessoAdmin(admin.ModelAdmin):
    list_display = (
        'usuario', 'perfil', 'nome', 'cpf', 'aprovada', 'conta_ativa', 'perfil_vinculado'
    )
    list_filter = ('perfil', 'aprovada')
    readonly_fields = ('usuario', 'perfil', 'aprovada')
    actions = ('aprovar_contas',)

    def conta_ativa(self, obj):
        return obj.usuario.is_active
    conta_ativa.boolean = True
    conta_ativa.short_description = 'Conta ativa'

    @admin.display(boolean=True, description='Perfil cadastrado')
    def perfil_vinculado(self, obj):
        if obj.perfil == SolicitacaoAcesso.Perfil.ALUNO:
            return Aluno.objects.filter(usuario=obj.usuario).exists()
        return Instrutor.objects.filter(usuario=obj.usuario).exists()

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    @admin.action(description='Aprovar e criar/vincular perfis selecionados')
    def aprovar_contas(self, request, queryset):
        if not request.user.is_superuser:
            return

        quantidade = 0
        vinculadas = 0
        incompletas = 0
        conflitos = 0
        for solicitacao in queryset.select_related('usuario', 'plano'):
            campos_obrigatorios = ['nome', 'cpf']
            if solicitacao.perfil == SolicitacaoAcesso.Perfil.ALUNO:
                campos_obrigatorios.append('plano')
            else:
                campos_obrigatorios.extend(['especialidade', 'cref'])

            if any(not getattr(solicitacao, campo) for campo in campos_obrigatorios):
                incompletas += 1
                continue

            usuario = solicitacao.usuario
            with transaction.atomic():
                perfil_criado_ou_vinculado = False
                if solicitacao.perfil == SolicitacaoAcesso.Perfil.ALUNO:
                    perfil = Aluno.objects.filter(usuario=usuario).first()
                    if perfil is None:
                        perfil = Aluno.objects.filter(cpf=solicitacao.cpf).first()
                    if perfil is not None:
                        if perfil.usuario_id and perfil.usuario_id != usuario.pk:
                            conflitos += 1
                            continue
                        if perfil.usuario_id is None:
                            perfil.usuario = usuario
                            perfil.save(update_fields=['usuario'])
                            perfil_criado_ou_vinculado = True
                    else:
                        Aluno.objects.create(
                            usuario=usuario,
                            nome=solicitacao.nome,
                            cpf=solicitacao.cpf,
                            plano=solicitacao.plano,
                        )
                        perfil_criado_ou_vinculado = True
                else:
                    perfil = Instrutor.objects.filter(usuario=usuario).first()
                    if perfil is None:
                        perfil = Instrutor.objects.filter(cpf=solicitacao.cpf).first()
                    if perfil is not None:
                        if perfil.usuario_id and perfil.usuario_id != usuario.pk:
                            conflitos += 1
                            continue
                        if perfil.usuario_id is None:
                            perfil.usuario = usuario
                            perfil.save(update_fields=['usuario'])
                            perfil_criado_ou_vinculado = True
                    else:
                        if Instrutor.objects.filter(cref=solicitacao.cref).exists():
                            conflitos += 1
                            continue
                        Instrutor.objects.create(
                            usuario=usuario,
                            nome=solicitacao.nome,
                            cpf=solicitacao.cpf,
                            especialidade=solicitacao.especialidade,
                            cref=solicitacao.cref,
                        )
                        perfil_criado_ou_vinculado = True

                if not usuario.is_active:
                    usuario.is_active = True
                    usuario.save(update_fields=['is_active'])
                if not solicitacao.aprovada:
                    solicitacao.aprovada = True
                    solicitacao.save(update_fields=['aprovada'])
                    quantidade += 1
                if perfil_criado_ou_vinculado:
                    vinculadas += 1

        if quantidade or vinculadas:
            self.message_user(
                request,
                f'{quantidade} conta(s) aprovada(s); {vinculadas} perfil(is) criado(s) ou vinculado(s).',
                messages.SUCCESS,
            )
        if incompletas:
            self.message_user(
                request,
                f'{incompletas} solicitação(ões) não aprovada(s): complete os dados do perfil e tente novamente.',
                messages.WARNING,
            )
        if conflitos:
            self.message_user(
                request,
                f'{conflitos} solicitação(ões) não aprovada(s) por conflito de CPF, CREF ou vínculo de usuário.',
                messages.ERROR,
            )

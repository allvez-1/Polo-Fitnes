from django.contrib import admin, messages
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin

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
    list_display = ('usuario', 'perfil', 'aprovada', 'conta_ativa')
    list_filter = ('perfil', 'aprovada')
    readonly_fields = ('usuario', 'perfil', 'aprovada')
    actions = ('aprovar_contas',)

    def conta_ativa(self, obj):
        return obj.usuario.is_active
    conta_ativa.boolean = True
    conta_ativa.short_description = 'Conta ativa'

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    @admin.action(description='Aprovar contas selecionadas')
    def aprovar_contas(self, request, queryset):
        if not request.user.is_superuser:
            return
        quantidade = 0
        for solicitacao in queryset.select_related('usuario'):
            usuario = solicitacao.usuario
            if not usuario.is_active:
                usuario.is_active = True
                usuario.save(update_fields=['is_active'])
            if not solicitacao.aprovada:
                solicitacao.aprovada = True
                solicitacao.save(update_fields=['aprovada'])
                quantidade += 1
        self.message_user(request, f'{quantidade} conta(s) aprovada(s). Vincule cada usuário ao cadastro correspondente.', messages.SUCCESS)

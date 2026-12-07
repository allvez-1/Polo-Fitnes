from django.db.models import Q

from .models import SolicitacaoAcesso


def solicitacoes_acesso(request):
    if request.user.is_authenticated and request.user.is_superuser:
        pendentes = SolicitacaoAcesso.objects.filter(
            Q(aprovada=False)
            | Q(perfil=SolicitacaoAcesso.Perfil.ALUNO, usuario__aluno__isnull=True)
            | Q(perfil=SolicitacaoAcesso.Perfil.INSTRUTOR, usuario__instrutor__isnull=True)
        ).distinct().count()
        return {'solicitacoes_pendentes': pendentes}
    return {'solicitacoes_pendentes': 0}

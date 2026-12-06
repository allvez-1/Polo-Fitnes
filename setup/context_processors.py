from .models import SolicitacaoAcesso


def solicitacoes_acesso(request):
    if request.user.is_authenticated and request.user.is_superuser:
        return {'solicitacoes_pendentes': SolicitacaoAcesso.objects.filter(aprovada=False).count()}
    return {'solicitacoes_pendentes': 0}

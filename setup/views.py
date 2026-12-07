from django.contrib.auth.decorators import login_not_required, login_required
from django.db.models import Q
from django.shortcuts import redirect, render
from django.db import transaction
from django.urls import reverse

from alunos.models import Aluno
from exercicios.models import Exercicio
from instrutor.models import Instrutor
from planos.models import Plano
from treinos.models import Treino

from .forms import PublicSignUpForm
from .models import SolicitacaoAcesso


@login_required
def inicio(request):
    return render(
        request,
        'index.html',
        {
            'total_alunos': Aluno.objects.count(),
            'total_instrutores': Instrutor.objects.count(),
            'total_exercicios': Exercicio.objects.count(),
            'total_planos': Plano.objects.count(),
            'total_treinos': Treino.objects.count(),
        }
    )


@login_required
def buscar(request):
    consulta = (request.GET.get('q') or '').strip()
    resultados = []

    if consulta:
        buscas = [
            (Aluno.objects.filter(Q(nome__icontains=consulta) | Q(cpf__icontains=consulta)), 'Aluno', 'alunos:detalhes'),
            (Instrutor.objects.filter(
                Q(nome__icontains=consulta)
                | Q(cpf__icontains=consulta)
                | Q(especialidade__icontains=consulta)
                | Q(cref__icontains=consulta)
            ), 'Instrutor', 'instrutor:detalhes'),
            (Exercicio.objects.filter(
                Q(nome__icontains=consulta)
                | Q(grupo_muscular__icontains=consulta)
                | Q(equipamento__icontains=consulta)
            ), 'Exercício', 'exercicios:detalhes'),
            (Plano.objects.filter(nome__icontains=consulta), 'Plano', 'planos:detalhes'),
            (Treino.objects.filter(
                Q(nome__icontains=consulta)
                | Q(objetivo__icontains=consulta)
                | Q(instrutor__nome__icontains=consulta)
            ), 'Treino', 'treinos:detalhes'),
        ]

        for queryset, tipo, rota in buscas:
            resultados.extend({
                'objeto': objeto,
                'tipo': tipo,
                'url': reverse(rota, args=[objeto.pk]),
            } for objeto in queryset)

    return render(request, 'busca/resultados.html', {
        'consulta': consulta,
        'resultados': resultados,
    })


@login_not_required
def cadastro(request):
    if request.user.is_authenticated:
        return redirect('inicio')

    form = PublicSignUpForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            usuario = form.save(commit=False)
            usuario.is_active = False
            usuario.save()
            SolicitacaoAcesso.objects.create(
                usuario=usuario,
                perfil=form.cleaned_data['perfil'],
                nome=form.cleaned_data['nome'],
                cpf=form.cleaned_data['cpf'],
                plano=form.cleaned_data['plano'],
                especialidade=form.cleaned_data['especialidade'],
                cref=form.cleaned_data['cref'],
            )
        return redirect('cadastro_pendente')

    return render(request, 'registration/cadastro.html', {'form': form})


@login_not_required
def cadastro_pendente(request):
    return render(request, 'registration/cadastro_pendente.html')

def acesso_negado(request, exception):
    return render(request, '403.html', status=403)

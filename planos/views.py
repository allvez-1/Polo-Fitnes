from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import get_object_or_404, redirect, render
from django.db.models.deletion import ProtectedError

from .forms import PlanoForm
from .models import Plano


@login_required
def lista(request):
    return render(request, 'crud/lista.html', {'objetos': Plano.objects.all(), 
    'titulo': 'Planos', 'criar_url': 'planos:criar', 'editar_url': 'planos:editar', 'excluir_url': 'planos:excluir', 'detalhes_url': 'planos:detalhes'})


@login_required
@permission_required('planos.add_plano', raise_exception=True)
def criar(request):
    form = PlanoForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Plano cadastrado com sucesso.")
        return redirect('planos:lista')
    else:
        if request.method == 'POST':
            messages.error(request, 'Confira os campos destacados e tente novamente.')
    return render(request, 'planos/formulario.html', {'form': form, 'titulo': 'Cadastrar plano'})


@login_required
@permission_required('planos.change_plano', raise_exception=True)
def editar(request, pk):
    plano = get_object_or_404(Plano, pk=pk)
    form = PlanoForm(request.POST or None, instance=plano)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Plano atualizado com sucesso.")
        return redirect('planos:lista')
    else:
        if request.method == 'POST':
            messages.error(request, 'Confira os campos destacados e tente novamente.')
    return render(request, 'planos/formulario.html', {'form': form, 'titulo': 'Editar plano'})


@login_required
@permission_required('planos.delete_plano', raise_exception=True)
def excluir(request, pk):
    plano = get_object_or_404(Plano, pk=pk)
    if request.method == 'POST':
        try:
            plano.delete()
            messages.success(request, "Plano excluído com sucesso.")
        except ProtectedError:
            return render(request, 'crud/confirmar_exclusao.html', {
                'objeto': plano, 'titulo': 'Excluir plano',
                'erro': 'Este plano possui alunos associados e não pode ser excluído.',
            })
        else:
            return redirect('planos:lista')
    return render(request, 'crud/confirmar_exclusao.html', {'objeto': plano, 'titulo': 'Excluir plano'})


@login_required
def detalhes(request, pk):
    plano = get_object_or_404(Plano, pk=pk)

    campos = [
        ('Nome', plano.nome),
        
        ('Valor', plano.valor),
        ('Duração em dias', plano.duracao_dias),
        ('Ativo', 'Sim' if plano.ativo else 'Não'),
    ]

    return render(request, 'crud/detalhes.html', {
        'objeto': plano,
        'campos': campos,
        'titulo': 'Detalhes do plano',
    })

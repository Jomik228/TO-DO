from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.views import LoginView
from .models import Task
from .forms import TaskForm, SignUpForm
from datetime import date


class MyLoginView(LoginView):
    template_name = 'registration/login.html'  

    def get_success_url(self):
        return '/tasks/'  

def signup_view(request):
    """Регистрация нового пользователя"""
    if request.user.is_authenticated:
        return redirect('tasks:task_list')  # если уже вошёл, сразу на список задач

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # автоматический вход после регистрации
            return redirect('tasks:task_list')
    else:
        form = SignUpForm()
    
    return render(request, 'registration/signup.html', {'form': form})


@login_required
def task_list(request):
    filter_mode = request.GET.get('filter', 'all')
    tasks = Task.objects.filter(owner=request.user).order_by('-created_at')

    if filter_mode == 'done':
        tasks = tasks.filter(is_done=True)
    elif filter_mode == 'pending':
        tasks = tasks.filter(is_done=False)

    context = {
        'tasks': tasks,
        'filter_mode': filter_mode,
        'today': date.today(),
    }
    return render(request, 'tasks/task_list.html', context)


@login_required
def task_create(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.owner = request.user
            task.save()
            return redirect('tasks:task_list')
    else:
        form = TaskForm()
    return render(request, 'tasks/task_form.html', {'form': form})


@login_required
def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk, owner=request.user)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            return redirect('tasks:task_list')
    else:
        form = TaskForm(instance=task)
    return render(request, 'tasks/task_form.html', {'form': form, 'edit_mode': True})


@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, owner=request.user)
    if request.method == 'POST':
        task.delete()
        return redirect('tasks:task_list')
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})


@login_required
def task_toggle(request, pk):
    task = get_object_or_404(Task, pk=pk, owner=request.user)
    task.is_done = not task.is_done
    task.save()
    return redirect('tasks:task_list')
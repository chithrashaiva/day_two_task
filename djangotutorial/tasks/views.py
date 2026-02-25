from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Task
from .forms import TaskForm


def task_list(request):
    """Display all tasks, optionally filtered by status."""
    status_filter = request.GET.get('status', '')
    tasks = Task.objects.all()

    if status_filter:
        tasks = tasks.filter(status=status_filter)

    # Summary counts
    total = Task.objects.count()
    todo_count = Task.objects.filter(status='todo').count()
    in_progress_count = Task.objects.filter(status='in_progress').count()
    done_count = Task.objects.filter(status='done').count()

    context = {
        'tasks': tasks,
        'status_filter': status_filter,
        'total': total,
        'todo_count': todo_count,
        'in_progress_count': in_progress_count,
        'done_count': done_count,
    }
    return render(request, 'tasks/task_list.html', context)


def task_create(request):
    """Create a new task."""
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save()
            messages.success(request, f'Task "{task.title}" created successfully!')
            return redirect('task_list')
    else:
        form = TaskForm()
    return render(request, 'tasks/task_form.html', {'form': form, 'action': 'Create'})


def task_update(request, pk):
    """Update an existing task."""
    task = get_object_or_404(Task, pk=pk)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, f'Task "{task.title}" updated successfully!')
            return redirect('task_list')
    else:
        form = TaskForm(instance=task)
    return render(request, 'tasks/task_form.html', {'form': form, 'action': 'Update', 'task': task})


def task_delete(request, pk):
    """Confirm and delete a task."""
    task = get_object_or_404(Task, pk=pk)
    if request.method == 'POST':
        title = task.title
        task.delete()
        messages.success(request, f'Task "{title}" deleted successfully!')
        return redirect('task_list')
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})


def task_toggle(request, pk):
    """Cycle task status: To Do → In Progress → Done → To Do."""
    task = get_object_or_404(Task, pk=pk)
    cycle = {'todo': 'in_progress', 'in_progress': 'done', 'done': 'todo'}
    task.status = cycle.get(task.status, 'todo')
    task.save()
    status_display = dict(Task.STATUS_CHOICES).get(task.status, task.status)
    messages.info(request, f'Task "{task.title}" moved to {status_display}.')
    return redirect('task_list')

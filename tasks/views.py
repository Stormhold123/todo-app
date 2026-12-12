from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Item, TodoList


def signup(request):
    if request.user.is_authenticated:
        return redirect("lists")
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("lists")
    else:
        form = UserCreationForm()
    return render(request, "registration/signup.html", {"form": form})


def _own_list(request, pk):
    """Fetch a list only if it belongs to the logged-in user, otherwise 404."""
    return get_object_or_404(TodoList, pk=pk, owner=request.user)


def _own_item(request, pk):
    """Fetch an item only if its list belongs to the logged-in user, otherwise 404."""
    return get_object_or_404(
        Item.objects.select_related("todo_list"), pk=pk, todo_list__owner=request.user
    )


@login_required
def lists(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        if name:
            TodoList.objects.create(owner=request.user, name=name[:100])
        else:
            messages.error(request, "Please enter a name for the list.")
        return redirect("lists")
    todo_lists = TodoList.objects.filter(owner=request.user).annotate(
        open_count=Count("items", filter=Q(items__done=False))
    )
    return render(request, "lists/index.html", {"todo_lists": todo_lists})


@login_required
def list_detail(request, pk):
    todo = _own_list(request, pk)
    if request.method == "POST":
        text = request.POST.get("text", "").strip()
        if text:
            Item.objects.create(todo_list=todo, text=text[:200])
        else:
            messages.error(request, "Please enter some text for the item.")
        return redirect("list_detail", pk=todo.pk)
    context = {
        "todo": todo,
        "items": todo.items.all(),
        "open_count": todo.items.filter(done=False).count(),
    }
    return render(request, "lists/detail.html", context)


@login_required
@require_POST
def list_rename(request, pk):
    todo = _own_list(request, pk)
    name = request.POST.get("name", "").strip()
    if name:
        todo.name = name[:100]
        todo.save()
    else:
        messages.error(request, "The list name cannot be empty.")
    return redirect("list_detail", pk=todo.pk)


@login_required
def list_delete(request, pk):
    todo = _own_list(request, pk)
    if request.method == "POST":
        todo.delete()
        return redirect("lists")
    return render(request, "lists/confirm_delete.html", {"todo": todo})


@login_required
@require_POST
def item_toggle(request, pk):
    item = _own_item(request, pk)
    item.done = not item.done
    item.save()
    return redirect("list_detail", pk=item.todo_list_id)


@login_required
def item_edit(request, pk):
    item = _own_item(request, pk)
    if request.method == "POST":
        text = request.POST.get("text", "").strip()
        if text:
            item.text = text[:200]
            item.save()
            return redirect("list_detail", pk=item.todo_list_id)
        messages.error(request, "The item text cannot be empty.")
    return render(request, "lists/item_edit.html", {"item": item})


@login_required
@require_POST
def item_delete(request, pk):
    item = _own_item(request, pk)
    list_pk = item.todo_list_id
    item.delete()
    return redirect("list_detail", pk=list_pk)

from django.contrib import admin

from .models import Item, TodoList

admin.site.register(TodoList)
admin.site.register(Item)

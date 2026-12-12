from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from tasks.models import Item, TodoList


class Command(BaseCommand):
    help = "Create a demo account with sample lists (the judges' test account)."

    def add_arguments(self, parser):
        parser.add_argument("--username", default="judge")
        parser.add_argument("--password", default="Judge-Pass-2026!")

    def handle(self, *args, **options):
        User = get_user_model()
        user, _ = User.objects.get_or_create(username=options["username"])
        user.set_password(options["password"])
        user.save()
        if not user.lists.exists():
            groceries = TodoList.objects.create(owner=user, name="Groceries")
            work = TodoList.objects.create(owner=user, name="Work")
            for text, done in [("Rice", True), ("Tomatoes", False), ("Bread", False)]:
                Item.objects.create(todo_list=groceries, text=text, done=done)
            for text, done in [("Send report", True), ("Book meeting", False)]:
                Item.objects.create(todo_list=work, text=text, done=done)
        self.stdout.write(self.style.SUCCESS(
            f"Demo account ready: {options['username']} / {options['password']}"
        ))

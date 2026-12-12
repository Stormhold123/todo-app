from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Item, TodoList

User = get_user_model()


class AuthTests(TestCase):
    def test_signed_out_redirected_to_login(self):
        for name, args in [("lists", []), ("list_detail", [1]), ("item_toggle", [1])]:
            response = self.client.get(reverse(name, args=args))
            self.assertEqual(response.status_code, 302)
            self.assertIn("/accounts/login/", response["Location"])

    def test_signup_logs_user_in(self):
        response = self.client.post(reverse("signup"), {
            "username": "newuser", "password1": "Strong-Pass-9271", "password2": "Strong-Pass-9271",
        })
        self.assertRedirects(response, reverse("lists"))
        self.assertTrue(User.objects.filter(username="newuser").exists())

    def test_signup_duplicate_and_empty_show_errors(self):
        User.objects.create_user("taken", password="Strong-Pass-9271")
        dup = self.client.post(reverse("signup"), {
            "username": "taken", "password1": "Strong-Pass-9271", "password2": "Strong-Pass-9271",
        })
        self.assertEqual(dup.status_code, 200)
        self.assertTrue(dup.context["form"].errors)
        empty = self.client.post(reverse("signup"), {})
        self.assertTrue(empty.context["form"].errors)

    def test_wrong_password_shows_error(self):
        User.objects.create_user("sam", password="Strong-Pass-9271")
        response = self.client.post(reverse("login"), {"username": "sam", "password": "wrong"})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)


class ListAndItemTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("sam", password="Strong-Pass-9271")
        self.other = User.objects.create_user("eve", password="Strong-Pass-9271")
        self.client.login(username="sam", password="Strong-Pass-9271")

    def test_create_rename_delete_list(self):
        self.client.post(reverse("lists"), {"name": "Home"})
        todo = TodoList.objects.get(owner=self.user)
        self.client.post(reverse("list_rename", args=[todo.pk]), {"name": "House"})
        todo.refresh_from_db()
        self.assertEqual(todo.name, "House")
        self.assertEqual(self.client.get(reverse("list_delete", args=[todo.pk])).status_code, 200)
        self.assertTrue(TodoList.objects.filter(pk=todo.pk).exists())
        self.client.post(reverse("list_delete", args=[todo.pk]))
        self.assertFalse(TodoList.objects.filter(pk=todo.pk).exists())

    def test_item_add_edit_toggle_delete(self):
        todo = TodoList.objects.create(owner=self.user, name="Home")
        self.client.post(reverse("list_detail", args=[todo.pk]), {"text": "Sweep"})
        item = Item.objects.get(todo_list=todo)
        self.client.post(reverse("item_edit", args=[item.pk]), {"text": "Mop"})
        item.refresh_from_db()
        self.assertEqual(item.text, "Mop")
        self.client.post(reverse("item_toggle", args=[item.pk]))
        item.refresh_from_db()
        self.assertTrue(item.done)
        self.client.post(reverse("item_toggle", args=[item.pk]))
        item.refresh_from_db()
        self.assertFalse(item.done)
        self.client.post(reverse("item_delete", args=[item.pk]))
        self.assertEqual(Item.objects.count(), 0)

    def test_open_count_shown(self):
        todo = TodoList.objects.create(owner=self.user, name="Home")
        Item.objects.create(todo_list=todo, text="a", done=False)
        Item.objects.create(todo_list=todo, text="b", done=True)
        response = self.client.get(reverse("lists"))
        self.assertEqual(response.context["todo_lists"][0].open_count, 1)

    def test_user_cannot_touch_another_users_data(self):
        theirs = TodoList.objects.create(owner=self.other, name="Secret")
        item = Item.objects.create(todo_list=theirs, text="hidden")
        self.assertEqual(self.client.get(reverse("list_detail", args=[theirs.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("list_rename", args=[theirs.pk]), {"name": "x"}).status_code, 404)
        self.assertEqual(self.client.post(reverse("list_delete", args=[theirs.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("item_toggle", args=[item.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("item_edit", args=[item.pk]), {"text": "x"}).status_code, 404)
        self.assertEqual(self.client.post(reverse("item_delete", args=[item.pk])).status_code, 404)
        self.assertTrue(TodoList.objects.filter(pk=theirs.pk).exists())
        self.assertNotIn(theirs, self.client.get(reverse("lists")).context["todo_lists"])

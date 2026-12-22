from http import HTTPStatus

import pytest
from pytest_django.asserts import assertFormError

from news.models import Comment

from .constants import BAD_FORM_DATA, BAD_WORD_ERROR, EDIT_DATA, FORM_DATA

pytestmark = pytest.mark.django_db


def _assert_comment_unchanged(comment, count_before):
    """Проверяет неизменность комментария и количества записей."""
    assert Comment.objects.count() == count_before
    saved_comment = Comment.objects.get(pk=comment.pk)
    assert saved_comment.text == comment.text
    assert saved_comment.author_id == comment.author_id
    assert saved_comment.news_id == comment.news_id
    assert saved_comment.created == comment.created


def test_anonymous_user_cannot_create_comment(client, detail_url, login_url):
    """Анонимный пользователь не может создать комментарий."""
    Comment.objects.all().delete()

    client.post(detail_url, data=FORM_DATA)

    assert not Comment.objects.exists()


def test_authorized_user_can_create_comment(
        author_client, author, news, detail_url,
):
    """Авторизованный пользователь может создать комментарий."""
    Comment.objects.all().delete()

    author_client.post(detail_url, data=FORM_DATA)

    assert Comment.objects.count() == 1
    comment = Comment.objects.get()
    assert comment.text == FORM_DATA['text']
    assert comment.author == author
    assert comment.news == news


def test_author_can_edit_comment(author_client, comment, edit_url):
    """Автор может изменить текст своего комментария."""
    count_before = Comment.objects.count()

    author_client.post(edit_url, data=EDIT_DATA)

    assert Comment.objects.count() == count_before
    updated_comment = Comment.objects.get(pk=comment.pk)
    assert updated_comment.text == EDIT_DATA['text']
    assert updated_comment.author_id == comment.author_id
    assert updated_comment.news_id == comment.news_id


def test_author_can_delete_comment(author_client, comment, delete_url):
    """Автор может удалить свой комментарий."""
    count_before = Comment.objects.count()

    author_client.post(delete_url)

    assert Comment.objects.count() == count_before - 1
    assert not Comment.objects.filter(pk=comment.pk).exists()


def test_comment_with_bad_word_is_rejected(author_client, detail_url):
    """Комментарий со стоп-словом не сохраняется."""
    Comment.objects.all().delete()

    response = author_client.post(detail_url, data=BAD_FORM_DATA)

    assertFormError(response.context['form'], 'text', BAD_WORD_ERROR)
    assert not Comment.objects.exists()


def test_reader_cannot_edit_comment(reader_client, comment, edit_url):
    """Пользователь не может изменить чужой комментарий."""
    count_before = Comment.objects.count()

    response = reader_client.post(edit_url, data=EDIT_DATA)

    assert response.status_code == HTTPStatus.NOT_FOUND
    _assert_comment_unchanged(comment, count_before)


def test_reader_cannot_delete_comment(reader_client, comment, delete_url):
    """Пользователь не может удалить чужой комментарий."""
    count_before = Comment.objects.count()

    response = reader_client.post(delete_url)

    assert response.status_code == HTTPStatus.NOT_FOUND
    _assert_comment_unchanged(comment, count_before)


def test_anonymous_user_cannot_edit_comment(client, comment, edit_url):
    """Анонимный пользователь не может изменить комментарий."""
    count_before = Comment.objects.count()

    client.post(edit_url, data=EDIT_DATA)

    _assert_comment_unchanged(comment, count_before)


def test_anonymous_user_cannot_delete_comment(client, comment, delete_url):
    """Анонимный пользователь не может удалить комментарий."""
    count_before = Comment.objects.count()

    client.post(delete_url)

    _assert_comment_unchanged(comment, count_before)

from http import HTTPStatus

import pytest

from news.models import Comment

from .constants import BAD_FORM_DATA, BAD_WORD_ERROR, EDIT_DATA, FORM_DATA

pytestmark = pytest.mark.django_db


def test_anonymous_user_cannot_create_comment(client, detail_url, login_url):
    count_before = Comment.objects.count()

    response = client.post(detail_url, data=FORM_DATA)

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == f'{login_url}?next={detail_url}'
    assert Comment.objects.count() == count_before


def test_authorized_user_can_create_comment(
        author_client, author, news, detail_url, comments_url,
):
    existing_ids = set(Comment.objects.values_list('pk', flat=True))

    response = author_client.post(detail_url, data=FORM_DATA)

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == comments_url
    assert Comment.objects.count() == len(existing_ids) + 1
    created = Comment.objects.exclude(pk__in=existing_ids).get()
    assert created.text == FORM_DATA['text']
    assert created.author == author
    assert created.news == news


def test_comment_with_bad_word_is_rejected(author_client, detail_url):
    count_before = Comment.objects.count()

    response = author_client.post(detail_url, data=BAD_FORM_DATA)

    assert response.status_code == HTTPStatus.OK
    assert response.context['form'].errors['text'] == [BAD_WORD_ERROR]
    assert Comment.objects.count() == count_before


def test_author_can_edit_comment(
        author_client, comment, edit_url, comments_url,
):
    original_author_id = comment.author_id
    original_news_id = comment.news_id

    response = author_client.post(edit_url, data=EDIT_DATA)

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == comments_url
    comment.refresh_from_db()
    assert comment.text == EDIT_DATA['text']
    assert comment.author_id == original_author_id
    assert comment.news_id == original_news_id


def test_author_can_delete_comment(
        author_client, comment, delete_url, comments_url,
):
    response = author_client.post(delete_url)

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == comments_url
    assert not Comment.objects.filter(pk=comment.pk).exists()


@pytest.mark.parametrize(
    'url_fixture, data',
    (
        ('edit_url', EDIT_DATA),
        ('delete_url', {}),
    ),
)
def test_reader_cannot_change_comment(
        reader_client, comment, request, url_fixture, data,
):
    url = request.getfixturevalue(url_fixture)
    original = Comment.objects.values().get(pk=comment.pk)

    response = reader_client.post(url, data=data)

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert Comment.objects.values().get(pk=comment.pk) == original

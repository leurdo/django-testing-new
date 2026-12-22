from http import HTTPStatus

import pytest
from django.contrib.auth import SESSION_KEY
from pytest_django.asserts import assertRedirects

from .constants import COMMENT_ACTIONS, COMMENT_URLS, PUBLIC_URLS

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize('url_fixture', PUBLIC_URLS)
def test_anonymous_user_can_view_public_pages(client, request, url_fixture):
    """Публичные страницы доступны без входа в аккаунт."""
    url = request.getfixturevalue(url_fixture)
    response = client.get(url)
    assert response.status_code == HTTPStatus.OK


@pytest.mark.parametrize('url_fixture', COMMENT_URLS)
def test_author_can_access_comment_pages(author_client, request, url_fixture):
    """Автор может открыть страницы правки и удаления своего комментария."""
    url = request.getfixturevalue(url_fixture)
    response = author_client.get(url)
    assert response.status_code == HTTPStatus.OK


@pytest.mark.parametrize('url_fixture', COMMENT_URLS)
def test_reader_gets_404_for_others_comment(
        reader_client, request, url_fixture,
):
    """Чужой комментарий недоступен для правки и удаления."""
    url = request.getfixturevalue(url_fixture)
    response = reader_client.get(url)
    assert response.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.parametrize('url_fixture', COMMENT_URLS)
def test_anonymous_user_redirected_to_login(
        client, login_url, request, url_fixture,
):
    """При попытке правки или удаления анонима перенаправляют на вход."""
    url = request.getfixturevalue(url_fixture)
    response = client.get(url)
    assertRedirects(response, f'{login_url}?next={url}')


def test_user_can_log_out_via_post(author_client, logout_url):
    """После выхода из аккаунта сессия не содержит ID пользователя."""
    assert SESSION_KEY in author_client.session

    response = author_client.post(logout_url)

    assert response.status_code == HTTPStatus.OK
    assert SESSION_KEY not in author_client.session


@pytest.mark.parametrize('url_fixture, data', COMMENT_ACTIONS)
def test_anonymous_post_redirects_to_login(
        client, login_url, request, url_fixture, data,
):
    """Анонимного пользователя перенаправляют на страницу входа."""
    url = request.getfixturevalue(url_fixture)

    response = client.post(url, data=data)

    assertRedirects(response, f'{login_url}?next={url}')


@pytest.mark.parametrize('url_fixture, data', COMMENT_ACTIONS)
def test_author_redirects_to_comments(
        author_client,
        comments_url,
        request,
        url_fixture,
        data,
):
    """После успешного действия автора перенаправляют к комментариям."""
    url = request.getfixturevalue(url_fixture)

    response = author_client.post(url, data=data)

    assertRedirects(response, comments_url)

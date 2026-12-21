from http import HTTPStatus

import pytest
from django.contrib.auth import SESSION_KEY

from .constants import COMMENT_URLS, PUBLIC_URLS

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize('url_fixture', PUBLIC_URLS)
def test_anonymous_user_can_view_public_pages(client, request, url_fixture):
    url = request.getfixturevalue(url_fixture)
    response = client.get(url)
    assert response.status_code == HTTPStatus.OK


@pytest.mark.parametrize('url_fixture', COMMENT_URLS)
def test_author_can_access_comment_pages(author_client, request, url_fixture):
    url = request.getfixturevalue(url_fixture)
    response = author_client.get(url)
    assert response.status_code == HTTPStatus.OK


@pytest.mark.parametrize('url_fixture', COMMENT_URLS)
def test_reader_gets_404_for_others_comment(
        reader_client, request, url_fixture,
):
    url = request.getfixturevalue(url_fixture)
    response = reader_client.get(url)
    assert response.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.parametrize('url_fixture', COMMENT_URLS)
def test_anonymous_user_redirected_to_login(
        client, login_url, request, url_fixture,
):
    url = request.getfixturevalue(url_fixture)
    response = client.get(url)
    assert response.status_code == HTTPStatus.FOUND
    assert response.url == f'{login_url}?next={url}'


def test_user_can_log_out_via_post(author_client, logout_url):
    assert SESSION_KEY in author_client.session

    response = author_client.post(logout_url)

    assert response.status_code == HTTPStatus.OK
    assert SESSION_KEY not in author_client.session

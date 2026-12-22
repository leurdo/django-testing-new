import pytest
from django.conf import settings

from news.forms import CommentForm

pytestmark = pytest.mark.django_db


@pytest.mark.usefixtures('news_set')
def test_home_page_news_count(client, home_url):
    """Число новостей на главной странице равно лимиту из настроек."""
    response = client.get(home_url)
    news = response.context['object_list']
    assert news.count() == settings.NEWS_COUNT_ON_HOME_PAGE


def test_news_order(client, home_url, news_set):
    """На главной странице новости идут от самых свежих к самым старым."""
    response = client.get(home_url)
    dates = [item.date for item in response.context['object_list']]
    expected_dates = sorted(dates, reverse=True)

    assert dates == expected_dates[:settings.NEWS_COUNT_ON_HOME_PAGE]


def test_comments_order(client, detail_url, comments):
    """Комментарии к новости идут от самых старых к самым новым."""
    response = client.get(detail_url)
    news = response.context['news']
    timestamps = [item.created for item in news.comment_set.all()]

    assert timestamps == sorted(item.created for item in comments)


def test_anonymous_user_has_no_comment_form(client, detail_url):
    """Аноним не видит форму комментария на странице новости."""
    response = client.get(detail_url)
    assert 'form' not in response.context


def test_authorized_user_has_comment_form(reader_client, detail_url):
    """Авторизованный пользователь получает экземпляр CommentForm."""
    response = reader_client.get(detail_url)
    assert isinstance(response.context['form'], CommentForm)

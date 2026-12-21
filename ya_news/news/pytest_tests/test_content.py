import pytest

from news.forms import CommentForm

from .constants import NEWS_ON_PAGE

pytestmark = pytest.mark.django_db


def test_home_page_news_count(client, home_url, news_set):
    assert len(news_set) == NEWS_ON_PAGE + 1

    response = client.get(home_url)
    assert len(response.context['object_list']) == NEWS_ON_PAGE


def test_news_order(client, home_url, news_set):
    response = client.get(home_url)
    dates = [item.date for item in response.context['object_list']]
    expected_dates = sorted((item.date for item in news_set), reverse=True)

    assert dates == expected_dates[:NEWS_ON_PAGE]


def test_comments_order(client, detail_url, comments):
    response = client.get(detail_url)
    news = response.context['news']
    timestamps = [item.created for item in news.comment_set.all()]

    assert timestamps == sorted(item.created for item in comments)


def test_anonymous_user_has_no_comment_form(client, detail_url):
    response = client.get(detail_url)
    assert 'form' not in response.context


def test_authorized_user_has_comment_form(reader_client, detail_url):
    response = reader_client.get(detail_url)
    assert isinstance(response.context['form'], CommentForm)

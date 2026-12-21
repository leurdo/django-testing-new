from datetime import date, timedelta

import pytest
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from news.models import Comment, News

from .constants import COMMENT_MINUTES_AGO, COMMENTS_ANCHOR, NEWS_ON_PAGE


@pytest.fixture
def author(django_user_model, db):
    return django_user_model.objects.create(username='Комментатор')


@pytest.fixture
def reader(django_user_model, db):
    return django_user_model.objects.create(username='Читатель')


@pytest.fixture
def author_client(author):
    client = Client()
    client.force_login(author)
    return client


@pytest.fixture
def reader_client(reader):
    client = Client()
    client.force_login(reader)
    return client


@pytest.fixture
def news(db):
    return News.objects.create(
        title='Тестовая новость',
        text='Текст тестовой новости',
    )


@pytest.fixture
def comment(author, news):
    return Comment.objects.create(
        text='Текст тестового комментария',
        news=news,
        author=author,
    )


@pytest.fixture
def news_set(db):
    today = date.today()
    return News.objects.bulk_create(
        [
            News(
                title=f'Новость {index}',
                text='Текст тестовой новости',
                date=today - timedelta(days=index),
            )
            for index in range(NEWS_ON_PAGE + 1)
        ]
    )


@pytest.fixture
def comments(author, news):
    """Создать комментарии вразнобой и вернуть от старого к новому."""
    now = timezone.now()
    items = []
    for minutes_ago in COMMENT_MINUTES_AGO:
        item = Comment.objects.create(
            news=news,
            author=author,
            text=f'Комментарий за {minutes_ago} мин. до проверки',
        )
        # При создании auto_now_add автоматически заполняет created.
        item.created = now - timedelta(minutes=minutes_ago)
        item.save(update_fields=['created'])
        items.append(item)
    return sorted(items, key=lambda item: item.created)


@pytest.fixture
def home_url():
    return reverse('news:home')


@pytest.fixture
def detail_url(news):
    return reverse('news:detail', args=(news.pk,))


@pytest.fixture
def edit_url(comment):
    return reverse('news:edit', args=(comment.pk,))


@pytest.fixture
def delete_url(comment):
    return reverse('news:delete', args=(comment.pk,))


@pytest.fixture
def login_url():
    return reverse('users:login')


@pytest.fixture
def logout_url():
    return reverse('users:logout')


@pytest.fixture
def signup_url():
    return reverse('users:signup')


@pytest.fixture
def comments_url(detail_url):
    return f'{detail_url}{COMMENTS_ANCHOR}'

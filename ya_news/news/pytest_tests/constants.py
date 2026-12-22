COMMENT_MINUTES_AGO = (1, 2, 0)
COMMENTS_ANCHOR = '#comments'

PUBLIC_URLS = ('home_url', 'detail_url', 'login_url', 'signup_url')
COMMENT_URLS = ('edit_url', 'delete_url')

FORM_DATA = {'text': 'Спасибо за новость!'}
EDIT_DATA = {'text': 'Обновлённый комментарий'}
COMMENT_ACTIONS = (
    ('detail_url', FORM_DATA),
    ('edit_url', EDIT_DATA),
    ('delete_url', {}),
)

BAD_FORM_DATA = {'text': 'Ну ты и редиска!'}
BAD_WORD_ERROR = 'Не ругайтесь!'

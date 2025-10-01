import random, re
from flask import Flask, render_template, request, redirect, url_for
from faker import Faker

fake = Faker()

app = Flask(__name__)
application = app

images_ids = ['7d4e9175-95ea-4c5f-8be5-92a6b708bb3c',
              '2d2ab7df-cdbc-48a8-a936-35bba702def5',
              '6e12f3de-d5fd-4ebb-855b-8cbc485278b7',
              'afc2cfe7-5cac-4b80-9b9a-d5c65ef0c728',
              'cab5b7f2-774e-4884-a200-0c0180fa777f']

def generate_comments(replies=True):
    comments = []
    for i in range(random.randint(1, 3)):
        comment = { 'author': fake.name(), 'text': fake.text() }
        if replies:
            comment['replies'] = generate_comments(replies=False)
        comments.append(comment)
    return comments

def generate_post(i):
    return {
        'title': 'Заголовок поста',
        'text': fake.paragraph(nb_sentences=100),
        'author': fake.name(),
        'date': fake.date_time_between(start_date='-2y', end_date='now'),
        'image_id': f'{images_ids[i]}.jpg',
        'comments': generate_comments()
    }

posts_list = sorted([generate_post(i) for i in range(5)], key=lambda p: p['date'], reverse=True)

# ----------- Комментарии
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/posts')
def posts():
    return render_template('posts.html', title='Посты', posts=posts_list)

@app.route('/posts/<int:index>', methods=['GET', 'POST'])
def post(index):
    p = posts_list[index]
    if request.method == 'POST':
        text = request.form.get('text', '').strip()
        if text:
            p['comments'].insert(0, {'author': 'Гость', 'text': text, 'replies': []})
        return redirect(url_for('post', index=index))
    return render_template('post.html', title=p['title'], post=p)

@app.route('/about')
def about():
    return render_template('about.html', title='Об авторе')

# ----------- Данные
@app.route('/show_url')
def show_url():
    return render_template('show_url.html', params=request.args)

@app.route('/show_headers')
def show_headers():
    return render_template('show_headers.html', headers=request.headers)

@app.route('/show_cookies')
def show_cookies():
    return render_template('show_cookies.html', cookies=request.cookies)

@app.route('/login', methods=['GET', 'POST'])
def login():
    username = password = None
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
    return render_template('login.html', username=username, password=password)

# ----------- Телефон
ALLOWED_CHARS_RE = re.compile(r'^[0-9 ()+\-\.]*$')

def normalize_phone(raw: str):
    if not ALLOWED_CHARS_RE.fullmatch(raw):
        return None, 'Недопустимый ввод. В номере телефона встречаются недопустимые символы.'
    digits = re.sub(r'\D', '', raw)
    starts_like_11 = raw.strip().startswith('+7') or raw.strip().startswith('8')
    if not (len(digits) in (10, 11)):
        return None, 'Недопустимый ввод. Неверное количество цифр.'
    if len(digits) == 11:
        if starts_like_11 or digits.startswith('7') or digits.startswith('8'):
            digits = digits[-10:]
        else:
            return None, 'Недопустимый ввод. Неверное количество цифр.'
    formatted = f"8-{digits[0:3]}-{digits[3:6]}-{digits[6:8]}-{digits[8:10]}"
    return formatted, None

@app.route('/phone', methods=['GET', 'POST'])
def phone():
    error = None
    formatted = None
    number = ''
    if request.method == 'POST':
        number = request.form.get('phone', '')
        formatted, error = normalize_phone(number)
    return render_template('phone.html', error=error, formatted=formatted, number=number)

# ----------- Фильтр Лабораторной 2
@app.route('/lab2')
def lab2():
    return render_template('lab2.html', title='ЛР2 · Навигация')

@app.route('/set_test_cookie')
def set_test_cookie():
    resp = redirect(url_for('show_cookies'))
    resp.set_cookie('sample', '12345')
    return resp


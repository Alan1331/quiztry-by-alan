import os
import random
from datetime import datetime, timezone

from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user, UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
import requests
from dotenv import load_dotenv

load_dotenv()

APP_ROOT = os.path.dirname(os.path.abspath(__file__))
OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY', '')

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(APP_ROOT, 'quiz.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    nickname = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    score = db.Column(db.Integer, default=0)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.Text, nullable=False)
    choice1 = db.Column(db.String(255), nullable=False)
    choice2 = db.Column(db.String(255), nullable=False)
    choice3 = db.Column(db.String(255), nullable=False)
    choice4 = db.Column(db.String(255), nullable=False)
    correct = db.Column(db.Integer, nullable=False)  # 1-4


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def init_db():
    db.create_all()
    if Question.query.count() == 0:
        seed_questions()


def seed_questions():
    samples = [
        ("Apa itu pembelajaran mendalam (deep learning)?",
         "Sebuah bentuk pembelajaran mesin yang menggunakan jaringan saraf berlapis",
         "Sebuah metode menggambar grafik dengan Python",
         "Bahasa pemrograman baru untuk AI",
         "Alat untuk mengumpulkan data", 1),
        ("Library Python populer untuk pembelajaran mesin yang mendukung model neural network?",
         "NumPy",
         "Pandas",
         "TensorFlow",
         "matplotlib", 3),
        ("Apa fungsi dari aktivasi ReLU pada jaringan saraf?",
         "Mengurangi ukuran dataset",
         "Menambahkan noise ke input",
         "Mengenalkan non-linearitas dan membantu konvergensi",
         "Mempercepat disk I/O", 3),
        ("Apa kepanjangan dari AI?",
         "Artificial Intelligence",
         "Automated Integration",
         "Advanced Internet",
         "Application Interface", 1),
        ("Library Python yang sering digunakan untuk manipulasi data dalam machine learning?",
         "Flask",
         "Pandas",
         "Django",
         "FastAPI", 2),
        ("Apa tujuan utama dari supervised learning?",
         "Menemukan pola tersembunyi tanpa label",
         "Belajar dari data berlabel untuk membuat prediksi",
         "Mengoptimalkan reward dalam lingkungan",
         "Membuat game AI", 2),
        ("Framework deep learning yang dikembangkan oleh Facebook (Meta)?",
         "TensorFlow",
         "PyTorch",
         "Keras",
         "Scikit-learn", 2),
        ("Apa yang dimaksud dengan overfitting dalam machine learning?",
         "Model terlalu sederhana",
         "Model bekerja baik di data training tapi buruk di data baru",
         "Model tidak bisa dilatih",
         "Model terlalu cepat", 2),
        ("Algoritma yang menggunakan 'pohon keputusan' untuk klasifikasi?",
         "K-Means",
         "Decision Tree",
         "Linear Regression",
         "PCA", 2),
        ("Apa fungsi dari layer dropout dalam neural network?",
         "Meningkatkan kecepatan training",
         "Mengurangi overfitting dengan mematikan neuron secara acak",
         "Menambah jumlah layer",
         "Mengubah ukuran input", 2),
        ("Library Python untuk visualisasi data yang populer?",
         "NumPy",
         "Matplotlib",
         "SciPy",
         "Requests", 2),
        ("Apa yang dimaksud dengan epoch dalam training neural network?",
         "Jumlah layer dalam network",
         "Satu iterasi penuh melalui seluruh dataset training",
         "Jumlah neuron per layer",
         "Waktu training dalam detik", 2),
        ("Teknik untuk membagi dataset menjadi training dan testing disebut?",
         "Data splitting",
         "Cross-validation",
         "Normalization",
         "Augmentation", 1),
        ("Fungsi aktivasi yang menghasilkan output antara 0 dan 1?",
         "ReLU",
         "Sigmoid",
         "Tanh",
         "Linear", 2),
        ("Apa kepanjangan dari CNN dalam deep learning?",
         "Computer Neural Network",
         "Convolutional Neural Network",
         "Complex Number Network",
         "Central Node Network", 2),
        ("Library scikit-learn digunakan untuk?",
         "Web development",
         "Machine learning",
         "Game development",
         "Database management", 2),
        ("Apa yang dimaksud dengan gradient descent?",
         "Metode untuk menambah data",
         "Algoritma optimasi untuk meminimalkan loss function",
         "Teknik visualisasi",
         "Cara membuat neural network", 2),
        ("Jenis neural network yang bagus untuk pemrosesan gambar?",
         "RNN",
         "CNN",
         "LSTM",
         "GAN", 2),
        ("Apa fungsi dari batch normalization?",
         "Menambah jumlah batch",
         "Menormalkan input setiap layer untuk mempercepat training",
         "Mengurangi ukuran model",
         "Mengubah learning rate", 2),
        ("Library Python untuk komputasi numerik yang efisien?",
         "Pandas",
         "NumPy",
         "Matplotlib",
         "Seaborn", 2),
        ("Apa yang dimaksud dengan learning rate?",
         "Kecepatan komputer",
         "Parameter yang mengontrol seberapa besar update bobot saat training",
         "Jumlah data per detik",
         "Ukuran dataset", 2),
        ("Teknik augmentasi data digunakan untuk?",
         "Menghapus data",
         "Memperbanyak variasi data training",
         "Mempercepat testing",
         "Mengurangi overfitting dengan menghapus data", 2),
    ]
    for q, c1, c2, c3, c4, corr in samples:
        question = Question(question=q, choice1=c1, choice2=c2, choice3=c3, choice4=c4, correct=corr)
        db.session.add(question)
    db.session.commit()


def search_cities(query):
    """Search for cities matching the query from OpenWeatherMap API"""
    if not OPENWEATHER_API_KEY or OPENWEATHER_API_KEY.startswith('YOUR_'):
        return []
    
    try:
        geo_url = 'http://api.openweathermap.org/geo/1.0/direct'
        params = {'q': query, 'limit': 10, 'appid': OPENWEATHER_API_KEY}
        r = requests.get(geo_url, params=params, timeout=5)
        if r.status_code != 200:
            return []
        results = []
        for loc in r.json():
            city_name = loc['name']
            country = loc.get('country', '')
            state = loc.get('state', '')
            display = f"{city_name}, {country}"
            if state:
                display = f"{city_name}, {state}, {country}"
            results.append({
                'name': city_name,
                'country': country,
                'state': state,
                'display': display,
                'lat': loc['lat'],
                'lon': loc['lon']
            })
        return results
    except Exception as e:
        return []


def get_weather_forecast(city_name):
    if not OPENWEATHER_API_KEY or OPENWEATHER_API_KEY.startswith('YOUR_'):
        return {'error': 'API key not configured', 'forecast': []}

    # Geocoding - search for city
    geo_url = 'http://api.openweathermap.org/geo/1.0/direct'
    params = {'q': city_name, 'limit': 1, 'appid': OPENWEATHER_API_KEY}
    r = requests.get(geo_url, params=params, timeout=5)
    if r.status_code != 200 or not r.json():
        return {'error': 'City not found', 'forecast': []}
    loc = r.json()[0]
    lat, lon = loc['lat'], loc['lon']

    # One Call API (preferred)
    onecall = 'https://api.openweathermap.org/data/2.5/onecall'
    p2 = {'lat': lat, 'lon': lon, 'exclude': 'minutely,hourly,alerts', 'units': 'metric', 'appid': OPENWEATHER_API_KEY}
    r2 = requests.get(onecall, params=p2, timeout=5)
    if r2.status_code == 200:
        data = r2.json()
        # map English weekdays to Indonesian
        weekday_map = {
            'Monday': 'Senin', 'Tuesday': 'Selasa', 'Wednesday': 'Rabu', 'Thursday': 'Kamis',
            'Friday': 'Jumat', 'Saturday': 'Sabtu', 'Sunday': 'Minggu'
        }
        forecast = []
        for i in range(3):
            day = data['daily'][i]
            dt = datetime.fromtimestamp(day['dt'])
            en_name = dt.strftime('%A')
            name = weekday_map.get(en_name, en_name)
            formatted_date = dt.strftime('%d-%m-%Y')
            forecast.append({
                'day_name': name,
                'date': formatted_date,
                'temp_day': day['temp']['day'],
                'temp_night': day['temp']['night'],
                'description': day['weather'][0]['description'].title()
            })
        return {'error': None, 'forecast': forecast}

    # Fallback: some API keys don't allow One Call. Use 5 day / 3 hour forecast endpoint and aggregate.
    try:
        forecast_url = 'https://api.openweathermap.org/data/2.5/forecast'
        p3 = {'lat': lat, 'lon': lon, 'units': 'metric', 'appid': OPENWEATHER_API_KEY}
        r3 = requests.get(forecast_url, params=p3, timeout=5)
        if r3.status_code != 200:
            app.logger.info('forecast endpoint failed: %s', r3.text)
            return {'error': 'Weather fetch failed', 'forecast': []}
        flist = r3.json().get('list', [])
        if not flist:
            return {'error': 'Weather fetch failed', 'forecast': []}

        from collections import defaultdict, Counter
        groups = defaultdict(list)
        for item in flist:
            # dt_txt like '2025-12-03 12:00:00'
            dt_txt = item.get('dt_txt')
            if not dt_txt:
                continue
            date = dt_txt.split(' ')[0]
            groups[date].append(item)

        dates = sorted(groups.keys())
        forecast = []
        weekday_map = {
            'Monday': 'Senin', 'Tuesday': 'Selasa', 'Wednesday': 'Rabu', 'Thursday': 'Kamis',
            'Friday': 'Jumat', 'Saturday': 'Sabtu', 'Sunday': 'Minggu'
        }
        for date in dates[:3]:
            entries = groups[date]
            temps = [e['main']['temp'] for e in entries if 'main' in e]
            if not temps:
                continue
            temp_day = max(temps)
            temp_night = min(temps)
            descs = [e['weather'][0]['description'] for e in entries if e.get('weather')]
            description = Counter(descs).most_common(1)[0][0].title() if descs else ''
            dt = datetime.strptime(date, '%Y-%m-%d')
            en_name = dt.strftime('%A')
            name = weekday_map.get(en_name, en_name)
            formatted_date = dt.strftime('%d-%m-%Y')
            forecast.append({
                'day_name': name,
                'date': formatted_date,
                'temp_day': round(temp_day, 1),
                'temp_night': round(temp_night, 1),
                'description': description
            })
        if not forecast:
            return {'error': 'Weather fetch failed', 'forecast': []}
        return {'error': None, 'forecast': forecast}
    except Exception:
        return {'error': 'Weather fetch failed', 'forecast': []}


@app.route('/', methods=['GET', 'POST'])
def index():
    city = request.form.get('city') if request.method == 'POST' else request.args.get('city', '')
    weather = None
    if city:
        weather = get_weather_forecast(city)
    return render_template('index.html', weather=weather, city=city)


@app.route('/api/search-cities')
def api_search_cities():
    """API endpoint to search cities"""
    query = request.args.get('q', '').strip()
    if not query or len(query) < 2:
        return []
    results = search_cities(query)
    return results


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        nickname = request.form['nickname'].strip()
        password = request.form['password']
        password2 = request.form['password2']
        if password != password2:
            flash('Password and confirmation do not match', 'danger')
            return redirect(url_for('register'))
        if User.query.filter_by(username=username).first():
            flash('Username already taken', 'danger')
            return redirect(url_for('register'))
        if User.query.filter_by(nickname=nickname).first():
            flash('Nickname already taken', 'danger')
            return redirect(url_for('register'))
        user = User(username=username, nickname=nickname)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash('Registration successful. Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            flash('Logged in successfully.', 'success')
            return redirect(url_for('quiz'))
        flash('Invalid username or password', 'danger')
        return redirect(url_for('login'))
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out', 'info')
    return redirect(url_for('index'))


@app.route('/quiz', methods=['GET', 'POST'])
@login_required
def quiz():
    user_score = current_user.score
    if request.method == 'POST':
        qid = int(request.form['question_id'])
        selected = int(request.form.get('choice', 0))
        q = Question.query.get(qid)
        if q and selected == q.correct:
            current_user.score += 1
            db.session.commit()
            flash('Benar! Skor Anda bertambah.', 'success')
        else:
            flash('Salah.', 'warning')
        return redirect(url_for('quiz'))

    # get random question
    q = Question.query.order_by(db.func.random()).first()
    return render_template('quiz.html', question=q, user_score=user_score)


@app.route('/leaderboard')
def leaderboard():
    users = User.query.order_by(User.score.desc()).all()
    return render_template('leaderboard.html', users=users)


if __name__ == '__main__':
    with app.app_context():
        init_db()
    app.run(debug=True)

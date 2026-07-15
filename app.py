import os
import time
from urllib.parse import quote_plus
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash


def get_database_uri():
    explicit_uri = os.environ.get('SQLALCHEMY_DATABASE_URI')
    if explicit_uri:
        return explicit_uri

    mysql_user = os.environ.get('MYSQL_USER')
    mysql_password = os.environ.get('MYSQL_PASSWORD')
    mysql_database = os.environ.get('MYSQL_DATABASE')
    mysql_host = os.environ.get('MYSQL_HOST', 'db')
    mysql_port = os.environ.get('MYSQL_PORT', '3306')

    if mysql_user and mysql_password and mysql_database:
        encoded_password = quote_plus(mysql_password)
        return (
            f'mysql+pymysql://{mysql_user}:{encoded_password}'
            f'@{mysql_host}:{mysql_port}/{mysql_database}'
        )

    return os.environ.get('DATABASE_URL', 'sqlite:///app.db')


app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'ERRO')
app.config['SQLALCHEMY_DATABASE_URI'] = get_database_uri()
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_confirmed = db.Column(db.Boolean, default=False)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def initialize_database(max_attempts=10, delay=3):
    last_error = None
    for attempt in range(max_attempts):
        try:
            with app.app_context():
                db.create_all()
            return
        except Exception as exc:
            last_error = exc
            if attempt == max_attempts - 1:
                raise last_error
            time.sleep(delay)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/cadastro', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email ja cadastrado.')
            return redirect(url_for('register'))

        new_user = User(
            email=email,
            password_hash=generate_password_hash(password, method='pbkdf2:sha256'),
        )
        db.session.add(new_user)
        db.session.commit()

        flash('Cadastro realizado com sucesso! Aguarde a confirmacao.')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('dashboard'))

        flash('Email ou senha incorretos.')
    return render_template('login.html')


@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', name=current_user.email)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))


if __name__ == '__main__':
    initialize_database()
    app.run(host='0.0.0.0', port=5000)

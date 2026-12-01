from flask import Blueprint, render_template
from routes.auth import login_required
from database.db import get_db

home_route = Blueprint('home', __name__)

@home_route.route('/')
@login_required
def home():
    db = get_db()
    stats = {
        'questoes': db.execute('SELECT COUNT(*) c FROM questoes').fetchone()['c'],
        'exames': db.execute('SELECT COUNT(*) c FROM exames').fetchone()['c'],
        'alunos': db.execute('SELECT COUNT(*) c FROM alunos').fetchone()['c'],
        'submissoes': db.execute('SELECT COUNT(*) c FROM submissoes_exame').fetchone()['c'],
    }
    return render_template('index.html', stats=stats)

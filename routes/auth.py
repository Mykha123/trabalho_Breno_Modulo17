from functools import wraps
from flask import Blueprint, flash, redirect, render_template, request, session, url_for, g
from werkzeug.security import check_password_hash
from database.db import get_db

auth_route = Blueprint('auth', __name__, url_prefix='/auth')

@auth_route.before_app_request
def load_logged_in_user():
    user_id = session.get('user_id')
    if user_id is None:
        g.user = None
    else:
        g.user = get_db().execute(
            'SELECT id, username, role FROM utilizadores WHERE id = ?', (user_id,)
        ).fetchone()


def login_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            flash('Inicie sessão para continuar.', 'warning')
            return redirect(url_for('auth.login'))
        return view(**kwargs)
    return wrapped_view


def admin_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            return redirect(url_for('auth.login'))
        if g.user['role'] != 'admin':
            flash('Apenas o administrador pode executar esta ação.', 'danger')
            return redirect(url_for('home.home'))
        return view(**kwargs)
    return wrapped_view

@auth_route.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = get_db().execute('SELECT * FROM utilizadores WHERE username = ?', (username,)).fetchone()
        if user is None or not check_password_hash(user['password_hash'], password):
            flash('Utilizador ou palavra-passe inválidos.', 'danger')
        else:
            session.clear()
            session['user_id'] = user['id']
            return redirect(url_for('home.home'))
    return render_template('login.html')

@auth_route.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))

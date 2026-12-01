from sqlite3 import IntegrityError
from flask import Blueprint, flash, redirect, render_template, request, url_for
from database.db import get_db
from routes.auth import login_required, admin_required

alunos_route = Blueprint('alunos', __name__, url_prefix='/alunos')

@alunos_route.route('/')
@login_required
def lista():
    db = get_db()
    alunos = db.execute('''SELECT a.*, t.nome turma_nome FROM alunos a
        LEFT JOIN turmas t ON t.id=a.turma_id ORDER BY a.nome''').fetchall()
    turmas = db.execute('SELECT * FROM turmas ORDER BY nome').fetchall()
    return render_template('alunos/lista.html', alunos=alunos, turmas=turmas)

@alunos_route.route('/turmas/nova', methods=['POST'])
@login_required
def nova_turma():
    nome = request.form.get('nome', '').strip()
    if not nome:
        flash('O nome da turma é obrigatório.', 'danger')
    else:
        try:
            db = get_db(); db.execute('INSERT INTO turmas (nome) VALUES (?)', (nome,)); db.commit()
            flash('Turma criada.', 'success')
        except IntegrityError:
            flash('Já existe uma turma com esse nome.', 'warning')
    return redirect(url_for('alunos.lista'))

@alunos_route.route('/novo', methods=['GET', 'POST'])
@login_required
def novo():
    db = get_db()
    turmas = db.execute('SELECT * FROM turmas ORDER BY nome').fetchall()
    if request.method == 'POST':
        numero = request.form.get('numero_aluno', '').strip()
        nome = request.form.get('nome', '').strip()
        email = request.form.get('email', '').strip()
        turma_id = request.form.get('turma_id') or None
        if not numero or not nome or not email:
            flash('Número, nome e email são obrigatórios.', 'danger')
        else:
            try:
                db.execute('INSERT INTO alunos (numero_aluno,nome,email,turma_id) VALUES (?,?,?,?)',
                           (numero,nome,email,turma_id)); db.commit()
                flash('Aluno registado.', 'success')
                return redirect(url_for('alunos.lista'))
            except IntegrityError:
                flash('Número de aluno ou email já registado.', 'danger')
    return render_template('alunos/form.html', aluno=None, turmas=turmas)

@alunos_route.route('/<int:aluno_id>/editar', methods=['GET','POST'])
@login_required
def editar(aluno_id):
    db=get_db(); aluno=db.execute('SELECT * FROM alunos WHERE id=?',(aluno_id,)).fetchone()
    turmas=db.execute('SELECT * FROM turmas ORDER BY nome').fetchall()
    if aluno is None:
        flash('Aluno não encontrado.','danger'); return redirect(url_for('alunos.lista'))
    if request.method=='POST':
        try:
            db.execute('UPDATE alunos SET numero_aluno=?,nome=?,email=?,turma_id=? WHERE id=?',(
                request.form.get('numero_aluno','').strip(), request.form.get('nome','').strip(),
                request.form.get('email','').strip(), request.form.get('turma_id') or None, aluno_id))
            db.commit(); flash('Aluno atualizado.','success'); return redirect(url_for('alunos.lista'))
        except IntegrityError:
            flash('Número de aluno ou email já registado.','danger')
    return render_template('alunos/form.html', aluno=aluno, turmas=turmas)

@alunos_route.route('/<int:aluno_id>/eliminar', methods=['POST'])
@admin_required
def eliminar(aluno_id):
    db=get_db(); db.execute('DELETE FROM alunos WHERE id=?',(aluno_id,)); db.commit()
    flash('Aluno eliminado.','success'); return redirect(url_for('alunos.lista'))

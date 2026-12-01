from sqlite3 import IntegrityError
from flask import Blueprint, flash, redirect, render_template, request, url_for, g
from database.db import get_db
from routes.auth import login_required, admin_required

exames_route = Blueprint('exames', __name__, url_prefix='/exames')

@exames_route.route('/')
@login_required
def lista():
    exames = get_db().execute('''SELECT e.*, u.username criado_por_nome,
        (SELECT COUNT(*) FROM exame_questoes eq WHERE eq.exame_id=e.id) total_questoes
        FROM exames e LEFT JOIN utilizadores u ON u.id=e.criado_por ORDER BY e.id DESC''').fetchall()
    return render_template('exames/lista.html', exames=exames)

@exames_route.route('/novo', methods=['GET','POST'])
@login_required
def novo():
    db=get_db()
    if request.method=='POST':
        titulo=request.form.get('titulo','').strip(); dur=request.form.get('duracao_minutos','').strip()
        inicio=request.form.get('data_hora_inicio','').strip() or None
        try:
            dur=int(dur)
            if not titulo or dur <= 0: raise ValueError
            cur=db.execute('INSERT INTO exames (titulo,data_hora_inicio,duracao_minutos,criado_por) VALUES (?,?,?,?)',
                           (titulo,inicio,dur,g.user['id']))
            exame_id=cur.lastrowid
            # questões selecionadas: q_<id> = pontuação
            ordem=1
            for key, value in request.form.items():
                if key.startswith('q_') and request.form.get(f'use_{key[2:]}') == '1':
                    qid=int(key[2:]); pont=float(value or 1)
                    db.execute('INSERT INTO exame_questoes (exame_id,questao_id,pontuacao,ordem) VALUES (?,?,?,?)',
                               (exame_id,qid,pont,ordem)); ordem+=1
            db.commit(); flash('Exame criado com sucesso.','success')
            return redirect(url_for('exames.detalhe', exame_id=exame_id))
        except Exception:
            db.rollback(); flash('Preencha corretamente o título e a duração.','danger')
    questoes=db.execute('SELECT * FROM questoes ORDER BY disciplina,id DESC').fetchall()
    return render_template('exames/form.html', questoes=questoes, exame=None, selecionadas={})


@exames_route.route('/<int:exame_id>/editar', methods=['GET','POST'])
@login_required
def editar(exame_id):
    db=get_db()
    exame=db.execute('SELECT * FROM exames WHERE id=?',(exame_id,)).fetchone()
    if exame is None:
        flash('Exame não encontrado.','danger')
        return redirect(url_for('exames.lista'))
    if request.method=='POST':
        titulo=request.form.get('titulo','').strip()
        inicio=request.form.get('data_hora_inicio','').strip() or None
        try:
            dur=int(request.form.get('duracao_minutos',''))
            if not titulo or dur <= 0:
                raise ValueError
            db.execute('UPDATE exames SET titulo=?,data_hora_inicio=?,duracao_minutos=? WHERE id=?',
                       (titulo,inicio,dur,exame_id))
            db.execute('DELETE FROM exame_questoes WHERE exame_id=?',(exame_id,))
            ordem=1
            for key, value in request.form.items():
                if key.startswith('q_') and request.form.get(f'use_{key[2:]}') == '1':
                    qid=int(key[2:]); pont=float(value or 1)
                    db.execute('INSERT INTO exame_questoes (exame_id,questao_id,pontuacao,ordem) VALUES (?,?,?,?)',
                               (exame_id,qid,pont,ordem)); ordem+=1
            db.commit()
            flash('Exame atualizado.','success')
            return redirect(url_for('exames.detalhe',exame_id=exame_id))
        except Exception:
            db.rollback()
            flash('Preencha corretamente o título e a duração.','danger')
    questoes=db.execute('SELECT * FROM questoes ORDER BY disciplina,id DESC').fetchall()
    selecionadas={r['questao_id']: r['pontuacao'] for r in db.execute(
        'SELECT questao_id,pontuacao FROM exame_questoes WHERE exame_id=?',(exame_id,)).fetchall()}
    return render_template('exames/form.html', questoes=questoes, exame=exame, selecionadas=selecionadas)

@exames_route.route('/<int:exame_id>')
@login_required
def detalhe(exame_id):
    db=get_db(); exame=db.execute('SELECT * FROM exames WHERE id=?',(exame_id,)).fetchone()
    if exame is None:
        flash('Exame não encontrado.','danger'); return redirect(url_for('exames.lista'))
    questoes=db.execute('''SELECT q.*,eq.pontuacao,eq.ordem FROM exame_questoes eq
        JOIN questoes q ON q.id=eq.questao_id WHERE eq.exame_id=? ORDER BY eq.ordem''',(exame_id,)).fetchall()
    inscritos=db.execute('''SELECT a.* FROM inscricoes_exame i JOIN alunos a ON a.id=i.aluno_id
        WHERE i.exame_id=? ORDER BY a.nome''',(exame_id,)).fetchall()
    alunos=db.execute('SELECT * FROM alunos ORDER BY nome').fetchall()
    return render_template('exames/detalhe.html', exame=exame, questoes=questoes, inscritos=inscritos, alunos=alunos)

@exames_route.route('/<int:exame_id>/inscrever', methods=['POST'])
@login_required
def inscrever(exame_id):
    db=get_db(); aluno_id=request.form.get('aluno_id')
    try:
        db.execute('INSERT INTO inscricoes_exame (exame_id,aluno_id) VALUES (?,?)',(exame_id,aluno_id)); db.commit()
        flash('Aluno inscrito no exame.','success')
    except IntegrityError:
        flash('Este aluno já está inscrito.','warning')
    return redirect(url_for('exames.detalhe',exame_id=exame_id))

@exames_route.route('/<int:exame_id>/eliminar', methods=['POST'])
@admin_required
def eliminar(exame_id):
    db=get_db(); db.execute('DELETE FROM exames WHERE id=?',(exame_id,)); db.commit()
    flash('Exame eliminado.','success'); return redirect(url_for('exames.lista'))

import json
from flask import Blueprint, flash, redirect, render_template, request, url_for
from database.db import get_db
from routes.auth import login_required, admin_required

questoes_route = Blueprint('questoes', __name__, url_prefix='/questoes')


def _ler_formulario():
    tipo = request.form.get('tipo', '')
    opcoes = request.form.get('opcoes', '').strip()
    resposta = request.form.get('resposta_correta', '').strip()
    if tipo == 'multipla_escolha':
        lista = [o.strip() for o in opcoes.split('\n') if o.strip()]
        if len(lista) < 2:
            raise ValueError('Indique pelo menos duas opções, uma por linha.')
        if resposta not in lista:
            raise ValueError('A resposta correta deve ser igual a uma das opções.')
        opcoes_json = json.dumps(lista, ensure_ascii=False)
    elif tipo == 'verdadeiro_falso':
        if resposta not in ('Verdadeiro', 'Falso'):
            raise ValueError('Escolha Verdadeiro ou Falso como resposta correta.')
        opcoes_json = json.dumps(['Verdadeiro', 'Falso'], ensure_ascii=False)
    elif tipo == 'dissertativa':
        opcoes_json = None
        resposta = ''
    else:
        raise ValueError('Tipo de questão inválido.')
    return {
        'texto': request.form.get('texto', '').strip(),
        'tipo': tipo,
        'opcoes_json': opcoes_json,
        'resposta_correta': resposta,
        'dificuldade': request.form.get('dificuldade', 'media'),
        'disciplina': request.form.get('disciplina', '').strip(),
    }

@questoes_route.route('/')
@login_required
def lista():
    questoes = get_db().execute('SELECT * FROM questoes ORDER BY id DESC').fetchall()
    return render_template('questoes/lista.html', questoes=questoes)

@questoes_route.route('/nova', methods=['GET', 'POST'])
@login_required
def nova():
    if request.method == 'POST':
        try:
            dados = _ler_formulario()
            if not dados['texto'] or not dados['disciplina']:
                raise ValueError('Texto e disciplina são obrigatórios.')
            db = get_db()
            db.execute('''INSERT INTO questoes
                (texto, tipo, opcoes_json, resposta_correta, dificuldade, disciplina)
                VALUES (?, ?, ?, ?, ?, ?)''', tuple(dados.values()))
            db.commit()
            flash('Questão criada com sucesso.', 'success')
            return redirect(url_for('questoes.lista'))
        except (ValueError, Exception) as e:
            flash(str(e), 'danger')
    return render_template('questoes/form.html', questao=None, opcoes_text='')

@questoes_route.route('/<int:questao_id>/editar', methods=['GET', 'POST'])
@login_required
def editar(questao_id):
    db = get_db()
    questao = db.execute('SELECT * FROM questoes WHERE id = ?', (questao_id,)).fetchone()
    if questao is None:
        flash('Questão não encontrada.', 'danger')
        return redirect(url_for('questoes.lista'))
    if request.method == 'POST':
        try:
            dados = _ler_formulario()
            if not dados['texto'] or not dados['disciplina']:
                raise ValueError('Texto e disciplina são obrigatórios.')
            db.execute('''UPDATE questoes SET texto=?, tipo=?, opcoes_json=?, resposta_correta=?,
                dificuldade=?, disciplina=? WHERE id=?''', (*dados.values(), questao_id))
            db.commit()
            flash('Questão atualizada.', 'success')
            return redirect(url_for('questoes.lista'))
        except Exception as e:
            flash(str(e), 'danger')
    
    opcoes_text = ''
    if questao['opcoes_json']:
        try:
            opcoes_text = '\n'.join(json.loads(questao['opcoes_json']))
        except Exception:
            opcoes_text = ''
    return render_template('questoes/form.html', questao=questao, opcoes_text=opcoes_text)

@questoes_route.route('/<int:questao_id>/eliminar', methods=['POST'])
@admin_required
def eliminar(questao_id):
    db = get_db()
    db.execute('DELETE FROM questoes WHERE id = ?', (questao_id,))
    db.commit()
    flash('Questão eliminada.', 'success')
    return redirect(url_for('questoes.lista'))

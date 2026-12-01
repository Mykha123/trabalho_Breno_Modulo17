import json
from datetime import datetime
from flask import Blueprint, flash, redirect, render_template, request, url_for
from database.db import get_db

provas_route = Blueprint('provas', __name__, url_prefix='/prova')

@provas_route.route('/', methods=['GET','POST'])
def entrada():
    db=get_db()
    if request.method=='POST':
        numero=request.form.get('numero_aluno','').strip()
        aluno=db.execute('SELECT * FROM alunos WHERE numero_aluno=?',(numero,)).fetchone()
        if aluno is None:
            flash('Número de aluno não encontrado.','danger')
        else:
            return redirect(url_for('provas.disponiveis', aluno_id=aluno['id']))
    return render_template('provas/entrada.html')

@provas_route.route('/aluno/<int:aluno_id>')
def disponiveis(aluno_id):
    db=get_db(); aluno=db.execute('SELECT * FROM alunos WHERE id=?',(aluno_id,)).fetchone()
    exames=db.execute('''SELECT e.*, s.id submissao_id FROM inscricoes_exame i
        JOIN exames e ON e.id=i.exame_id LEFT JOIN submissoes_exame s
        ON s.exame_id=e.id AND s.aluno_id=i.aluno_id WHERE i.aluno_id=? ORDER BY e.id DESC''',(aluno_id,)).fetchall()
    return render_template('provas/disponiveis.html', aluno=aluno, exames=exames)

@provas_route.route('/<int:exame_id>/aluno/<int:aluno_id>', methods=['GET','POST'])
def realizar(exame_id, aluno_id):
    db=get_db()
    inscricao=db.execute('SELECT 1 FROM inscricoes_exame WHERE exame_id=? AND aluno_id=?',(exame_id,aluno_id)).fetchone()
    if not inscricao:
        flash('Aluno não inscrito neste exame.','danger'); return redirect(url_for('provas.entrada'))
    existente=db.execute('SELECT id FROM submissoes_exame WHERE exame_id=? AND aluno_id=?',(exame_id,aluno_id)).fetchone()
    if existente:
        return redirect(url_for('provas.resultado', submissao_id=existente['id']))
    exame=db.execute('SELECT * FROM exames WHERE id=?',(exame_id,)).fetchone()
    questoes=db.execute('''SELECT q.*,eq.pontuacao,eq.ordem FROM exame_questoes eq JOIN questoes q ON q.id=eq.questao_id
        WHERE eq.exame_id=? ORDER BY eq.ordem''',(exame_id,)).fetchall()
    if request.method=='POST':
        total=0.0; maximo=sum(float(q['pontuacao']) for q in questoes); tem_dissertativa=False
        cur=db.execute('''INSERT INTO submissoes_exame (exame_id,aluno_id,data_submissao,pontuacao_total,pontuacao_maxima,estado)
            VALUES (?,?,?,?,?,?)''',(exame_id,aluno_id,datetime.now().isoformat(timespec='seconds'),0,maximo,'corrigida'))
        sid=cur.lastrowid
        for q in questoes:
            resposta=request.form.get(f'q_{q["id"]}','').strip()
            pontos=0.0
            if q['tipo']=='dissertativa':
                tem_dissertativa=True
            else:
                if resposta.casefold() == (q['resposta_correta'] or '').strip().casefold():
                    pontos=float(q['pontuacao'])
                    total += pontos
            db.execute('INSERT INTO respostas (submissao_id,questao_id,resposta_dada,pontuacao_atribuida) VALUES (?,?,?,?)',
                       (sid,q['id'],resposta,pontos))
        estado='corrigida_parcialmente' if tem_dissertativa else 'corrigida'
        db.execute('UPDATE submissoes_exame SET pontuacao_total=?,estado=? WHERE id=?',(total,estado,sid)); db.commit()
        return redirect(url_for('provas.resultado', submissao_id=sid))
    # converter opções para facilitar template
    qlist=[]
    for q in questoes:
        d=dict(q); d['opcoes']=json.loads(q['opcoes_json']) if q['opcoes_json'] else [] ; qlist.append(d)
    return render_template('provas/realizar.html', exame=exame, aluno_id=aluno_id, questoes=qlist)

@provas_route.route('/resultado/<int:submissao_id>')
def resultado(submissao_id):
    db=get_db(); sub=db.execute('''SELECT s.*,e.titulo,a.nome aluno_nome FROM submissoes_exame s
        JOIN exames e ON e.id=s.exame_id JOIN alunos a ON a.id=s.aluno_id WHERE s.id=?''',(submissao_id,)).fetchone()
    if sub is None:
        flash('Resultado não encontrado.','danger'); return redirect(url_for('provas.entrada'))
    respostas=db.execute('''SELECT r.*,q.texto,q.tipo,eq.pontuacao pontuacao_max FROM respostas r JOIN questoes q ON q.id=r.questao_id
        JOIN exame_questoes eq ON eq.questao_id=q.id AND eq.exame_id=? WHERE r.submissao_id=? ORDER BY eq.ordem''',
        (sub['exame_id'],submissao_id)).fetchall()
    return render_template('provas/resultado.html', sub=sub, respostas=respostas)

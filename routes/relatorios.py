from flask import Blueprint, render_template
from database.db import get_db
from routes.auth import login_required

relatorios_route = Blueprint('relatorios', __name__, url_prefix='/relatorios')

@relatorios_route.route('/')
@login_required
def index():
    db=get_db()
    por_aluno=db.execute('''SELECT a.numero_aluno,a.nome,e.titulo,s.pontuacao_total,s.pontuacao_maxima,s.estado,s.data_submissao
        FROM submissoes_exame s JOIN alunos a ON a.id=s.aluno_id JOIN exames e ON e.id=s.exame_id
        ORDER BY a.nome,e.titulo''').fetchall()
    por_exame=db.execute('''SELECT e.id,e.titulo,COUNT(s.id) total_submissoes,
        ROUND(AVG(CASE WHEN s.pontuacao_maxima>0 THEN (s.pontuacao_total/s.pontuacao_maxima)*100 END),1) media_percentual
        FROM exames e LEFT JOIN submissoes_exame s ON s.exame_id=e.id GROUP BY e.id,e.titulo ORDER BY e.titulo''').fetchall()
    return render_template('relatorios/index.html', por_aluno=por_aluno, por_exame=por_exame)

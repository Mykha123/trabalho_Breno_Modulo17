
from datetime import datetime
from flask import Flask, abort, flash, redirect, render_template, request, url_for
from modelos import Aluno, Exame, ExameQuestao, Questao, Resposta, SubmissaoExame, db

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///escola_exames.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'chave_secreta_epbjc_gpsi'

db.init_app(app)

with app.app_context():
  db.create_all()


def verificar_permissao(papel_necessario):
  role_atual = request.args.get('role', 'admin')
  if papel_necessario == 'admin' and role_atual != 'admin':
    abort(403, description='Acesso negado: Requer privilégios de Administrador.')


@app.route('/')
def index():
  role = request.args.get('role', 'admin')
  exames = Exame.query.all()
  questoes = Questao.query.all()
  alunos = Aluno.query.all()
  return render_template(
      'index.html',
      exames=exames,
      questoes=questoes,
      alunos=alunos,
      role=role,
  )


@app.route('/questoes/novo', methods=['GET', 'POST'])
def criar_questao():
  verificar_permissao('admin')
  if request.method == 'POST':
    try:
      nova_q = Questao(
          texto=request.form['texto'],
          tipo=request.form['tipo'],
          opcoes_json=request.form.get('opcoes_json', ''),
          resposta_correta=request.form['resposta_correta'],
          dificuldade=request.form['dificuldade'],
          disciplina=request.form['disciplina'],
      )
      db.session.add(nova_q)
      db.session.commit()
      flash('Questão criada com sucesso!', 'success')
      return redirect(url_for('index'))
    except Exception as e:
      db.session.rollback()
      flash(f'Erro ao criar questão: {str(e)}', 'danger')
  return render_template('criar_questao.html')


@app.route('/exames/novo', methods=['GET', 'POST'])
def criar_exame():
  verificar_permissao('admin')
  questoes = Questao.query.all()
  if request.method == 'POST':
    try:
      titulo = request.form['titulo']
      data_inicio = request.form['data_hora_inicio']
      duracao = int(request.form['duracao_minutos'])
      criado_por = request.form['criado_por']

      novo_exame = Exame(
          titulo=titulo,
          data_hora_inicio=data_inicio,
          duracao_minutos=duracao,
          criado_por=criado_por,
      )
      db.session.add(novo_exame)
      db.session.commit()

      questoes_ids = request.form.getlist('questoes_ids')
      for ordem, q_id in enumerate(questoes_ids, start=1):
        pontuacao = float(request.form.get(f'pontuacao_{q_id}', 1.0))
        eq = ExameQuestao(
            exame_id=novo_exame.id,
            questao_id=int(q_id),
            pontuacao=pontuacao,
            ordem=ordem,
        )
        db.session.add(eq)
      db.session.commit()

      flash('Exame criado com sucesso!', 'success')
      return redirect(url_for('index'))
    except Exception as e:
      db.session.rollback()
      flash(f'Erro ao criar exame: {str(e)}', 'danger')
  return render_template('criar_exame.html', questoes=questoes)


@app.route('/exames/<int:exame_id>/realizar', methods=['GET', 'POST'])
def realizar_exame(exame_id):
  exame = Exame.query.get_or_404(exame_id)
  
  # Buscar relações e associar o objeto questão correspondente
  rel_questoes_raw = (
      ExameQuestao.query.filter_by(exame_id=exame_id)
      .order_by(ExameQuestao.ordem)
      .all()
  )
  
  dados_questoes = []
  for eq in rel_questoes_raw:
    q = Questao.query.get(eq.questao_id)
    dados_questoes.append({'eq': eq, 'questao': q})

  alunos = Aluno.query.all()

  if request.method == 'POST':
    try:
      aluno_id = int(request.form['aluno_id'])

      sub_existente = SubmissaoExame.query.filter_by(
          exame_id=exame_id, aluno_id=aluno_id
      ).first()
      if sub_existente:
        flash('Este aluno já realizou este exame!', 'warning')
        return redirect(url_for('index'))

      submissao = SubmissaoExame(
          exame_id=exame_id,
          aluno_id=aluno_id,
          data_submissao=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
          pontuacao_total=0.0,
          estado='corrigido',
      )
      db.session.add(submissao)
      db.session.commit()

      pontos_totais = 0.0

      for item in dados_questoes:
        eq = item['eq']
        questao = item['questao']
        resposta_dada = request.form.get(f'questao_{questao.id}', '').strip()
        pontuado = 0.0

        if questao.tipo in ['multipla-escolha', 'verdadeiro-falso']:
          if resposta_dada.lower() == questao.resposta_correta.lower():
            pontuado = eq.pontuacao
        elif questao.tipo == 'dissertativa':
          pontuado = 0.0

        pontos_totais += pontuado

        resposta_obj = Resposta(
            submissao_id=submissao.id,
            questao_id=questao.id,
            resposta_dada=resposta_dada,
            pontuacao_atribuida=pontuado,
        )
        db.session.add(resposta_obj)

      submissao.pontuacao_total = pontos_totais
      db.session.commit()

      flash(
          f'Exame submetido com sucesso! Nota parcial calculada:'
          f' {pontos_totais} valores.',
          'success',
      )
      return redirect(
          url_for('ver_resultado_submissao', submissao_id=submissao.id)
      )
    except Exception as e:
      db.session.rollback()
      flash(f'Erro ao processar submissão: {str(e)}', 'danger')

  return render_template(
      'realizar_exame.html',
      exame=exame,
      dados_questoes=dados_questoes,
      alunos=alunos,
  )


@app.route('/resultados/<int:submissao_id>')
def ver_resultado_submissao(submissao_id):
  submissao = SubmissaoExame.query.get_or_404(submissao_id)
  aluno = Aluno.query.get(submissao.aluno_id)
  exame = Exame.query.get(submissao.exame_id)
  respostas = Resposta.query.filter_by(submissao_id=submissao.id).all()
  return render_template(
      'resultado.html',
      submissao=submissao,
      aluno=aluno,
      exame=exame,
      respostas=respostas,
  )


@app.route('/relatorios')
def relatorios():
  submissoes = SubmissaoExame.query.all()
  return render_template('relatorios.html', submissoes=submissoes)


@app.route('/alunos/novo', methods=['GET', 'POST'])
def criar_aluno():
  if request.method == 'POST':
    try:
      aluno = Aluno(
          numero_aluno=request.form['numero_aluno'],
          nome=request.form['nome'],
          email=request.form['email'],
          turma=request.form['turma'],
      )
      db.session.add(aluno)
      db.session.commit()
      flash('Aluno registado com sucesso!', 'success')
      return redirect(url_for('index'))
    except Exception as e:
      db.session.rollback()
      flash(f'Erro ao registar aluno: {str(e)}', 'danger')
  return render_template('criar_aluno.html')


@app.errorhandler(403)
def acesso_negado(e):
  return (
      render_template(
          'erro.html', codigo=403, mensagem=str(e.description)
      ),
      403,
  )


@app.errorhandler(404)
def pagina_nao_encontrada(e):
  return (
      render_template(
          'erro.html',
          codigo=404,
          mensagem='A página ou recurso solicitado não foi encontrado.',
      ),
      404,
  )


@app.errorhandler(500)
def erro_interno(e):
  return (
      render_template(
          'erro.html',
          codigo=500,
          mensagem='Ocorreu um erro interno no servidor.',
      ),
      500,
  )


if __name__ == '__main__':
  app.run(debug=True)
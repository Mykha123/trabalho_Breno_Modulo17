from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Questao(db.Model):
    __tablename__ = 'questoes'
    id = db.Column(db.Integer, primary_key=True)
    texto = db.Column(db.Text, nullable=False)
    tipo = db.Column(db.String(50), nullable=False) 
    opcoes_json = db.Column(db.Text, nullable=True)
    resposta_correta = db.Column(db.String(255), nullable=False)
    dificuldade = db.Column(db.String(50), nullable=False) 
    disciplina = db.Column(db.String(100), nullable=False)

class Exame(db.Model):
    __tablename__ = 'exames'
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(150), nullable=False)
    data_hora_inicio = db.Column(db.String(50), nullable=False)
    duracao_minutos = db.Column(db.Integer, nullable=False)
    criado_por = db.Column(db.String(100), nullable=False)

class ExameQuestao(db.Model):
    __tablename__ = 'exame_questoes'
    id = db.Column(db.Integer, primary_key=True)
    exame_id = db.Column(db.Integer, db.ForeignKey('exames.id'), nullable=False)
    questao_id = db.Column(db.Integer, db.ForeignKey('questoes.id'), nullable=False)
    pontuacao = db.Column(db.Float, nullable=False)
    ordem = db.Column(db.Integer, nullable=False)

class Aluno(db.Model):
    __tablename__ = 'alunos'
    id = db.Column(db.Integer, primary_key=True)
    numero_aluno = db.Column(db.String(50), unique=True, nullable=False)
    nome = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    turma = db.Column(db.String(50), nullable=False)

class SubmissaoExame(db.Model):
    __tablename__ = 'submissoes_exame'
    id = db.Column(db.Integer, primary_key=True)
    exame_id = db.Column(db.Integer, db.ForeignKey('exames.id'), nullable=False)
    aluno_id = db.Column(db.Integer, db.ForeignKey('alunos.id'), nullable=False)
    data_submissao = db.Column(db.String(50), nullable=False)
    pontuacao_total = db.Column(db.Float, default=0.0)
    estado = db.Column(db.String(50), default='pendente') 

class Resposta(db.Model):
    __tablename__ = 'respostas'
    id = db.Column(db.Integer, primary_key=True)
    submissao_id = db.Column(db.Integer, db.ForeignKey('submissoes_exame.id'), nullable=False)
    questao_id = db.Column(db.Integer, db.ForeignKey('questoes.id'), nullable=False)
    resposta_dada = db.Column(db.Text, nullable=True)
    pontuacao_atribuida = db.Column(db.Float, default=0.0)
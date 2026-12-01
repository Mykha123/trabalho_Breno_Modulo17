import os
import sqlite3
from flask import current_app, g
from werkzeug.security import generate_password_hash

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS utilizadores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('admin', 'operador'))
);

CREATE TABLE IF NOT EXISTS turmas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS alunos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_aluno TEXT NOT NULL UNIQUE,
    nome TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    turma_id INTEGER,
    FOREIGN KEY (turma_id) REFERENCES turmas(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS questoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    texto TEXT NOT NULL,
    tipo TEXT NOT NULL CHECK(tipo IN ('multipla_escolha', 'dissertativa', 'verdadeiro_falso')),
    opcoes_json TEXT,
    resposta_correta TEXT,
    dificuldade TEXT NOT NULL DEFAULT 'media' CHECK(dificuldade IN ('facil', 'media', 'dificil')),
    disciplina TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS exames (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    data_hora_inicio TEXT,
    duracao_minutos INTEGER NOT NULL CHECK(duracao_minutos > 0),
    criado_por INTEGER,
    FOREIGN KEY (criado_por) REFERENCES utilizadores(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS exame_questoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exame_id INTEGER NOT NULL,
    questao_id INTEGER NOT NULL,
    pontuacao REAL NOT NULL DEFAULT 1 CHECK(pontuacao >= 0),
    ordem INTEGER NOT NULL DEFAULT 1,
    UNIQUE(exame_id, questao_id),
    FOREIGN KEY (exame_id) REFERENCES exames(id) ON DELETE CASCADE,
    FOREIGN KEY (questao_id) REFERENCES questoes(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS inscricoes_exame (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exame_id INTEGER NOT NULL,
    aluno_id INTEGER NOT NULL,
    UNIQUE(exame_id, aluno_id),
    FOREIGN KEY (exame_id) REFERENCES exames(id) ON DELETE CASCADE,
    FOREIGN KEY (aluno_id) REFERENCES alunos(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS submissoes_exame (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exame_id INTEGER NOT NULL,
    aluno_id INTEGER NOT NULL,
    data_submissao TEXT NOT NULL,
    pontuacao_total REAL NOT NULL DEFAULT 0,
    pontuacao_maxima REAL NOT NULL DEFAULT 0,
    estado TEXT NOT NULL DEFAULT 'corrigida_parcialmente',
    UNIQUE(exame_id, aluno_id),
    FOREIGN KEY (exame_id) REFERENCES exames(id) ON DELETE CASCADE,
    FOREIGN KEY (aluno_id) REFERENCES alunos(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS respostas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    submissao_id INTEGER NOT NULL,
    questao_id INTEGER NOT NULL,
    resposta_dada TEXT,
    pontuacao_atribuida REAL NOT NULL DEFAULT 0,
    FOREIGN KEY (submissao_id) REFERENCES submissoes_exame(id) ON DELETE CASCADE,
    FOREIGN KEY (questao_id) REFERENCES questoes(id) ON DELETE CASCADE
);
"""


def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(current_app.config['DATABASE'])
        g.db.row_factory = sqlite3.Row
        g.db.execute('PRAGMA foreign_keys = ON')
    return g.db


def close_db(exception=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.executescript(SCHEMA)

    # Contas iniciais criadas durante a execução da aplicação.
    users = [
        ('admin', generate_password_hash('admin123'), 'admin'),
        ('operador', generate_password_hash('operador123'), 'operador'),
    ]
    for username, password_hash, role in users:
        db.execute(
            'INSERT OR IGNORE INTO utilizadores (username, password_hash, role) VALUES (?, ?, ?)',
            (username, password_hash, role),
        )
    db.commit()


def init_app(app):
    os.makedirs(os.path.dirname(app.config['DATABASE']), exist_ok=True)
    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()

import os
from flask import Flask, render_template
from database.db import init_app
from routes.home import home_route
from routes.auth import auth_route
from routes.questoes import questoes_route
from routes.alunos import alunos_route
from routes.exames import exames_route
from routes.provas import provas_route
from routes.relatorios import relatorios_route


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY='gpsiexames-chave-local',
        DATABASE=os.path.join(app.instance_path, 'exames.db'),
    )
    if test_config:
        app.config.update(test_config)

    init_app(app)
    app.register_blueprint(home_route)
    app.register_blueprint(auth_route)
    app.register_blueprint(questoes_route)
    app.register_blueprint(alunos_route)
    app.register_blueprint(exames_route)
    app.register_blueprint(provas_route)
    app.register_blueprint(relatorios_route)

    @app.errorhandler(404)
    def not_found(error):
        return render_template('erro.html', mensagem='Página não encontrada.'), 404

    @app.errorhandler(500)
    def internal_error(error):
        return render_template('erro.html', mensagem='Ocorreu um erro interno.'), 500

    return app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)

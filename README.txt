PLATAFORMA DE GESTÃO DE EXAMES - FLASK

1. Instalar dependências:
   pip install -r requirements.txt

2. Executar:
   python app.py

3. Abrir:
   http://127.0.0.1:5000

Contas criadas automaticamente ao iniciar a aplicação:
- Administrador: admin / admin123
- Operador: operador / operador123

Modo aluno:
- Aceder a http://127.0.0.1:5000/prova/
- Introduzir o número de aluno previamente registado e inscrito num exame.

A base de dados SQLite é criada automaticamente em instance/exames.db.

Funções incluídas:
- Login e autorização por roles admin/operador
- CRUD de questões
- Criação e eliminação de exames, com seleção de questões e pontuação
- Gestão de turmas e alunos
- Inscrição de alunos em exames
- Realização de prova
- Correção automática de múltipla escolha e verdadeiro/falso
- Registo de respostas e pontuação
- Relatórios por aluno e por exame
- Tratamento básico de erros e validações

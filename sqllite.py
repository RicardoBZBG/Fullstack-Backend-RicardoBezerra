import sqlite3

# Função responsável por executar qualquer comando SQL no banco.
# sql: o código SQL, usando "?" no lugar de cada valor que vem do usuário
# params: os valores, na mesma ordem dos "?"
# Passar os valores separados (em vez de colocar dentro da string com f-string) faz o próprio
# sqlite3 tratar cada valor como dado, e não como código SQL. Isso impede SQL injection.
def run_sql(sql: str, params: tuple = ()):
    # Abre (ou cria, se não existir) o banco de dados users.db
    con = sqlite3.connect("users.db")

    try:
        # Cria um cursor, que é o objeto que executa os comandos SQL
        cur = con.cursor()

        # Executa o código SQL com os valores passados separadamente
        res = cur.execute(sql, params)

        # Busca todos os resultados retornados pelo comando, detalhe que para comandos de inserção de valores geralmente retorna uma lista vazia
        data = res.fetchall()

        # Confirma as alterações feitas no banco
        con.commit()

        # retorna as informações
        return data
    finally:
        # Fecha a conexão mesmo se der erro
        con.close()

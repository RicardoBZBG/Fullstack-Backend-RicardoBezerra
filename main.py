import hashlib
import secrets

from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from pydantic import BaseModel

from sqllite import run_sql

#função lifespan define uma função de ciclo de vida de uma API, no caso ela vai executar um código específico sempre que a API foi inicializada e sempre que ela for encerrada
#O bloco de código que vem antes do yield é a parte que é executada quando é inicializada e o que vem depois do yield é quando encerrada(nesse caso nada acontece quando ela é encerrada por que não tem nada)
#Essa função executar a função run_sql que está no arquivo de banco e manda como argumento um código SQL que cria o banco se ele não existir e se já existir não faz nada
@asynccontextmanager
async def lifespan(app: FastAPI):
    run_sql(
        """
        CREATE TABLE IF NOT EXISTS users (
            id_users            INTEGER PRIMARY KEY AUTOINCREMENT,
            password_users      VARCHAR(255) NOT NULL,
            name_users          VARCHAR(255) NOT NULL,
            email_users         VARCHAR(255) NOT NULL
        )
        """
    )
    yield


# Cria a aplicação FastAPI e registra o lifespan
app = FastAPI(lifespan=lifespan)


#Middleware de CORS permite que outros processos rodando em outras portas acessem a API, por exemplo o frontend rodando em http://localhost:3000 poder acessar uma API que está rodando em http://localhost:8000
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Router é uma forma de organizar rotas separadas do app principal
router = APIRouter()

#Modelo do Pydantic que define como deve ser o JSON no corpo da requisição, para mais informações pesquise sobre Pydantic e BaseModel
class User(BaseModel):
    password_users: str
    name_users: str
    email_users: str

# Gera o hash da senha para não guardar a senha em texto puro no banco.
# Usa PBKDF2 (da biblioteca padrão do Python) com um salt aleatório por usuário,
# então dois usuários com a mesma senha ficam com hashes diferentes.
# O valor salvo fica no formato "iteracoes$salt$hash".
def gerar_hash_senha(senha: str) -> str:
    iteracoes = 600_000
    salt = secrets.token_hex(16)
    hash_senha = hashlib.pbkdf2_hmac("sha256", senha.encode(), bytes.fromhex(salt), iteracoes).hex()
    return f"{iteracoes}${salt}${hash_senha}"

#Rota que excuta método GET
@router.get("/")
def get_users():
    #Busca todos os usuários, sem devolver a senha (nem o hash) na resposta
    rows = run_sql("SELECT id_users, name_users, email_users FROM users")
    return [{"id_users": r[0], "name_users": r[1], "email_users": r[2]} for r in rows]

#Rota que executa método POST
@router.post("/users", status_code=201)
def create_users(body: User):

    # Extraindo dados do body(Seguindo o padrão definido pelo BaseModel)
    password_users, name_users, email_users = body.password_users, body.name_users, body.email_users

    #Cadastra um novo usuário no banco. Os valores vão como parâmetros ("?"), e não
    #dentro da string do SQL, para evitar SQL injection. A senha é salva como hash.
    rows = run_sql(
        """
            INSERT INTO users(password_users, name_users, email_users)
            VALUES(?, ?, ?)
            RETURNING id_users
        """,
        (gerar_hash_senha(password_users), name_users, email_users),
    )

    #Devolve o usuário criado, sem a senha
    return {"id_users": rows[0][0], "name_users": name_users, "email_users": email_users}

#Registra as rotas dentro do app
app.include_router(router=router)

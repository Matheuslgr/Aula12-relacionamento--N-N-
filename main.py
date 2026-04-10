# Relacionamemtos Muitos para muitos (N:N)

# Estudantes se inscrevem em cursos.
# Um estudante pode fazer varios cursos
# Um curso pode ter varios estudantes

# Forma simples:
# A relação não precisa guardar dados extras
# Só fazer o relacionamento 

from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Table
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

Base = declarative_base()


#Tabela Intermediária
incricoes = Table(
    "inscrioes", #nome da tabela
    Base.metadata,
    Column("aluno_id", Integer, ForeignKey("alunos.id"), primary_key=True),
    Column("curso_id", Integer, ForeignKey("cursos.id"), primary_key=True),
)


# Tabelas cursos e alunos

class Aluno(Base):
    __tablename__ = "alunos"

    #Como cria uma coluna
    id = Column(Integer, primary_key=True, autoincrement=True)
    nome = Column(String(100), nullable=False)

    #Relacionamento
    cursos = relationship("Curso", secondary=incricoes, back_populates="alunos")


    #Função para imprimir
    def __repr__(self):
        return f" ID: {self.id} - NOME: {self.nome}"
    

class Curso(Base):
    __tablename__ = "cursos"

    #Como cria uma coluna
    id = Column(Integer, primary_key=True, autoincrement=True)
    nome = Column(String(100), nullable=False)

    alunos = relationship("Aluno", secondary=incricoes, back_populates="cursos")


    #Função para imprimir
    def __repr__(self):
        return f" ID: {self.id} - NOME: {self.nome}"
    


#Conexão com db
engine = create_engine("sqlite:///gestao_escola.db")

Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)


#Criar
def cadastrar_curso():
    with Session() as session:
        try:
            #Criar o objeto curso
            nome_curso = input("Digite o nome do curso: ").capitalize()

            curso = Curso(nome=nome_curso)
            #Adicionar no banco
            session.add(curso)
            #Salvar
            session.commit()
            print(f"Curso {nome_curso} Cadastrado com sucesso!")
        except Exception as erro:
            session.rollback()
            print(f"Ocorreu um erro {erro}")
 
def cadastrar_aluno():
    with Session() as session:
        try:
            nome_curso = input("Digite o nome do curso para cadastrar o aluno: ").capitalize()
            curso = session.query(Curso).filter_by(nome=nome_curso).first()
            if curso == None:
                print(f"Nenhum curso encontrado com esse nome {nome_curso}")
                return
            else:
                nome_aluno = input("Digite o nome do aluno: ").capitalize()
                aluno = Aluno(nome=nome_aluno)
                aluno.cursos.append(curso)

                session.add(aluno)
                session.commit()
                print(f"Aluno cadastrado com sucesso!")

        except Exception as erro:
            session.rollback()
            print(f"Ocorreu um erro {erro}")

def cadastrar_aluno_curso():
    with Session() as session:
        try:
            nome_curso = input("Digite o nome do curso para cadastrar o aluno: ").capitalize()
            curso = session.query(Curso).filter_by(nome=nome_curso).first()
            if curso == None:
                print(f"Nenhum curso encontrado com esse nome {nome_curso}")
                return
            
            nome_aluno = input("Digite o nome do aluno: ").capitalize()
            aluno = session.query(Aluno).filter_by(nome=nome_aluno).first()
            
            if aluno == None:
                print(f"Nenhum aluno encontrado com esse nome {nome_aluno}")
                return
            
            else:
                aluno.cursos.append(curso)
                session.commit()
                print(f"Curso alterado com sucesso!")
    
        except Exception as erro:
                session.rollback()
                print(f"Ocorreu um erro {erro}")


#Listar
#Opcão 1 pra listar
def listar_cursos():
    with Session() as session:
        try:
            busca = session.query(Curso).all()
            for b in busca:
                print(f"\n --- Curso {b.nome} --- ")
                for aluno in b.alunos:
                    print(aluno.nome)
            

        except Exception as erro:
            session.rollback()
            print(f"Ocorreu um erro {erro}")

#Opcão 2 pra listar
def listar_alunos():
    with Session() as session:
        try:
            #Como pegar todos os registros da tabela?
            todos_alunos = session.query(Aluno).all()
            for aluno in todos_alunos:
                nomes_cursos = [curso.nome for curso in aluno.cursos]
                print(f"Nome: {aluno.nome} - Cursos: {nomes_cursos}")
        except Exception as erro:
            session.rollback()
            print(f"Ocorreu um erro {erro}")



#Atualizar
def atualizar_aluno():
    with Session() as session:
        try:
            nome_busca = input("Nome do aluno que deseja alterar: ").capitalize()
            aluno = session.query(Aluno).filter_by(nome=nome_busca).first()

            if aluno:
                novo_nome = input(f"Novo nome para {aluno.nome}: ").capitalize()
                aluno.nome = novo_nome # Altera o atributo do objeto carregado
                session.commit()
                print("Dados atualizados!")
            else:
                print("Aluno não encontrado.")
        except Exception as e:
            session.rollback()
            print(f"Erro: {e}")


def deletar_aluno():
    """Remove um aluno do banco (automaticamente remove as ligações nas inscrições)"""
    with Session() as session:
        try:
            nome_busca = input("Nome do aluno para excluir: ").capitalize()
            aluno = session.query(Aluno).filter_by(nome=nome_busca).first()

            if aluno:
                session.delete(aluno)
                session.commit()
                print(f"Aluno {nome_busca} removido com sucesso!")
            else:
                print("Aluno não encontrado.")
        except Exception as e:
            session.rollback()
            print(f"Erro: {e}")

def desvincular_aluno_curso():
    """Remove apenas a relação entre um aluno e um curso específico"""
    with Session() as session:
        try:
            nome_aluno = input("Nome do aluno: ").capitalize()
            nome_curso = input("Nome do curso para desvincular: ").capitalize()
            
            aluno = session.query(Aluno).filter_by(nome=nome_aluno).first()
            curso = session.query(Curso).filter_by(nome=nome_curso).first()

            if aluno and curso in aluno.cursos:
                aluno.cursos.remove(curso) # Remove da lista (deleta da tabela intermediária)
                session.commit()
                print("Vínculo removido!")
            else:
                print("Relação não encontrada.")
        except Exception as e:
            session.rollback()
            print(f"Erro: {e}")



atualizar_aluno()
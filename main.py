# pip install flask_sqlalchemy
# Permite a conexão da API com o banco de dados
# FLASK Permite a criação de API com python
# Response e request -> Requisição

from flask import Flask, Response, request
from flask_sqlalchemy import SQLAlchemy
import json

app = Flask('carros') #nome da aplicação

# Rastreia a modificações que serão realizadas
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = True

# Configuração da conexão com o banco
# %40 = @
# 1 - Usuario (root) / 2 - senha (senai%40134) / 3 - localhost (127.0.0.1) / 4 - nome do banco de dados
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:senai%40134@127.0.0.1/db_carro'

mybd = SQLAlchemy(app)

# Classe para definir o modelo dos dados que correspondem a tabela do banco de dados
class Carros(mybd.Model): #Primeira letra precisa ser maiuscula
    __tablename__ = 'tb_carro'
    id_carro = mybd.Column(mybd.Integer, primary_key=True)
    marca = mybd.Column(mybd.String(255))
    modelo = mybd.Column(mybd.String(255))
    ano = mybd.Column(mybd.String(255))
    valor = mybd.Column(mybd.String(255))
    cor = mybd.Column(mybd.String(255))
    numero_Vendas = mybd.Column(mybd.String(255))

# O metodo to_json é utilizado para converter o objeto em json
    def to_json(self):
        return {
            "id_carro": self.id_carro,
            "marca": self.marca,
            "modelo": self.modelo,
            "ano": self.ano,
            "valor": float(self.valor),
            "cor": self.cor,
            "numero_Vendas": self.numero_Vendas
        }
    
# Metodo 1 - Get
##a query all executa uma consulta no banco de dados, como se fosse um select * e armazena na variavel carro_selecionado
# a API não entende objetos, então eles são transformados em json - chave-valor
@app.route('/carros', methods=['GET']) 
def seleciona_carro():
    carro_selecionado = Carros.query.all() 
    carro_json = [carro.to_json() 
                  for carro in carro_selecionado]
    
    return gera_resposta(200, carro_json)

# METODO 2 - GET POR ID 
@app.route('/carros/<id_carro_pam>', methods=['GET']) #id_carro_pam é o id que será colocado na nossa pesquisa no insomnia
def seleciona_carro_id(id_carro_pam):
    carro_selecionado = Carros.query.filter_by(id_carro = id_carro_pam).first()
    carro_json = carro_selecionado.to_json()

    return gera_resposta(200, carro_json,'Carro Encontrado!')

# METODO 3 - POST
@app.route('/carros', methods = ['POST'])
def criar_carro():
    requisicao = request.get_json()

    try:
        carro = Carros(
            id_carro = requisicao['id_carro'],
            marca = requisicao['marca'],
            modelo = requisicao['modelo'],
            ano = requisicao['ano'],
            valor = requisicao['valor'],
            cor = requisicao['cor'],
            numero_Vendas = requisicao['numero_Vendas']
        )

        mybd.session.add(carro)
        #Adiciona ao banco
        mybd.session.commit()
        #Salva 

        return gera_resposta(201, carro.to_json(),'Criado com sucesso!')
    
    except Exception as e:
        print('Erro', e)
        return gera_resposta(400,{},"Erro ao cadastrar!")
    
#METODO 4 - DELETE
#FIRST RETORNA SOMENTE 1
@app.route('/carros/<id_carro_pam>', methods=['DELETE'])
def deleta_carro(id_carro_pam):
    carro = Carros.query.filter_by(id_carro = id_carro_pam).first()

    try:
        mybd.session.delete(carro)
        mybd.session.commit()
        return gera_resposta(200, carro.to_json(),"Deletado com sucesso!")
    
    except Exception as e:
        print('Erro', e)
        return gera_resposta(400,{},"Erro ao deletar!")
    
#METODO 5 - PUT
@app.route('/carros/<id_carro_pam>', methods=['PUT'])
def atualiza_carro(id_carro_pam):
    carro = Carros.query.filter_by(id_carro = id_carro_pam).first()
    requisicao = request.get_json()

    try: 
        if ('marca' in requisicao):
            carro.marca = requisicao['marca']

        if ('modelo' in requisicao):
            carro.modelo = requisicao['modelo']

        if ('ano' in requisicao):
            carro.ano = requisicao['ano']

        if ('valor' in requisicao):
            carro.valor = requisicao['valor']
        
        if ('cor' in requisicao):
            carro.cor = requisicao['cor']
        
        if ('numero_Vendas' in requisicao):
            carro.numero_Vendas = requisicao['numero_Vendas']

        mybd.session.add(carro)
        mybd.session.commit()
        
        return gera_resposta(200,carro.to_json(),"Carro atualizado com sucesso!")
    
    except Exception as e:
        print("Erro", e)
        return gera_resposta (400, {}, "Erro ao atualizar!")





# RESPOSTA PADRÃO
 # STATUS (200,201)
    # NOME DO CONTEUDO
    # CONTEUDO
    # MENSAGEM - Opcional
def gera_resposta(status, conteudo, mensagem=False):
    body = {}
    body["Lista de Carros"] = conteudo

    if (mensagem):
        body ['mensagem'] = mensagem

    return Response(json.dumps(body), status=status, mimetype='application/json')
# Dumps converte o dicionario criado (body) em json (json.dumps)


app.run(port=5000, host='localhost', debug=True)

import html

import re

import requests

import random

import json

with open("respostas.json", "r", encoding="utf-8") as arquivo:
 banco = json.load(arquivo)

with open("sinonimos.json", "r", encoding="utf-8") as arquivo:
 sinonimo = json.load(arquivo)

with open("desenvolvedores.json", "r", encoding="utf-8") as arquivo:
 desenvolvedores = json.load(arquivo)


def procurar_respostas(mensagem):
  for categoria in banco.values():
    if mensagem in categoria:
     resposta = categoria[mensagem]

     if isinstance(resposta, list):
         return random.choice(resposta)

     return resposta

  return None 

def interpretar_mensagem(mensagem):
     for frase_padrao, lista in sinonimo.items():
       if mensagem in lista:
          return frase_padrao

     return mensagem
 
def autenticar_desenvolvedor():
    id_dev = input("ID: ")
    senha = input("senha: ")

    for dev in desenvolvedores["desenvolvedores"]:
        if dev["id"] == id_dev and dev["senha"] == senha:
            print(f"\nBem-vindo, {dev['usuario']}!")
            menu_dsenvolvedor()
            return True

        print("\nAesso negado.")
        return False


def menu_dsenvolvedor():
   while True:
       print("\n========= ADT console =========")
       print("[1] informações atlas")
       print("[2] ver verção")
       print("[3] listar desenvolvedor")
       print("[4] configurações criticas")
       print("[5] sair")
       print("\n================================")
       print()

       opcao = input("\nEscolha uma opção: ")

       if opcao == "1":
           print("\nATLAS AI V1.4 alpha")
           print("Status: operacionais")


       elif opcao == "2":
           print("\nversão v1.4 alpha")

       elif opcao == "3":
           print("\n=== desenvolvedores ===")
           for dev in desenvolvedores["desenvolvedores"]:
            print(f"ID: {dev['id']}")
            print(f"usuario: {dev['usuario']}")
            print(f"nivel: {dev['nivel']}")
            print("--------------------------")


       elif opcao == "4":
           print("\nÁrea em desenvolvimento...")

       elif opcao == "5":
           print("\nSaindo do modo desenvolvedor...")
           break

       else:
          print("\nOpção invalida")

def mostrar_ajuda():
    print("tenho alguns comandos publicos para você")
    print("você pode dizer:")
    print()
    print("- cadastro")
    print("- projeto")
    print("- creditos")
    print("- sair")
    print()

    print("eu tenho um vocabulario limitado, mas pode conversar comigo normalmente")

def mostrar_versão():
    print("versão: 1.5 alpha")
    print()
    print("desenvolvido pela:")
    print("Atlas Development Team")
    print()
    print("novidades:")
    print("-pequisa a internet") 
    print("-integração com wikipedia")
    print("-Github Integrado")
    print("-melhorias de estabilidade")
    print()
    print("status:")    
    print("Alpha")

def pesquisar_internet(pergunta):
    print("pesquisando na internet...")
    
    url = f"https://pt.wikipedia.org/w/api.php?action=query&list=search&srsearch={pergunta}&format=json"

    cabecalho = {
        "User-Agent": "ATLAS-AI/1.5 (Atlas Development Team"}
                                                             



    respostas = requests.get(url, headers=cabecalho)


    if respostas.status_code == 200:
        dados = respostas.json()

        resultado = dados["query"]["search"][0]

        

        texto = resultado["snippet"]
        texto = re.sub(r"<.*?>", "", texto)
        texto = html.unescape(texto)


        print(texto)
    else:
        print("Erro ao conectar.", respostas.status_code)

import time


print("=" * 40)
print("   ATLAS v1.5 alpha")
print("=" * 40)

time.sleep(1)

print("iniciando sistema!")

time.sleep(2)

print("carregando modulos.")

time.sleep(2)

print("sistema iniciado com sucesso")


time.sleep(2)


def realizar_cadastro():

   print()
   print("ATLAS AI")
   print("entendido, vamos iniciar seu cadastro")
   print("AS informações solocitadas serão utilizadas")
   print("apenas durante esta execução do programa.")
   print()
   print("quando estiver pronto, responda as perguntas abaixo")

   time.sleep(1)

   print()
   nome = input("digite seu nome: ")
   idade = int(input("digite sua idade: "))
   cidade = input("digite sua cidade: ")


   print("ATLAS AI:")
   print("seu cadastro foi realizado com sucesso!")

   time.sleep(1)

   print()
   print("ATLAS AI:")
   print(f"Olá, {nome}!")
   print(f"você tem {idade} anos!")

   if idade >=18:
    print("você é maior de idade")
    print("seja bem-vindo ao projeto ATLAS AI.")

    print()
    print("ATLAS AI:")
    resposta = input("você deseja saber mais sobre o projeto (s/n) ")
    print()


    if resposta == "s":
     print("ATLAS AI:")
     print("O projeto ATLAS ainda esta em desenvolvimento mas agradecemos sua visita")
     print("um dia este programa ajudará empresas a analisar seus dados.")
     print()
     input("pressione enter para sair...")
    else:
     print("ATLAS AI:")
     print(" agradecemos sua visita")
     input("precione enter para sair...")
   else:
    print("ATLAS AI:")
    print("você e menor de idade")
    print()
    print("continue estudando, pois a programação abre muitas portas pra vida")
    print(f"você mora em {cidade}!")
    print()
  

    input("precione enter para sair...")
    

def mostrar_projeto():

  print("ATLAS AI:")
  print("Você escolheu conhecer mais sobre ATLAS AI")
  print()

  time.sleep(2)

  print("ATLAS AI:")
  print("antes de compartilhar informações sobre este")
  print("projeto, preciso realizar uma verificação de idade")
  print()

  time.sleep(1)
  print("ATLAS AI:")
  print("essa etapa garante que o acesso ao conteudo esteja")
  print("de acordo com as regras do projeto, definidas pelo")
  print("meu desenvolvedor")

  idade = int(input("digite sua idade: "))

  if idade >=18:
   print("ATLAS AI:")
   print("verificação concluida")
   print()

   time.sleep(1)

   print("carregando informações")
   print()

   time.sleep(2)

   print("você é maior de idade")
   print("carregando informações do projeto ATLAS AI")
   print()

   time.sleep(2)

   print("ATLAS AI:")
   print("seja bem-vindo ao projeto ATLAS AI.")
   print("O projeto ATLAS ainda esta em desenvolvimento mas agradecemos sua visita")
   print("um dia este programa ajudará empresas a analisar seus dados.")
   print()

   input("precione enter para sair...")
  else:
    print("ATLAS AI:")
    print("verificação concluida")
    print("carregando informações")
    print()

    time.sleep(2)

    print("ATLAS AI:")
    print("você e menor de idade")
    print()

    time.sleep(1)
    
    print("no momento esta seção está disponivel apenas")
    print("para maiores de idade")
    print()

    print(" continue estudando")
    print("a programação abre muitas portas, vai que um dia você também poça criar uma IA")
    print()
    input("precione enter para sair...")
    


def mostrar_creditos():

  print("ATLAS AI:")
  print("bem-vindo a seção de creditos")
  print()
  print("agradeço por dedicar um momento para conhecer a equipe")
  print("por trás deste projeto")
  print("As informações a seguir apresentam os responsaveis por")
  print("este projeto")

  time.sleep(2)

  print()
  print("desenvolvedor: kauã gabriel")
  print("assistente de desenvolvimento: chatgpt")
  print("auxiliar de desenvolvimento: vinicios gomes")
  print()
  print(" versão: v1.2")
  print()
  input("precione enter para sair...")
  



def encerrar_programa():

  print("ATLAS AI:")
  print("solicitação de encerramento recebida!")

  time.sleep(2)

  print()
  print("foi um prazer conversar com você")
  print("obrigado por utilizar o atlas AI")
  print("espero encontra-lo novamente na proxima seção")
  print("agradecemos sua visita")
  print()
  input("precione enter para sair...")
  

def modo_ia():

   print()
   print("ATLAS AI:")
   print("olá! É um prazer falar com você")
   print()
   print("Em caso de duvida digite /ajuda")
   print("para saber de novidades do ATLAS AI digite /versão")
   print()

   print("como posso ajudar")
   print()

   while True:

      mensagem = input("você: ").lower()

      mensagem = mensagem.replace(".", "")
      mensagem = mensagem.replace(",", "")
      mensagem = mensagem.replace("!", "")
      mensagem = mensagem.replace("?", "")

      mensagem = interpretar_mensagem(mensagem)
      resposta = procurar_respostas(mensagem)
      
      if resposta:

         
         print("ATLAS: ", resposta)    
      else:
         pesquisar_internet(mensagem)
         continue


      if mensagem == "/dev":
          autenticar_desenvolvedor()
          continue

      if mensagem == "/ajuda":
          mostrar_ajuda()
          continue   
       
      if mensagem == "/versão":
          mostrar_versão()
          continue 


      if "cadastro" in mensagem:
         realizar_cadastro()

      elif "projeto" in mensagem:
           mostrar_projeto()

      elif "creditos" in mensagem:
           mostrar_creditos()

      elif "sair" in mensagem:
           encerrar_programa()

      else:
         print()
         print("ATLAS AI: ")
         print("desculpa, ainda não entendi esse comando")
         print("você pode dizer:")
         print()
         print("- cadastro")
         print("- projeto")
         print("- creditos")
         print("- sair")
         print()
         
     
modo_ia()

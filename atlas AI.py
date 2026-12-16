from ddgs import DDGS

import html

import csv

import os

import unicodedata

from collections import defaultdict

from datetime import date, datetime, timedelta

from urllib.parse import quote_plus, urlparse

import re

import requests

import random

import json

with open("json/respostas.json", "r", encoding="utf-8") as arquivo:
 banco = json.load(arquivo)

with open("json/sinonimos.json", "r", encoding="utf-8") as arquivo:
 sinonimo = json.load(arquivo)

with open("json/desenvolvedores.json", "r", encoding="utf-8") as arquivo:
 desenvolvedores = json.load(arquivo)


def procurar_respostas(mensagem):
  texto = _normalizar_texto(mensagem)
  if texto in ("/ajuda", "/versao", "/dev") or any(comando in texto for comando in ("cadastro", "projeto", "creditos", "sair")):
      return " "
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
            menu_desenvolvedor()
            return True

    print("\nAcesso negado.")
    return False


def menu_desenvolvedor():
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
           print("\nATLAS AI V1.5 alpha")
           print("Status: alpha")


       elif opcao == "2":
           print("\nversão v1.5 alpha")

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
    print("- analisar planilha")
    print("- comparar planilhas")
    print("- lucro")
    print("- alerta de estoque")
    print("- ranking")
    print("- promocao")
    print("- previsao")
    print("- contas")
    print("- relatorio")
    print("- clientes")
    print("- respostas")
    print("- planos")
    print("- ativar")
    print("- fluxo de caixa")
    print("- precificação")
    print("- marketing")
    print("- estoque")
    print("- sair")
    print()

    print("sou uma IA de suporte a empresas e PJ: posso ajudar com vendas, planilhas e gestão do negócio")

def mostrar_versão():
    print("versão: 1.5 alpha")
    print()
    print("desenvolvido pela:")
    print("Atlas Development Team")
    print()
    print("novidades:")
    print("-suporte a empresas e PJ") 
    print("-análise de planilha de vendas")
    print("-pesquisa na internet limitada a sites que ajudam empresas")
    print("-orientações de vendas, caixa, estoque e marketing")
    print()
    print("status:")    
    print("Alpha")

def pesquisar_internet(pergunta):
    if not tema_empresarial(pergunta):
        return _recusar_fora_do_negocio()
    print("pesquisando em fontes que ajudam empresas...")
    
    url = "https://pt.wikipedia.org/w/api.php?action=query&list=search&format=json&srsearch=" + quote_plus(pergunta)

    cabecalho = {
        "User-Agent": "ATLAS-AI/1.5 (Atlas Development Team"}
                                                             



    respostas = requests.get(url, headers=cabecalho, timeout=15)


    if respostas.status_code == 200:
        dados = respostas.json()

        resultados = dados.get("query", {}).get("search", [])
        if not resultados:
            print("ATLAS: Não encontrei resultados empresariais para essa pesquisa.")
            return False
        resultado = resultados[0]

        

        texto = resultado["snippet"]
        texto = re.sub(r"<.*?>", "", texto)
        texto = html.unescape(texto)


        print(texto)
    else:
        print("Erro ao conectar.", respostas.status_code)

def pesquisar_web(perguntar):
    texto = _normalizar_texto(perguntar)
    if any(comando in texto for comando in ("responder cliente", "resposta para cliente")) or texto == "respostas":
        print("ATLAS: ", sugerir_resposta_interativo())
        return True
    if texto in ("planos", "plano", "meu plano"):
        print("ATLAS: ", mostrar_planos())
        return True
    if texto == "ativar" or texto.startswith("ativar "):
        if texto.startswith("ativar ") and len(texto.split(maxsplit=1)) > 1:
            chave = texto.split(maxsplit=1)[1].strip().upper()
            plano = CHAVES_PLANOS.get(chave)
            if plano:
                estado = _ler_estado_plano(); estado["plano"] = plano; _salvar_estado_plano(estado)
                print(f"ATLAS: Plano {PLANOS_ATLAS[plano]['nome']} ativado com sucesso.")
            else:
                print("ATLAS: Chave não reconhecida. Confira a chave do seu plano Plus ou Premium.")
        else:
            print("ATLAS: ", ativar_plano_interativo())
        return True
    if any(comando in texto for comando in ("historico de clientes", "analisar clientes")) or texto == "clientes":
        bloqueio = _verificar_acesso("clientes")
        if bloqueio:
            print("ATLAS: ", bloqueio)
            return True
        _registrar_analise()
        print("ATLAS: ", analisar_clientes_interativo())
        return True
    if any(comando in texto for comando in ("gerar relatorio", "relatorio de vendas")) or texto == "relatorio":
        bloqueio = _verificar_acesso("relatorio")
        if bloqueio:
            print("ATLAS: ", bloqueio)
            return True
        _registrar_analise()
        print("ATLAS: ", gerar_relatorio_interativo())
        return True
    if any(comando in texto for comando in ("contas a pagar", "contas a receber")) or texto == "contas":
        bloqueio = _verificar_acesso("contas")
        if bloqueio:
            print("ATLAS: ", bloqueio)
            return True
        _registrar_analise()
        print("ATLAS: ", analisar_contas_interativo())
        return True
    if any(comando in texto for comando in ("previsao de vendas", "prever vendas")) or texto == "previsao":
        bloqueio = _verificar_acesso("previsao")
        if bloqueio:
            print("ATLAS: ", bloqueio)
            return True
        _registrar_analise()
        print("ATLAS: ", prever_vendas_interativo())
        return True
    if any(comando in texto for comando in ("promocao inteligente", "sugerir promocao", "ideia de promocao")) or texto == "promocao":
        bloqueio = _verificar_acesso("analise")
        if bloqueio:
            print("ATLAS: ", bloqueio)
            return True
        _registrar_analise()
        print("ATLAS: ", sugerir_promocao_interativo())
        return True
    if any(comando in texto for comando in ("ranking de produtos", "ranking completo")) or texto == "ranking":
        bloqueio = _verificar_acesso("analise")
        if bloqueio:
            print("ATLAS: ", bloqueio)
            return True
        _registrar_analise()
        print("ATLAS: ", ranking_produtos_interativo())
        return True
    if any(comando in texto for comando in ("alerta de estoque", "analisar estoque", "estoque baixo", "repor estoque")):
        bloqueio = _verificar_acesso("analise")
        if bloqueio:
            print("ATLAS: ", bloqueio)
            return True
        _registrar_analise()
        print("ATLAS: ", analisar_estoque_interativo())
        return True
    if any(comando in texto for comando in ("analisar lucro", "lucro e margem", "margem de lucro")) or texto in ("lucro", "margem"):
        bloqueio = _verificar_acesso("lucro")
        if bloqueio:
            print("ATLAS: ", bloqueio)
            return True
        _registrar_analise()
        print("ATLAS: ", analisar_lucro_interativo())
        return True
    if any(comando in texto for comando in ("comparar planilhas", "comparar meses", "comparar vendas", "comparacao de vendas")):
        bloqueio = _verificar_acesso("analise")
        if bloqueio:
            print("ATLAS: ", bloqueio)
            return True
        _registrar_analise()
        print("ATLAS: ", comparar_planilhas_interativo())
        return True
    if any(comando in texto for comando in ("analisar planilha", "analise de vendas", "item menos vendido", "menos vendido", "planilha de vendas")):
        bloqueio = _verificar_acesso("analise")
        if bloqueio:
            print("ATLAS: ", bloqueio)
            return True
        _registrar_analise()
        print("ATLAS: ", analisar_planilha_interativa())
        return True
    orientacao = orientacao_empresarial(perguntar)
    if orientacao:
        print("ATLAS: ", orientacao)
        return True
    for categoria in banco.values():
        if perguntar in categoria:
            resposta = categoria[perguntar]
            print("ATLAS: ", random.choice(resposta) if isinstance(resposta, list) else resposta)
            return True
    if not tema_empresarial(perguntar):
        return _recusar_fora_do_negocio()
    try:
       resultados = [r for r in DDGS().text(perguntar, max_results=10) if site_empresarial(r.get("href", ""))][:5]

       if not resultados:
           print("ATLAS: Não encontrei resultados em sites que ajudam empresas para essa pesquisa.")
           print("Tente perguntar de outro jeito ou diga 'analisar planilha' para eu olhar seus números.")
           return True

       frases = []
       frases_vistas = set()

       for resultado in resultados:
           descricao = resultado.get("body", "").strip()

           if not descricao:
               continue

           primeira_frase = descricao.split(".")[0].strip()

           if not primeira_frase:
                continue

           chave = primeira_frase.casefold()

           if chave not in frases_vistas:
                frases.append(primeira_frase)
                frases_vistas.add(chave)

           if len(frases) == 3:
                break

       resumo = "".join(frases)

       limite = 600

       if len(resumo) > limite:
          resumo = resumo[:limite].rsplit(" ",1)[0]+ "..."

       print()
       print("ATLAS AI -- RESUMO DA PESQUISA")
       print("-" * 35)

       if resumo:
           print(resumo)
       else:
           print("Não foi possivel montar um resumo.")

       print()
       print("ATLAS AI -- FONTES ENCONTRADAS")
       print("-" * 35)

       for resultado in resultados:
           print("titulo:", resultado.get("title", "Sem titulo"))
           print("descrição:", resultado.get("body", "Sem descrição"))
           print("link:", resultado.get("href", "Sem link"))
           print()
          

       return True

    except Exception as erro:
        print("ATLAS: Não consegui realizar a pesquisa na web agora.")
        print("Mas posso ajudar com seus números: diga 'analisar planilha', 'fluxo de caixa', 'estoque' ou 'marketing'.")
        return True

    return resultados
     



# ============================================================
# ATLAS para empresas e PJ
# Pesquisa limitada a temas e sites que ajudam o negócio.
# ============================================================

TEMAS_EMPRESARIAIS = {
    "empresa", "empresas", "negocio", "negocios", "venda", "vendas", "vender",
    "cliente", "clientes", "produto", "produtos", "item", "itens", "estoque",
    "preco", "precificacao", "lucro", "receita", "faturamento", "caixa",
    "fluxo de caixa", "marketing", "divulgacao", "divulgar", "anuncio",
    "loja", "comercio", "mei", "pj", "cnpj", "imposto", "impostos", "nota fiscal",
    "atendimento", "fornecedor", "fornecedores", "planilha", "relatorio",
    "gestao", "financeiro", "financas", "custo", "custos", "despesa", "despesas",
    "promocao", "desconto", "mercado", "concorrencia", "empreendedor",
    "pequena empresa", "microempresa", "servico", "servicos", "contrato",
    "funcionario", "equipe", "contratacao", "salario", "contabilidade",
}

TEMAS_FORA_DO_NEGOCIO = {
    "fortnite", "jogo", "jogos", "game", "games", "futebol", "anime",
    "filme", "filmes", "serie", "series", "musica", "celebridade",
    "fofoca", "horoscopo", "receita de bolo",
}

SITES_EMPRESARIAIS = (
    "sebrae.com.br", "gov.br", "ibge.gov.br", "bcb.gov.br", "caixa.gov.br",
    "bndes.gov.br", "exame.com", "valor.globo.com", "infomoney.com.br",
    "contabeis.com.br", "jornalcontabil.com.br", "empreendedor.com.br",
    "pequenasempresasgrandesnegocios.globo.com", "administradores.com.br",
    "endeavor.org.br", "fgv.br", "wikipedia.org",
)


def _normalizar_texto(texto):
    texto = unicodedata.normalize("NFKD", str(texto).lower())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", texto).strip()


def tema_empresarial(texto):
    normalizado = _normalizar_texto(texto)
    if any(tema in normalizado for tema in TEMAS_FORA_DO_NEGOCIO):
        return False
    return any(tema in normalizado for tema in TEMAS_EMPRESARIAIS)


def site_empresarial(url):
    dominio = urlparse(url or "").netloc.lower().removeprefix("www.")
    return any(dominio == site or dominio.endswith("." + site) for site in SITES_EMPRESARIAIS)


def _recusar_fora_do_negocio():
    print("ATLAS: Eu sou uma IA de suporte a empresas e PJ.")
    print("Posso ajudar com vendas, planilhas, estoque, precificação,")
    print("fluxo de caixa, marketing, atendimento e gestão do negócio.")
    return True


def orientacao_empresarial(mensagem):
    texto = _normalizar_texto(mensagem)
    if "fluxo de caixa" in texto or "caixa" in texto:
        return ("Para cuidar do fluxo de caixa: registre toda entrada e saída com data, "
                "separe o dinheiro da empresa do pessoal, acompanhe o saldo toda semana "
                "e só faça uma compra grande depois de conferir os pagamentos próximos.")
    if "precific" in texto or "preco" in texto:
        return ("Para precificar: some custo do produto, taxas, frete e impostos, "
                "adicione a margem de lucro que você precisa e compare com o mercado. "
                "Não baixe o preço sem saber se ele ainda cobre todos os custos.")
    if "estoque" in texto:
        return ("Para organizar o estoque: conte o que tem, marque o mínimo de cada item, "
                "acompanhe o que gira rápido e evite deixar dinheiro parado em produto "
                "que quase não vende.")
    if "marketing" in texto or "divulg" in texto or "anuncio" in texto:
        return ("Para divulgar melhor: mostre o benefício principal do produto, use foto ou "
                "vídeo claro, diga o preço e como comprar, e destaque depoimentos de clientes. "
                "Teste uma divulgação por vez para saber o que trouxe venda.")
    if "atendimento" in texto or "cliente" in texto:
        return ("Para melhorar o atendimento: responda rápido, confirme o pedido e o prazo, "
                "avise se atrasar e peça uma avaliação depois da entrega. Cliente bem atendido "
                "volta e indica a empresa.")
    if "mei" in texto or "imposto" in texto or "nota fiscal" in texto or "cnpj" in texto:
        return ("Sobre MEI, CNPJ, impostos e nota fiscal, as regras mudam conforme a atividade "
                "e o faturamento. Eu posso pesquisar em sites oficiais e de apoio a empresas, "
                "mas confirme a decisão final com um contador.")
    if any(frase in texto for frase in ("vendendo mal", "vendendo pouco", "nao ta vendendo", "não tá vendendo", "nao esta vendendo", "nao vende", "vende pouco", "vende mal", "nao vendendo")):
        return ("Consigo descobrir analisando sua planilha de vendas: exporte a planilha e diga "
                "'analisar planilha'. Eu comparo esse item com os outros e aponto se ele está "
                "vendendo pouco. As causas mais comuns são preço alto para o mercado, pouca "
                "divulgação, foto ou descrição fraca, falta de estoque e concorrência mais forte.")
    if "venda" in texto or "vender" in texto:
        return ("Para vender mais: identifique seu item mais vendido e o menos vendido, "
                "divulgue as qualidades do item fraco, monte um combo com o item forte e "
                "acompanhe o resultado na planilha. Se quiser, diga 'analisar planilha'.")
    return None


def _numero(valor):
    if valor is None:
        return 0.0
    if isinstance(valor, (int, float)):
        return float(valor)
    texto = str(valor).strip().replace("R$", "").replace(" ", "")
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    try:
        return float(texto)
    except ValueError:
        return 0.0


def _ler_planilha(caminho):
    extensao = os.path.splitext(caminho)[1].lower()
    if extensao in (".xlsx", ".xlsm"):
        try:
            from openpyxl import load_workbook
        except ImportError:
            raise ValueError("Para ler Excel (.xlsx), instale o pacote openpyxl ou exporte a planilha em CSV.")
        planilha = load_workbook(caminho, read_only=True, data_only=True).active
        linhas = list(planilha.iter_rows(values_only=True))
        if not linhas:
            return []
        cabecalhos = [str(c).strip() if c is not None else "" for c in linhas[0]]
        return [dict(zip(cabecalhos, linha)) for linha in linhas[1:] if any(v is not None for v in linha)]
    with open(caminho, "r", encoding="utf-8-sig", newline="") as arquivo:
        amostra = arquivo.read(4096)
        arquivo.seek(0)
        try:
            dialeto = csv.Sniffer().sniff(amostra, delimiters=";,\t")
        except csv.Error:
            dialeto = csv.excel
        return list(csv.DictReader(arquivo, dialect=dialeto))


def analisar_vendas(registros):
    totais = defaultdict(lambda: {"quantidade": 0.0, "receita": 0.0})
    for registro in registros:
        dados = {_normalizar_texto(chave): valor for chave, valor in registro.items() if chave}
        item = next((dados[c] for c in ("produto", "item", "nome", "descricao", "mercadoria") if dados.get(c)), None)
        if item is None:
            continue
        quantidade = _numero(next((dados[c] for c in ("quantidade", "qtd", "vendas", "unidades", "quantidade vendida") if c in dados), 1))
        if any(c in dados for c in ("receita", "faturamento", "valor total", "total")):
            receita = _numero(next(dados[c] for c in ("receita", "faturamento", "valor total", "total") if c in dados))
        elif any(c in dados for c in ("preco", "valor", "preco unitario", "valor unitario")):
            receita = quantidade * _numero(next(dados[c] for c in ("preco", "valor", "preco unitario", "valor unitario") if c in dados))
        else:
            receita = 0.0
        totais[str(item).strip()]["quantidade"] += quantidade
        totais[str(item).strip()]["receita"] += receita
    if not totais:
        return ("Não encontrei itens na planilha. Confira se ela tem colunas como "
                "produto/item, quantidade/vendas e valor/preço.")
    ordenados = sorted(totais.items(), key=lambda par: par[1]["quantidade"])
    menor_nome, menor = ordenados[0]
    maior_nome, maior = ordenados[-1]
    total_qtd = sum(v["quantidade"] for v in totais.values())
    total_receita = sum(v["receita"] for v in totais.values())
    participacao = (menor["quantidade"] / total_qtd * 100) if total_qtd else 0
    linhas = [
        f"Analisei {len(totais)} item(ns), com {total_qtd:.0f} venda(s) no total.",
        f"O item menos vendido é {menor_nome}, com {menor['quantidade']:.0f} venda(s) "
        f"({participacao:.1f}% do total).",
        f"O item mais vendido é {maior_nome}, com {maior['quantidade']:.0f} venda(s).",
    ]
    if total_receita:
        receita_formatada = f"{total_receita:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        linhas.append(f"A receita total da planilha é R$ {receita_formatada}.")
    linhas.append(
        f"Para melhorar as vendas de {menor_nome}: divulgue as qualidades dele, "
        f"coloque ele em destaque, monte um combo com {maior_nome}, revise foto, "
        "descrição, preço e estoque, e acompanhe se as vendas sobem na próxima planilha."
    )
    return " ".join(linhas)



def _totais_por_item(registros):
    totais = defaultdict(lambda: {"quantidade": 0.0, "receita": 0.0})
    for registro in registros:
        dados = {_normalizar_texto(chave): valor for chave, valor in registro.items() if chave}
        item = next((dados[c] for c in ("produto", "item", "nome", "descricao", "mercadoria") if dados.get(c)), None)
        if item is None:
            continue
        quantidade = _numero(next((dados[c] for c in ("quantidade", "qtd", "vendas", "unidades", "quantidade vendida") if c in dados), 1))
        if any(c in dados for c in ("receita", "faturamento", "valor total", "total")):
            receita = _numero(next(dados[c] for c in ("receita", "faturamento", "valor total", "total") if c in dados))
        elif any(c in dados for c in ("preco", "valor", "preco unitario", "valor unitario")):
            receita = quantidade * _numero(next(dados[c] for c in ("preco", "valor", "preco unitario", "valor unitario") if c in dados))
        else:
            receita = 0.0
        totais[str(item).strip()]["quantidade"] += quantidade
        totais[str(item).strip()]["receita"] += receita
    return dict(totais)


def _variacao(antes, depois):
    if antes == 0:
        return "novo" if depois else "0%"
    return f"{(depois - antes) / antes * 100:+.1f}%"


def comparar_vendas(registros_antes, registros_depois):
    antes = _totais_por_item(registros_antes)
    depois = _totais_por_item(registros_depois)
    if not antes or not depois:
        return "Não encontrei itens em uma das planilhas. Confira as colunas produto/item, quantidade/vendas e valor/preço."
    itens = sorted(set(antes) | set(depois))
    linhas = ["Comparando os dois meses:"]
    for item in itens:
        q_antes = antes.get(item, {}).get("quantidade", 0)
        q_depois = depois.get(item, {}).get("quantidade", 0)
        linhas.append(f"- {item}: {q_antes:.0f} -> {q_depois:.0f} venda(s) ({_variacao(q_antes, q_depois)})")
    total_antes = sum(v["quantidade"] for v in antes.values())
    total_depois = sum(v["quantidade"] for v in depois.values())
    receita_antes = sum(v["receita"] for v in antes.values())
    receita_depois = sum(v["receita"] for v in depois.values())
    linhas.append(f"Total de vendas: {total_antes:.0f} -> {total_depois:.0f} ({_variacao(total_antes, total_depois)}).")
    if receita_antes or receita_depois:
        fmt = lambda v: f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        linhas.append(f"Receita: R$ {fmt(receita_antes)} -> R$ {fmt(receita_depois)} ({_variacao(receita_antes, receita_depois)}).")
    quedas = [i for i in itens if depois.get(i, {}).get("quantidade", 0) < antes.get(i, {}).get("quantidade", 0)]
    if quedas:
        pior = min(quedas, key=lambda i: depois.get(i, {}).get("quantidade", 0) - antes.get(i, {}).get("quantidade", 0))
        linhas.append(f"Quem mais precisa de atenção é {pior}: divulgue as qualidades dele, revise preço, foto, descrição e estoque, e monte um combo com um item que cresceu.")
    else:
        linhas.append("Nenhum item caiu de um mês para o outro. Continue divulgando o que está crescendo.")
    return "\n".join(linhas)


def comparar_planilhas_interativo():
    caminho_antes = input("ATLAS: Envie o caminho da planilha do mês anterior: ").strip().strip('"').strip("'")
    caminho_depois = input("ATLAS: Agora envie o caminho da planilha do mês atual: ").strip().strip('"').strip("'")
    for caminho in (caminho_antes, caminho_depois):
        if not caminho or not os.path.exists(caminho):
            return "Não encontrei um dos arquivos. Confira os caminhos das planilhas e tente de novo dizendo 'comparar planilhas'."
    try:
        return comparar_vendas(_ler_planilha(caminho_antes), _ler_planilha(caminho_depois))
    except Exception as erro:
        return f"Não consegui ler uma das planilhas. Detalhes: {erro}"



def analisar_lucro(registros):
    totais = defaultdict(lambda: {"quantidade": 0.0, "receita": 0.0, "custo": 0.0, "tem_custo": False})
    for registro in registros:
        dados = {_normalizar_texto(chave): valor for chave, valor in registro.items() if chave}
        item = next((dados[c] for c in ("produto", "item", "nome", "descricao", "mercadoria") if dados.get(c)), None)
        if item is None:
            continue
        quantidade = _numero(next((dados[c] for c in ("quantidade", "qtd", "vendas", "unidades", "quantidade vendida") if c in dados), 1))
        if any(c in dados for c in ("receita", "faturamento", "valor total", "total")):
            receita = _numero(next(dados[c] for c in ("receita", "faturamento", "valor total", "total") if c in dados))
        elif any(c in dados for c in ("preco", "valor", "preco unitario", "valor unitario")):
            receita = quantidade * _numero(next(dados[c] for c in ("preco", "valor", "preco unitario", "valor unitario") if c in dados))
        else:
            receita = 0.0
        custo = 0.0
        tem_custo = any(c in dados for c in ("custo", "custo unitario", "custo total", "preco de custo"))
        if tem_custo:
            valor_custo = _numero(next(dados[c] for c in ("custo", "custo unitario", "custo total", "preco de custo") if c in dados))
            custo = valor_custo if "custo total" in dados else quantidade * valor_custo
        dados_item = totais[str(item).strip()]
        dados_item["quantidade"] += quantidade
        dados_item["receita"] += receita
        dados_item["custo"] += custo
        dados_item["tem_custo"] = dados_item["tem_custo"] or tem_custo
    if not totais:
        return "Não encontrei itens na planilha. Confira as colunas produto/item, quantidade/vendas, valor/preço e custo."
    if not any(v["tem_custo"] for v in totais.values()):
        return ("Para calcular lucro e margem, sua planilha precisa de uma coluna de custo por item, "
                "por exemplo: produto;quantidade;valor;custo. Adicione o custo e tente de novo dizendo 'lucro'.")
    fmt = lambda v: f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    linhas = ["Lucro e margem por item:"]
    for item, v in sorted(totais.items(), key=lambda par: par[1]["receita"] - par[1]["custo"], reverse=True):
        lucro = v["receita"] - v["custo"]
        margem = (lucro / v["receita"] * 100) if v["receita"] else 0
        linhas.append(f"- {item}: receita R$ {fmt(v['receita'])}, custo R$ {fmt(v['custo'])}, lucro R$ {fmt(lucro)} (margem de {margem:.1f}%)")
    receita_total = sum(v["receita"] for v in totais.values())
    custo_total = sum(v["custo"] for v in totais.values())
    lucro_total = receita_total - custo_total
    margem_total = (lucro_total / receita_total * 100) if receita_total else 0
    linhas.append(f"Total: receita R$ {fmt(receita_total)}, custo R$ {fmt(custo_total)}, lucro R$ {fmt(lucro_total)} (margem de {margem_total:.1f}%).")
    pior = min(totais.items(), key=lambda par: ((par[1]["receita"] - par[1]["custo"]) / par[1]["receita"]) if par[1]["receita"] else 0)
    linhas.append(f"A menor margem é de {pior[0]}. Vale revisar o custo com fornecedor, o preço de venda e os descontos desse item.")
    return "\n".join(linhas)


def analisar_lucro_interativo():
    caminho = input("ATLAS: Envie o caminho da planilha com produto, quantidade, valor e custo: ").strip().strip('"').strip("'")
    if not caminho or not os.path.exists(caminho):
        return "Não encontrei esse arquivo. Confira o caminho da planilha e tente de novo dizendo 'lucro'."
    try:
        return analisar_lucro(_ler_planilha(caminho))
    except Exception as erro:
        return f"Não consegui ler essa planilha. Detalhes: {erro}"



def analisar_estoque(registros):
    alertas = []
    ok = []
    encontrou = False
    for registro in registros:
        dados = {_normalizar_texto(chave): valor for chave, valor in registro.items() if chave}
        item = next((dados[c] for c in ("produto", "item", "nome", "descricao", "mercadoria") if dados.get(c)), None)
        if item is None:
            continue
        encontrou = True
        estoque = _numero(next((dados[c] for c in ("estoque", "estoque atual", "quantidade em estoque", "saldo") if c in dados), 0))
        minimo = _numero(next((dados[c] for c in ("estoque minimo", "minimo", "estoque ideal") if c in dados), 0))
        vendas = _numero(next((dados[c] for c in ("vendas", "quantidade vendida", "vendas no mes") if c in dados), 0))
        nome = str(item).strip()
        if estoque <= 0:
            alertas.append(f"🔴 {nome}: estoque zerado. Reponha urgente, você está perdendo venda.")
        elif minimo and estoque < minimo:
            falta = minimo * 2 - estoque
            alertas.append(f"🟠 {nome}: só {estoque:.0f} em estoque, abaixo do mínimo de {minimo:.0f}. Sugiro repor pelo menos {falta:.0f} unidade(s).")
        elif minimo and estoque <= minimo * 1.5:
            alertas.append(f"🟡 {nome}: {estoque:.0f} em estoque, perto do mínimo de {minimo:.0f}. Fique de olho e prepare a reposição.")
        elif vendas and estoque > vendas * 3:
            alertas.append(f"🔵 {nome}: {estoque:.0f} em estoque para {vendas:.0f} venda(s). Produto parado, dinheiro preso: vale promoção ou combo para girar.")
        else:
            ok.append(nome)
    if not encontrou:
        return "Não encontrei itens na planilha. Confira as colunas produto/item, estoque, estoque minimo e vendas."
    linhas = ["Alerta de estoque:"]
    linhas.extend(alertas if alertas else ["Nenhum alerta. Todos os itens estão com estoque saudável."])
    if ok:
        linhas.append("Sem alerta: " + ", ".join(ok) + ".")
    return "\n".join(linhas)


def analisar_estoque_interativo():
    caminho = input("ATLAS: Envie o caminho da planilha de estoque: ").strip().strip('"').strip("'")
    if not caminho or not os.path.exists(caminho):
        return "Não encontrei esse arquivo. Confira o caminho da planilha e tente de novo dizendo 'alerta de estoque'."
    try:
        return analisar_estoque(_ler_planilha(caminho))
    except Exception as erro:
        return f"Não consegui ler essa planilha. Detalhes: {erro}"



def ranking_produtos(registros):
    totais = _totais_por_item(registros)
    if not totais:
        return "Não encontrei itens na planilha. Confira as colunas produto/item, quantidade/vendas e valor/preço."
    ordenados = sorted(totais.items(), key=lambda par: par[1]["quantidade"], reverse=True)
    total_qtd = sum(v["quantidade"] for v in totais.values())
    total_receita = sum(v["receita"] for v in totais.values())
    fmt = lambda v: f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    def linha(posicao, item, v):
        participacao = (v["receita"] / total_receita * 100) if total_receita else 0
        return f"{posicao}. {item}: {v['quantidade']:.0f} venda(s), receita R$ {fmt(v['receita'])} ({participacao:.1f}% da receita)"
    linhas = [f"Ranking de produtos ({len(ordenados)} itens, {total_qtd:.0f} vendas, receita de R$ {fmt(total_receita)}):", "", "🏆 Mais vendidos:"]
    linhas.extend(linha(i + 1, item, v) for i, (item, v) in enumerate(ordenados[:5]))
    linhas.append("")
    linhas.append("📉 Menos vendidos:")
    piores = list(reversed(ordenados[-5:]))
    linhas.extend(linha(len(ordenados) - i, item, v) for i, (item, v) in enumerate(piores))
    linhas.append("")
    linhas.append(f"O campeão é {ordenados[0][0]}. Quem mais precisa de atenção é {ordenados[-1][0]}: divulgue as qualidades dele e monte um combo com {ordenados[0][0]}.")
    return "\n".join(linhas)


def ranking_produtos_interativo():
    caminho = input("ATLAS: Envie o caminho da planilha de vendas: ").strip().strip('"').strip("'")
    if not caminho or not os.path.exists(caminho):
        return "Não encontrei esse arquivo. Confira o caminho da planilha e tente de novo dizendo 'ranking'."
    try:
        return ranking_produtos(_ler_planilha(caminho))
    except Exception as erro:
        return f"Não consegui ler essa planilha. Detalhes: {erro}"



def sugerir_promocao(registros):
    totais = _totais_por_item(registros)
    if len(totais) < 2:
        return "Preciso de pelo menos 2 itens na planilha para montar uma promoção inteligente."
    ordenados = sorted(totais.items(), key=lambda par: par[1]["quantidade"])
    fraco_nome, fraco = ordenados[0]
    forte_nome, forte = ordenados[-1]
    preco_fraco = (fraco["receita"] / fraco["quantidade"]) if fraco["quantidade"] else 0
    preco_forte = (forte["receita"] / forte["quantidade"]) if forte["quantidade"] else 0
    fmt = lambda v: f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    linhas = [
        "Promoção inteligente sugerida:",
        f"Item fraco: {fraco_nome} ({fraco['quantidade']:.0f} vendas, R$ {fmt(preco_fraco)}).",
        f"Item forte: {forte_nome} ({forte['quantidade']:.0f} vendas, R$ {fmt(preco_forte)}).",
        "",
        f"1. Combo {forte_nome} + {fraco_nome}: de R$ {fmt(preco_forte + preco_fraco)} por R$ {fmt(preco_forte + preco_fraco * 0.8)}, com 20% de desconto só no {fraco_nome}.",
        f"2. Destaque na loja e nas redes: coloque o {fraco_nome} ao lado de {forte_nome}, mostrando a qualidade principal dele.",
        f"3. Teste por 7 dias e compare com a semana anterior usando o comando 'comparar planilhas'.",
        "",
        "Não baixe o preço de tudo de uma vez: o desconto fica só no item fraco dentro do combo, e o item forte continua com o preço cheio.",
    ]
    return "\n".join(linhas)


def sugerir_promocao_interativo():
    caminho = input("ATLAS: Envie o caminho da planilha de vendas: ").strip().strip('"').strip("'")
    if not caminho or not os.path.exists(caminho):
        return "Não encontrei esse arquivo. Confira o caminho da planilha e tente de novo dizendo 'promocao'."
    try:
        return sugerir_promocao(_ler_planilha(caminho))
    except Exception as erro:
        return f"Não consegui ler essa planilha. Detalhes: {erro}"



def _prever_proximo(valores):
    n = len(valores)
    media_x = (n - 1) / 2
    media_y = sum(valores) / n
    denominador = sum((x - media_x) ** 2 for x in range(n))
    inclinacao = sum((x - media_x) * (y - media_y) for x, y in enumerate(valores)) / denominador if denominador else 0
    return max(0.0, media_y + inclinacao * (n - media_x)), inclinacao


def prever_vendas(registros):
    meses = []
    vendas = []
    receitas = []
    for registro in registros:
        dados = {_normalizar_texto(chave): valor for chave, valor in registro.items() if chave}
        if not any(c in dados for c in ("mes", "periodo", "data")):
            continue
        meses.append(str(next(dados[c] for c in ("mes", "periodo", "data") if c in dados)))
        vendas.append(_numero(next((dados[c] for c in ("vendas", "quantidade", "quantidade vendida") if c in dados), 0)))
        receitas.append(_numero(next((dados[c] for c in ("receita", "faturamento", "valor", "total") if c in dados), 0)))
    if len(vendas) < 3:
        return ("Para prever as vendas, preciso de uma planilha com pelo menos 3 meses de histórico, "
                "por exemplo: mes;vendas;receita. Quanto mais meses, melhor a previsão.")
    previsao_vendas, tendencia = _prever_proximo(vendas)
    fmt = lambda v: f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    linhas = [
        f"Previsão de vendas com base em {len(vendas)} meses ({meses[0]} a {meses[-1]}):",
        f"- Último mês: {vendas[-1]:.0f} venda(s).",
        f"- Previsão para o próximo mês: cerca de {previsao_vendas:.0f} venda(s).",
    ]
    if any(receitas):
        previsao_receita, _ = _prever_proximo(receitas)
        linhas.append(f"- Receita prevista: cerca de R$ {fmt(previsao_receita)}.")
    if tendencia > 0:
        linhas.append("A tendência é de crescimento. Prepare estoque e atendimento para não perder venda.")
    elif tendencia < 0:
        linhas.append("A tendência é de queda. Vale reforçar divulgação e revisar os itens mais fracos com o comando 'ranking'.")
    else:
        linhas.append("A tendência está estável. Uma promoção inteligente pode ajudar a sair do lugar.")
    linhas.append("É uma estimativa pela tendência dos meses anteriores, não uma garantia.")
    return "\n".join(linhas)


def prever_vendas_interativo():
    caminho = input("ATLAS: Envie o caminho da planilha com o histórico de meses: ").strip().strip('"').strip("'")
    if not caminho or not os.path.exists(caminho):
        return "Não encontrei esse arquivo. Confira o caminho da planilha e tente de novo dizendo 'previsao'."
    try:
        return prever_vendas(_ler_planilha(caminho))
    except Exception as erro:
        return f"Não consegui ler essa planilha. Detalhes: {erro}"



def _ler_data(valor):
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    texto = str(valor or "").strip()
    for formato in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(texto, formato).date()
        except ValueError:
            continue
    return None


def analisar_contas(registros):
    hoje = date.today()
    pagar = receber = 0.0
    vencidas = []
    proximas = []
    encontrou = False
    for registro in registros:
        dados = {_normalizar_texto(chave): valor for chave, valor in registro.items() if chave}
        descricao = next((dados[c] for c in ("descricao", "conta", "nome", "cliente", "fornecedor") if dados.get(c)), None)
        if descricao is None:
            continue
        encontrou = True
        tipo = _normalizar_texto(next((dados[c] for c in ("tipo", "natureza") if c in dados), ""))
        status = _normalizar_texto(next((dados[c] for c in ("status", "situacao") if c in dados), "pendente"))
        if status in ("pago", "recebido", "quitado", "baixado"):
            continue
        valor = _numero(next((dados[c] for c in ("valor", "total", "quantia") if c in dados), 0))
        vencimento = _ler_data(next((dados[c] for c in ("vencimento", "data", "prazo") if c in dados), None))
        eh_receber = "receb" in tipo or "entrada" in tipo
        if eh_receber:
            receber += valor
        else:
            pagar += valor
        rotulo = "receber de" if eh_receber else "pagar"
        if vencimento and vencimento < hoje:
            vencidas.append((vencimento, f"🔴 Vencida em {vencimento.strftime('%d/%m/%Y')}: {rotulo} {descricao} — R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")))
        elif vencimento and vencimento <= hoje + timedelta(days=7):
            proximas.append((vencimento, f"🟡 Vence em {vencimento.strftime('%d/%m/%Y')}: {rotulo} {descricao} — R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")))
    if not encontrou:
        return "Não encontrei contas na planilha. Confira as colunas descricao, tipo (pagar/receber), valor, vencimento e status."
    fmt = lambda v: f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    saldo = receber - pagar
    linhas = [
        "Contas a pagar e receber:",
        f"- A receber: R$ {fmt(receber)}",
        f"- A pagar: R$ {fmt(pagar)}",
        f"- Saldo previsto: R$ {fmt(saldo)}",
    ]
    if vencidas:
        linhas.append("")
        linhas.extend(texto for _, texto in sorted(vencidas))
    if proximas:
        linhas.append("")
        linhas.append("Vencendo nos próximos 7 dias:")
        linhas.extend(texto for _, texto in sorted(proximas))
    if saldo < 0:
        linhas.append("")
        linhas.append("Atenção: o saldo previsto está negativo. Priorize cobrar quem está devendo e renegociar os vencimentos mais próximos.")
    return "\n".join(linhas)


def analisar_contas_interativo():
    caminho = input("ATLAS: Envie o caminho da planilha de contas: ").strip().strip('"').strip("'")
    if not caminho or not os.path.exists(caminho):
        return "Não encontrei esse arquivo. Confira o caminho da planilha e tente de novo dizendo 'contas'."
    try:
        return analisar_contas(_ler_planilha(caminho))
    except Exception as erro:
        return f"Não consegui ler essa planilha. Detalhes: {erro}"



def gerar_relatorio(registros):
    totais = _totais_por_item(registros)
    if not totais:
        return None
    ordenados = sorted(totais.items(), key=lambda par: par[1]["quantidade"], reverse=True)
    total_qtd = sum(v["quantidade"] for v in totais.values())
    total_receita = sum(v["receita"] for v in totais.values())
    fmt = lambda v: f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    linhas = [
        "📊 RELATÓRIO ATLAS AI",
        f"Gerado em {date.today().strftime('%d/%m/%Y')}",
        "",
        f"Itens analisados: {len(ordenados)}",
        f"Vendas no total: {total_qtd:.0f}",
        f"Receita total: R$ {fmt(total_receita)}",
        "",
        "🏆 Mais vendidos:",
    ]
    linhas.extend(f"{i + 1}. {item} — {v['quantidade']:.0f} vendas, R$ {fmt(v['receita'])}" for i, (item, v) in enumerate(ordenados[:5]))
    linhas.append("")
    linhas.append("📉 Menos vendidos:")
    linhas.extend(f"{len(ordenados) - i}. {item} — {v['quantidade']:.0f} vendas, R$ {fmt(v['receita'])}" for i, (item, v) in enumerate(reversed(ordenados[-5:])))
    linhas.append("")
    linhas.append(f"🎯 Foco da semana: melhorar as vendas de {ordenados[-1][0]}, divulgando as qualidades dele e montando um combo com {ordenados[0][0]}.")
    linhas.append("")
    linhas.append("— ATLAS AI, suporte inteligente para empresas e PJ")
    return "\n".join(linhas)


def gerar_relatorio_interativo():
    caminho = input("ATLAS: Envie o caminho da planilha de vendas: ").strip().strip('"').strip("'")
    if not caminho or not os.path.exists(caminho):
        return "Não encontrei esse arquivo. Confira o caminho da planilha e tente de novo dizendo 'relatorio'."
    try:
        relatorio = gerar_relatorio(_ler_planilha(caminho))
    except Exception as erro:
        return f"Não consegui ler essa planilha. Detalhes: {erro}"
    if not relatorio:
        return "Não encontrei itens na planilha. Confira as colunas produto/item, quantidade/vendas e valor/preço."
    nome_arquivo = f"relatorio-atlas-{date.today().strftime('%Y-%m-%d')}.txt"
    with open(nome_arquivo, "w", encoding="utf-8") as arquivo:
        arquivo.write(relatorio)
    return f"Relatório pronto e salvo em {nome_arquivo}, pronto para copiar e compartilhar:\n\n{relatorio}"



def analisar_clientes(registros):
    clientes = {}
    for registro in registros:
        dados = {_normalizar_texto(chave): valor for chave, valor in registro.items() if chave}
        nome = next((dados[c] for c in ("cliente", "nome", "comprador") if dados.get(c)), None)
        if nome is None:
            continue
        nome = str(nome).strip()
        atual = clientes.setdefault(nome, {"compras": 0.0, "total": 0.0, "ultima": None})
        atual["compras"] += _numero(next((dados[c] for c in ("compras", "quantidade de compras", "pedidos") if c in dados), 1))
        atual["total"] += _numero(next((dados[c] for c in ("total gasto", "total", "valor", "gasto") if c in dados), 0))
        ultima = _ler_data(next((dados[c] for c in ("ultima compra", "data da ultima compra", "data") if c in dados), None))
        if ultima and (atual["ultima"] is None or ultima > atual["ultima"]):
            atual["ultima"] = ultima
    if not clientes:
        return "Não encontrei clientes na planilha. Confira as colunas cliente, compras, total gasto e ultima compra."
    fmt = lambda v: f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    ordenados = sorted(clientes.items(), key=lambda par: par[1]["total"], reverse=True)
    linhas = [f"Clientes e histórico de compras ({len(clientes)} clientes):", "", "🏆 Quem mais compra:"]
    linhas.extend(f"{i + 1}. {nome}: {v['compras']:.0f} compra(s), R$ {fmt(v['total'])} no total" for i, (nome, v) in enumerate(ordenados[:5]))
    hoje = date.today()
    sumidos = [(nome, v) for nome, v in clientes.items() if v["ultima"] and (hoje - v["ultima"]).days > 60]
    linhas.append("")
    if sumidos:
        linhas.append("😴 Clientes sumidos há mais de 60 dias:")
        for nome, v in sorted(sumidos, key=lambda par: par[1]["ultima"]):
            dias = (hoje - v["ultima"]).days
            linhas.append(f"- {nome}: última compra há {dias} dias, já gastou R$ {fmt(v['total'])}. Vale mandar uma oferta de volta.")
    else:
        linhas.append("Nenhum cliente sumido há mais de 60 dias. Bom sinal de fidelidade.")
    return "\n".join(linhas)


def analisar_clientes_interativo():
    caminho = input("ATLAS: Envie o caminho da planilha de clientes: ").strip().strip('"').strip("'")
    if not caminho or not os.path.exists(caminho):
        return "Não encontrei esse arquivo. Confira o caminho da planilha e tente de novo dizendo 'clientes'."
    try:
        return analisar_clientes(_ler_planilha(caminho))
    except Exception as erro:
        return f"Não consegui ler essa planilha. Detalhes: {erro}"



RESPOSTAS_CLIENTES = [
    (("preco", "valor", "quanto custa", "quanto e"), "Olá! Obrigado pelo contato 😊 O valor é R$ [preço]. Quer que eu reserve um para você?"),
    (("entrega", "entregam", "frete", "prazo"), "Olá! Entregamos sim 🚚 O prazo é de [prazo] e o frete fica em R$ [frete]. Me passa seu endereço que confirmo certinho."),
    (("desconto", "promocao", "mais barato"), "Olá! Consigo fazer [desconto]% de desconto para pagamento no Pix 😊 Assim sai por R$ [valor final]. Fechamos?"),
    (("pix", "cartao", "pagamento", "parcel"), "Olá! Aceitamos Pix, cartão de crédito e débito 💳 No Pix tem desconto, e no cartão parcelamos em até [parcelas]x."),
    (("troca", "devolver", "devolucao", "defeito"), "Olá! Sinto muito pelo transtorno 🙏 Fazemos a troca em até [dias] dias. Me manda uma foto do produto e seu pedido que já resolvo para você."),
    (("horario", "aberto", "funcionamento", "abre"), "Olá! Funcionamos de [dias], das [horário inicial] às [horário final] 😊 Posso ajudar em mais alguma coisa?"),
    (("estoque", "tem disponivel", "disponivel", "ainda tem"), "Olá! Temos disponível sim ✅ Quer que eu separe um para você? É só confirmar o tamanho/modelo."),
    (("endereco", "onde fica", "localizacao"), "Olá! Estamos em [endereço] 📍 Quer que eu te mande a localização?"),
]


def sugerir_resposta(pergunta):
    texto = _normalizar_texto(pergunta)
    for palavras, resposta in RESPOSTAS_CLIENTES:
        if any(palavra in texto for palavra in palavras):
            return "Resposta pronta para copiar e enviar:\n\n" + resposta + "\n\nTroque os trechos entre [colchetes] pelos dados da sua empresa."
    return ("Resposta pronta para copiar e enviar:\n\n"
            "Olá! Obrigado pelo contato 😊 Já vou verificar isso para você e te respondo em instantes.\n\n"
            "Se quiser, cole outra pergunta do cliente dizendo 'respostas' de novo.")


def sugerir_resposta_interativo():
    pergunta = input("ATLAS: Cole a pergunta do cliente: ").strip()
    if not pergunta:
        return "Não recebi a pergunta. Tente de novo dizendo 'respostas' e cole a mensagem do cliente."
    return sugerir_resposta(pergunta)



PLANOS_ATLAS = {
    "gratis": {"nome": "ATLAS Grátis", "preco": "R$ 0", "limite_analises": 15},
    "plus": {"nome": "ATLAS Plus", "preco": "R$ 19,90/mês", "limite_analises": None},
    "premium": {"nome": "ATLAS Premium", "preco": "R$ 49,90/mês", "limite_analises": None},
}
COMANDOS_PLUS = {"lucro", "relatorio", "previsao"}
COMANDOS_PREMIUM = {"contas", "clientes"}
CHAVES_PLANOS = {
    "ATLAS-PLUS-2026": "plus",
    "ATLAS-PREMIUM-2026": "premium",
}
ARQUIVO_PLANO = "atlas-plano.json"


def _ler_estado_plano():
    try:
        with open(ARQUIVO_PLANO, encoding="utf-8") as arquivo:
            estado = json.load(arquivo)
    except Exception:
        estado = {}
    mes_atual = date.today().strftime("%Y-%m")
    if estado.get("mes") != mes_atual:
        estado = {"plano": estado.get("plano", "gratis"), "mes": mes_atual, "analises": 0}
    if estado.get("plano") not in PLANOS_ATLAS:
        estado["plano"] = "gratis"
    return estado


def _salvar_estado_plano(estado):
    try:
        with open(ARQUIVO_PLANO, "w", encoding="utf-8") as arquivo:
            json.dump(estado, arquivo, ensure_ascii=False, indent=2)
    except Exception:
        pass


def plano_atual():
    return _ler_estado_plano()["plano"]


def mostrar_planos():
    estado = _ler_estado_plano()
    atual = PLANOS_ATLAS[estado["plano"]]["nome"]
    return f"""Planos do ATLAS AI (seu plano atual: {atual})

ATLAS Grátis — R$ 0
- Analisar planilha, comparar meses, ranking, promoção, alerta de estoque e respostas
- Orientações de negócio
- Até 15 análises por mês (você usou {estado.get('analises', 0)} neste mês)

ATLAS Plus — R$ 19,90/mês ou R$ 199/ano
- Tudo do Grátis, sem limite de análises
- Lucro e margem por item
- Relatório pronto para compartilhar
- Previsão de vendas

ATLAS Premium — R$ 49,90/mês ou R$ 499/ano
- Tudo do Plus
- Contas a pagar e receber
- Clientes, histórico de compras e cliente sumido
- Suporte prioritário e funções novas antes de todo mundo

Para ativar um plano pago, digite: ativar SUA-CHAVE"""


def ativar_plano_interativo():
    chave = input("ATLAS: Envie sua chave de ativação: ").strip().upper()
    plano = CHAVES_PLANOS.get(chave)
    if not plano:
        return "Chave não reconhecida. Confira a chave do seu plano Plus ou Premium e tente de novo."
    estado = _ler_estado_plano()
    estado["plano"] = plano
    _salvar_estado_plano(estado)
    return f"Plano {PLANOS_ATLAS[plano]['nome']} ativado com sucesso. Aproveite todas as funções do seu plano."


def _registrar_analise():
    estado = _ler_estado_plano()
    estado["analises"] = int(estado.get("analises", 0)) + 1
    _salvar_estado_plano(estado)


def _verificar_acesso(comando):
    plano = plano_atual()
    if comando in COMANDOS_PREMIUM and plano != "premium":
        return ("Essa função é do ATLAS Premium (R$ 49,90/mês): contas, clientes, histórico de compras e cliente sumido.\n"
                "Digite 'planos' para ver os planos ou 'ativar' se você já tem uma chave Premium.")
    if comando in COMANDOS_PLUS and plano == "gratis":
        return ("Essa função é do ATLAS Plus (R$ 19,90/mês): lucro e margem, relatório e previsão de vendas, sem limite de análises.\n"
                "Digite 'planos' para ver os planos ou 'ativar' se você já tem uma chave Plus.")
    estado = _ler_estado_plano()
    limite = PLANOS_ATLAS[plano]["limite_analises"]
    if limite is not None and int(estado.get("analises", 0)) >= limite:
        return ("Você atingiu o limite de 15 análises do plano Grátis neste mês.\n"
                "No ATLAS Plus e no Premium as análises são ilimitadas. Digite 'planos' para conhecer.")
    return None


def analisar_planilha_interativa():
    caminho = input("ATLAS: Envie o caminho da planilha CSV ou Excel exportada: ").strip().strip('"').strip("'")
    if not caminho or not os.path.exists(caminho):
        return "Não encontrei esse arquivo. Confira o caminho da planilha e tente de novo dizendo 'analisar planilha'."
    try:
        return analisar_vendas(_ler_planilha(caminho))
    except Exception as erro:
        return f"Não consegui ler essa planilha. Detalhes: {erro}"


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
         pesquisou = pesquisar_web(mensagem)

         if pesquisou:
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

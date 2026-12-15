<p align="center">
  <img src="assets/atlas-logo.svg" alt="Logo oficial do ATLAS AI" width="180">
</p>

<p align="center">
  <img src="assets/atlas-banner.svg" alt="ATLAS AI — Suporte inteligente para empresas e PJ" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/vers%C3%A3o-1.5%20alpha-0ea5e9?style=flat-square" alt="Versão 1.5 alpha">
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3">
  <img src="https://img.shields.io/badge/foco-empresas%20e%20PJ-0284c7?style=flat-square" alt="Foco em empresas e PJ">
  <a href="licenca/LICENSE"><img src="https://img.shields.io/badge/licen%C3%A7a-n%C3%A3o%20comercial-334155?style=flat-square" alt="Licença não comercial"></a>
</p>

<p align="center"><b>A IA que ajuda sua empresa a entender os números e vender melhor.</b></p>

<p align="center">
  <a href="https://atlas-development-team.github.io/ATLAS-AI/site/">
    <img src="https://img.shields.io/badge/%F0%9F%9A%80%20ABRIR%20O%20ATLAS%20AI%20AGORA-clique%20aqui-0284c7?style=for-the-badge" alt="Abrir o ATLAS AI agora">
  </a>
</p>

> [!TIP]
> **Teste o ATLAS direto no navegador, sem instalar nada:**  
> 👉 **[https://atlas-development-team.github.io/ATLAS-AI/site/](https://atlas-development-team.github.io/ATLAS-AI/site/)**  
> Crie sua conta, envie uma planilha e descubra o item que precisa de atenção.

> [!WARNING]
> **SITE EM BETA:** o ATLAS ainda está em testes e está sujeito a bugs e falhas.  
> Encontrou um problema? Reporte para **[suporteatlasdevs@gmail.com](mailto:suporteatlasdevs@gmail.com)**.


<p align="center">
  Analise planilhas, descubra o item menos vendido e receba orientações práticas para o negócio.
</p>

---

## O que o ATLAS faz

| Recurso | Como ajuda sua empresa |
| --- | --- |
| **Análise de planilha** | Lê planilhas CSV ou Excel exportadas, soma as vendas por item e calcula a receita |
| **Item menos vendido** | Identifica o produto ou serviço mais fraco e sugere como melhorar as vendas dele |
| **Item mais vendido** | Mostra o campeão de vendas para montar combos e campanhas |
| **Gestão do negócio** | Orienta sobre fluxo de caixa, precificação, estoque, marketing e atendimento |
| **Pesquisa focada** | Pesquisa na internet somente temas e sites que ajudam empresas e PJ |
| **Conversa simples** | Responde em linguagem direta, sem complicar para quem está tocando o negócio |

## Exemplo

```text
você: analisar planilha
ATLAS: Envie o caminho da planilha CSV ou Excel exportada: vendas.csv
ATLAS: Analisei 3 item(ns), com 1870 venda(s) no total.
       O item menos vendido é item 3, com 320 venda(s) (17.1% do total).
       O item mais vendido é item 1, com 900 venda(s).
       A receita total da planilha é R$ 26.800,00.
       Para melhorar as vendas de item 3: divulgue as qualidades dele,
       coloque ele em destaque, monte um combo com item 1, revise foto,
       descrição, preço e estoque, e acompanhe se as vendas sobem
       na próxima planilha.
```

## Versão visual

O ATLAS também tem um visual de site, estilo chat, na pasta [`site/`](site/). Para testar, abra o arquivo `site/index.html` no navegador e toque no botão **+** para enviar uma planilha CSV ou Excel.

## Como rodar

```bash
pip install -r txt/requirements.txt
python "atlas AI.py"
```

## Comandos principais

| Comando | Para que serve |
| --- | --- |
| `analisar planilha` | Analisa uma planilha de vendas CSV ou Excel |
| `comparar planilhas` | Compara dois meses de vendas e mostra o que subiu ou caiu |
| `lucro` | Calcula lucro e margem por item usando a coluna de custo |
| `alerta de estoque` | Avisa item zerado, abaixo do mínimo ou parado |
| `ranking` | Mostra os mais e menos vendidos e a participação na receita |
| `promocao` | Sugere combo do item fraco com o item forte |
| `previsao` | Estima as vendas do próximo mês pelo histórico |
| `contas` | Resume contas a pagar e receber, vencidas e próximas |
| `relatorio` | Gera relatório pronto para copiar e compartilhar |
| `clientes` | Mostra quem mais compra e quem sumiu |
| `respostas` | Sugere resposta pronta para a pergunta do cliente |
| `fluxo de caixa` | Orientações para organizar entradas e saídas |
| `precificação` | Ajuda a formar preço sem perder margem |
| `marketing` | Ideias práticas para divulgar produtos e serviços |
| `estoque` | Orientações para não deixar dinheiro parado |
| `/ajuda` | Lista os comandos públicos |
| `/versão` | Mostra a versão e as novidades |
| `cadastro` | Inicia o cadastro no ATLAS |
| `projeto` | Apresenta o projeto ATLAS AI |
| `creditos` | Mostra a equipe por trás do projeto |
| `sair` | Encerra a conversa |

## Formato da planilha

Exporte a planilha em **CSV** ou **Excel (.xlsx)** com colunas como:

```csv
produto;quantidade;valor
camiseta;1240;49,90
calça jeans;860;129,90
boné;95;39,90
```

Também são aceitos nomes como `item`, `vendas`, `preço`, `receita` e `faturamento`. Planilhas com uma linha para cada venda também funcionam: o ATLAS soma os itens repetidos.

## Pesquisa com foco em empresas

A pesquisa na internet do ATLAS é limitada a temas e sites que ajudam empresas e PJ, como Sebrae, gov.br, IBGE, Banco Central e veículos de negócios. Perguntas fora do negócio não são pesquisadas.

## Estrutura do projeto

```text
ATLAS-AI/
├── atlas AI.py                          # código principal, versão 1.5 com DuckDuckGo
├── README.md                            # apresentação do projeto
├── json/
│   ├── respostas.json                   # respostas da conversa
│   ├── sinonimos.json                   # formas diferentes de pedir a mesma coisa
│   └── desenvolvedores.json             # equipe de desenvolvimento
├── txt/
│   └── requirements.txt                 # dependências
├── licenca/
│   └── LICENSE                          # licença do projeto
├── versao-antiga/
│   └── main.py                          # versão anterior
├── site/
│   └── index.html        # visual do ATLAS, estilo chat
└── assets/
    └── atlas-banner.svg                 # identidade visual do projeto
```

## Equipe

Desenvolvido pela **Atlas Development Team (ADT)**.

## Licença

Uso pessoal, educacional e não comercial, conforme a [licença do projeto](licenca/LICENSE).

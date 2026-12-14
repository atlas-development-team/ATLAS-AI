# ATLAS-AI
Assistente virtual desenvolvido pela Atlas Development Team (ADT)

O ATLAS é uma IA de suporte a empresas e PJ. Ele ajuda com vendas, análise de planilhas, fluxo de caixa, estoque, precificação, marketing, atendimento e gestão do negócio.

## Comandos principais
- `analisar planilha` — lê uma planilha CSV ou Excel exportada, identifica o item menos vendido e o mais vendido e sugere como melhorar as vendas.
- `fluxo de caixa`, `precificação`, `marketing`, `estoque` — orientações práticas para o negócio.
- `/ajuda` e `/versão` — comandos públicos.
- `cadastro`, `projeto`, `creditos` e `sair` — comandos já existentes.

A pesquisa na internet é limitada a temas e sites que ajudam empresas. Perguntas fora do negócio, como jogos, não são pesquisadas.

## Planilha de vendas
Exporte em CSV ou Excel com colunas como `produto` (ou `item`), `quantidade` (ou `vendas`) e `valor`/`preço` ou `receita`/`faturamento`.

## Instalação
```bash
pip install -r requirements.txt
```

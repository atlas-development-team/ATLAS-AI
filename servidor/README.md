# Pagamentos do ATLAS AI

Estrutura para o cliente pagar com Google Pay/cartão e o plano liberar automaticamente.

## Como funciona

1. Cliente cria conta no site do ATLAS.
2. Cliente toca em **Assinar Plus** ou **Assinar Premium**.
3. O servidor cria um checkout na Stripe.
4. Cliente paga com Google Pay ou cartão no checkout da Stripe.
5. A Stripe avisa o servidor pelo webhook.
6. O servidor ativa o plano na conta do cliente.

## O que Kauã precisa criar

1. Conta gratuita na Stripe: https://dashboard.stripe.com/register
2. Completar os dados de recebimento da Stripe.
3. Copiar a chave secreta de teste e depois a de produção.
4. Criar um webhook na Stripe apontando para:
   `https://SEU-SERVIDOR/api/stripe/webhook`
5. Copiar o segredo do webhook.

Nunca envie chave secreta da Stripe por WhatsApp/chat. Ela fica só no servidor.

## Rodar localmente para testar

```bash
cd servidor
STRIPE_SECRET_KEY=sk_test_... \
STRIPE_WEBHOOK_SECRET=whsec_... \
ATLAS_SITE_URL=http://localhost:8000 \
python3 atlas_pagamentos.py
```

O servidor sobe em `http://localhost:8787`.

## Variáveis do servidor

- `STRIPE_SECRET_KEY`: chave secreta da Stripe.
- `STRIPE_WEBHOOK_SECRET`: segredo do webhook.
- `ATLAS_SITE_URL`: endereço público do site.
- `PORT`: porta do servidor.
- `ATLAS_DB`: caminho do banco de contas.

## Publicar

O site pode continuar no GitHub Pages. O servidor precisa ficar em um serviço que rode Python, por exemplo Render, Railway, Fly.io ou uma VPS. Para começar, um plano gratuito/barato resolve.

Depois de publicar o servidor, configure no navegador/site o endereço dele em `atlasApiUrl` ou altere o padrão no `site/index.html`.

## Planos

- Plus: R$ 19,90/mês
- Premium: R$ 49,90/mês

A Stripe desconta a taxa de cada venda. Sem venda, sem mensalidade da Stripe.

## Login com Google

O ATLAS pede somente **e-mail e foto de perfil**. Não pede senha do Google, contatos, arquivos nem outras permissões.

Para ativar:

1. Abra o Google Cloud Console e crie um projeto chamado ATLAS AI.
2. Vá em **APIs e serviços → Tela de consentimento OAuth**.
3. Escolha **Externo**, coloque nome do app, e-mail de suporte e salve.
4. Em escopos, mantenha somente `openid`, `email` e `profile`.
5. Vá em **Credenciais → Criar credenciais → ID do cliente OAuth**.
6. Tipo: **Aplicativo da Web**.
7. Em **Origens JavaScript autorizadas**, adicione o endereço do site, por exemplo `https://atlasai.com.br` e, para teste local, `http://localhost:8000`.
8. Copie o **Client ID**. Ele não é segredo e vai no site/servidor como `GOOGLE_CLIENT_ID`.

Variável no servidor:

```bash
GOOGLE_CLIENT_ID=seu-client-id.apps.googleusercontent.com
```

No site, enquanto o domínio final não estiver pronto, o Client ID pode ser salvo no navegador com a chave `atlasGoogleClientId`. Depois ele deve ficar fixo no código do site.

# Lojinha

Marketplace de roupas desenvolvido com Django. O projeto oferece catálogo de
produtos, categorias, lojas de vendedores, páginas institucionais e gestão de
produtos pelo Django Admin.

> **Estado atual:** o projeto é uma vitrine informativa. Não há checkout nem
> processamento de pedidos ou pagamentos. Os dados jurídicos do operador ainda
> precisam ser definidos antes do início das vendas.

## Requisitos

- Python 3.10 ou superior
- pip

## Configuração local

Crie e ative um ambiente virtual, instale as dependências e configure as
variáveis de ambiente:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Gere uma chave secreta local e configure as variáveis para a sessão do terminal:

```bash
export DJANGO_SECRET_KEY="$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')"
export DJANGO_DEBUG=True
export DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
```

Não reutilize uma chave publicada nem salve a chave secreta no Git. Em produção,
defina uma chave privada e estável em `DJANGO_SECRET_KEY`, configure
`DJANGO_DEBUG=False` e informe os domínios em `DJANGO_ALLOWED_HOSTS`.

Prepare o banco e inicie o servidor local:

```bash
python manage.py migrate
python manage.py popular_loja
python manage.py createsuperuser
python manage.py runserver
```

O SQLite local (`db.sqlite3`), arquivos enviados (`media/`) e arquivos de
ambiente são ignorados pelo Git. Em produção, configure armazenamento persistente
para o banco e as imagens.

## Peças de demonstração

Como o banco e a pasta `media/` não vão para o Git, as imagens enviadas pelo
admin ficam só no computador de quem as enviou. Para que todos vejam a vitrine
com fotos, as imagens de demonstração ficam versionadas em
`lojinha/seed/imagens/` e o comando abaixo cadastra as categorias, a loja
"Lojinha Demo" e oito peças com preço, tamanhos e foto. As fotos são do
Unsplash, sob licença gratuita; a origem de cada uma está em
`lojinha/seed/CREDITOS.md`. Para cadastrar tudo, rode:

```bash
python manage.py popular_loja
```

O comando pode ser executado mais de uma vez sem duplicar dados. Para trocar as
imagens, substitua o arquivo `.jpg` de mesmo nome em `lojinha/seed/imagens/` e
rode `python manage.py popular_loja --recriar-imagens`. Para adicionar uma peça,
inclua a imagem nessa pasta e um item na lista `PRODUTOS` de
`lojinha/management/commands/popular_loja.py`.

## Administração de produtos

Acesse `/admin/` com uma conta superusuária para cadastrar categorias,
vendedores, tamanhos e peças. O cadastro de uma peça permite imagem, preço,
preço promocional, categoria, vendedor e tamanhos disponíveis.

## Páginas institucionais

- `/institucional/termos/`
- `/institucional/privacidade/`
- `/institucional/suporte/`
- `/institucional/trocas-e-devolucoes/`
- `/institucional/pagamentos/`

Os textos são informativos e não substituem revisão jurídica. Antes de vender,
complete os dados do operador e revise os fluxos de compra, pagamento,
atendimento, privacidade, entrega e devolução conforme a operação real.

# breve resumo do projeto

O projeto consiste em dois conteiners gerenciados pelo compose, eles são levantados numa rede 'app_net_alpha' pelas configuras no docker-compose.yaml, app.py é uma plaicação em flask com rotas simples de cadastro e login de usuário enquanto db é o serviço que guarda essas informações.

## Inicialização

NOTA, assumindo que docker esteja instalado

python3 -m venv .venv

source .venv/bin/activate

pip3 install -r requirements.txt

sudo docker compose up -d

## acesso 

localhost:5000
#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install chromium
if [ ! -f .env ]; then
  cp .env.example .env
  echo "Criado .env. Agora edite OPENAI_API_KEY antes de rodar."
fi
echo "Instalação concluída. Rode: source .venv/bin/activate && python main.py"

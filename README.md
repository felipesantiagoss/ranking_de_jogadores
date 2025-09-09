
# Ranking de Jogadores (Flask + SQLite + CSV)

Este projeto lê **arquivos CSV** contendo jogadores, importa para o banco SQLite 
e mostra um dashboard com destaque para os 3 primeiros colocados.

## Como rodar

```bash
cd ranking_app_csv
python3 -m venv .venv
source .venv/bin/activate   # macOS/Linux
# .venv\Scripts\activate  # Windows

pip install -r requirements.txt
python app.py
```

Depois abra: http://127.0.0.1:5000

## CSVs esperados

Coloque na pasta `data/` dois arquivos:

- `jogadores1.csv`
- `jogadores2.csv`

Formato esperado (com cabeçalho):

```csv
nome,nivel,pontuacao
Felipe,12,450.5
Ellen,10,320.0
Maria,13,470.7
```

Se os CSVs não existirem, o sistema usa cadastros fixos como fallback.

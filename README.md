# Campeonato de eSports (API FastAPI + POO)

API REST desenvolvida em Python com **FastAPI** para gerenciamento de jogadores, times, partidas e classificação de um campeonato de eSports, aplicando princípios de Programação Orientada a Objetos (herança, polimorfismo, encapsulamento e persistência abstrata em JSON).

## Estrutura do Projeto

```text
.
├── main.py
├── requirements.txt
├── app/
│   ├── controllers/
│   │   ├── jogador_controller.py
│   │   ├── time_controller.py
│   │   └── partida_controller.py
│   ├── data/
│   │   └── repositorio.py
│   ├── models/
│   │   ├── excecoes.py
│   │   ├── jogador.py
│   │   ├── time.py
│   │   └── partida.py
│   └── routes/
│       ├── jogador_routes.py
│       ├── time_routes.py
│       └── partida_routes.py
└── tests/
    ├── test_partida.py
    └── test_partida_routes.py
```

## Pré-requisitos

- Python 3.11+

## Como Executar

1. **Crie e ative um ambiente virtual** (recomendado):

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # macOS / Linux
   # No Windows (PowerShell): .venv\Scripts\Activate.ps1
   ```

2. **Instale as dependências**:

   ```bash
   pip install -r requirements.txt
   ```

3. **Inicie o servidor da API**:

   ```bash
   uvicorn main:app --reload
   ```

4. **Acesse a documentação interativa**:
   - Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
   - ReDoc: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

## Principais Endpoints

### Jogadores (`/jogadores`)
- `GET /jogadores` — Lista todos os jogadores
- `GET /jogadores/{id}` — Busca jogador por ID
- `POST /jogadores` — Cadastra um jogador
- `PUT /jogadores/{id}` — Atualiza um jogador
- `DELETE /jogadores/{id}` — Remove um jogador (bloqueado se vinculado a um time)

### Times (`/times`)
- `GET /times` — Lista todos os times
- `GET /times/{id}` — Busca time por ID
- `POST /times` — Cadastra um time (máximo de 5 jogadores titulares exclusivos)
- `PUT /times/{id}` — Atualiza um time
- `DELETE /times/{id}` — Remove um time (bloqueado se vinculado a uma partida)

### Partidas (`/partidas`)
- `GET /partidas` — Lista todas as partidas
- `GET /partidas?tipo=amistosa|classificatoria|final` — Filtra partidas por tipo
- `GET /partidas/{id}` — Busca partida por ID
- `POST /partidas` — Cadastra uma partida (`tipo`: `amistosa`, `classificatoria` ou `final`; exige times completos com 5 jogadores)
- `PUT /partidas/{id}` — Registra o placar da partida (`is_admin: true` obrigatório; impede alteração após finalizada)
- `DELETE /partidas/{id}` — Remove uma partida

### Classificação (`/classificacao` - RN06)
- `GET /classificacao` — Calcula a tabela de classificação geral usando polimorfismo (`Partida.calcular_pontos()`):
  - **Amistosa**: vitória = 1 pt, empate = 0 pt, derrota = 0 pt
  - **Classificatória**: vitória = 3 pts, derrota = 0 pt (sem empate)
  - **Final**: vitória = 5 pts, derrota = 1 pt (sem empate)

## Como Executar os Testes

```bash
pytest
```

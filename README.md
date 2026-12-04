# Campeonato de eSports (API FastAPI + POO)

API REST desenvolvida em Python com **FastAPI** para gerenciamento de jogadores, times, partidas e classificação de um campeonato de eSports, aplicando princípios de Programação Orientada a Objetos (**Classe Abstrata/Herança, Polimorfismo, Encapsulamento, Composição** e **Persistência Abstrata em JSON**).

Projeto desenvolvido para a disciplina de **Programação Orientada a Objetos** — FATEC Mogi das Cruzes (ADS).

## Regras de Negócio

- **RN01 (Times completos):** Um time só pode participar de uma partida se tiver exatamente **5 jogadores titulares** (`TOTAL_TITULARES = 5`).
- **RN02 (Exclusividade de jogador):** Um mesmo jogador não pode pertencer a dois times simultaneamente (`409 Conflict`).
- **RN03 (Dois times distintos):** Cada partida possui exatamente 2 times distintos (`time_a` e `time_b`); um time não pode enfrentar a si mesmo (`422 Unprocessable Entity`).
- **RN04 (Pontuação por tipo de partida):** Cada subclasse de `Partida` calcula os pontos polimorficamente via `calcular_pontos()`:
  - **Amistosa:** vitória = `1` pt, empate = `0` pt, derrota = `0` pt
  - **Classificatória:** vitória = `3` pts, derrota = `0` pt (sem empate)
  - **Final:** vitória = `5` pts, derrota = `1` pt (sem empate)
- **RN05 (Placar e Vencedor):** Atributos protegidos; somente administrador (`is_admin: true`) pode registrar resultado; partidas já finalizadas não podem ser alteradas (`409 Conflict`); empates são bloqueados em partidas competitivas (`422 Unprocessable Entity`).
- **RN06 (Classificação):** `GET /classificacao` percorre todas as partidas finalizadas chamando `calcular_pontos()` polimorficamente e retorna a tabela ordenada de forma decrescente por pontos (desempate por vitórias, saldo de placar e nome).

## Diagrama de Classes

```mermaid
classDiagram
    class Partida {
        <<abstract>>
        #int id
        #Time time_a
        #Time time_b
        #int placar_a
        #int placar_b
        #bool finalizada
        +registrar_resultado(int, int, bool) void
        +calcular_pontos()* dict
        #_validar_placar(int, int) void
        #_obter_vencedor_e_perdedor() tuple
    }

    class Amistosa {
        +int PONTOS_VITORIA = 1
        +int PONTOS_EMPATE = 0
        +int PONTOS_DERROTA = 0
        +calcular_pontos() dict
        #_validar_placar(int, int) void
    }

    class Classificatoria {
        +int PONTOS_VITORIA = 3
        +int PONTOS_DERROTA = 0
        +calcular_pontos() dict
    }

    class Final {
        +int PONTOS_VITORIA = 5
        +int PONTOS_DERROTA = 1
        +calcular_pontos() dict
    }

    class Time {
        +int TOTAL_TITULARES = 5
        #int id
        #str nome
        +adicionar_jogador(Jogador) void
        +remover_jogador(Jogador) void
        +validar_exclusividade(Jogador, list) void
        +esta_completo() bool
    }

    class Jogador {
        #int id
        #str nome
        #str nickname
    }

    Partida <|-- Amistosa
    Partida <|-- Classificatoria
    Partida <|-- Final
    Partida "0..*" --> "2" Time : envolve
    Time "0..1" *-- "0..5" Jogador : possui
```

## Arquitetura e Estrutura do Projeto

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

- **Rotas (`app/routes/`):** Entrada HTTP (FastAPI), validação Pydantic e conversão de exceções de domínio para HTTP `404`, `409` e `422`.
- **Controllers (`app/controllers/`):** Orquestração dos casos de uso e cálculo da classificação sem condicionais de tipo.
- **Models (`app/models/`):** Entidades de domínio (`Jogador`, `Time`, `Partida`, `Amistosa`, `Classificatoria`, `Final`) e exceções (`excecoes.py`).
- **Persistência (`app/data/`):** Classe abstrata `Repositorio` e implementação `RepositorioJson` persistindo em `app/data/*.json`.

## Pré-requisitos

- Python 3.11+

## Como Executar

1. **Clone o repositório e acesse a pasta do projeto:**

   ```bash
   git clone <url-do-repositorio>
   cd e-sport
   ```

2. **Crie e ative um ambiente virtual** (recomendado):

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # macOS / Linux
   # No Windows (PowerShell): .venv\Scripts\Activate.ps1
   ```

3. **Instale as dependências:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Inicie o servidor da API:**

   ```bash
   uvicorn main:app --reload
   ```

5. **Acesse a documentação interativa:**
   - Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
   - ReDoc: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

## Endpoints da API

### Jogadores (`/jogadores`)
- `GET /jogadores` — Lista todos os jogadores (`200`)
- `GET /jogadores/{id}` — Busca jogador por ID (`200`, `404`)
- `POST /jogadores` — Cadastra um jogador (`201`, `409`, `422`)
- `PUT /jogadores/{id}` — Atualiza nome e nickname (`200`, `404`, `422`)
- `DELETE /jogadores/{id}` — Remove um jogador, bloqueado se vinculado a um time (`204`, `404`, `409`)

### Times (`/times`)
- `GET /times` — Lista todos os times (`200`)
- `GET /times/{id}` — Busca time por ID (`200`, `404`)
- `POST /times` — Cadastra um time com até 5 jogadores exclusivos (`201`, `404`, `409`, `422`)
- `PUT /times/{id}` — Atualiza nome e elenco (`200`, `404`, `409`, `422`)
- `DELETE /times/{id}` — Remove um time, bloqueado se vinculado a uma partida (`204`, `404`, `409`)

### Partidas (`/partidas`)
- `GET /partidas` — Lista todas as partidas (`200`)
- `GET /partidas?tipo=amistosa|classificatoria|final` — Filtra partidas por tipo (`200`, `422`)
- `GET /partidas/{id}` — Busca partida por ID (`200`, `404`)
- `POST /partidas` — Cadastra uma partida (`201`, `404`, `409`, `422`)
- `PUT /partidas/{id}` — Registra o placar e finaliza a partida (`200`, `404`, `409`, `422`)
- `DELETE /partidas/{id}` — Remove uma partida (`204`, `404`)

### Classificação (`/classificacao` - RN06)
- `GET /classificacao` — Retorna a tabela de classificação ordenada por pontos (`200`)

### Exemplos de JSON

**Registrar resultado (`PUT /partidas/1`):**
```json
{
  "placar_a": 2,
  "placar_b": 1,
  "is_admin": true
}
```

**Resposta (`200 OK`):**
```json
{
  "id": 1,
  "tipo": "classificatoria",
  "time_a_id": 1,
  "time_b_id": 2,
  "placar_a": 2,
  "placar_b": 1,
  "finalizada": true
}
```

**Tabela de classificação (`GET /classificacao`):**
```json
[
  {
    "posicao": 1,
    "time_id": 1,
    "nome": "Dragons Esports",
    "pontos": 8,
    "partidas_jogadas": 2,
    "vitorias": 2,
    "empates": 0,
    "derrotas": 0,
    "saldo_placar": 3
  }
]
```

## Tratamento de Erros

| Exceção (`app/models/excecoes.py`) | HTTP | Motivo |
| :--- | :--- | :--- |
| `NaoEncontradoError` | `404` | Jogador, time ou partida não encontrado |
| `ConflitoError` | `409` | ID duplicado, jogador já em outro time, limite de titulares excedido, exclusão com vínculo ou partida já finalizada |
| `DadoInvalidoError` | `422` | Time incompleto, mesmo time contra si mesmo, tipo inválido, placar negativo, empate competitivo ou usuário não admin |

## Testes

A suíte de testes automatizados utiliza **pytest** e conta com **13 testes** cobrindo domínio, POO, persistência JSON e rotas:

- **`tests/test_partida.py` (9 testes):**
  - Bloqueio de instanciação direta da classe abstrata `Partida` (`ABC`)
  - Validação de times incompletos (RN01) e confronto contra si mesmo (RN03)
  - Encapsulamento, permissão de administrador (`is_admin`), placar negativo e bloqueio após finalização (RN05)
  - Proibição de empate em `Classificatoria` e `Final`, e permissão de empate em `Amistosa`
  - Cálculo polimórfico de pontos em `Amistosa`, `Classificatoria` e `Final` (RN04)
- **`tests/test_partida_routes.py` (4 testes):**
  - Registro das rotas `/partidas`, `/partidas/{id}` e `/classificacao` no FastAPI
  - CRUD completo de `/partidas`, filtro `?tipo=`, persistência com `RepositorioJson` e erros HTTP `404`, `409` e `422`
  - Bloqueio de time incompleto via rota (`422`)
  - Cálculo polimórfico da tabela em `GET /classificacao` (RN06)

### Como executar os testes

Com o ambiente virtual (`.venv`) ativado, execute na raiz do projeto:

- **Todos os testes:**

  ```bash
  pytest -v
  ```

- **Apenas um arquivo de teste:**

  ```bash
  pytest -v tests/test_partida.py
  pytest -v tests/test_partida_routes.py
  pytest -v tests/test_time.py
  ```

- **Teste de classe abstrata (`ABC`) + cálculo de pontos / polimorfismo:**

  ```bash
  pytest -v tests/test_partida.py -k "abstrata or calcula_pontos or polimorfismo"
  ```

- **Apenas o teste de classe abstrata (`Partida` não instancia):**

  ```bash
  pytest -v tests/test_partida.py::test_partida_abstrata_nao_pode_ser_instanciada
  ```

- **Apenas os testes de cálculo de pontos (Amistosa, Classificatória, Final e Polimorfismo):**

  ```bash
  pytest -v tests/test_partida.py -k "calcula_pontos or polimorfismo"
  ```

> **Sem ativar o `.venv`:** substitua `pytest` por `.venv/bin/pytest` (macOS/Linux) ou `.venv\Scripts\pytest` (Windows PowerShell/CMD).

# Campeonato de eSports — API em POO

Backend de um campeonato de eSports feito em **Python + FastAPI**, com arquitetura em quatro camadas e persistência em arquivos JSON.
Projeto da prova final de **Programação Orientada a Objetos** — Fatec Mogi das Cruzes (ADS), Prof. Rodrigo dos Santos Faustino.

## Integrantes

| Integrante | Responsabilidade |
|---|---|
| Amanda | Arquitetura e base: estrutura, `main.py`, exceções, repositório JSON |
| Sabrina | Domínio Jogador e Time: models, controllers e rotas |
| Isabela | Hierarquia de Partida: classe abstrata, herança e polimorfismo |
| Eduardo | Rotas de partidas, classificação e suíte de testes |

## Regras de negócio

- **RN01** — Um time só pode jogar se tiver 5 jogadores titulares.
- **RN02** — Um jogador não pode pertencer a dois times ao mesmo tempo.
- **RN03** — Cada partida tem exatamente 2 times.
- **RN04** — Pontuação por tipo de partida:
  - Amistosa: vitória 1, derrota 0 (permite empate, 0 para cada time)
  - Classificatória: vitória 3, derrota 0
  - Final: vitória 5, derrota 1
- **RN05** — O placar não pode ser alterado diretamente; só o administrador registra o resultado. Não há empate em partidas competitivas.
- **RN06** — A tabela de classificação é atualizada a partir das partidas finalizadas.

## Estrutura do projeto

```
app/
  data/          arquivos .json e as classes Repositorio / RepositorioJson
  models/        classes do domínio (Jogador, Time, Partida e filhas) e excecoes.py
  controllers/   regras de aplicação: chamam os models e o repositório
  routes/        rotas FastAPI: recebem a requisição e devolvem a resposta
tests/           testes com pytest
main.py          cria o app, registra as rotas e trata as exceções
requirements.txt
```

## Como instalar

Requisito: **Python 3.10 ou superior**.

```bash
git clone https://github.com/ZabelaBro/e-sport.git
cd e-sport
pip install -r requirements.txt
```

## Como executar

```bash
uvicorn main:app --reload
```

Depois abra a documentação interativa (Swagger) em: **http://127.0.0.1:8000/docs**

Os dados ficam salvos em `app/data/*.json` e continuam lá depois que o servidor é reiniciado.

## Como rodar os testes

Na raiz do projeto:

```bash
pytest
```

## Rotas

### Jogadores

| Método | Caminho | O que faz | Respostas |
|---|---|---|---|
| GET | `/jogadores` | Lista os jogadores | 200 |
| GET | `/jogadores/{id}` | Busca um jogador | 200, 404 |
| POST | `/jogadores` | Cadastra um jogador | 201, 409, 422 |
| PUT | `/jogadores/{id}` | Altera nome e nickname | 200, 404, 422 |
| DELETE | `/jogadores/{id}` | Remove um jogador (se não estiver em um time) | 204, 404, 409 |

### Times

| Método | Caminho | O que faz | Respostas |
|---|---|---|---|
| GET | `/times` | Lista os times | 200 |
| GET | `/times/{id}` | Busca um time | 200, 404 |
| POST | `/times` | Cadastra um time com seus jogadores | 201, 404, 409, 422 |
| PUT | `/times/{id}` | Altera nome e jogadores | 200, 404, 409, 422 |
| DELETE | `/times/{id}` | Remove um time (se não estiver em uma partida) | 204, 404, 409 |

### Partidas e classificação

| Método | Caminho | O que faz | Respostas |
|---|---|---|---|
| GET | `/partidas?tipo=` | Lista partidas, com filtro opcional por tipo (`amistosa`, `classificatoria`, `final`) | 200, 422 |
| GET | `/partidas/{id}` | Busca uma partida | 200, 404 |
| POST | `/partidas` | Cadastra uma partida | 201, 404, 409, 422 |
| PATCH | `/partidas/{id}/resultado` | Registra o placar (somente administrador) | 200, 404, 409, 422 |
| DELETE | `/partidas/{id}` | Remove uma partida | 204, 404 |
| GET | `/classificacao` | Tabela de classificação calculada (RN06) | 200 |

### Exemplo — cadastrar um jogador

Requisição `POST /jogadores`:

```json
{ "id": 1, "nome": "Ana Souza", "nickname": "anaS" }
```

Resposta `201`:

```json
{ "id": 1, "nome": "Ana Souza", "nickname": "anaS" }
```

## Erros

| Exceção | Código HTTP | Quando acontece |
|---|---|---|
| `NaoEncontradoError` | 404 | Jogador, time ou partida não existe |
| `ConflitoError` | 409 | ID repetido, jogador já está em outro time, time com mais de 5 jogadores, partida já finalizada |
| `DadoInvalidoError` | 422 | Nome vazio, placar negativo, empate em partida competitiva, time incompleto, tipo de partida inválido |

Todas herdam de `ErroNegocio`. O `main.py` traduz cada uma no código HTTP correto, então nenhuma regra de negócio termina em erro 500.

## Tecnologias

FastAPI, Pydantic, Uvicorn e pytest. Sem banco de dados.

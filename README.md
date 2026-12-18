# API Multilinguagem — mesmo contrato, 6 linguagens

![Testes](https://github.com/adalissonborges/api-multilinguagem-qa/actions/workflows/testes.yml/badge.svg)

A mesma API REST de usuários implementada em **Python, Node.js, Go, PHP, Ruby e Java**,
todas sem framework e sem dependências. O ponto do projeto, para QA: **uma única suíte
de testes valida todas as implementações**, porque o que se testa é o contrato
(rotas, status, JSON), não a linguagem.

## O contrato (igual em todas)

| Método | Rota             | Descrição                               | Status |
|--------|------------------|-----------------------------------------|--------|
| GET    | `/health`        | Status da API                           | 200    |
| GET    | `/usuarios`      | Lista todos                             | 200    |
| GET    | `/usuarios/{id}` | Busca um (404 se não existir)           | 200    |
| POST   | `/usuarios`      | Cria `{"nome","email"}` (400 se faltar) | 201    |
| PUT    | `/usuarios/{id}` | Atualiza                                | 200    |
| DELETE | `/usuarios/{id}` | Remove                                  | 204    |

## Como rodar cada uma (todas na porta 8000, uma por vez)

```bash
python3 python/api.py          # Python 3
node node/api.js               # Node.js
go run go/api.go               # Go
php -S localhost:8000 php/api.php   # PHP (estado em php/dados.json)
ruby ruby/api.rb               # Ruby (gem install webrick se pedir)
java java/Api.java             # Java 11+ (sem compilar antes)
```

## Rodar os testes contra qualquer uma

```bash
python3 testes/test_api.py
# outra porta: API_URL=http://localhost:9000 python3 testes/test_api.py
```

6 testes: health, listagem, criar + buscar, erro 400, erro 404, atualizar + deletar.
Suba uma implementação, rode a suíte, derrube, suba a próxima: o resultado tem que ser
idêntico. Se alguma divergir, você achou um bug de contrato — é exatamente assim que
teste de API pega regressão quando o backend muda de tecnologia.

## Ideias para praticar

- Rodar a suíte contra as 6 e montar uma tabelinha de resultados
- Quebrar uma implementação de propósito (ex.: POST retornar 200 em vez de 201) e ver o teste pegar
- Adicionar um endpoint novo (`GET /usuarios?busca=maria`) nas 6 e um teste novo na suíte
- Adicionar validação de email nas 6 e testar o 400
- Comparar: em qual linguagem o código ficou mais simples? E o mais verboso?

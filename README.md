# Search Elastic Pipeline - Postman Collection

Esta coleção Postman cobre os principais endpoints da API `search-elastic-pipeline`:

- **/health**: verificação de saúde do serviço.
- **/search**: busca textual com filtros, paginação, sort e range.
- **/agg**: agregação por campo (ex.: categoria, cidade, status).
- **/suggest**: autocomplete com prefixo.
- **/metrics**: métricas Prometheus.

## Estrutura

- `SearchElasticPipeline.postman_collection.json` → definição dos requests + testes.
- `SearchElasticPipeline.postman_environment.json` → variáveis de ambiente (baseUrl, index, filtros).

## Como usar

1. Importar **collection** e **environment** no Postman.
2. Selecionar o ambiente `Localhost`.
3. Executar requisições manualmente **ou** rodar via `Runner`.

## Automação com Newman

```bash
npm install -g newman

newman run postman/SearchElasticPipeline.postman_collection.json   -e postman/SearchElasticPipeline.postman_environment.json   --reporters cli,json --reporter-json-export newman-report.json
```

## Boas práticas incluídas

- Variáveis centralizadas (`baseUrl`, `index`).
- Testes básicos de contrato (status, shape).
- Requests organizados em ordem lógica (health → search → agg → suggest → metrics).

---

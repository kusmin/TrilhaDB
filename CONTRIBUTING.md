# Contribuindo com o TrilhaDB

Obrigado pelo interesse. Este é um projeto pessoal de engenharia, mantido em
ritmo leve: issues são respondidas em até 7 dias, e PRs pequenos e focados
têm o caminho mais curto até o merge.

## Regra de ouro: nada real

Nenhuma contribuição pode conter cliente, credencial, endpoint, esquema real
ou dado de negócio — nem em código, teste, exemplo, issue ou print. Use
sempre esquemas fictícios, como o de `examples/sample_schema.sql`. PR com
dado real é fechado sem merge, por segurança de quem enviou também.

## Como rodar

Pré-requisito: Python 3.11+. A demonstração usa só a biblioteca padrão.

```bash
make demo   # cria o banco fictício e roda resumo, linhagem e auditoria
make test   # suíte de testes
make lint   # ruff em src/ e tests/ (pip install ruff)
```

## Fluxo

1. Abra uma issue descrevendo o problema ou a proposta antes de PR grande.
2. Faça fork, crie uma branch curta e focada (`fix/...`, `feat/...`, `docs/...`).
3. Mantenha o desenho: metadados somente leitura, respostas determinísticas,
   segredo mascarado antes de log. Veja o
   [ADR 0001](docs/adr/0001-metadados-somente-leitura-para-agentes.md).
4. Adicione ou ajuste testes para o comportamento que mudou.
5. Rode `make test` e `make lint` antes de abrir o PR; o CI roda os dois.

## O que combina com o projeto

- Novos extratores de dialetos relacionais (somente leitura).
- Regras de auditoria estrutural objetivas, com teste sobre esquema fictício.
- Exportação do catálogo (OpenAPI, Markdown) e diff entre ambientes.
- Documentação, exemplos e correções de clareza.

## O que não combina

- Leitura de linhas de dados ou escrita no banco de origem.
- Dependência pesada para o núcleo demonstrável, que roda com a biblioteca padrão.
- Métrica, cliente ou caso de uso inventado em documentação.

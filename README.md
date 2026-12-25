# TrilhaDB

[![CI](https://github.com/kusmin/TrilhaDB/actions/workflows/ci.yml/badge.svg)](https://github.com/kusmin/TrilhaDB/actions/workflows/ci.yml)

Agentes de IA sem contexto de esquema chutam nomes de tabelas e colunas.
Dar a eles acesso irrestrito ao banco resolve o chute e cria um problema maior.
O TrilhaDB expõe só os metadados — catálogo, linhagem e auditoria estrutural —
em ferramentas determinísticas e somente leitura, sem nenhuma linha de dado de negócio.

> **Nota honesta:** esta é a vitrine pública e curada do projeto. Ela traz um
> núcleo executável e demonstrável com dados fictícios. A implementação
> completa, com interface web, conectores adicionais e integrações, evolui em
> repositório privado. Nada aqui contém cliente, credencial, endpoint ou
> esquema real.

![Catálogo, linhagem e auditoria sobre o esquema fictício](docs/assets/trilhadb-demo.svg)

## Instalação e demonstração em 1 comando

Pré-requisito: Python 3.11+. A demonstração usa só a biblioteca padrão.

```bash
git clone https://github.com/kusmin/TrilhaDB.git && cd TrilhaDB && make demo
```

O `make demo` cria o banco fictício de uma loja (`clientes`, `produtos`,
`pedidos`, `pedido_itens` e uma tabela propositalmente sem chave primária) e
roda resumo, linhagem e auditoria sobre ele.

## Exemplo mínimo e saída

```bash
PYTHONPATH=src python3 -m trilhadb.cli examples/sample.db summary
```

```json
{
  "tables": 5,
  "views": 1,
  "triggers": 0,
  "indexes": 4,
  "relationships": 3
}
```

```bash
PYTHONPATH=src python3 -m trilhadb.cli examples/sample.db relationships
```

```json
[
  {
    "from_table": "pedido_itens",
    "from_column": "produto_id",
    "to_table": "produtos",
    "to_column": "id"
  },
  {
    "from_table": "pedido_itens",
    "from_column": "pedido_id",
    "to_table": "pedidos",
    "to_column": "id"
  },
  {
    "from_table": "pedidos",
    "from_column": "cliente_id",
    "to_table": "clientes",
    "to_column": "id"
  }
]
```

```bash
PYTHONPATH=src python3 -m trilhadb.cli examples/sample.db audit
```

```json
[
  {
    "rule": "table_without_primary_key",
    "table": "eventos_sem_chave"
  }
]
```

## Ferramentas de metadados

| Ferramenta | O que responde |
|---|---|
| `schema_summary` | Totais de tabelas, views, índices e relacionamentos |
| `list_tables` | Tabelas catalogadas |
| `describe_table` | Colunas, tipos, chaves e índices de uma tabela |
| `list_relationships` | Arestas de chave estrangeira (a trilha entre tabelas) |
| `find_columns` | Colunas cujo nome contém um termo |
| `audit_schema` | Achados estruturais: tabela sem PK, FK sem índice, etc. |

Na implementação completa, essas consultas são expostas por um servidor MCP
(Model Context Protocol) modular em plugins, ao lado de catálogo OpenAPI e
busca sobre DDL — sempre sobre metadados e documentação, nunca sobre dados
de clientes. A decisão por trás disso está no
[ADR 0001](docs/adr/0001-metadados-somente-leitura-para-agentes.md).

## Arquitetura

```text
Banco relacional
      │  introspecção de metadados (somente leitura)
      ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────────┐
│  Extratores  │──▶│   Catálogo   │──▶│ Auditoria        │
│  por dialeto │   │  normalizado │   │ estrutural       │
└──────────────┘   └──────┬───────┘   └──────────────────┘
                          │
                 ┌────────▼─────────┐
                 │ Ferramentas MCP  │  list_tables, describe_table,
                 │ (metadados)      │  relationships, audit_schema…
                 └──────────────────┘
```

- **Metadados, não dados.** Nenhuma consulta retorna linhas de tabelas de negócio.
- **Somente leitura por padrão.** Extração nunca escreve no banco de origem.
- **Modelo normalizado.** Dialetos diferentes viram o mesmo catálogo.
- **Sanitização de logs.** Connection strings, senhas e tokens são mascarados
  antes de qualquer registro (ver `src/trilhadb/redaction.py`).
- **Isolamento por workspace.** Catálogos de projetos diferentes não se misturam.

Detalhes em [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## O que ele não faz

Comparativo honesto, para não vender o que não existe:

- **Não lê nem expõe linhas de dados.** Só estrutura: tabelas, colunas,
  chaves, índices, views, triggers e relacionamentos.
- **Não escreve no banco de origem.** Sem DDL, sem migração, sem correção
  automática dos achados de auditoria — ele aponta, quem decide é a pessoa.
- **Não substitui um catálogo de dados corporativo.** Sem glossário de
  negócio, stewardship, classificação de PII ou linhagem de ETL nesta vitrine.
- **Não interpreta.** As ferramentas retornam o catálogo de forma
  determinística; a interpretação é do agente ou da pessoa que pergunta.
- **A vitrine não é o produto completo.** Interface web, conectores
  adicionais e integrações evoluem em repositório privado até estarem
  prontos para publicação curada.

## Testes

```bash
make test
```

## Roadmap

- Extratores adicionais de dialetos relacionais
- Exportação do catálogo em OpenAPI e Markdown
- Diff de esquemas entre ambientes
- Regras de auditoria configuráveis por workspace

## Contribuindo

Veja [`CONTRIBUTING.md`](CONTRIBUTING.md) e o
[`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md). Issues e PRs são bem-vindos —
sem dado real, credencial ou esquema de cliente em nenhum exemplo, por favor.

## Licença

MIT — veja [`LICENSE`](LICENSE).

---

Projeto pessoal de engenharia de software. Sem cliente, sem dado real e sem
métrica inventada: o que está aqui roda com os comandos acima.

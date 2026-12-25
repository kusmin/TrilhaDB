# Changelog

Todas as mudanças relevantes deste projeto são registradas aqui, no formato
de [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/), e o projeto
segue [versionamento semântico](https://semver.org/lang/pt-BR/).

## [Não publicado]

## [0.1.0] - rascunho, aguardando aprovação para release

### Adicionado

- Núcleo executável de governança de metadados com dados fictícios:
  extrator SQLite somente leitura, catálogo normalizado, linhagem por chaves
  estrangeiras e auditoria estrutural.
- Ferramentas de metadados no estilo MCP: `schema_summary`, `list_tables`,
  `describe_table`, `list_relationships`, `find_columns` e `audit_schema`.
- Sanitização de segredos em logs (connection strings, chave=valor e Bearer).
- README de vitrine com problema, demonstração em 1 comando, exemplo com
  saída, arquitetura, comparativo honesto e roadmap.
- ADR 0001 sobre governança de metadados somente leitura para agentes de IA.
- CONTRIBUTING, CODE_OF_CONDUCT, templates de issue e PR e CI com testes
  e lint no GitHub Actions.
- Licença MIT.

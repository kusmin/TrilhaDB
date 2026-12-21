-- Esquema fictício de uma loja, só para demonstração.
CREATE TABLE clientes (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    criado_em TEXT NOT NULL
);

CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    sku TEXT NOT NULL UNIQUE,
    nome TEXT NOT NULL,
    preco_centavos INTEGER NOT NULL
);

CREATE TABLE pedidos (
    id INTEGER PRIMARY KEY,
    cliente_id INTEGER NOT NULL REFERENCES clientes (id),
    status TEXT NOT NULL,
    criado_em TEXT NOT NULL
);
CREATE INDEX idx_pedidos_cliente ON pedidos (cliente_id);

CREATE TABLE pedido_itens (
    pedido_id INTEGER NOT NULL REFERENCES pedidos (id),
    produto_id INTEGER NOT NULL REFERENCES produtos (id),
    quantidade INTEGER NOT NULL,
    PRIMARY KEY (pedido_id, produto_id)
);

CREATE TABLE eventos_sem_chave (
    tipo TEXT,
    ocorrido_em TEXT
);

CREATE VIEW vw_pedidos_por_cliente AS
SELECT c.nome AS cliente, COUNT(p.id) AS total_pedidos
FROM clientes c
LEFT JOIN pedidos p ON p.cliente_id = c.id
GROUP BY c.nome;

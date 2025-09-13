-- Schema para PostgreSQL - ClickBus Challenge 2025

-- Tabela de clientes
CREATE TABLE clientes (
    id VARCHAR(255) PRIMARY KEY,
    nome VARCHAR(255),
    email VARCHAR(255),
    data_cadastro DATE DEFAULT CURRENT_DATE,
    cidade_origem VARCHAR(255),
    estado_origem VARCHAR(2),
    data_nascimento DATE,
    genero VARCHAR(20),
    ultima_compra DATE
);

-- Tabela de trechos
CREATE TABLE trechos (
    id SERIAL PRIMARY KEY,
    origem TEXT NOT NULL,
    destino TEXT NOT NULL,
    distancia_km INTEGER,
    duracao_media_minutos INTEGER,
    popularidade INTEGER DEFAULT 0,
    preco_medio NUMERIC(10,2)
);

-- Tabela de viagens
CREATE TABLE viagens (
    id SERIAL PRIMARY KEY,
    trecho_id INTEGER REFERENCES trechos(id),
    data_viagem TIMESTAMP,
    preco NUMERIC(10,2),
    empresa_onibus TEXT,
    tipo_onibus VARCHAR(100)
);

-- Tabela de compras
CREATE TABLE compras (
    id TEXT PRIMARY KEY,
    cliente_id VARCHAR(255) REFERENCES clientes(id),
    viagem_id INTEGER REFERENCES viagens(id),
    data_compra TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    quantidade_passagens INTEGER DEFAULT 1,
    valor_total NUMERIC(10,2),
    canal_compra VARCHAR(50) DEFAULT 'web',
    status_pagamento VARCHAR(50) DEFAULT 'aprovado'
);

-- Índices para performance
CREATE INDEX idx_cliente_id ON compras(cliente_id);
CREATE INDEX idx_data_compra ON compras(data_compra);
CREATE INDEX idx_trecho_id ON viagens(trecho_id);
CREATE INDEX idx_origem_destino ON trechos(origem, destino);

-- Comentários
COMMENT ON TABLE clientes IS 'Tabela de clientes ClickBus';
COMMENT ON TABLE trechos IS 'Tabela de trechos/rotas disponíveis';
COMMENT ON TABLE viagens IS 'Tabela de viagens específicas';
COMMENT ON TABLE compras IS 'Tabela de compras/transações';

"""schema inicial

Revision ID: 171755bfab65
Revises:
Create Date: 2026-12-13 12:52:50.011600
"""

from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic. teste de fogo
revision: str = "171755bfab65"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Cria a estrutura inicial do banco da Camargo Distribuidora.
    """

    # =========================================================
    # 1. Usuários
    # =========================================================

    op.execute(
        """
        CREATE TABLE users (
            id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            email TEXT NOT NULL,
            nome TEXT NOT NULL,
            senha_hash TEXT NOT NULL,

            papel TEXT NOT NULL DEFAULT 'leitor'
                CHECK (papel IN ('admin', 'operador', 'leitor')),

            ativo BOOLEAN NOT NULL DEFAULT TRUE,
            criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            ultimo_login TIMESTAMPTZ
        )
        """
    )

    op.execute(
        """
        CREATE UNIQUE INDEX users_email_uq
        ON users (LOWER(email))
        """
    )

    # =========================================================
    # 2. Estados brasileiros
    # =========================================================

    op.execute(
        """
        CREATE TABLE ufs (
            sigla TEXT PRIMARY KEY,
            nome TEXT NOT NULL
        )
        """
    )

    op.execute(
        """
        INSERT INTO ufs (sigla, nome) VALUES
            ('AC', 'Acre'),
            ('AL', 'Alagoas'),
            ('AP', 'Amapá'),
            ('AM', 'Amazonas'),
            ('BA', 'Bahia'),
            ('CE', 'Ceará'),
            ('DF', 'Distrito Federal'),
            ('ES', 'Espírito Santo'),
            ('GO', 'Goiás'),
            ('MA', 'Maranhão'),
            ('MT', 'Mato Grosso'),
            ('MS', 'Mato Grosso do Sul'),
            ('MG', 'Minas Gerais'),
            ('PA', 'Pará'),
            ('PB', 'Paraíba'),
            ('PR', 'Paraná'),
            ('PE', 'Pernambuco'),
            ('PI', 'Piauí'),
            ('RJ', 'Rio de Janeiro'),
            ('RN', 'Rio Grande do Norte'),
            ('RS', 'Rio Grande do Sul'),
            ('RO', 'Rondônia'),
            ('RR', 'Roraima'),
            ('SC', 'Santa Catarina'),
            ('SP', 'São Paulo'),
            ('SE', 'Sergipe'),
            ('TO', 'Tocantins')
        """
    )

    # =========================================================
    # 3. Classificação das situações
    # =========================================================

    op.execute(
        """
        CREATE TABLE status_map (
            situacao_norm TEXT PRIMARY KEY,
            exibicao TEXT NOT NULL,

            categoria TEXT NOT NULL
                CHECK (
                    categoria IN (
                        'venda_valida',
                        'cancelamento_devolucao',
                        'nao_contabilizado'
                    )
                ),

            observacao TEXT
        )
        """
    )

    op.execute(
        """
        INSERT INTO status_map (
            situacao_norm,
            exibicao,
            categoria,
            observacao
        )
        VALUES
            (
                'atendido',
                'Atendido',
                'venda_valida',
                'Venda válida'
            ),
            (
                'verificado',
                'Verificado',
                'venda_valida',
                'Situação encontrada em arquivos antigos'
            ),
            (
                'full magalu',
                'FULL MAGALU',
                'venda_valida',
                'Venda válida'
            ),
            (
                'entregue',
                'Entregue',
                'venda_valida',
                'Venda válida'
            ),
            (
                'enviado',
                'Enviado',
                'venda_valida',
                'Venda válida'
            ),
            (
                'cancelado',
                'Cancelado',
                'cancelamento_devolucao',
                'Cancelamento'
            ),
            (
                'devolvido',
                'DEVOLVIDO',
                'cancelamento_devolucao',
                'Devolução'
            ),
            (
                'não entregue (full)',
                'Não entregue (full)',
                'cancelamento_devolucao',
                'Não entregue'
            ),
            (
                'a caminho',
                'A CAMINHO',
                'nao_contabilizado',
                'Ainda não contabilizado'
            ),
            (
                'aguardando coleta',
                'Aguardando Coleta',
                'nao_contabilizado',
                'Ainda não contabilizado'
            ),
            (
                'aguardando envio',
                'Aguardando Envio',
                'nao_contabilizado',
                'Ainda não contabilizado'
            ),
            (
                'completado',
                'Completado',
                'nao_contabilizado',
                'Fora das métricas conforme decisão atual'
            ),
            (
                'em andamento',
                'Em andamento',
                'nao_contabilizado',
                'Ainda não contabilizado'
            ),
            (
                'em digitação',
                'Em digitação',
                'nao_contabilizado',
                'Ainda não contabilizado'
            ),
            (
                'envio full',
                'envio full',
                'nao_contabilizado',
                'Ainda não contabilizado'
            )
        """
    )

    # =========================================================
    # 4. Alíquotas
    # =========================================================

    op.execute(
        """
        CREATE TABLE aliquotas (
            vigente_desde DATE PRIMARY KEY,

            aliquota NUMERIC(6, 4) NOT NULL
                CHECK (aliquota >= 0 AND aliquota <= 1)
        )
        """
    )

    op.execute(
        """
        INSERT INTO aliquotas (
            vigente_desde,
            aliquota
        )
        VALUES ('2000-01-01', 0.09)
        """
    )

    # =========================================================
    # 5. Aliases de plataforma e loja
    # =========================================================

    op.execute(
        """
        CREATE TABLE value_aliases (
            id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

            campo TEXT NOT NULL
                CHECK (campo IN ('nome', 'plataforma', 'loja')),

            valor_origem_norm TEXT NOT NULL,
            valor_canonico TEXT NOT NULL,

            ativo BOOLEAN NOT NULL DEFAULT TRUE,

            UNIQUE (campo, valor_origem_norm)
        )
        """
    )

    op.execute(
        """
        INSERT INTO value_aliases (
            campo,
            valor_origem_norm,
            valor_canonico
        )
        VALUES
            (
                'plataforma',
                'integracommerce',
                'Magalu'
            ),
            (
                'plataforma',
                'mercadoshopsml',
                'Mercado Livre'
            ),
            (
                'loja',
                'ml - full',
                'FULL'
            ),
            (
                'loja',
                'somente para exportar anúncios',
                'MERCADO LIVRE'
            ),
            (
                'loja',
                'magalu-2',
                'MAGALU'
            )
        """
    )

    # =========================================================
    # 6. Regras de autopreenchimento
    # =========================================================

    op.execute(
        """
        CREATE TABLE fill_rules (
            id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

            prioridade INTEGER NOT NULL DEFAULT 100,

            se_nome TEXT,
            se_plataforma TEXT,
            se_loja TEXT,

            define_nome TEXT,
            define_plataforma TEXT,
            define_loja TEXT,

            ativo BOOLEAN NOT NULL DEFAULT TRUE,

            criado_por BIGINT REFERENCES users(id),

            CHECK (
                se_nome IS NOT NULL
                OR se_plataforma IS NOT NULL
                OR se_loja IS NOT NULL
            ),

            CHECK (
                define_nome IS NOT NULL
                OR define_plataforma IS NOT NULL
                OR define_loja IS NOT NULL
            )
        )
        """
    )

    # =========================================================
    # 7. Lotes de importação
    # =========================================================

    op.execute(
        """
        CREATE TABLE import_batches (
            id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

            nome_arquivo TEXT NOT NULL,
            arquivo_sha256 TEXT NOT NULL,
            caminho_arquivo TEXT NOT NULL,

            enviado_por BIGINT NOT NULL REFERENCES users(id),
            enviado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),

            data_min DATE,
            data_max DATE,

            total_linhas INTEGER,
            linhas_validas INTEGER,
            linhas_invalidas INTEGER,
            linhas_duplicadas INTEGER,

            status TEXT NOT NULL DEFAULT 'processando'
                CHECK (
                    status IN (
                        'processando',
                        'aguardando_revisao',
                        'aplicado',
                        'rejeitado',
                        'erro'
                    )
                ),

            resumo JSONB,
            aplicado_em TIMESTAMPTZ
        )
        """
    )

    op.execute(
        """
        CREATE INDEX import_batches_sha_ix
        ON import_batches (arquivo_sha256)
        """
    )

    # =========================================================
    # 8. Vendas oficiais
    # =========================================================

    op.execute(
        """
        CREATE TABLE sales (
            id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

            numero_pedido BIGINT NOT NULL UNIQUE,
            data DATE NOT NULL,

            nome TEXT,
            plataforma TEXT,
            loja TEXT,

            numero_nota TEXT,
            contato TEXT,
            uf TEXT,

            valor_total NUMERIC(14, 2) NOT NULL,
            custo_frete NUMERIC(14, 2) NOT NULL DEFAULT 0,
            taxa_comissao NUMERIC(14, 2) NOT NULL DEFAULT 0,
            total_produtos NUMERIC(14, 2),
            preco_custo NUMERIC(14, 2) NOT NULL DEFAULT 0,

            situacao TEXT NOT NULL,

            situacao_norm TEXT
                GENERATED ALWAYS AS (
                    LOWER(BTRIM(situacao))
                ) STORED,

            loja_norm TEXT
                GENERATED ALWAYS AS (
                    LOWER(BTRIM(COALESCE(loja, '')))
                ) STORED,

            plataforma_norm TEXT
                GENERATED ALWAYS AS (
                    LOWER(BTRIM(COALESCE(plataforma, '')))
                ) STORED,

            classificacao_manual BOOLEAN NOT NULL DEFAULT FALSE,

            lote_origem BIGINT NOT NULL
                REFERENCES import_batches(id),

            criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            atualizado_em TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
        """
    )

    op.execute(
        """
        CREATE INDEX sales_data_ix
        ON sales (data)
        """
    )

    op.execute(
        """
        CREATE INDEX sales_situacao_ix
        ON sales (situacao_norm)
        """
    )

    op.execute(
        """
        CREATE INDEX sales_plataforma_ix
        ON sales (plataforma_norm)
        """
    )

    op.execute(
        """
        CREATE INDEX sales_loja_ix
        ON sales (loja_norm)
        """
    )

    op.execute(
        """
        CREATE INDEX sales_uf_ix
        ON sales (uf)
        """
    )

    op.execute(
        """
        CREATE INDEX sales_nota_ix
        ON sales (numero_nota, plataforma_norm)
        WHERE numero_nota IS NOT NULL
        """
    )

    # =========================================================
    # 9. Área de staging para os arquivos importados
    # =========================================================

    op.execute(
        """
        CREATE TABLE sales_staging (
            id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

            lote_id BIGINT NOT NULL
                REFERENCES import_batches(id)
                ON DELETE CASCADE,

            linha_origem INTEGER NOT NULL,

            numero_pedido BIGINT,
            data DATE,

            nome TEXT,
            plataforma TEXT,
            loja TEXT,
            numero_nota TEXT,
            contato TEXT,
            uf TEXT,

            valor_total NUMERIC(14, 2),
            custo_frete NUMERIC(14, 2),
            taxa_comissao NUMERIC(14, 2),
            total_produtos NUMERIC(14, 2),
            preco_custo NUMERIC(14, 2),

            situacao TEXT,

            linha_original JSONB NOT NULL,

            diagnostico TEXT NOT NULL DEFAULT 'pendente'
                CHECK (
                    diagnostico IN (
                        'pendente',
                        'novo',
                        'identico',
                        'atualiza_situacao',
                        'atualiza_nota',
                        'divergencia',
                        'duplicado_no_arquivo',
                        'invalido'
                    )
                ),

            avisos TEXT[] NOT NULL DEFAULT '{}',
            mensagem TEXT,

            decisao TEXT
                CHECK (decisao IN ('aplicar', 'ignorar')),

            decidido_por BIGINT REFERENCES users(id)
        )
        """
    )

    op.execute(
        """
        CREATE INDEX staging_lote_ix
        ON sales_staging (lote_id, diagnostico)
        """
    )

    op.execute(
        """
        CREATE INDEX staging_pedido_ix
        ON sales_staging (numero_pedido)
        """
    )

    # =========================================================
    # 10. Histórico das alterações nas vendas
    # =========================================================

    op.execute(
        """
        CREATE TABLE sales_change_log (
            id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

            sale_id BIGINT NOT NULL
                REFERENCES sales(id),

            campo TEXT NOT NULL,
            valor_anterior TEXT,
            valor_novo TEXT,

            origem TEXT NOT NULL
                CHECK (origem IN ('importacao', 'manual', 'regra')),

            lote_id BIGINT REFERENCES import_batches(id),
            usuario_id BIGINT REFERENCES users(id),

            alterado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            motivo TEXT
        )
        """
    )

    op.execute(
        """
        CREATE INDEX change_log_sale_ix
        ON sales_change_log (sale_id, alterado_em)
        """
    )

    # =========================================================
    # 11. Regras fiscais configuráveis
    # =========================================================

    op.execute(
        """
        CREATE TABLE fiscal_rules (
            id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

            campo TEXT NOT NULL
                CHECK (campo IN ('loja', 'plataforma', 'situacao')),

            valor_norm TEXT NOT NULL,
            valor_exibicao TEXT NOT NULL,

            descricao TEXT,

            vigente_desde DATE NOT NULL,
            vigente_ate DATE,

            ativo BOOLEAN NOT NULL DEFAULT TRUE,

            criado_por BIGINT REFERENCES users(id),
            criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),

            CHECK (
                vigente_ate IS NULL
                OR vigente_ate >= vigente_desde
            )
        )
        """
    )

    op.execute(
        """
        CREATE UNIQUE INDEX fiscal_rules_uq
        ON fiscal_rules (
            campo,
            valor_norm,
            vigente_desde
        )
        """
    )

    # Regras herdadas do Power BI
    op.execute(
        """
        INSERT INTO fiscal_rules (
            campo,
            valor_norm,
            valor_exibicao,
            descricao,
            vigente_desde
        )
        VALUES
            (
                'loja',
                'full',
                'FULL',
                'Nome da Loja = FULL',
                '2000-01-01'
            ),
            (
                'situacao',
                'full magalu',
                'FULL MAGALU',
                'Situação = FULL MAGALU',
                '2000-01-01'
            )
        """
    )

    # =========================================================
    # 12. Auditoria de alterações nas configurações
    # =========================================================

    op.execute(
        """
        CREATE TABLE config_audit (
            id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

            tabela TEXT NOT NULL,
            registro_id BIGINT,

            acao TEXT NOT NULL
                CHECK (
                    acao IN (
                        'criar',
                        'editar',
                        'encerrar',
                        'desativar'
                    )
                ),

            antes JSONB,
            depois JSONB,

            usuario_id BIGINT REFERENCES users(id),
            em TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
        """
    )

    op.execute(
        """
        CREATE INDEX config_audit_ix
        ON config_audit (tabela, registro_id, em)
        """
    )

    # =========================================================
    # 13. View de vendas e métricas
    # =========================================================

    op.execute(
        """
        CREATE VIEW v_sales AS
        WITH base AS (
            SELECT
                s.*,

                (
                    s.numero_nota IS NOT NULL
                ) AS fiscal_por_nota,

                EXISTS (
                    SELECT 1
                    FROM fiscal_rules fr
                    WHERE fr.ativo = TRUE
                      AND s.data >= fr.vigente_desde
                      AND (
                          fr.vigente_ate IS NULL
                          OR s.data <= fr.vigente_ate
                      )
                      AND fr.valor_norm = CASE fr.campo
                          WHEN 'loja'
                              THEN s.loja_norm
                          WHEN 'plataforma'
                              THEN s.plataforma_norm
                          WHEN 'situacao'
                              THEN s.situacao_norm
                      END
                ) AS fiscal_por_regra

            FROM sales s
        ),

        calculada AS (
            SELECT
                b.*,

                COALESCE(
                    sm.categoria,
                    'nao_classificada'
                ) AS categoria,

                COALESCE(
                    u.nome,
                    b.uf
                ) AS uf_nome,

                (
                    b.fiscal_por_nota
                    OR b.fiscal_por_regra
                ) AS gera_fiscal,

                CASE
                    WHEN (
                        b.fiscal_por_nota
                        OR b.fiscal_por_regra
                    )
                    THEN b.valor_total * al.aliquota
                    ELSE 0
                END AS valor_nota

            FROM base b

            LEFT JOIN status_map sm
                ON sm.situacao_norm = b.situacao_norm

            LEFT JOIN ufs u
                ON u.sigla = UPPER(BTRIM(b.uf))

            LEFT JOIN LATERAL (
                SELECT a.aliquota
                FROM aliquotas a
                WHERE a.vigente_desde <= b.data
                ORDER BY a.vigente_desde DESC
                LIMIT 1
            ) al ON TRUE
        )

        SELECT
            id,
            numero_pedido,
            data,
            nome,
            plataforma,
            loja,
            numero_nota,
            contato,
            uf,
            uf_nome,

            valor_total,
            custo_frete,
            taxa_comissao,
            total_produtos,
            preco_custo,

            situacao,
            categoria,

            (
                categoria = 'venda_valida'
            ) AS eh_venda_valida,

            gera_fiscal,
            fiscal_por_nota,
            fiscal_por_regra,

            (
                categoria = 'venda_valida'
                AND gera_fiscal
            ) AS eh_fiscal,

            valor_nota,

            CASE
                WHEN categoria = 'venda_valida'
                THEN taxa_comissao + preco_custo + valor_nota
                ELSE 0
            END AS custos

        FROM calculada
        """
    )


def downgrade() -> None:
    """
    Remove o schema inicial.
    """

    op.execute("DROP VIEW IF EXISTS v_sales")

    op.execute("DROP TABLE IF EXISTS config_audit")
    op.execute("DROP TABLE IF EXISTS fiscal_rules")
    op.execute("DROP TABLE IF EXISTS sales_change_log")
    op.execute("DROP TABLE IF EXISTS sales_staging")
    op.execute("DROP TABLE IF EXISTS sales")
    op.execute("DROP TABLE IF EXISTS import_batches")
    op.execute("DROP TABLE IF EXISTS fill_rules")
    op.execute("DROP TABLE IF EXISTS value_aliases")
    op.execute("DROP TABLE IF EXISTS aliquotas")
    op.execute("DROP TABLE IF EXISTS status_map")
    op.execute("DROP TABLE IF EXISTS ufs")
    op.execute("DROP TABLE IF EXISTS users")
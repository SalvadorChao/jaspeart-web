BEGIN;

CREATE TYPE public.pim_operation AS ENUM
    ('TYPE', 'SALE_FORM', 'ATTRIBUTE', 'COLOR', 'TECHNIQUES', 'MEMBERSHIP', 'REVIEW');
CREATE TYPE public.pim_proposal_status AS ENUM ('PENDING', 'ACCEPTED', 'REJECTED');
CREATE TYPE public.pim_decision_mode AS ENUM ('AUTO', 'HUMAN');

CREATE TABLE public.pim_catalog_revision (
    id smallint PRIMARY KEY CHECK (id = 1),
    revision bigint NOT NULL DEFAULT 0 CHECK (revision >= 0)
);
INSERT INTO public.pim_catalog_revision (id) VALUES (1);

CREATE TABLE public.pim_batch (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at timestamptz(3) NOT NULL DEFAULT now(),
    source_ref text NOT NULL
);

CREATE TABLE public.pim_proposal (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    batch_id uuid NOT NULL REFERENCES public.pim_batch ON DELETE RESTRICT ON UPDATE RESTRICT,
    operation public.pim_operation NOT NULL,
    product_id uuid NOT NULL REFERENCES public.product ON DELETE RESTRICT ON UPDATE RESTRICT,
    definition_id uuid REFERENCES public.attribute_definition ON DELETE RESTRICT ON UPDATE RESTRICT,
    payload_version integer NOT NULL CHECK (payload_version > 0),
    before jsonb,
    candidate jsonb NOT NULL CHECK (jsonb_typeof(candidate) = 'object'),
    impact jsonb NOT NULL CHECK (jsonb_typeof(impact) = 'object'),
    expected_revision bigint NOT NULL CHECK (expected_revision >= 0),
    dedupe_key text NOT NULL UNIQUE,
    status public.pim_proposal_status NOT NULL DEFAULT 'PENDING',
    decided_at timestamptz(3),
    decided_by text,
    decision_mode public.pim_decision_mode,
    CHECK ((operation = 'ATTRIBUTE') = (definition_id IS NOT NULL)),
    CHECK (
        (status = 'PENDING' AND num_nonnulls(decided_at, decided_by, decision_mode) = 0)
        OR (status <> 'PENDING' AND num_nonnulls(decided_at, decided_by, decision_mode) = 3
            AND length(btrim(decided_by)) > 0 AND (status <> 'REJECTED' OR decision_mode = 'HUMAN'))
    )
);
CREATE INDEX pim_proposal_batch_id_status_idx ON public.pim_proposal (batch_id, status);
CREATE INDEX pim_proposal_product_id_idx ON public.pim_proposal (product_id);

CREATE TABLE public.pim_proposal_evidence (
    proposal_id uuid NOT NULL REFERENCES public.pim_proposal ON DELETE CASCADE ON UPDATE RESTRICT,
    evidence_id uuid NOT NULL REFERENCES public.pim_evidence ON DELETE RESTRICT ON UPDATE RESTRICT,
    PRIMARY KEY (proposal_id, evidence_id)
);

CREATE FUNCTION public.pim_guard_decision() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'DELETE' OR OLD.status <> 'PENDING' OR NEW.status = 'PENDING'
        OR (to_jsonb(OLD) - ARRAY['status','decided_at','decided_by','decision_mode']) IS DISTINCT FROM
           (to_jsonb(NEW) - ARRAY['status','decided_at','decided_by','decision_mode'])
    THEN
        RAISE EXCEPTION 'PIM proposals permit a single decision' USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END
$$;
CREATE TRIGGER pim_proposal_guard_decision BEFORE UPDATE OR DELETE ON public.pim_proposal
    FOR EACH ROW EXECUTE FUNCTION public.pim_guard_decision();

CREATE FUNCTION public.pim_bump_catalog_revision() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    UPDATE public.pim_catalog_revision SET revision = revision + 1 WHERE id = 1;
    RETURN NULL;
END
$$;

DO $$
DECLARE name text;
BEGIN
    FOREACH name IN ARRAY ARRAY[
        'product', 'product_range', 'range_color', 'range_presentation', 'color_classification',
        'color_classification_secondary', 'technique_assignment', 'technique_assignment_member',
        'attribute_value', 'attribute_value_option', 'product_type_attribute', 'attribute_definition',
        'attribute_option', 'product_type', 'technique', 'color_family', 'brand'
    ] LOOP
        EXECUTE format('CREATE TRIGGER pim_revision AFTER INSERT OR UPDATE OR DELETE OR TRUNCATE '
                       'ON public.%I FOR EACH STATEMENT EXECUTE FUNCTION public.pim_bump_catalog_revision()', name);
    END LOOP;
END
$$;

CREATE FUNCTION public.pim_resolve(product_ids uuid[])
RETURNS TABLE (product_id uuid, resolved jsonb)
LANGUAGE sql STABLE SET search_path = pg_catalog, public AS $$
    WITH selected AS (
        SELECT p.*, b.name AS brand, pt.code AS type_code,
               r.id AS active_range, r.parent_id,
               CASE WHEN r.id IS NOT NULL THEN p.range_presentation_id END AS active_presentation,
               CASE WHEN r.id IS NOT NULL THEN p.range_color_id END AS active_color
        FROM public.product p
        LEFT JOIN public.brand b ON b.id = p.brand_id
        LEFT JOIN public.product_type pt ON pt.id = p.product_type_id
        LEFT JOIN public.product_range r ON r.id = p.range_id AND r.brand_id = p.brand_id
        WHERE p.id = ANY(product_ids)
    ),
    applicable AS (
        SELECT p.id AS product_id, d.*, p.sale_form
        FROM selected p JOIN public.product_type_attribute ta USING (product_type_id)
        JOIN public.attribute_definition d ON d.id = ta.definition_id
    ),
    attribute_owners AS (
        SELECT p.id AS product_id, owner.level, owner.kind, owner.id
        FROM selected p CROSS JOIN LATERAL (VALUES
            (1, 'SKU', p.id), (2, 'PRESENTATION', p.active_presentation), (2, 'COLOR', p.active_color),
            (3, 'RANGE', p.active_range), (4, 'RANGE', p.parent_id)
        ) owner(level, kind, id) WHERE owner.id IS NOT NULL
    ),
    matches AS (
        SELECT o.product_id, v.definition_id, o.level, o.kind AS owner_kind, v.evidence_id, v.state,
               CASE WHEN v.state = 'VALUE' THEN CASE v.kind
                    WHEN 'TEXT' THEN to_jsonb(v.text_value)
                    WHEN 'INTEGER' THEN to_jsonb(v.int_value)
                    WHEN 'DECIMAL' THEN to_jsonb(v.decimal_value)
                    WHEN 'BOOLEAN' THEN to_jsonb(v.boolean_value)
                    WHEN 'ENUM_ONE' THEN to_jsonb(option.code)
                    WHEN 'ENUM_MANY' THEN COALESCE((
                        SELECT jsonb_agg(ao.code ORDER BY ao.code)
                        FROM public.attribute_value_option vo JOIN public.attribute_option ao ON ao.id = vo.option_id
                        WHERE vo.value_id = v.id
                    ), '[]'::jsonb)
                    WHEN 'TEXT_LIST' THEN to_jsonb(v.text_items)
                    WHEN 'NUMERIC_INTERVAL' THEN jsonb_build_object('min', v.min_value, 'max', v.max_value)
               END END AS value
        FROM attribute_owners o
        JOIN public.attribute_value v ON
            (o.kind = 'SKU' AND v.product_id = o.id) OR
            (o.kind = 'PRESENTATION' AND v.presentation_id = o.id) OR
            (o.kind = 'COLOR' AND v.color_id = o.id) OR
            (o.kind = 'RANGE' AND v.range_id = o.id)
        JOIN applicable a ON a.product_id = o.product_id AND a.id = v.definition_id
        JOIN selected p ON p.id = o.product_id
        LEFT JOIN public.attribute_option option ON option.id = v.option_id
        WHERE (v.sale_scope = 'BOTH' OR v.sale_scope::text = a.sale_form::text)
          AND (v.context_hash IS NULL OR v.context_hash = md5(jsonb_build_array(
              p.brand_id, p.product_type_id, p.sale_form, p.active_range, p.active_presentation, p.active_color
          )::text))
    ),
    ranked AS (
        SELECT *, dense_rank() OVER (PARTITION BY product_id, definition_id ORDER BY level) AS precedence
        FROM matches
    ),
    effective AS (
        SELECT product_id, definition_id,
               count(DISTINCT jsonb_build_array(state, value)) > 1 AS conflict,
               min(state::text) AS state, (jsonb_agg(value ORDER BY owner_kind) -> 0) AS value,
               jsonb_agg(jsonb_build_object('owner', owner_kind, 'evidence_id', evidence_id,
                                            'state', state, 'value', value) ORDER BY owner_kind) AS sources
        FROM ranked WHERE precedence = 1 GROUP BY product_id, definition_id
    ),
    attributes AS (
        SELECT a.product_id, jsonb_object_agg(a.code, jsonb_build_object(
            'kind', a.kind, 'unit', a.canonical_unit,
            'state', CASE WHEN e.conflict THEN 'CONFLICT' ELSE coalesce(e.state, 'UNINFORMED') END,
            'value', CASE WHEN NOT e.conflict AND e.state = 'VALUE' THEN e.value END,
            'sources', coalesce(e.sources, '[]'::jsonb)
        )) AS data
        FROM applicable a LEFT JOIN effective e ON e.product_id = a.product_id AND e.definition_id = a.id
        GROUP BY a.product_id
    )
    SELECT p.id, jsonb_build_object(
        'id', p.id, 'erp_code', p.erp_code, 'erp_name', p.erp_name, 'brand_id', p.brand_id, 'brand', p.brand,
        'type', p.type_code, 'type_evidence_id', p.product_type_evidence_id,
        'sale_form', p.sale_form, 'sale_form_evidence_id', p.sale_form_evidence_id,
        'range_id', p.active_range, 'membership_evidence_id', p.membership_evidence_id,
        'presentation_id', p.active_presentation, 'color_id', p.active_color,
        'price', p.price, 'stock_quantity', p.stock_quantity, 'stock_status', p.stock_status,
        'catalog_status', p.catalog_status, 'quality_reason', p.quality_reason,
        'commercial_status', p.commercial_status, 'is_published', p.is_published,
        'attributes', coalesce(a.data, '{}'::jsonb), 'techniques', t.data, 'color_classification', c.data,
        'invalid_membership', p.range_id IS NOT NULL AND p.active_range IS NULL
    )
    FROM selected p
    LEFT JOIN attributes a ON a.product_id = p.id
    LEFT JOIN LATERAL (
        SELECT jsonb_build_object('evidence_id', ta.evidence_id, 'owner_id', coalesce(ta.product_id, ta.range_id),
            'members', coalesce((
                SELECT jsonb_agg(jsonb_build_object('code', tx.code, 'evidence_id', tm.evidence_id) ORDER BY tx.code)
                FROM public.technique_assignment_member tm JOIN public.technique tx ON tx.id = tm.technique_id
                WHERE tm.assignment_id = ta.id
            ), '[]'::jsonb)) AS data
        FROM public.technique_assignment ta
        WHERE (ta.product_id = p.id OR ta.range_id IN (p.active_range, p.parent_id))
          AND (ta.sale_scope = 'BOTH' OR ta.sale_scope::text = p.sale_form::text)
        ORDER BY CASE WHEN ta.product_id = p.id THEN 1 WHEN ta.range_id = p.active_range THEN 2 ELSE 3 END
        LIMIT 1
    ) t ON true
    LEFT JOIN LATERAL (
        SELECT jsonb_build_object('primary', f.code, 'evidence_id', cc.evidence_id, 'secondary', coalesce((
            SELECT jsonb_agg(jsonb_build_object('code', sf.code, 'evidence_id', sc.evidence_id) ORDER BY sf.code)
            FROM public.color_classification_secondary sc JOIN public.color_family sf ON sf.id = sc.family_id
            WHERE sc.classification_id = cc.id
        ), '[]'::jsonb)) AS data
        FROM public.color_classification cc JOIN public.color_family f ON f.id = cc.primary_family_id
        WHERE cc.range_color_id = p.active_color OR (p.active_color IS NULL AND cc.product_id = p.id)
    ) c ON true;
$$;

COMMIT;

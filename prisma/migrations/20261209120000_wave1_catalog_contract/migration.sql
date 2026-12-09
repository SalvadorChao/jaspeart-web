BEGIN;

LOCK TABLE public.subfamily, public.product_range, public.product, public.product_image
    IN ACCESS EXCLUSIVE MODE;

DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM public.subfamily) THEN
        RAISE EXCEPTION 'Subfamily contiene datos; revisar los vínculos antes de retirar family_id';
    END IF;
    IF EXISTS (SELECT 1 FROM public.product_range)
       OR EXISTS (SELECT 1 FROM public.product WHERE range_id IS NOT NULL)
       OR EXISTS (SELECT 1 FROM public.product_image WHERE range_id IS NOT NULL) THEN
        RAISE EXCEPTION 'ProductRange contiene datos o referencias; revisar antes de migrar';
    END IF;
    IF EXISTS (SELECT 1 FROM public.product WHERE is_published) THEN
        RAISE EXCEPTION 'Hay productos publicados sin evaluación contractual; revisar antes de migrar';
    END IF;
END
$$;

CREATE TYPE public.catalog_status_enum AS ENUM ('READY', 'BLOCKED');

ALTER TABLE public.subfamily
    DROP CONSTRAINT subfamily_family_id_fkey,
    DROP COLUMN family_id RESTRICT;

ALTER TABLE public.product_image
    DROP CONSTRAINT product_image_range_id_fkey,
    DROP COLUMN range_id RESTRICT;

ALTER TABLE public.product
    DROP CONSTRAINT product_range_id_fkey,
    DROP COLUMN range_id RESTRICT,
    ALTER COLUMN price TYPE numeric(18, 4),
    ADD COLUMN size_code text,
    ADD COLUMN format text,
    ADD COLUMN catalog_status public.catalog_status_enum,
    ADD COLUMN quality_reason text,
    ADD CONSTRAINT product_catalog_quality_check CHECK (
        CASE catalog_status
            WHEN 'READY' THEN
                price IS NOT NULL AND price > 0 AND price < 'Infinity'::numeric
                AND quality_reason IS NOT NULL AND quality_reason = 'READY'
            WHEN 'BLOCKED' THEN
                price IS NULL AND NOT is_published
                AND quality_reason IS NOT NULL AND quality_reason ~ '[^[:space:]]'
                AND quality_reason <> 'READY'
            ELSE quality_reason IS NULL AND NOT is_published
        END
    );

DROP TABLE public.product_range RESTRICT;

COMMIT;

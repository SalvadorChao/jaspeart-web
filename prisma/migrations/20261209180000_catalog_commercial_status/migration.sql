BEGIN;

CREATE TYPE public.commercial_status_enum AS ENUM ('APPROVED', 'PROVISIONAL', 'OUT_OF_SCOPE');

ALTER TABLE public.product
    ADD COLUMN commercial_status public.commercial_status_enum NOT NULL DEFAULT 'OUT_OF_SCOPE';

UPDATE public.product SET is_published = false WHERE is_published;

ALTER TABLE public.product
    ADD CONSTRAINT product_commercial_publication_check CHECK (
        NOT is_published OR (
            commercial_status = 'APPROVED' AND catalog_status IS NOT DISTINCT FROM 'READY'
        )
    );

COMMIT;

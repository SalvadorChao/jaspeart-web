BEGIN;

ALTER TABLE public.pim_batch ADD COLUMN input_hash text, ADD COLUMN manifest jsonb,
    ADD CHECK ((input_hash IS NULL AND manifest IS NULL) OR
               (input_hash IS NOT NULL AND input_hash ~ '^[0-9a-f]{64}$' AND
                manifest IS NOT NULL AND jsonb_typeof(manifest) = 'object'));
CREATE UNIQUE INDEX pim_batch_input_hash_key ON public.pim_batch (input_hash);

CREATE TABLE public.external_source (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    code text NOT NULL,
    editor text NOT NULL,
    kind public.pim_evidence_source NOT NULL CHECK (kind IN ('MANUFACTURER', 'SUPPLIER', 'EDITORIAL')),
    home_url text NOT NULL
);
CREATE UNIQUE INDEX external_source_code_key ON public.external_source (code);

CREATE TABLE public.external_snapshot (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    source_id uuid NOT NULL REFERENCES public.external_source ON DELETE RESTRICT ON UPDATE RESTRICT,
    url text NOT NULL,
    captured_at timestamptz(3) NOT NULL,
    fingerprint text NOT NULL CHECK (fingerprint ~ '^[0-9a-f]{64}$'),
    storage_key text,
    content_hash text CHECK (content_hash ~ '^[0-9a-f]{64}$'),
    manifest jsonb NOT NULL CHECK (jsonb_typeof(manifest) = 'object'),
    CHECK ((storage_key IS NULL) = (content_hash IS NULL))
);
CREATE UNIQUE INDEX external_snapshot_fingerprint_key ON public.external_snapshot (fingerprint);
CREATE INDEX external_snapshot_source_id_idx ON public.external_snapshot (source_id);

CREATE TABLE public.external_record (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    snapshot_id uuid NOT NULL REFERENCES public.external_snapshot ON DELETE RESTRICT ON UPDATE RESTRICT,
    kind text NOT NULL CHECK (kind IN ('GAMA', 'COLOR', 'PRESENTACION', 'REFERENCIA_COMERCIAL')),
    local_key text NOT NULL,
    locator text NOT NULL,
    extractor text NOT NULL,
    payload jsonb NOT NULL CHECK (jsonb_typeof(payload) = 'object')
);
CREATE UNIQUE INDEX external_record_snapshot_id_extractor_kind_local_key_key
    ON public.external_record (snapshot_id, extractor, kind, local_key);

ALTER TABLE public.pim_evidence ADD COLUMN external_record_id uuid
    REFERENCES public.external_record ON DELETE RESTRICT ON UPDATE RESTRICT;
ALTER TABLE public.pim_evidence ADD CHECK (external_record_id IS NULL OR source_kind IN ('MANUFACTURER','SUPPLIER','EDITORIAL'));
CREATE INDEX pim_evidence_external_record_id_idx ON public.pim_evidence (external_record_id);

CREATE TABLE public.media_asset (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    storage_key text NOT NULL,
    content_hash text NOT NULL CHECK (content_hash ~ '^[0-9a-f]{64}$'),
    mime_type text NOT NULL CHECK (mime_type LIKE 'image/%'),
    width integer CHECK (width > 0),
    height integer CHECK (height > 0),
    source_evidence_id uuid NOT NULL REFERENCES public.pim_evidence ON DELETE RESTRICT ON UPDATE RESTRICT,
    rights_evidence_id uuid NOT NULL REFERENCES public.pim_evidence ON DELETE RESTRICT ON UPDATE RESTRICT,
    rights_state text NOT NULL CHECK (rights_state IN ('PENDING','ALLOWED','REVOKED')),
    rights_valid_until timestamptz(3),
    derived_from_id uuid REFERENCES public.media_asset ON DELETE RESTRICT ON UPDATE RESTRICT,
    derivation_method text,
    CHECK ((width IS NULL) = (height IS NULL)),
    CHECK ((derived_from_id IS NULL AND derivation_method IS NULL) OR
           (derived_from_id IS NOT NULL AND derived_from_id <> id AND length(btrim(coalesce(derivation_method, ''))) > 0))
);
CREATE UNIQUE INDEX media_asset_storage_key_key ON public.media_asset (storage_key);
CREATE UNIQUE INDEX media_asset_content_hash_key ON public.media_asset (content_hash);
CREATE INDEX media_asset_derived_from_id_idx ON public.media_asset (derived_from_id);

CREATE FUNCTION public.pim_guard_acquisition() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'Acquisition records are immutable' USING ERRCODE = 'check_violation';
END
$$;
CREATE TRIGGER external_snapshot_immutable BEFORE UPDATE OR DELETE ON public.external_snapshot
    FOR EACH ROW EXECUTE FUNCTION public.pim_guard_acquisition();
CREATE TRIGGER external_record_immutable BEFORE UPDATE OR DELETE ON public.external_record
    FOR EACH ROW EXECUTE FUNCTION public.pim_guard_acquisition();
CREATE TRIGGER pim_acquisition_batch_immutable BEFORE UPDATE OR DELETE ON public.pim_batch
    FOR EACH ROW WHEN (OLD.input_hash IS NOT NULL) EXECUTE FUNCTION public.pim_guard_acquisition();

COMMIT;

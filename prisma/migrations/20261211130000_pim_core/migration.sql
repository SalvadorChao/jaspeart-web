BEGIN;

-- CreateEnum
CREATE TYPE "public"."sale_form" AS ENUM ('INDIVIDUAL', 'SET');

-- CreateEnum
CREATE TYPE "public"."sale_scope" AS ENUM ('INDIVIDUAL', 'SET', 'BOTH');

-- CreateEnum
CREATE TYPE "public"."attribute_kind" AS ENUM ('TEXT', 'INTEGER', 'DECIMAL', 'BOOLEAN', 'ENUM_ONE', 'ENUM_MANY', 'TEXT_LIST', 'NUMERIC_INTERVAL');

-- CreateEnum
CREATE TYPE "public"."attribute_state" AS ENUM ('VALUE', 'NOT_APPLICABLE', 'UNKNOWN_EXCEPTION');

-- CreateEnum
CREATE TYPE "public"."erp_basis" AS ENUM ('SIZE_CODE', 'FORMAT');

-- CreateEnum
CREATE TYPE "public"."pim_evidence_source" AS ENUM ('ERP', 'DW', 'ANALYTICS', 'MANUFACTURER', 'SUPPLIER', 'EDITORIAL');

-- CreateEnum
CREATE TYPE "public"."pim_evidence_method" AS ENUM ('CODE', 'AI', 'IMPORT', 'MANUAL');

-- AlterTable
ALTER TABLE "public"."product" ADD COLUMN     "commerce_name_evidence_id" UUID,
ADD COLUMN     "membership_evidence_id" UUID,
ADD COLUMN     "product_type_evidence_id" UUID,
ADD COLUMN     "product_type_id" UUID,
ADD COLUMN     "range_color_id" UUID,
ADD COLUMN     "range_id" UUID,
ADD COLUMN     "range_presentation_id" UUID,
ADD COLUMN     "sale_form" "public"."sale_form",
ADD COLUMN     "sale_form_evidence_id" UUID;

-- CreateTable
CREATE TABLE "public"."product_range" (
    "id" UUID NOT NULL DEFAULT gen_random_uuid(),
    "brand_id" UUID NOT NULL,
    "parent_id" UUID,
    "code" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "evidence_id" UUID NOT NULL,
    "shared_description" TEXT,
    "description_evidence_id" UUID,

    CONSTRAINT "product_range_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "public"."range_presentation" (
    "id" UUID NOT NULL DEFAULT gen_random_uuid(),
    "range_id" UUID NOT NULL,
    "code" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "evidence_id" UUID NOT NULL,
    "shared_description" TEXT,
    "description_evidence_id" UUID,

    CONSTRAINT "range_presentation_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "public"."range_color" (
    "id" UUID NOT NULL DEFAULT gen_random_uuid(),
    "range_id" UUID NOT NULL,
    "code" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "manufacturer_code" TEXT,
    "evidence_id" UUID NOT NULL,
    "shared_description" TEXT,
    "description_evidence_id" UUID,

    CONSTRAINT "range_color_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "public"."product_type" (
    "id" UUID NOT NULL DEFAULT gen_random_uuid(),
    "code" TEXT NOT NULL,
    "label" TEXT NOT NULL,

    CONSTRAINT "product_type_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "public"."technique" (
    "id" UUID NOT NULL DEFAULT gen_random_uuid(),
    "code" TEXT NOT NULL,
    "label" TEXT NOT NULL,

    CONSTRAINT "technique_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "public"."color_family" (
    "id" UUID NOT NULL DEFAULT gen_random_uuid(),
    "code" TEXT NOT NULL,
    "label" TEXT NOT NULL,

    CONSTRAINT "color_family_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "public"."attribute_definition" (
    "id" UUID NOT NULL DEFAULT gen_random_uuid(),
    "code" TEXT NOT NULL,
    "label" TEXT NOT NULL,
    "kind" "public"."attribute_kind" NOT NULL,
    "magnitude" TEXT,
    "canonical_unit" TEXT,
    "erp_basis" "public"."erp_basis",

    CONSTRAINT "attribute_definition_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "public"."product_type_attribute" (
    "product_type_id" UUID NOT NULL,
    "definition_id" UUID NOT NULL,
    "priority" INTEGER NOT NULL DEFAULT 0,

    CONSTRAINT "product_type_attribute_pkey" PRIMARY KEY ("product_type_id","definition_id")
);

-- CreateTable
CREATE TABLE "public"."attribute_option" (
    "id" UUID NOT NULL DEFAULT gen_random_uuid(),
    "definition_id" UUID NOT NULL,
    "kind" "public"."attribute_kind" NOT NULL,
    "code" TEXT NOT NULL,
    "label" TEXT NOT NULL,
    "aliases" TEXT[] DEFAULT ARRAY[]::TEXT[],

    CONSTRAINT "attribute_option_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "public"."attribute_value" (
    "id" UUID NOT NULL DEFAULT gen_random_uuid(),
    "definition_id" UUID NOT NULL,
    "kind" "public"."attribute_kind" NOT NULL,
    "state" "public"."attribute_state" NOT NULL,
    "product_id" UUID,
    "range_id" UUID,
    "presentation_id" UUID,
    "color_id" UUID,
    "sale_scope" "public"."sale_scope" NOT NULL,
    "evidence_id" UUID NOT NULL,
    "context_hash" TEXT,
    "text_value" TEXT,
    "int_value" INTEGER,
    "decimal_value" DECIMAL(18,6),
    "boolean_value" BOOLEAN,
    "option_id" UUID,
    "text_items" TEXT[] DEFAULT ARRAY[]::TEXT[],
    "min_value" DECIMAL(18,6),
    "max_value" DECIMAL(18,6),

    CONSTRAINT "attribute_value_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "public"."attribute_value_option" (
    "value_id" UUID NOT NULL,
    "definition_id" UUID NOT NULL,
    "option_id" UUID NOT NULL,
    "kind" "public"."attribute_kind" NOT NULL DEFAULT 'ENUM_MANY',
    "state" "public"."attribute_state" NOT NULL DEFAULT 'VALUE',

    CONSTRAINT "attribute_value_option_pkey" PRIMARY KEY ("value_id","option_id")
);

-- CreateTable
CREATE TABLE "public"."color_classification" (
    "id" UUID NOT NULL DEFAULT gen_random_uuid(),
    "product_id" UUID,
    "range_color_id" UUID,
    "primary_family_id" UUID NOT NULL,
    "evidence_id" UUID NOT NULL,

    CONSTRAINT "color_classification_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "public"."color_classification_secondary" (
    "classification_id" UUID NOT NULL,
    "primary_family_id" UUID NOT NULL,
    "family_id" UUID NOT NULL,
    "evidence_id" UUID NOT NULL,

    CONSTRAINT "color_classification_secondary_pkey" PRIMARY KEY ("classification_id","family_id")
);

-- CreateTable
CREATE TABLE "public"."technique_assignment" (
    "id" UUID NOT NULL DEFAULT gen_random_uuid(),
    "product_id" UUID,
    "range_id" UUID,
    "sale_scope" "public"."sale_scope" NOT NULL,
    "evidence_id" UUID NOT NULL,

    CONSTRAINT "technique_assignment_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "public"."technique_assignment_member" (
    "assignment_id" UUID NOT NULL,
    "technique_id" UUID NOT NULL,
    "evidence_id" UUID NOT NULL,

    CONSTRAINT "technique_assignment_member_pkey" PRIMARY KEY ("assignment_id","technique_id")
);

-- CreateTable
CREATE TABLE "public"."pim_evidence" (
    "id" UUID NOT NULL DEFAULT gen_random_uuid(),
    "source_kind" "public"."pim_evidence_source" NOT NULL,
    "source_ref" TEXT NOT NULL,
    "locator" TEXT NOT NULL,
    "source_version" TEXT,
    "source_hash" TEXT,
    "extracted_at" TIMESTAMPTZ(3) NOT NULL,
    "method" "public"."pim_evidence_method" NOT NULL,
    "literal" JSONB NOT NULL,
    "fingerprint" TEXT NOT NULL,

    CONSTRAINT "pim_evidence_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE INDEX "product_range_parent_id_idx" ON "public"."product_range"("parent_id");

-- CreateIndex
CREATE UNIQUE INDEX "product_range_brand_id_code_key" ON "public"."product_range"("brand_id", "code");

-- CreateIndex
CREATE UNIQUE INDEX "product_range_id_brand_id_key" ON "public"."product_range"("id", "brand_id");

-- CreateIndex
CREATE UNIQUE INDEX "range_presentation_range_id_code_key" ON "public"."range_presentation"("range_id", "code");

-- CreateIndex
CREATE UNIQUE INDEX "range_presentation_id_range_id_key" ON "public"."range_presentation"("id", "range_id");

-- CreateIndex
CREATE INDEX "range_color_range_id_manufacturer_code_idx" ON "public"."range_color"("range_id", "manufacturer_code");

-- CreateIndex
CREATE UNIQUE INDEX "range_color_range_id_code_key" ON "public"."range_color"("range_id", "code");

-- CreateIndex
CREATE UNIQUE INDEX "range_color_id_range_id_key" ON "public"."range_color"("id", "range_id");

-- CreateIndex
CREATE UNIQUE INDEX "product_type_code_key" ON "public"."product_type"("code");

-- CreateIndex
CREATE UNIQUE INDEX "technique_code_key" ON "public"."technique"("code");

-- CreateIndex
CREATE UNIQUE INDEX "color_family_code_key" ON "public"."color_family"("code");

-- CreateIndex
CREATE UNIQUE INDEX "attribute_definition_code_key" ON "public"."attribute_definition"("code");

-- CreateIndex
CREATE UNIQUE INDEX "attribute_definition_id_kind_key" ON "public"."attribute_definition"("id", "kind");

-- CreateIndex
CREATE INDEX "product_type_attribute_definition_id_idx" ON "public"."product_type_attribute"("definition_id");

-- CreateIndex
CREATE UNIQUE INDEX "attribute_option_definition_id_code_key" ON "public"."attribute_option"("definition_id", "code");

-- CreateIndex
CREATE UNIQUE INDEX "attribute_option_id_definition_id_key" ON "public"."attribute_option"("id", "definition_id");

-- CreateIndex
CREATE UNIQUE INDEX "attribute_value_id_definition_id_kind_state_key" ON "public"."attribute_value"("id", "definition_id", "kind", "state");

-- CreateIndex
CREATE INDEX "attribute_value_option_option_id_definition_id_idx" ON "public"."attribute_value_option"("option_id", "definition_id");

-- CreateIndex
CREATE UNIQUE INDEX "color_classification_product_id_key" ON "public"."color_classification"("product_id");

-- CreateIndex
CREATE UNIQUE INDEX "color_classification_range_color_id_key" ON "public"."color_classification"("range_color_id");

-- CreateIndex
CREATE INDEX "color_classification_primary_family_id_idx" ON "public"."color_classification"("primary_family_id");

-- CreateIndex
CREATE UNIQUE INDEX "color_classification_id_primary_family_id_key" ON "public"."color_classification"("id", "primary_family_id");

-- CreateIndex
CREATE INDEX "color_classification_secondary_family_id_classification_id_idx" ON "public"."color_classification_secondary"("family_id", "classification_id");

-- CreateIndex
CREATE UNIQUE INDEX "technique_assignment_product_id_key" ON "public"."technique_assignment"("product_id");

-- CreateIndex
CREATE UNIQUE INDEX "technique_assignment_range_id_key" ON "public"."technique_assignment"("range_id");

-- CreateIndex
CREATE INDEX "technique_assignment_member_technique_id_assignment_id_idx" ON "public"."technique_assignment_member"("technique_id", "assignment_id");

-- CreateIndex
CREATE UNIQUE INDEX "pim_evidence_fingerprint_key" ON "public"."pim_evidence"("fingerprint");

-- CreateIndex
CREATE INDEX "product_range_id_idx" ON "public"."product"("range_id");

-- CreateIndex
CREATE INDEX "product_range_presentation_id_idx" ON "public"."product"("range_presentation_id");

-- CreateIndex
CREATE INDEX "product_range_color_id_idx" ON "public"."product"("range_color_id");

-- CreateIndex
CREATE INDEX "product_product_type_id_idx" ON "public"."product"("product_type_id");

-- CreateIndex
CREATE INDEX "product_brand_id_idx" ON "public"."product"("brand_id");

-- AddForeignKey
ALTER TABLE "public"."product" ADD CONSTRAINT "product_product_type_id_fkey" FOREIGN KEY ("product_type_id") REFERENCES "public"."product_type"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."product" ADD CONSTRAINT "product_range_id_fkey" FOREIGN KEY ("range_id") REFERENCES "public"."product_range"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."product" ADD CONSTRAINT "product_range_presentation_id_range_id_fkey" FOREIGN KEY ("range_presentation_id", "range_id") REFERENCES "public"."range_presentation"("id", "range_id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."product" ADD CONSTRAINT "product_range_color_id_range_id_fkey" FOREIGN KEY ("range_color_id", "range_id") REFERENCES "public"."range_color"("id", "range_id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."product" ADD CONSTRAINT "product_membership_evidence_id_fkey" FOREIGN KEY ("membership_evidence_id") REFERENCES "public"."pim_evidence"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."product" ADD CONSTRAINT "product_product_type_evidence_id_fkey" FOREIGN KEY ("product_type_evidence_id") REFERENCES "public"."pim_evidence"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."product" ADD CONSTRAINT "product_sale_form_evidence_id_fkey" FOREIGN KEY ("sale_form_evidence_id") REFERENCES "public"."pim_evidence"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."product" ADD CONSTRAINT "product_commerce_name_evidence_id_fkey" FOREIGN KEY ("commerce_name_evidence_id") REFERENCES "public"."pim_evidence"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."product_range" ADD CONSTRAINT "product_range_description_evidence_id_fkey" FOREIGN KEY ("description_evidence_id") REFERENCES "public"."pim_evidence"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."product_range" ADD CONSTRAINT "product_range_brand_id_fkey" FOREIGN KEY ("brand_id") REFERENCES "public"."brand"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."product_range" ADD CONSTRAINT "product_range_parent_id_brand_id_fkey" FOREIGN KEY ("parent_id", "brand_id") REFERENCES "public"."product_range"("id", "brand_id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."product_range" ADD CONSTRAINT "product_range_evidence_id_fkey" FOREIGN KEY ("evidence_id") REFERENCES "public"."pim_evidence"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."range_presentation" ADD CONSTRAINT "range_presentation_description_evidence_id_fkey" FOREIGN KEY ("description_evidence_id") REFERENCES "public"."pim_evidence"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."range_presentation" ADD CONSTRAINT "range_presentation_range_id_fkey" FOREIGN KEY ("range_id") REFERENCES "public"."product_range"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."range_presentation" ADD CONSTRAINT "range_presentation_evidence_id_fkey" FOREIGN KEY ("evidence_id") REFERENCES "public"."pim_evidence"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."range_color" ADD CONSTRAINT "range_color_description_evidence_id_fkey" FOREIGN KEY ("description_evidence_id") REFERENCES "public"."pim_evidence"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."range_color" ADD CONSTRAINT "range_color_range_id_fkey" FOREIGN KEY ("range_id") REFERENCES "public"."product_range"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."range_color" ADD CONSTRAINT "range_color_evidence_id_fkey" FOREIGN KEY ("evidence_id") REFERENCES "public"."pim_evidence"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."product_type_attribute" ADD CONSTRAINT "product_type_attribute_product_type_id_fkey" FOREIGN KEY ("product_type_id") REFERENCES "public"."product_type"("id") ON DELETE CASCADE ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."product_type_attribute" ADD CONSTRAINT "product_type_attribute_definition_id_fkey" FOREIGN KEY ("definition_id") REFERENCES "public"."attribute_definition"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."attribute_option" ADD CONSTRAINT "attribute_option_definition_id_kind_fkey" FOREIGN KEY ("definition_id", "kind") REFERENCES "public"."attribute_definition"("id", "kind") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."attribute_value" ADD CONSTRAINT "attribute_value_definition_id_kind_fkey" FOREIGN KEY ("definition_id", "kind") REFERENCES "public"."attribute_definition"("id", "kind") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."attribute_value" ADD CONSTRAINT "attribute_value_option_id_definition_id_fkey" FOREIGN KEY ("option_id", "definition_id") REFERENCES "public"."attribute_option"("id", "definition_id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."attribute_value" ADD CONSTRAINT "attribute_value_product_id_fkey" FOREIGN KEY ("product_id") REFERENCES "public"."product"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."attribute_value" ADD CONSTRAINT "attribute_value_range_id_fkey" FOREIGN KEY ("range_id") REFERENCES "public"."product_range"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."attribute_value" ADD CONSTRAINT "attribute_value_presentation_id_fkey" FOREIGN KEY ("presentation_id") REFERENCES "public"."range_presentation"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."attribute_value" ADD CONSTRAINT "attribute_value_color_id_fkey" FOREIGN KEY ("color_id") REFERENCES "public"."range_color"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."attribute_value" ADD CONSTRAINT "attribute_value_evidence_id_fkey" FOREIGN KEY ("evidence_id") REFERENCES "public"."pim_evidence"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."attribute_value_option" ADD CONSTRAINT "attribute_value_option_value_id_definition_id_kind_state_fkey" FOREIGN KEY ("value_id", "definition_id", "kind", "state") REFERENCES "public"."attribute_value"("id", "definition_id", "kind", "state") ON DELETE CASCADE ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."attribute_value_option" ADD CONSTRAINT "attribute_value_option_option_id_definition_id_fkey" FOREIGN KEY ("option_id", "definition_id") REFERENCES "public"."attribute_option"("id", "definition_id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."color_classification" ADD CONSTRAINT "color_classification_product_id_fkey" FOREIGN KEY ("product_id") REFERENCES "public"."product"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."color_classification" ADD CONSTRAINT "color_classification_range_color_id_fkey" FOREIGN KEY ("range_color_id") REFERENCES "public"."range_color"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."color_classification" ADD CONSTRAINT "color_classification_primary_family_id_fkey" FOREIGN KEY ("primary_family_id") REFERENCES "public"."color_family"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."color_classification" ADD CONSTRAINT "color_classification_evidence_id_fkey" FOREIGN KEY ("evidence_id") REFERENCES "public"."pim_evidence"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."color_classification_secondary" ADD CONSTRAINT "color_classification_secondary_classification_id_primary_f_fkey" FOREIGN KEY ("classification_id", "primary_family_id") REFERENCES "public"."color_classification"("id", "primary_family_id") ON DELETE CASCADE ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."color_classification_secondary" ADD CONSTRAINT "color_classification_secondary_family_id_fkey" FOREIGN KEY ("family_id") REFERENCES "public"."color_family"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."color_classification_secondary" ADD CONSTRAINT "color_classification_secondary_evidence_id_fkey" FOREIGN KEY ("evidence_id") REFERENCES "public"."pim_evidence"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."technique_assignment" ADD CONSTRAINT "technique_assignment_product_id_fkey" FOREIGN KEY ("product_id") REFERENCES "public"."product"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."technique_assignment" ADD CONSTRAINT "technique_assignment_range_id_fkey" FOREIGN KEY ("range_id") REFERENCES "public"."product_range"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."technique_assignment" ADD CONSTRAINT "technique_assignment_evidence_id_fkey" FOREIGN KEY ("evidence_id") REFERENCES "public"."pim_evidence"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."technique_assignment_member" ADD CONSTRAINT "technique_assignment_member_assignment_id_fkey" FOREIGN KEY ("assignment_id") REFERENCES "public"."technique_assignment"("id") ON DELETE CASCADE ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."technique_assignment_member" ADD CONSTRAINT "technique_assignment_member_technique_id_fkey" FOREIGN KEY ("technique_id") REFERENCES "public"."technique"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- AddForeignKey
ALTER TABLE "public"."technique_assignment_member" ADD CONSTRAINT "technique_assignment_member_evidence_id_fkey" FOREIGN KEY ("evidence_id") REFERENCES "public"."pim_evidence"("id") ON DELETE RESTRICT ON UPDATE RESTRICT;

-- Cross-column invariants that Prisma 6 cannot represent.
ALTER TABLE public.product
    ADD CONSTRAINT product_range_axes_require_range CHECK (
        range_id IS NOT NULL OR (range_presentation_id IS NULL AND range_color_id IS NULL)
    ),
    ADD CONSTRAINT product_pim_evidence_pairs CHECK (
        (range_id IS NULL) = (membership_evidence_id IS NULL)
        AND (product_type_id IS NULL) = (product_type_evidence_id IS NULL)
        AND (sale_form IS NULL) = (sale_form_evidence_id IS NULL)
        AND (commerce_name_evidence_id IS NULL OR commerce_name IS NOT NULL)
    );

ALTER TABLE public.product_range
    ADD CONSTRAINT product_range_not_own_parent CHECK (parent_id IS DISTINCT FROM id),
    ADD CONSTRAINT product_range_description_evidence CHECK (
        (shared_description IS NULL) = (description_evidence_id IS NULL)
    );

ALTER TABLE public.range_presentation
    ADD CONSTRAINT range_presentation_description_evidence CHECK (
        (shared_description IS NULL) = (description_evidence_id IS NULL)
    );

ALTER TABLE public.range_color
    ADD CONSTRAINT range_color_description_evidence CHECK (
        (shared_description IS NULL) = (description_evidence_id IS NULL)
    );

ALTER TABLE public.attribute_definition
    ADD CONSTRAINT attribute_definition_interval_unit CHECK (
        kind <> 'NUMERIC_INTERVAL' OR (
            magnitude IS NOT NULL AND btrim(magnitude) <> ''
            AND canonical_unit IS NOT NULL AND btrim(canonical_unit) <> ''
        )
    );

ALTER TABLE public.attribute_option
    ALTER COLUMN aliases SET NOT NULL,
    ADD CONSTRAINT attribute_option_enum_kind CHECK (kind IN ('ENUM_ONE', 'ENUM_MANY')),
    ADD CONSTRAINT attribute_option_aliases_shape CHECK (
        cardinality(aliases) = 0 OR (
            array_ndims(aliases) = 1 AND array_position(aliases, NULL) IS NULL
        )
    );

ALTER TABLE public.attribute_value
    ALTER COLUMN text_items SET NOT NULL,
    ADD CONSTRAINT attribute_value_single_owner CHECK (
        num_nonnulls(product_id, range_id, presentation_id, color_id) = 1
    ),
    ADD CONSTRAINT attribute_value_shape CHECK (
        num_nonnulls(text_value, int_value, decimal_value, boolean_value, option_id, min_value, max_value)
        = CASE
            WHEN state <> 'VALUE' OR kind IN ('ENUM_MANY', 'TEXT_LIST') THEN 0
            WHEN kind = 'NUMERIC_INTERVAL' THEN 2
            ELSE 1
          END
        AND CASE
            WHEN state <> 'VALUE' THEN true
            WHEN kind = 'TEXT' THEN text_value IS NOT NULL
            WHEN kind = 'INTEGER' THEN int_value IS NOT NULL
            WHEN kind = 'DECIMAL' THEN decimal_value IS NOT NULL
                AND decimal_value > '-Infinity'::numeric AND decimal_value < 'Infinity'::numeric
            WHEN kind = 'BOOLEAN' THEN boolean_value IS NOT NULL
            WHEN kind = 'ENUM_ONE' THEN option_id IS NOT NULL
            WHEN kind IN ('ENUM_MANY', 'TEXT_LIST') THEN true
            WHEN kind = 'NUMERIC_INTERVAL' THEN min_value IS NOT NULL AND max_value IS NOT NULL
                AND min_value > '-Infinity'::numeric AND max_value < 'Infinity'::numeric
                AND min_value <= max_value
            ELSE false
        END
        AND CASE
            WHEN state = 'VALUE' AND kind = 'TEXT_LIST' THEN
                cardinality(text_items) = 0 OR (
                    array_ndims(text_items) = 1 AND array_position(text_items, NULL) IS NULL
                )
            ELSE cardinality(text_items) = 0
        END
    );

-- One effective value per definition and its actual owner.
CREATE UNIQUE INDEX attribute_value_product_definition_uq
    ON public.attribute_value (product_id, definition_id) WHERE product_id IS NOT NULL;
CREATE UNIQUE INDEX attribute_value_range_definition_uq
    ON public.attribute_value (range_id, definition_id) WHERE range_id IS NOT NULL;
CREATE UNIQUE INDEX attribute_value_presentation_definition_uq
    ON public.attribute_value (presentation_id, definition_id) WHERE presentation_id IS NOT NULL;
CREATE UNIQUE INDEX attribute_value_color_definition_uq
    ON public.attribute_value (color_id, definition_id) WHERE color_id IS NOT NULL;

ALTER TABLE public.attribute_value_option
    ADD CONSTRAINT attribute_value_option_many_value CHECK (kind = 'ENUM_MANY' AND state = 'VALUE');

ALTER TABLE public.color_classification
    ADD CONSTRAINT color_classification_single_owner CHECK (
        num_nonnulls(product_id, range_color_id) = 1
    );

ALTER TABLE public.color_classification_secondary
    ADD CONSTRAINT color_classification_secondary_not_primary CHECK (family_id <> primary_family_id);

ALTER TABLE public.technique_assignment
    ADD CONSTRAINT technique_assignment_single_owner CHECK (num_nonnulls(product_id, range_id) = 1);

CREATE FUNCTION public.pim_guard_range_hierarchy() RETURNS trigger
LANGUAGE plpgsql SET search_path = pg_catalog, public AS $$
DECLARE
    ancestor_id uuid;
BEGIN
    IF TG_OP = 'UPDATE' THEN
        IF NEW.brand_id IS DISTINCT FROM OLD.brand_id THEN
            RAISE check_violation USING
                CONSTRAINT = 'product_range_brand_immutable',
                MESSAGE = 'A product range brand cannot be changed';
        END IF;
        IF NEW.parent_id IS NOT DISTINCT FROM OLD.parent_id THEN
            RETURN NEW;
        END IF;
    END IF;

    IF NEW.parent_id IS NOT NULL THEN
        SELECT parent_id INTO ancestor_id FROM public.product_range
        WHERE id = NEW.parent_id FOR NO KEY UPDATE;

        IF NOT FOUND THEN
            RAISE foreign_key_violation USING
                CONSTRAINT = 'product_range_parent_id_brand_id_fkey',
                MESSAGE = 'The parent range must exist before assigning a child';
        END IF;
        IF ancestor_id IS NOT NULL OR EXISTS (
            SELECT 1 FROM public.product_range WHERE parent_id = NEW.id
        ) THEN
            RAISE check_violation USING
                CONSTRAINT = 'product_range_depth',
                MESSAGE = 'Product ranges have at most two levels';
        END IF;
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER product_range_guard_hierarchy
    BEFORE INSERT OR UPDATE OF parent_id, brand_id ON public.product_range
    FOR EACH ROW EXECUTE FUNCTION public.pim_guard_range_hierarchy();

CREATE FUNCTION public.pim_guard_product_membership() RETURNS trigger
LANGUAGE plpgsql SET search_path = pg_catalog, public AS $$
BEGIN
    IF TG_OP = 'UPDATE' THEN
        IF (NEW.range_id, NEW.range_presentation_id, NEW.range_color_id, NEW.membership_evidence_id)
            IS NOT DISTINCT FROM
           (OLD.range_id, OLD.range_presentation_id, OLD.range_color_id, OLD.membership_evidence_id) THEN
            RETURN NEW;
        END IF;
    END IF;

    -- A later ERP brand correction may leave a stored membership inactive.
    IF NEW.range_id IS NOT NULL AND NOT EXISTS (
        SELECT 1 FROM public.product_range WHERE id = NEW.range_id AND brand_id = NEW.brand_id
    ) THEN
        RAISE check_violation USING
            CONSTRAINT = 'product_range_brand_matches_erp',
            MESSAGE = 'A new range membership must match the current ERP brand';
    END IF;
    IF NEW.range_color_id IS NOT NULL AND EXISTS (
        SELECT 1 FROM public.color_classification WHERE product_id = NEW.id
    ) THEN
        RAISE check_violation USING
            CONSTRAINT = 'product_color_classification_exclusive',
            MESSAGE = 'A product with a direct color classification cannot have a range color';
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER product_guard_pim_membership
    BEFORE INSERT OR UPDATE OF range_id, range_presentation_id, range_color_id, membership_evidence_id
    ON public.product FOR EACH ROW EXECUTE FUNCTION public.pim_guard_product_membership();

CREATE FUNCTION public.pim_guard_direct_color_classification() RETURNS trigger
LANGUAGE plpgsql SET search_path = pg_catalog, public AS $$
DECLARE
    existing_range_color uuid;
BEGIN
    IF NEW.product_id IS NOT NULL THEN
        SELECT range_color_id INTO existing_range_color
        FROM public.product WHERE id = NEW.product_id FOR NO KEY UPDATE;

        IF existing_range_color IS NOT NULL THEN
            RAISE check_violation USING
                CONSTRAINT = 'product_color_classification_exclusive',
                MESSAGE = 'A product with a range color cannot have a direct color classification';
        END IF;
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER color_classification_guard_direct
    BEFORE INSERT OR UPDATE OF product_id ON public.color_classification
    FOR EACH ROW EXECUTE FUNCTION public.pim_guard_direct_color_classification();

CREATE FUNCTION public.pim_guard_definition_semantics() RETURNS trigger
LANGUAGE plpgsql SET search_path = pg_catalog, public AS $$
BEGIN
    IF (NEW.code, NEW.kind, NEW.magnitude, NEW.canonical_unit, NEW.erp_basis) IS DISTINCT FROM
       (OLD.code, OLD.kind, OLD.magnitude, OLD.canonical_unit, OLD.erp_basis)
       AND EXISTS (SELECT 1 FROM public.attribute_value WHERE definition_id = OLD.id) THEN
        RAISE check_violation USING
            CONSTRAINT = 'attribute_definition_semantics_in_use',
            MESSAGE = 'An attribute definition with accepted values requires a new definition to change semantics';
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER attribute_definition_guard_semantics
    BEFORE UPDATE OF code, kind, magnitude, canonical_unit, erp_basis ON public.attribute_definition
    FOR EACH ROW EXECUTE FUNCTION public.pim_guard_definition_semantics();

CREATE FUNCTION public.pim_guard_evidence_immutability() RETURNS trigger
LANGUAGE plpgsql SET search_path = pg_catalog, public AS $$
BEGIN
    IF NEW IS DISTINCT FROM OLD THEN
        RAISE check_violation USING
            CONSTRAINT = 'pim_evidence_immutable',
            MESSAGE = 'Evidence observations are immutable';
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER pim_evidence_guard_immutability
    BEFORE UPDATE ON public.pim_evidence
    FOR EACH ROW EXECUTE FUNCTION public.pim_guard_evidence_immutability();

COMMIT;

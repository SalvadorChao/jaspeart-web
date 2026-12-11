# Sincronización de catálogo Analytics → Ecommerce

El flujo es ERP → Landing → Staging → DW Analytics → vista contractual → sincronizador Python → PostgreSQL Ecommerce → Prisma / Next.js. La ejecución usa las dos conexiones PostgreSQL del sincronizador. El frontend consulta Ecommerce.

## Contrato vigente

- **OFFICIAL**, modo predeterminado, consume `dw.v_ecommerce_producto_v1`. Su conjunto es la unión de `prod_cod` distintos `APPROVED` en cualquier Wave.
- **PREVIEW** consume `dw.v_ecommerce_producto_preview_v1` y la vista oficial dentro de la misma transacción del DW. Analytics incluye todos los aprobados y los candidatos `WAVE2 / CANDIDATE` cuyo código figura en la lista fija de la vista. Ecommerce lee esa lista en la definición desplegada y consulta la membresía únicamente para validar el conjunto. Una definición incompatible, una vista ausente o cualquier diferencia de clave o de atributos comunes invalida la ejecución.

La extracción se mantiene en `REPEATABLE READ, READ ONLY`. Ambos modos validan las doce columnas y sus tipos, la unicidad, el conjunto exacto y los atributos antes de escribir. PREVIEW clasifica una referencia como aprobada por su pertenencia efectiva al catálogo oficial.

| Origen | Destino |
|---|---|
| `prod_cod` | `Product.erpCode`, texto opaco y clave de UPSERT |
| `descripcion` | `Product.erpName` |
| `marca_nombre` | `Brand.sourceBrandId` y `Brand.name`, por nombre exacto |
| `familia_cod`, `familia_nombre` | `Family.sourceFamilyId`, `Family.name`, relación independiente en Product |
| `subfamilia_cod`, `subfamilia_nombre` | `Subfamily.sourceSubfamilyId`, `Subfamily.name`, relación independiente en Product |
| `tamano_cod`, `formato` | `Product.sizeCode`, `Product.format` como par |
| `precio_web` | `Product.price`, decimal exacto, escala máxima de cuatro |
| `catalog_status`, `quality_reason` | `Product.catalogStatus`, `Product.qualityReason` |

La transformación detecta claves inválidas o duplicadas, colisiones de marca, nombres incompatibles para un mismo código y precios o estados incoherentes. Ante una clasificación con código y sin nombre se intenta reutilizar el maestro existente. Una descripción obligatoria ausente en un alta cancela el lote.

Según ADR-008, un código con formato `NULL` se conserva y se registra como tamaño sin mapping gobernado. Un código informado aplica su formato contractual, incluido `NULL`. Si faltan ambos datos, se conserva el par previo. Un formato informado sin código genera un diagnóstico y conserva el par previo.

## Aprobación, calidad y publicación

- `commercialStatus` distingue `APPROVED`, `PROVISIONAL` y `OUT_OF_SCOPE`. Las filas sin verificación empiezan en `OUT_OF_SCOPE`. Un UPSERT que promociona a `APPROVED` conserva el UUID y el enriquecimiento editorial.
- `catalogStatus` es el gate de precio. `READY` exige precio positivo, finito y motivo `READY`. `BLOCKED` exige motivo de bloqueo, invalida el precio y despublica en la misma operación.
- `isPublished` es la decisión editorial. PostgreSQL solo permite `true` con `APPROVED` y `READY`. Una promoción o recuperación de calidad permite una nueva decisión editorial.
- Las referencias que salen del conjunto activo conservan el producto y todo su enriquecimiento. La reconciliación las marca `OUT_OF_SCOPE` y despublica. Este estado expresa alcance de sincronización y no una decisión de exclusión comercial. El sync recurrente conserva las filas ausentes.

Las futuras consultas públicas, variantes, búsqueda y checkout deberán comprobar en backend que el producto está `APPROVED` y `READY`, junto con la publicación editorial y los demás requisitos de cada flujo. El catálogo provisional puede consultarse y enriquecerse desde herramientas privadas de desarrollo y PIM.

## Ejecución y transacciones

La CLI previsualiza por defecto con una sesión Ecommerce de solo lectura. `--limit` reduce el resumen de destino después de validar el origen completo. `--apply` escribe el conjunto completo y reconcilia las ausencias en una transacción. Un bloqueo consultivo serializa los escritores antes del snapshot del DW. El plan de destino se protege de ediciones concurrentes hasta el commit.

El UPSERT mantiene el UUID y escribe solo cambios efectivos. `priceSyncedAt` registra la primera evaluación o un cambio de precio o calidad. `importedFromDwAt` registra el alta o último cambio efectivo, incluidas las transiciones comerciales. Una repetición idéntica conserva ambos timestamps. La huella SHA-256 cubre atributos y membresía aprobada, y en PREVIEW incluye la lista gobernada y los candidatos efectivos. El resumen separa las operaciones por calidad, estado comercial y salidas de alcance.

PREVIEW exige `ECOMMERCE_ENV=development` o `test`, una conexión TCP explícita a un destino de desarrollo o pruebas local y validación de la base, puerto y direcciones de la sesión conectada. La configuración ausente, productiva o ambigua se rechaza tanto para dry-run como para apply. Analytics se consulta con un rol dedicado de lectura cuando está disponible.

## Contrato complementario DW → PIM

La evidencia ERP adicional para el PIM (referencia de fabricante, `clacol`, procedencia, ausencias y conflictos) se entrega por vistas contractuales independientes del catálogo: `dw.v_pim_articulo_origen_official_v1` y `dw.v_pim_articulo_origen_preview_v1`. Su universo es exactamente el de la vista operativa de cada modalidad y no depende de ninguna Wave. Este sincronizador de catálogo no las consume: lo hace la ingestión de evidencias descrita a continuación. Contrato y estado de despliegue en Analytics: `docs/ecommerce/contracts/pim-articulo-origen-v1.md`. Diseño aprobado en [04-internal-sources.md](../product/pim/discovery/04-internal-sources.md).

### Ingestión de evidencias ERP (2B.2B.1)

`dw-pim-evidence` (`dw_catalog_sync.pim_evidence_cli`) es la primera etapa del pipeline de enriquecimiento: copia las evidencias ERP de las proyecciones a `pim_evidence`. No extrae atributos, no infiere, no usa IA y no acepta enriquecimiento.

- **Fuente.** Solo `dw.v_pim_articulo_origen_official_v1` (predeterminada) o `..._preview_v1` (PREVIEW, solo en `development`/`test` con la misma validación de destino local que el sincronizador). Lectura en `REPEATABLE READ READ ONLY`.
- **Validación previa.** Antes de escribir se valida el contrato completo: tipos de columna, estados del maestro, `source_row_count`, mes único, coherencia de `field_states` con las observaciones, forma de las observaciones, ausencia de duplicados y de filas de origen repetidas. Cualquier incumplimiento aborta sin escribir. `--expect-count` y `--expect-sha256` fijan el corte revisado.
- **Conciliación.** Cada `prod_cod` se concilia por igualdad exacta con `product.erp_code`, sin normalizar ceros iniciales. Los códigos sin `Product` se informan (`reconciliation.unknown`, con muestra) y se omiten; nunca se crea un `Product`. Los artículos `BLOCKED` se ingieren igual que los `READY`.
- **Evidencias.** Por cada SKU se generan una `erp_observation` por observación del maestro (`source_kind` ERP, locator `articulo_maestro:<fichero>:<fila>`) y una `sku_state` (`source_kind` DW, locator `sku:<código>`) con `master_state`, `source_row_count`, `field_states`, valores y observaciones, de modo que ausencias y conflictos quedan registrados. `method=IMPORT`, `source_ref=dw:pim-articulo-origen-v1`. Una procedencia incompleta se conserva con `provenance_complete=false` y no podrá aceptarse en etapas posteriores.
- **Idempotencia.** La huella es el SHA-256 del JSON canónico sin `extracted_at` ni estado operativo, por lo que `catalog_status` no la altera. `pim_evidence` es inmutable: la escritura es `INSERT ... ON CONFLICT (fingerprint) DO NOTHING`, nunca `UPDATE`. Una repetición no crea duplicados y un nuevo corte añade solo evidencias nuevas. No se toca ningún dato maestro ni conocimiento PIM aceptado.
- **Ejecución.** `--dry-run` es el valor predeterminado y no escribe. `--apply` exige confirmación explícita, toma un advisory lock y ejecuta todo en una única transacción (rollback íntegro ante cualquier error). El resumen JSON informa del origen (recuento, SHA-256 y desglose), la conciliación y las evidencias planificadas, nuevas y existentes.
- **Rol de lectura.** El rol `jaspeart_pim_dw_reader` de mínimo privilegio (Analytics, `sql/dw/ecommerce/pim_articulo_origen_consumer_role.sql`) está aplicado en el DW local y es el usado por la ingestión: `DW_DATABASE_URL=postgresql://jaspeart_pim_dw_reader@localhost:5432/jaspeart`, sin contraseña en la URL (libpq la toma de `pgpass.conf`).

Validación de solo lectura sobre el DW real (2026-12-11, sin escrituras): OFFICIAL 776 SKU (1 `BLOCKED`, 776 observaciones) y PREVIEW 907 SKU (40 `BLOCKED`, 908 observaciones), con 1552 y 1815 evidencias de huella única respectivamente.

### Primera carga real en desarrollo (2026-12-11)

Carga OFFICIAL en `jaspeart_ecommerce` (`--apply --mode OFFICIAL --expect-count 776 --expect-sha256 4d9afc6c…08fa`), precedida de un dry-run idéntico. Resultado: 776 SKU conocidos y 0 desconocidos; 1552 evidencias nuevas (776 `erp_observation` y 776 `sku_state`, 85 SKU con cero inicial), incluido el SKU `BLOCKED`. Una segunda ejecución produjo 0 inserciones y 1552 existentes. Los 907 `Product` y el resto de tablas permanecen idénticos (huella de contenido antes y después) y los 131 SKU `PROVISIONAL` no tienen evidencias. PREVIEW no se ha aplicado.

[CLI y pruebas](../../integrations/dw_catalog_sync/README.md) · [Procedimiento histórico de primera carga](wave1-dev-load.md)

## Evidencias históricas de V0

Las siguientes evidencias documentan el perfil anterior de Analytics y el origen de la integración de prueba.

### Sources reviewed

- jaspeart-web:
  - README.md
  - .github/copilot-instructions.md
  - docs/architecture/ecommerce-core-v0.dbml
  - docs/architecture/ecommerce-core-v0.md
  - docs/product/ecommerce-data-model.md
- jaspeart-analytics:
  - sql/dw/dimensions/dimensions_create.sql
  - sql/dw/dimensions/d_producto_insert.sql
  - sql/dw/dimensions/d_marca_insert.sql
  - sql/dw/dimensions/d_familia_insert.sql
  - sql/dw/migration/20260819_split_historical_current_classification.sql
  - sql/staging/create_tables_staging_clean.sql
  - sql/staging/stgclean_producto_insert.sql
  - sql/staging/stgclean_marca_insert.sql
  - sql/staging/stgclean_familia_insert.sql
  - docs/adr/ADR-003-Modelo dimensional DW V1 frente a modelo TO-BE.md
  - docs/adr/ADR-004-Resolucion provisional de familia y marca.md
  - docs/bi/BI-V1-catalogo-funcional.md

### How Ecommerce gets current DW state

| Entity | Business key | DW technical PK | How to identify current version | Source |
|---|---|---|---|---|
| Product | dw.d_producto.prod_cod | dw.d_producto.producto_id | Current row is the single row in dw.d_producto per prod_cod. prod_desc is overwritten from latest stg.producto_clean by (_extract_month desc, _loaded_at desc). marca_id_actual and familia_id_actual are overwritten from latest sales classification in dw.f_ventas by (fecha_registro_erp desc, fecha_documento desc, ticket_id desc, lin_id desc). | sql/dw/dimensions/d_producto_insert.sql |
| Brand | dw.d_marca.mar_desc (normalized description) | dw.d_marca.marca_id | Single current row per mar_desc (unique). Insert-only on conflict do nothing. No SCD2 fields. | sql/dw/dimensions/d_marca_insert.sql, sql/dw/dimensions/dimensions_create.sql |
| Family | dw.d_familia.fam_cod | dw.d_familia.familia_id | Single current row per fam_cod (unique). fam_desc is overwritten by upsert from latest stg.familia_clean by (_extract_month desc, _loaded_at desc). | sql/dw/dimensions/d_familia_insert.sql, sql/dw/dimensions/dimensions_create.sql |
| Subfamily | Not established in dw schema | Not established in dw schema | No dw.d_subfamilia table found. landing.subfamilia_raw exists but is not promoted to stg clean or dw dimension in V1, and has no explicit family linkage column. | sql/staging/create_tables_staging_clean.sql, DB schema inspection, ADR-003, BI-V1 docs |

### Findings by certainty

#### HECHO

- dw.d_producto has PK producto_id and unique prod_cod.
- dw.d_familia has PK familia_id and unique fam_cod.
- dw.d_marca has PK marca_id and unique mar_desc.
- d_producto current classification is explicitly split:
  - historical values in dw.f_ventas.familia_id_historica / marca_id_historica
  - current values in dw.d_producto.familia_id_actual / marca_id_actual
- The SQL that sets d_producto current classification uses row_number with ordering:
  - fecha_registro_erp desc nulls last
  - fecha_documento desc nulls last
  - ticket_id desc
  - lin_id desc
- _extract_month is documented as ETL batch metadata, not business date.
- There is no dw V1 subfamily dimension currently implemented.
- landing.subfamilia_raw currently has columns:
  - falm_sfami_cod
  - falm_sfami_desc
  - _source_file
  - _extract_month
  - _loaded_at
  - _row_hash
- landing.subfamilia_raw has no explicit family reference column.

#### INFERENCIA

- Product current family/brand can lag the latest loaded fact month if dimensions are loaded before facts in monthly pipeline.
  - run_pipeline loads Dimensions stage before Facts stage.
  - observed mismatch exists between d_producto current fields and latest f_ventas-derived classification for latest month rows.
- For ecommerce V0, using d_producto as current-state source is still consistent with DW ownership, but this behavior must be documented as a DW pipeline characteristic.

#### OPEN QUESTION

- OQ-SUBFAMILY-001: What is the authoritative current-state source for subfamily in DW V1?
  - There is no dw subfamily dimension.
  - landing.subfamilia_raw is not integrated into stg/dw current model.
  - Ecommerce subfamily requires source_subfamily_id + family_id + name, but reliable family linkage for subfamily is not currently evidenced.

### Read-only data profiling summary

Executed in PostgreSQL with read-only session setting:

- Product (dw.d_producto)
  - total rows: 21087
  - distinct prod_cod: 21087
  - null/blank prod_cod: 0
  - null/blank prod_desc: 448
  - without familia_id_actual: 5452
  - without marca_id_actual: 5573
- Family (dw.d_familia)
  - total rows: 36
  - distinct fam_cod: 36
  - null/blank fam_cod: 0
  - null/blank fam_desc: 0
- Brand (dw.d_marca)
  - total rows: 360
  - distinct mar_desc: 360
  - null/blank mar_desc: 0
- Staging version signals
  - stg.producto_clean keys with >1 row: 21028
  - stg.familia_clean keys with >1 row: 36
  - stg.marca_clean descriptions with >1 row: 359
  - stg.producto_clean prod_cod with >1 distinct description: 339
  - stg.marca_clean mar_desc with >1 mar_cod: 12
  - stg.familia_clean fam_desc with >1 fam_cod: 0
- Fact classification quality
  - dw.f_ventas total rows: 225844
  - dw.f_ventas null producto_id: 4
  - dw.f_ventas null familia_id_historica: 317
  - dw.f_ventas null marca_id_historica: 9826
  - products whose historical classification changes over time: 2660

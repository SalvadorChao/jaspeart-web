# dw_catalog_sync

Sincroniza el catálogo gobernado de Analytics con PostgreSQL Ecommerce. Desde la raíz de JaspeArt Web, instalar las dependencias con `python -m pip install -e "./integrations/dw_catalog_sync[dev]"` o usar un entorno que ya disponga de `psycopg` y `pytest` con `PYTHONPATH` apuntando a `integrations/dw_catalog_sync/src`.

Configurar `DW_DATABASE_URL` con un rol dedicado de lectura cuando esté disponible y `ECOMMERCE_DATABASE_URL` para Ecommerce. Prisma usa `DATABASE_URL`, que debe apuntar a Ecommerce. Las credenciales se suministran por el entorno de ejecución. Para la ingestión de evidencias PIM, el rol DW es `jaspeart_pim_dw_reader`: la URL no lleva contraseña y libpq la obtiene de `pgpass.conf` local.

## OFFICIAL

```powershell
python -m dw_catalog_sync.main
python -m dw_catalog_sync.main --mode OFFICIAL --dry-run --limit 20
python -m dw_catalog_sync.main --mode OFFICIAL --apply
```

El modo predeterminado sincroniza la vista oficial y marca `APPROVED` el conjunto de aprobados de Analytics. El dry-run es la operación predeterminada. `--limit` limita solo el resumen de destino tras validar el origen completo.

## PREVIEW local

```powershell
$env:ECOMMERCE_ENV = 'development'
python -m dw_catalog_sync.main --mode PREVIEW --dry-run
python -m dw_catalog_sync.main --mode PREVIEW --apply --expect-sha256 $reviewedPreviewSha256
```

Asignar a `$reviewedPreviewSha256` el valor de `source.sha256` del dry-run revisado. `development` admite solo `jaspeart_ecommerce` por TCP loopback en el puerto 5432. Para `test`, usar `jaspeart_ecommerce_test` por TCP loopback en un puerto explícito distinto de 5432. La CLI verifica la conexión configurada y la sesión real.

PREVIEW sincroniza los aprobados y los candidatos gobernados como `PROVISIONAL`. Una referencia ausente del conjunto del modo activo pasa a `OUT_OF_SCOPE` y queda despublicada, conservando el UUID y el enriquecimiento. Para publicación pública se requieren `APPROVED`, `READY` e `isPublished = true`.

Los controles opcionales `--expect-exclusive-wave` y `--expect-count` comprueban un lanzamiento de Wave única sobre el conjunto oficial, también en PREVIEW. El modo elegido puede usarse con `--expect-sha256` para fijar el snapshot de atributos y membresía revisado.

## Evidencias ERP para el PIM

```powershell
python -m dw_catalog_sync.pim_evidence_cli                      # dry-run, OFFICIAL
python -m dw_catalog_sync.pim_evidence_cli --apply --expect-sha256 $reviewedSha256
$env:ECOMMERCE_ENV = 'development'
python -m dw_catalog_sync.pim_evidence_cli --mode PREVIEW --dry-run
```

También disponible como `dw-pim-evidence`. Ingiere en `pim_evidence` las evidencias de las proyecciones `dw.v_pim_articulo_origen_*_v1`: dry-run predeterminado, `--apply` explícito, incremental, idempotente y transaccional. PREVIEW solo en desarrollo o pruebas. Detalle en [Ingestión de evidencias ERP](../../docs/architecture/dw-catalog-sync.md#ingestión-de-evidencias-erp-2b2b1).

## Enriquecimiento interno OFFICIAL

```powershell
dw-pim-enrich --expect-count 776 --expect-sha256 $reviewedSha256
dw-pim-enrich --apply --expect-count 776 --expect-sha256 $reviewedSha256
dw-pim-review $proposalId
dw-pim-review $proposalId --decision ACCEPTED --actor $reviewer --expect-revision $revision --expect-impact $impactSha256
```

En un entorno con `PYTHONPATH`, también se puede ejecutar `python -m dw_catalog_sync.pim_enrich`. El dry-run no escribe; el apply usa el mismo corte y alcance revisados. La revisión de impacto puede agrupar varias propuestas y no persiste el ensayo. `REJECTED` registra un rechazo humano. Consulte [reglas y resultados](../../docs/architecture/dw-catalog-sync.md#enriquecimiento-interno-erp-y-revisión).

## Adquisición multifuente OFFICIAL en DEV

`dw-pim-acquire` fija el corte DW, reutiliza las evidencias ERP y registra un lote sellado de adquisición. El informe HTML compara el alcance de las fuentes y los indicios de identificador. Los indicios se conservan para evaluación posterior. El comando admite `ECOMMERCE_ENV=development` o `test` con los mismos destinos locales permitidos que PREVIEW.

```powershell
dw-pim-acquire --expect-count 776 --expect-sha256 $reviewedSha256 --manifest $sourcePlan --storage $assetStore --report $coverageHtml
dw-pim-acquire --apply --expect-count 776 --expect-sha256 $reviewedSha256 --manifest $sourcePlan --storage $assetStore --report $coverageHtml
dw-pim-acquire --replay-batch $batchId --export-assertions $erpAssertionsJson
```

El replay lee el manifiesto y las evidencias de Ecommerce en solo lectura, comprueba los fingerprints y requiere los módulos exactos del corte. El DW solo se consulta al adquirir un corte nuevo. El export contiene datos ERP internos y se guarda fuera de Git.

El plan JSON contiene una lista `captures`. Cada entrada declara `source` (`code`, `editor`, `kind`, `home_url`), `url`, `captured_at` con zona horaria, `rights_ref`, `access` y `scope` con listas opcionales `brand_codes`, `family_codes` y `subfamily_codes`. `lines` contiene los nombres de las líneas consultadas. `coverage: FULL_CATALOG` registra cobertura completa documentada del ámbito indicado. Una captura `AUTHORIZED` incorpora `file` y `adapter` (`json` o `csv`) y puede referenciar `document_file` con el original. `REFERENCE_ONLY` e `INACCESSIBLE` conservan la referencia y el motivo en `note`.

- Un JSON autorizado contiene registros con `kind`, `key`, `locator`, `assertions` y, cuando se acrediten, `relations` y `media`. Las afirmaciones llevan `predicate`, `literal`, `state` y `locator`, además de unidad, valor normalizado u otros calificadores documentados. Los predicados externos se conservan aunque estén pendientes de mapear al diccionario PIM.
- Un CSV autorizado tiene cabeceras. `mapping` especifica `kind`, la columna `key` y `fields` como asignación de predicados a columnas. Cada fila conserva su localizador y sus identificadores textuales.
- `media_references` registra candidatas sin archivo, con URL, vista, finalidad, ámbito y localizador. Los permisos `retention_allowed`, `transformation_allowed` y `publication_allowed` se registran por separado y pueden estar pendientes. Para incorporar el archivo original como `MediaAsset`, el registro incluye `retention_allowed: true`, `rights_ref` y un `file` relativo al plan. El importador verifica bytes, formato y resolución. El almacén usa claves por SHA-256 y deduplica archivos idénticos. Conservar su copia junto a la base para poder recuperar los originales.

Usar un directorio persistente fuera de PostgreSQL para `--storage`. El directorio local `.pim-acquisition/` está excluido de Git y puede contener ficheros de entrada, exportaciones y el informe detallado. [Arquitectura de adquisición](../../docs/product/pim/pim-multifuente.md)

## Pruebas

```powershell
python -B -m pytest -q -p no:cacheprovider integrations/dw_catalog_sync/tests
```

Las pruebas de integración requieren dos bases desechables en una instancia local separada del puerto 5432. Configurar `JASPEART_TEST_DW_DATABASE_URL` para `jaspeart_dw_test` y `JASPEART_TEST_ECOMMERCE_DATABASE_URL` para `jaspeart_ecommerce_test`. El fixture reconstruye los esquemas de esas bases. Sin estas variables, pytest ejecuta las pruebas unitarias y omite las de integración.

[Contrato y arquitectura](../../docs/architecture/dw-catalog-sync.md)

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

## Pruebas

```powershell
python -B -m pytest -q -p no:cacheprovider integrations/dw_catalog_sync/tests
```

Las pruebas de integración requieren dos bases desechables en una instancia local separada del puerto 5432. Configurar `JASPEART_TEST_DW_DATABASE_URL` para `jaspeart_dw_test` y `JASPEART_TEST_ECOMMERCE_DATABASE_URL` para `jaspeart_ecommerce_test`. El fixture reconstruye los esquemas de esas bases. Sin estas variables, pytest ejecuta las pruebas unitarias y omite las de integración.

[Contrato y arquitectura](../../docs/architecture/dw-catalog-sync.md)

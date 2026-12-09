# Primera carga de Wave 1 en DEV · Fase 1C

Procedimiento histórico de la carga completada en Fase 1C. Los comandos corresponden al estado previo y quedan como evidencia del procedimiento. El propietario autorizó omitir el respaldo previo exclusivamente para aquella carga DEV. La secuencia se preparó para una sesión PowerShell dedicada, desde el worktree `jaspeart-web-wave1`, en una ventana sin otros escritores a Ecommerce.

El preflight de Fase 1B verificó en solo lectura el snapshot de **776 aprobados de Wave 1**, **4 UUID reutilizables** y **92 residuos DEV** sin datos que proteger. Las huellas de abajo corresponden a ese snapshot. Si difieren, detener la secuencia y revisar el cambio de alcance antes de aplicar.

## Conexiones y snapshot

Cargar en memoria la credencial local verificada para la instancia. Las variables de la sesión mantienen Analytics y Ecommerce en bases separadas. Prisma solo usa la de Ecommerce. La sesión Analytics del sincronizador se abre en solo lectura.

```powershell
$jaspeartLocalUser = Read-Host 'Usuario PostgreSQL local'
$jaspeartLocalSecret = [System.Net.NetworkCredential]::new('', (Read-Host 'Contraseña PostgreSQL local' -AsSecureString)).Password
$jaspeartLocalAuth = [uri]::EscapeDataString($jaspeartLocalUser) + ':' + [uri]::EscapeDataString($jaspeartLocalSecret)
$env:DW_DATABASE_URL = 'postgresql://' + $jaspeartLocalAuth + '@localhost:5432/jaspeart?options=-c%20default_transaction_read_only%3Don'
$env:ECOMMERCE_DATABASE_URL = 'postgresql://' + $jaspeartLocalAuth + '@localhost:5432/jaspeart_ecommerce'
$env:DATABASE_URL = $env:ECOMMERCE_DATABASE_URL + '?schema=public'
$env:PGPASSWORD = $jaspeartLocalSecret
Remove-Variable jaspeartLocalSecret, jaspeartLocalAuth
$env:PYTHONPATH = Join-Path (Get-Location).Path 'integrations/dw_catalog_sync/src'
$env:PYTHONDONTWRITEBYTECODE = '1'
$catalogDigest = 'b48a44927586b6d47602d518e42a548cc8cbb55f182e5a2c54d42d1c89bf1840'
$residualDigest = '6a4d93ff372dcc745fbe71043c720f5cd1b7a3bca47fff976ec7fd628ae36579'
$waveGuard = @('--expect-exclusive-wave', 'WAVE1', '--expect-count', '776', '--expect-sha256', $catalogDigest)
$ecommercePg = @('--no-password', '--host=localhost', '--port=5432', "--username=$jaspeartLocalUser", '--dbname=jaspeart_ecommerce')

$inspectIds = @'
import json
import os
import sys
import psycopg
from dw_catalog_sync.extract import extract_current_dw_catalog
from dw_catalog_sync.transform import transform_catalog_data

source = extract_current_dw_catalog(os.environ["DW_DATABASE_URL"], exclusive_wave="WAVE1", expected_count=776)
if source.sha256 != sys.argv[1]:
    raise SystemExit(f"Snapshot distinto al revisado: {source.sha256}")
transform_catalog_data(source)
with psycopg.connect(os.environ["ECOMMERCE_DATABASE_URL"]) as conn:
    conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
    rows = conn.execute(
        "SELECT erp_code,id FROM public.product WHERE erp_code=ANY(%s)",
        ([row.prod_cod for row in source.rows],),
    ).fetchall()
print(json.dumps({code: str(identifier) for code, identifier in rows}, ensure_ascii=True))
'@
$idsBeforeJson = $inspectIds | python -B - $catalogDigest
if ($LASTEXITCODE -ne 0) { throw 'Preflight contractual fallido' }
$idsBefore = $idsBeforeJson | ConvertFrom-Json
if (@($idsBefore.PSObject.Properties).Count -ne 4) { throw 'El solapamiento inicial difiere de cuatro productos' }
```

## Copia restaurable y migración

El formato custom de PostgreSQL incluye esquema y datos. Guardar la copia en el espacio local de respaldos y comprobar que su índice es legible. La restauración se ensayó en Fase 1B en una base desechable. Para validar una nueva copia mediante restauración, usar una base vacía en una instancia de pruebas con `pg_restore --exit-on-error --single-transaction`. Mantener la copia previa disponible hasta completar la reconciliación.

```powershell
$backup = Join-Path $env:TEMP ('jaspeart-ecommerce-pre-wave1-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.dump')
& pg_dump @ecommercePg --format=custom "--file=$backup"
if ($LASTEXITCODE -ne 0) { throw 'Falló la copia de seguridad' }
& pg_restore --list $backup | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'El respaldo no es legible' }

$prismaCli = (Resolve-Path '../jaspeart-web/node_modules/prisma/build/index.js').Path
& node $prismaCli migrate deploy --schema prisma/schema.prisma
if ($LASTEXITCODE -ne 0) { throw 'Falló la migración Ecommerce' }
& node $prismaCli migrate status --schema prisma/schema.prisma
if ($LASTEXITCODE -ne 0) { throw 'El estado de migraciones requiere revisión' }
```

## Previsualización, limpieza y carga

Primero comprobar el plan completo. El dry-run debe dar 772 altas, 4 actualizaciones y 92 productos fuera del contrato. La previsualización específica de limpieza devuelve los 92 códigos exactos. Revisarlos antes de avanzar. La limpieza acepta solo el destino DEV local, pide las dos huellas y se detiene si encuentra enriquecimiento, imágenes, publicación, precio, stock, IVA u otras dependencias. Conserva los maestros y revierte el lote ante error.

```powershell
$previewJson = python -B -m dw_catalog_sync.main --dry-run @waveGuard
if ($LASTEXITCODE -ne 0) { throw 'Falló el dry-run del catálogo' }
$preview = ($previewJson -join [Environment]::NewLine) | ConvertFrom-Json
if ($preview.sync.product.inserted -ne 772 -or $preview.sync.product.updated -ne 4 -or $preview.diagnostics.destination_outside_contract -ne 92) {
    throw 'El destino difiere del plan de primera carga'
}
$previewJson

$cleanupGuard = @('--expected-count', '92', '--expected-sha256', $residualDigest, '--catalog-sha256', $catalogDigest)
python -B -m dw_catalog_sync.dev_cleanup @cleanupGuard
if ($LASTEXITCODE -ne 0) { throw 'Falló la previsualización de residuos DEV' }
```

Tras revisar el plan y los códigos, ejecutar las dos operaciones autorizadas. Cada una tiene su propia transacción. Si la carga falla después de la limpieza, el UPSERT habrá revertido sus cambios. Corregir el fallo y relanzar la carga para el mismo snapshot. Para recuperar el estado anterior completo, conservar el respaldo pre-migración y usar el procedimiento local de restauración con autorización.

```powershell
python -B -m dw_catalog_sync.dev_cleanup --apply --confirm-database jaspeart_ecommerce @cleanupGuard
if ($LASTEXITCODE -ne 0) { throw 'Falló la limpieza DEV' }

python -B -m dw_catalog_sync.main --apply @waveGuard
if ($LASTEXITCODE -ne 0) { throw 'Falló la carga Wave 1' }
```

## Reconciliación

Esperar **776 productos físicos**, **775 READY**, **1 BLOCKED sin precio y sin publicación**, **0 publicados**, **754 pares de tamaño informados** y **22 pares ausentes**. La última previsualización debe dar 776 sin cambios, 0 altas, 0 actualizaciones, 0 filas fuera del contrato y la misma huella. Comprobar los cuatro UUID capturados antes de migrar.

```powershell
@'
BEGIN READ ONLY;
SELECT count(*) AS total,
       count(*) FILTER (WHERE catalog_status = 'READY' AND price > 0) AS ready,
       count(*) FILTER (WHERE catalog_status = 'BLOCKED' AND price IS NULL AND NOT is_published) AS blocked,
       count(*) FILTER (WHERE is_published) AS published,
       count(*) FILTER (WHERE size_code IS NOT NULL AND format IS NOT NULL) AS sized,
       count(*) FILTER (WHERE size_code IS NULL AND format IS NULL) AS size_missing
FROM public.product;
ROLLBACK;
'@ | & psql @ecommercePg -X -v ON_ERROR_STOP=1
if ($LASTEXITCODE -ne 0) { throw 'Falló la reconciliación SQL' }

$idsAfterJson = $inspectIds | python -B - $catalogDigest
if ($LASTEXITCODE -ne 0) { throw 'Falló la comprobación de UUID' }
$idsAfter = $idsAfterJson | ConvertFrom-Json
foreach ($id in $idsBefore.PSObject.Properties) {
    if ($idsAfter.PSObject.Properties[$id.Name].Value -ne $id.Value) { throw 'Cambió un UUID existente' }
}

$finalJson = python -B -m dw_catalog_sync.main --dry-run @waveGuard
if ($LASTEXITCODE -ne 0) { throw 'Falló el dry-run de reconciliación' }
$final = ($finalJson -join [Environment]::NewLine) | ConvertFrom-Json
if ($final.sync.product.unchanged -ne 776 -or $final.sync.product.inserted -ne 0 -or $final.sync.product.updated -ne 0 -or $final.diagnostics.destination_outside_contract -ne 0) {
    throw 'La reconciliación detectó diferencias origen-destino'
}
$finalJson
Remove-Item Env:PGPASSWORD, Env:DATABASE_URL, Env:DW_DATABASE_URL, Env:ECOMMERCE_DATABASE_URL
```

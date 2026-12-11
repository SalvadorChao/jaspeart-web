# Primera carga de Wave 1 en DEV · Fase 1C

Procedimiento histórico de la carga completada en Fase 1C. Los comandos corresponden al estado previo y quedan como evidencia del procedimiento. El propietario autorizó omitir el respaldo previo exclusivamente para aquella carga DEV. La secuencia se preparó para una sesión PowerShell dedicada, desde el worktree `jaspeart-web-wave1`, en una ventana sin otros escritores a Ecommerce.

El preflight de Fase 1B verificó en solo lectura el snapshot de **776 aprobados de Wave 1**, **4 UUID reutilizables** y **92 residuos DEV** sin datos que proteger. Las huellas de abajo corresponden a ese snapshot. Si difieren, detener la secuencia y revisar el cambio de alcance antes de aplicar.

## Conexión PostgreSQL local de solo lectura

Procedimiento vigente para el preflight de Ecommerce desde la raíz de `jaspeart-web` en Windows. Usar `.env` para identificar el destino y el rol de `DATABASE_URL`. La credencial vigente se obtiene de `%APPDATA%\postgresql\pgpass.conf`. En el preflight, la entrada válida correspondía a la base de mantenimiento `postgres`, con el mismo rol y puerto de la instancia local. Libpq busca también por nombre de base, por lo que apuntar a ese fichero mediante `PGPASSFILE` no selecciona esa entrada para `jaspeart_ecommerce`.

El ejemplo utiliza `psycopg` del entorno del sincronizador. Selecciona la entrada local por rol y puerto, da prioridad a una entrada específica de Ecommerce si existe y usa la de mantenimiento como alternativa. Pasa la credencial en memoria al proceso que conecta. Mantener `.env` y `pgpass.conf` fuera del control de versiones y fuera de la salida de herramientas. Si la entrada falta, es ambigua o el servidor rechaza la autenticación, comunicar el motivo sin volcar valores ni cambiar el fichero o PostgreSQL.

```powershell
@'
import os
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

import psycopg

dotenv = Path(".env").read_text(encoding="utf-8-sig")
entry = re.search(r"(?m)^\s*DATABASE_URL\s*=\s*([^\r\n]+)", dotenv)
if entry is None:
    raise SystemExit("Falta DATABASE_URL en la configuración local")

target = urlsplit(entry[1].strip().strip('"').strip("'"))
local_hosts = {"127.0.0.1", "localhost", "::1"}
database = "jaspeart_ecommerce"
if (
    target.hostname not in local_hosts
    or (target.port or 5432) != 5432
    or target.path != "/" + database
    or not target.username
):
    raise SystemExit("DATABASE_URL no identifica el destino Ecommerce local")

role = unquote(target.username)
passfile = Path(os.environ["APPDATA"]) / "postgresql" / "pgpass.conf"
matches = {database: [], "postgres": []}
try:
    lines = passfile.read_text(encoding="utf-8-sig").splitlines()
except OSError:
    raise SystemExit("No se pudo leer el fichero local de PostgreSQL") from None

for line in lines:
    if not line.strip() or line.lstrip().startswith("#"):
        continue
    fields = re.split(r"(?<!\\):", line, maxsplit=4)
    if len(fields) != 5:
        continue
    host, port, db, user, secret = fields
    if host in local_hosts and port == "5432" and db in matches and user == role:
        matches[db].append(re.sub(r"\\(.)", r"\1", secret))

secrets = set(matches[database] or matches["postgres"])
if len(secrets) != 1 or "" in secrets:
    raise SystemExit("Falta una entrada local inequívoca para el rol Ecommerce")

try:
    conn = psycopg.connect(
        host="127.0.0.1", hostaddr="127.0.0.1", port=5432, dbname=database,
        user=role, password=secrets.pop(), connect_timeout=4,
        options="-c default_transaction_read_only=on -c statement_timeout=10000",
    )
except psycopg.OperationalError as exc:
    detail = str(exc).casefold()
    reason = "autenticación rechazada" if "autent" in detail or "authentication" in detail else "fallo de conexión"
    raise SystemExit(f"PostgreSQL local: {reason}") from None

with conn:
    conn.execute("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY")
    target_check = conn.execute("""
        SELECT current_database(), host(inet_server_addr()), inet_server_port(),
               current_setting('default_transaction_read_only'),
               current_setting('transaction_read_only'),
               current_setting('transaction_isolation')
    """).fetchone()
    if target_check != (database, "127.0.0.1", 5432, "on", "on", "repeatable read"):
        raise SystemExit("Destino o modo de transacción inesperado")
    print("Conexión local de solo lectura verificada")
    # Ejecutar aquí las consultas SELECT del preflight autorizado.
    conn.rollback()
'@ | python -B -X utf8 -
```

El [diseño físico del PIM](../product/pim/pim-physical-design.md#1-preflight-de-postgresql) registra el contraste de catálogo, esquema físico y migraciones. Los pasos de carga que siguen corresponden a la operación histórica de Wave 1.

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

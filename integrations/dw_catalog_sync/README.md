# dw_catalog_sync

Sincroniza el catálogo aprobado de Analytics con PostgreSQL Ecommerce. Desde la raíz de JaspeArt Web, instalar las dependencias con `python -m pip install -e "./integrations/dw_catalog_sync[dev]"` o usar un entorno que ya disponga de `psycopg` y `pytest` con `PYTHONPATH` apuntando a `integrations/dw_catalog_sync/src`.

Configurar `DW_DATABASE_URL` con acceso de solo lectura a Analytics y `ECOMMERCE_DATABASE_URL` para Ecommerce. Prisma usa `DATABASE_URL`, que debe apuntar a Ecommerce.

```powershell
python -m dw_catalog_sync.main
python -m dw_catalog_sync.main --dry-run --limit 20
python -m dw_catalog_sync.main --apply
```

La primera ejecución es una previsualización completa. `--limit` solo limita la previsualización después de validar todo el origen. `--apply` es una escritura transaccional completa. La CLI devuelve JSON con métricas y diagnósticos, y un código de salida distinto de cero ante errores.

Los controles opcionales `--expect-exclusive-wave` y `--expect-count` comprueban un lanzamiento de Wave única. `--expect-sha256` compara la huella de atributos y membresía aprobada con la previsualización revisada. El funcionamiento recurrente admite aprobados de varias Waves.

## Pruebas

```powershell
python -B -m pytest -q -p no:cacheprovider integrations/dw_catalog_sync/tests
```

Las pruebas de integración requieren dos bases desechables en una instancia local separada del puerto 5432. Configurar `JASPEART_TEST_DW_DATABASE_URL` para `jaspeart_dw_test` y `JASPEART_TEST_ECOMMERCE_DATABASE_URL` para `jaspeart_ecommerce_test`. El fixture reconstruye los esquemas de esas bases. Sin estas variables, pytest ejecuta las pruebas unitarias y omite las de integración.

[Contrato y arquitectura](../../docs/architecture/dw-catalog-sync.md) · [Primera carga y limpieza DEV](../../docs/architecture/wave1-dev-load.md)

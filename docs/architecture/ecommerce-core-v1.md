# Modelo de catálogo Ecommerce · Fase 1

El modelo operacional se define en [Prisma](../../prisma/schema.prisma). Cada `Product` representa una referencia ERP individual y mantiene un UUID interno y un `erpCode` único. Los códigos de origen se almacenan como texto.

| Entidad | Identidad y relaciones |
|---|---|
| Product | `erpCode`, `erpName`, FKs independientes y opcionales a Brand, Family y Subfamily. Conserva precio, estado de calidad, estado editorial y timestamps de integración. |
| Brand | `sourceBrandId` basado provisionalmente en `marca_nombre`. Mantiene `slug` editorial. |
| Family | `sourceFamilyId` y `name`, procedentes del código y nombre contractuales. |
| Subfamily | `sourceSubfamilyId` y `name`, procedentes del código y nombre contractuales. |
| ProductImage | Mantiene su relación con Product y sus metadatos de Ecommerce. |

`sizeCode` y `format` representan el par de tamaño contractual. `price` almacena `numeric(18,4)` para guardar el precio exacto. Ecommerce conserva los atributos editoriales, el IVA y los campos de stock de V0.

La migración incremental retira la FK de Subfamily a Family y el antiguo `ProductRange` con sus relaciones. Quedan pendientes de **Fase 2 · PIM** las gamas comerciales, las agrupaciones de compra, las variantes, los atributos especializados, el enriquecimiento PIM, las imágenes reales y la administración comercial.

## Calidad y publicación

| Estado contractual | Precio | Publicación |
|---|---|---|
| `READY` | Positivo, finito y con motivo `READY` | Depende de la decisión editorial de Ecommerce. |
| `BLOCKED` | `NULL` y motivo de bloqueo informado | `isPublished = false`. |
| `NULL` | Fila histórica pendiente de evaluación contractual | `isPublished = false` y `qualityReason = NULL`. |

La restricción PostgreSQL valida las combinaciones de estado, precio y publicación. La elegibilidad para una futura ruta de compra exige `READY` y precio válido. La recuperación de `BLOCKED` conserva la despublicación hasta una decisión editorial nueva.

[Contrato y propiedad de campos](dw-catalog-sync.md) · [Modelo histórico V0](ecommerce-core-v0.md)

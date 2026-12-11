# JaspeArt PIM v0.8 — Diseño lógico y físico

**Estado:** aprobado para iniciar la implementación incremental cuando se autorice.

**Referencia funcional:** [Modelo PIM v0.8](pim-modelv0.8.md).

**Base técnica:** `feat/v1-catalog-integration`, `14f42f9`, PostgreSQL 17.7 y Prisma 6.16.2.

## 1. Preflight de PostgreSQL

Se comprobó la base local `jaspeart_ecommerce` por TCP loopback en `127.0.0.1:5432`. Se verificaron `default_transaction_read_only=on`, `transaction_read_only=on` y aislamiento `REPEATABLE READ`. La sesión terminó con `ROLLBACK`. El procedimiento de acceso está en [Conexión PostgreSQL local de solo lectura](../../architecture/wave1-dev-load.md#conexión-postgresql-local-de-solo-lectura).

| Población comprobada | SKU distintos | APPROVED | PROVISIONAL | READY | BLOCKED |
| --- | ---: | ---: | ---: | ---: | ---: |
| C01–C08 | 849 | 776 | 73 | 829 | 20 |
| Fuera del banco | 58 | 0 | 58 | 38 | 20 |
| Total | 907 | 776 | 131 | 867 | 40 |

- Los 907 códigos coinciden en ambos sentidos con el manifiesto del corte del 9 de diciembre, incluidos los 90 con cero inicial. Las asignaciones de Wave coinciden. Los 849 del CSV coinciden campo a campo en los datos de origen y estados comprobados. Los 907 coinciden con la matriz en denominación, marca, familia, subfamilia, formato y motivo de calidad.
- Se comprobaron 39 `PRICE_WEB_MISSING` y un `PVP_INVALID`. No hubo incumplimientos de precio, calidad o publicación. Había cero `OUT_OF_SCOPE`, cero publicados, cero imágenes y cero filas con nombre comercial, descripción o slug. En 150 SKU eran nulos tanto tamaño como formato.
- Los 907 SKU tienen marca, familia y subfamilia. No hay relaciones huérfanas. Las cinco tablas de catálogo, sus 50 columnas y los tres enums coinciden con Prisma. Las tres migraciones están completas y sus checksums coinciden con el repositorio. Los 11 índices de catálogo están válidos. Las cuatro FK y los dos controles de calidad y publicación están validados. `product_range` no existe y `product.brand_id` carece de índice propio.
- Los 11 pinceles de la serie 296 siguen bajo marca ERP Amsterdam, provisionales y bloqueados. Las 22 tablillas del grupo Analytics siguen repartidas entre 15 Amsterdam y siete Talens. Las discrepancias de marca y las demás discrepancias de origen se resuelven en ERP y llegan a Ecommerce por DW.

Fuentes de contraste: [perfil](discovery/01-catalog-profile.md), [CSV de referencias](discovery/representative-skus.csv), [Prisma](../../../prisma/schema.prisma) y [migraciones](../../../prisma/migrations/). El preflight valida la base de partida. La propuesta siguiente se verificará al implementar sobre una instancia de pruebas.

## 2. Propiedad del dato e integración

`Product` conserva su UUID, su `erp_code` textual exacto y los datos operativos existentes. El ERP gobierna identidad, denominación de origen, `brand_id`, nombre de marca, familia, subfamilia, tamaño, formato, precio y stock de origen. DW aplica el contrato de integración y comunica incidencias. PIM guarda enriquecimiento, evidencia y candidatos, y deriva sus consecuencias sobre la lectura y publicación. Una corrección recibida del ERP no pasa por aceptación PIM.

Solo hay una asignación efectiva de marca, la de `brand_id`. La pertenencia PIM se acepta cuando la marca ERP coincide con la de la gama. Una corrección del ERP puede dejar inactiva una pertenencia ya guardada. Se conserva la decisión anterior, se omiten de la lectura pública los hechos que dependan de ella y se vuelve a evaluar el mínimo comercial. Una discrepancia confirmada del 296 se comunica al cauce ERP/DW y no puede resolverse asignando una marca alternativa en el PIM.

Fuentes: [punto de partida del v0.8](pim-modelv0.8.md#21-punto-de-partida-real) y [sincronizador](../../../integrations/dw_catalog_sync/src/dw_catalog_sync/load.py).

## 3. Delta lógico y Prisma

Las tablas describen el delta sobre `schema.prisma`. Usar `@map` y `@@map` para los nombres físicos en snake case. `UUID` corresponde a `String @db.Uuid`, `Texto` a `String @db.Text`, `Fecha` a `DateTime @db.Timestamptz(3)` y `JSON` a `Json @db.JsonB`. `?` indica nulabilidad. Las nuevas PK UUID independientes usan `@default(dbgenerated("gen_random_uuid()"))`. Los miembros de conjuntos y enlaces auxiliares pueden borrarse en cascada con su cabecera. Para las demás FK nuevas se restringe el borrado y cambio de clave mientras existan referencias.

### 3.1 SKU, gamas y diccionario

| Modelo Prisma | Campos, relaciones y claves |
| --- | --- |
| `Product`, ampliación | `productTypeId UUID? → ProductType`, `saleForm SaleForm?`, `rangeId UUID? → ProductRange`, `rangePresentationId UUID?`, `rangeColorId UUID?`. FK compuesta de cada eje con `rangeId`. `membershipEvidenceId`, `productTypeEvidenceId`, `saleFormEvidenceId` y `commerceNameEvidenceId`, todos UUID opcionales hacia `PimEvidence` y exigidos para las nuevas decisiones aceptadas que correspondan. Una evidencia puede respaldar la asignación conjunta de gama y ejes. |
| `ProductRange` | `id`, `brandId UUID → Brand`, `parentId UUID?`, `code Texto`, `name Texto`, `evidenceId UUID → PimEvidence`, `sharedDescription Texto?`, `descriptionEvidenceId UUID?`. Claves únicas `(brandId, code)` y `(id, brandId)`. FK del padre `(parentId, brandId) → (id, brandId)` e índice por `parentId`. |
| `RangePresentation` | `id`, `rangeId UUID → ProductRange`, `code Texto`, `name Texto`, `evidenceId UUID`, `sharedDescription Texto?`, `descriptionEvidenceId UUID?`. Claves únicas `(rangeId, code)` y `(id, rangeId)`. Volumen y envase se expresan mediante atributos. |
| `RangeColor` | Como presentación, más `manufacturerCode Texto?` e índice no único `(rangeId, manufacturerCode)`. `code` es una clave PIM estable. El código externo conserva su literal y admite colisiones. |
| `ProductType`, `Technique`, `ColorFamily` | Cada uno con `id`, `code Texto @unique` y `label Texto`. Semilla versionada. Incluir `PENCIL`, `PAINTING_SUPPORT` y `DRAWING_MARKER` junto a las tipologías del v0.8. |
| `AttributeDefinition` | `id`, `code Texto @unique`, `label Texto`, `kind AttributeKind`, `magnitude Texto?`, `canonicalUnit Texto?`, `erpBasis ErpBasis?` para definiciones que contrastan tamaño o formato de origen. Clave única `(id, kind)`. La magnitud, unidad y semántica son estables una vez usadas. |
| `ProductTypeAttribute` | `productTypeId UUID`, `definitionId UUID`, `priority Int @default(0)`. PK compuesta por las dos FK. Determina aplicabilidad y prioridad de enriquecimiento. |
| `AttributeOption` | `id`, `definitionId UUID`, `code Texto`, `label Texto`, `aliases String[] @default([])`. Claves únicas `(definitionId, code)` y `(id, definitionId)`. Las opciones solo se siembran para enumerados. |

`SaleForm` admite `INDIVIDUAL` y `SET`. Los ejes son opcionales e independientes y pertenecen a la gama exacta del SKU. La FK compuesta tiene como destino `(id, range_id)` en ambas tablas de ejes. La gama padre queda limitada a dos niveles y a la misma marca. Los sets son SKU con identidad, estados y contenido propios. Su composición se describe con atributos como `unit_count`, `unit_volume` y `assortment`.

Patrón Prisma de pertenencia en `Product`, con relaciones inversas en los modelos de destino:

```prisma
rangeId             String? @map("range_id") @db.Uuid
rangePresentationId String? @map("range_presentation_id") @db.Uuid
rangeColorId        String? @map("range_color_id") @db.Uuid

range ProductRange? @relation(
  fields: [rangeId], references: [id], onDelete: Restrict, onUpdate: Restrict
)
rangePresentation RangePresentation? @relation(
  fields: [rangePresentationId, rangeId], references: [id, rangeId],
  onDelete: Restrict, onUpdate: Restrict
)
rangeColor RangeColor? @relation(
  fields: [rangeColorId, rangeId], references: [id, rangeId],
  onDelete: Restrict, onUpdate: Restrict
)
```

### 3.2 Atributos, color y técnica

| Modelo Prisma | Campos, relaciones y claves |
| --- | --- |
| `AttributeValue` | `id`, `definitionId UUID`, `kind AttributeKind`, `state AttributeState`, `productId UUID?`, `rangeId UUID?`, `presentationId UUID?`, `colorId UUID?`, `saleScope SaleScope`, `evidenceId UUID`, `contextHash Texto?`. Columnas de valor `textValue Texto?`, `intValue Int?`, `decimalValue Decimal? @db.Decimal(18,6)`, `booleanValue Boolean?`, `optionId UUID?`, `textItems String[] @default([])`, `minValue Decimal? @db.Decimal(18,6)` y `maxValue Decimal? @db.Decimal(18,6)`. Una FK por propietario. FK `(definitionId, kind)` a la definición y `(optionId, definitionId)` a la opción. Clave de referencia `(id, definitionId, kind, state)`. |
| `AttributeValueOption` | `valueId UUID`, `definitionId UUID`, `optionId UUID`, `kind AttributeKind @default(ENUM_MANY)`, `state AttributeState @default(VALUE)`. PK `(valueId, optionId)`. FK `(valueId, definitionId, kind, state)` al valor y FK `(optionId, definitionId)` a la opción. |
| `ColorClassification` | `id`, `productId UUID? @unique`, `rangeColorId UUID? @unique`, `primaryFamilyId UUID → ColorFamily`, `evidenceId UUID`. Exactamente un propietario. Clave única `(id, primaryFamilyId)`. |
| `ColorClassificationSecondary` | `classificationId UUID`, `primaryFamilyId UUID`, `familyId UUID → ColorFamily`, `evidenceId UUID`. PK `(classificationId, familyId)`. FK `(classificationId, primaryFamilyId)` a cabecera. |
| `TechniqueAssignment` | `id`, `productId UUID? @unique`, `rangeId UUID? @unique`, `saleScope SaleScope`, `evidenceId UUID`. Exactamente un propietario. Una cabecera sin miembros representa un conjunto explícito vacío. Sin cabecera se busca la asignación aplicable más próxima. |
| `TechniqueAssignmentMember` | `assignmentId UUID`, `techniqueId UUID`, `evidenceId UUID`. PK `(assignmentId, techniqueId)` e índice inverso `(techniqueId, assignmentId)`. |

- `AttributeKind` incluye `TEXT`, `INTEGER`, `DECIMAL`, `BOOLEAN`, `ENUM_ONE`, `ENUM_MANY`, `TEXT_LIST` y **`NUMERIC_INTERVAL`**. El intervalo guarda dos límites finitos en `minValue` y `maxValue`, con `minValue ≤ maxValue`. La definición indica magnitud y unidad canónica. La aplicación normaliza ambos extremos a esa unidad antes de escribir y valida las cotas semánticas. PostgreSQL asegura la forma del par. Un punto usa extremos iguales. El Pigma `005 (0.20 MM)` puede guardar un intervalo de `0.20–0.20 mm` para la anchura de trazo y conservar `005` como calibre nominal.
- `AttributeState` incluye `VALUE`, `NOT_APPLICABLE` y `UNKNOWN_EXCEPTION`. La ausencia de fila es el cuarto estado, sin informar. Los dos últimos estados persistidos cortan herencia. El conflicto se calcula al leer.
- `SaleScope` incluye `INDIVIDUAL`, `SET` y `BOTH`. Un hecho compartido aplicable a sets requiere evidencia de ese alcance. Si el mismo atributo difiere por modalidad dentro de un propietario compartido, la excepción se guarda en SKU. Los conjuntos se sustituyen completos en una transacción.
- Las familias principal y secundarias participan en filtros contando SKU distintos. Si existe color de gama aplicable, su clasificación es la única fuente de familias cromáticas para el SKU. La asignación directa cubre productos independientes.
- La definición de volumen de artículo es distinta de volumen por unidad. Un literal de masa o de medida sin unidad conserva su evidencia. Una discrepancia con tamaño o formato de origen queda como incidencia y la afirmación PIM conflictiva se omite de lectura.

### 3.3 Evidencia, propuestas y recursos

| Modelo Prisma | Campos, relaciones y claves |
| --- | --- |
| `PimEvidence` | `id`, `sourceKind` (`ERP`, `DW`, `ANALYTICS`, `MANUFACTURER`, `SUPPLIER`, `EDITORIAL`), `sourceRef Texto`, `locator Texto`, `sourceVersion Texto?`, `sourceHash Texto?`, `extractedAt Fecha`, `method` (`CODE`, `AI`, `IMPORT`, `MANUAL`), `literal JSON`, `fingerprint Texto @unique`. Una observación inmutable que se reutiliza por huella. |
| `PimOriginIssue` | `id`, `productId UUID → Product`, `field`, `evidenceId UUID`, `originFingerprint Texto`, `material Boolean`, `openedAt Fecha`, `closedAt Fecha?`, `resolutionEvidenceId UUID?`. Índice único parcial por `(productId, field)` para una incidencia abierta. Registra una discrepancia y su resolución recibida de ERP/DW. Una discrepancia material de marca bloquea la elegibilidad. |
| `PimBatch` | `id`, `createdAt Fecha`, `sourceRef Texto`. Agrupa propuestas para revisarlas juntas. |
| `PimProposal` | `id`, `batchId UUID`, `operation` como enum cerrado, FK al destino correspondiente (`productId`, `rangeId`, `presentationId`, `colorId`, `mediaAssetId` o `brandId` al crear gama raíz), `definitionId UUID?`, `payloadVersion Int`, `before JSON?`, `candidate JSON`, `impact JSON`, `expectedRevision BigInt`, `dedupeKey Texto @unique`, `status` (`PENDING`, `ACCEPTED`, `REJECTED`), `decidedAt Fecha?`, `decidedBy Texto?` y `decisionMode` (`AUTO`, `HUMAN`) nullable hasta decidir. `PimProposalEvidence`, PK `(proposalId, evidenceId)`, enlaza las observaciones que respaldan o contradicen la propuesta. |
| `PimCatalogRevision` | Fila única con `id Int @db.SmallInt` fijado a `1` por SQL y `revision BigInt @default(0)`. Se incrementa por cambios que alteran hechos, pertenencias o elegibilidad. |
| `MediaAsset` | `id`, `storageKey Texto @unique`, `contentHash Texto?`, `mimeType Texto?`, `width Int?`, `height Int?`, `sourceEvidenceId UUID?`, `rightsEvidenceId UUID?`, `rightsState` (`PENDING`, `ALLOWED`, `REVOKED`), `rightsValidUntil Fecha?`. |
| `MediaLink` | `id`, `assetId UUID`, las mismas cuatro FK opcionales de propietario, `evidenceId UUID?`, `role` (`PACKSHOT`, `PRESENTATION`, `SWATCH`, `DETAIL`, `LIFESTYLE`, `DOCUMENT`), `saleScope SaleScope`, `altText Texto?`, `sortOrder Int @default(0)`, `isPrimary Boolean @default(false)`, `isRepresentative Boolean @default(false)`, `legacyImageId UUID? @unique`. Exactamente un propietario. La asociación acredita su alcance. |

El dato aceptado tiene una FK a su evidencia principal. Las fuentes adicionales se consultan en las propuestas vinculadas. Los datos no estructurados de extracción y las diferencias de revisión se guardan en JSONB. Las reglas de aceptación se implementan en un solo servicio con operaciones cerradas, una decisión por propuesta y transacción por conjunto aceptado. El lote tiene solo metadatos de agrupación y su estado se deriva de las propuestas.

## 4. Garantías SQL adicionales

Las FK, las unicidades ordinarias y los índices simples se declaran en Prisma. Los `CHECK`, índices parciales y triggers siguientes se agregan en SQL revisado. Validar las migraciones desde cero y desde el esquema integrado, y comprobar que las siguientes migraciones preservan esas garantías.

| Invariante | Restricción o índice |
| --- | --- |
| Propietario y pertenencia | `CHECK (num_nonnulls(product_id, range_id, presentation_id, color_id) = 1)` en valores y medios. `CHECK (range_id IS NOT NULL OR (range_presentation_id IS NULL AND range_color_id IS NULL))` en `product`, para cerrar el caso de FK compuesta con parte nula. En color y técnica, `num_nonnulls(...)=1` con las dos FK correspondientes. |
| Unicidad por propietario | Cuatro índices únicos parciales `(owner_id, definition_id) WHERE owner_id IS NOT NULL` en `attribute_value`, uno por cada FK. En `media_link`, el mismo patrón sobre `(owner_id, asset_id, role)` y a lo sumo un primario por propietario con índices únicos parciales filtrados por `is_primary`. |
| Forma del valor | `CHECK` por estado y tipo. Los cortes de herencia exigen escalares nulos y lista vacía. `VALUE` admite solo la representación de su tipo. `ENUM_MANY` usa miembros con `CHECK (kind='ENUM_MANY' AND state='VALUE')`. `TEXT_LIST` usa un array sin nulos. `NUMERIC_INTERVAL` exige ambos límites finitos y ordenados. Los valores decimales rechazan especiales como `NaN`. |
| Gama | `CHECK (parent_id IS DISTINCT FROM id)`, FK compuesta de marca y trigger acotado al cambio de padre. El padre debe ser raíz y una gama con hijos sigue siendo raíz. La marca de una gama persistida es inmutable. El alta o cambio de pertenencia de SKU exige marca ERP coincidente. Un cambio ERP que solo modifica la marca debe poder aplicarse y disparar reconciliación de la pertenencia efectiva. |
| Color | `CHECK (family_id <> primary_family_id)` en secundarias y FK compuesta a cabecera. Triggers en ambos sentidos impiden combinar clasificación directa con `range_color_id`. Se retira la clasificación directa y se asigna el eje en la misma transacción al aceptar el cambio. |
| Propuestas y medios | `CHECK` de destino y campo por operación y coherencia de decisión y actor. Índice único parcial sobre incidencia abierta. En activo, dimensiones positivas cuando existan y evidencia de permiso en `ALLOWED`. En asociación, orden no negativo, `PACKSHOT` exige SKU y una muestra o documento no puede ser representativo. |
| Índices iniciales | En `product`, `range_id`, `range_presentation_id`, `range_color_id`, `product_type_id` y `brand_id`. Índices inversos de miembros cromáticos y de técnica, `media_link(asset_id)` y `pim_proposal(batch_id, status)`. Los índices de atributo por opción o número se añaden según las consultas medidas. |

La aplicación valida identidad, fuentes, normalización, aplicabilidad, alcance, modalidad, representatividad e impacto. Los triggers que comprueban varias filas operan con el mismo protocolo de bloqueo que los escritores PIM y DW.

## 5. Aceptación por impacto

1. Extraer fuera de la transacción, conciliar candidatos por referencia y contexto, normalizar y vincular la evidencia. Calcular el antes/después efectivo, los SKU afectados y los cambios relevantes de faceta, imagen, texto y publicación.
2. Aplicar automáticamente el alta local inicial o dato ausente solo cuando sea determinista, acreditado y cumpla H01. Un cambio de información aceptada, publicada o compartida con efecto en varios SKU requiere aceptación humana. Las correcciones de datos maestros recibidas por DW siguen el contrato de origen.
3. Al decidir, adquirir primero el bloqueo consultivo transaccional del escritor DW y después las filas necesarias en orden estable de UUID. Recalcular el impacto conjunto bajo el bloqueo y contrastar la revisión esperada. Si el impacto cambió, mostrarlo de nuevo antes de aplicar. Confirmar hechos, conjuntos, decisión y reconciliación de exposición en la misma transacción.
4. La clave de deduplicación deriva de la operación, el destino, el contenido normalizado y la evidencia estable. Una nueva hora de extracción o una revisión global distinta no reabre un rechazo idéntico. La omisión de la fuente conserva lo aceptado. Una corrección humana solo se sustituye por un cambio aceptado.

Referencia funcional: [H01 y trazabilidad](pim-modelv0.8.md#9-enriquecimiento-trazabilidad-y-aceptación).

## 6. ResolvedProduct, medios y publicación

### 6.1 Resolución única

Implementar `pim_resolve(product_ids, projection)` como lectura SQL por conjuntos. Prisma la consume mediante consulta parametrizada y proyecta el contrato `ResolvedProduct`. Devuelve identidad, marca ERP, tipología, modalidad, pertenencias efectivas, técnicas, familias de color, valores tipados, texto, galería, precio, stock y estados operativos. La proyección interna incluye evidencias y diagnósticos. La pública solo devuelve afirmaciones efectivas acreditadas.

El orden es SKU, presentación y color al mismo nivel, gama inmediata y padre. Se filtra por tipología, modalidad y contexto. Los valores iguales de los ejes conservan ambas procedencias. Los diferentes, o un corte y una afirmación incompatible, producen conflicto sin retroceder a la gama. Un cambio de pertenencia revalida sus dependencias. Los hechos propios dependientes del contexto conservan `contextHash` y se omiten hasta revalidación cuando cambia el contexto que los acredita. Los hechos independientes pueden seguir efectivos.

PLP, PDP, facetas y selector usan esta misma resolución. Paginar tras filtrar por los datos efectivos y contar SKU distintos bajo los demás filtros. El selector usa las combinaciones reales de SKU públicos. Un stock insuficiente deshabilita compra sin retirar por sí solo la ficha. Las rutas públicas deben admitir las altas y bajas del catálogo efectivo. Comenzar con proyecciones pequeñas y consultas por lote, y medir antes de materializar.

### 6.2 Descripciones e imágenes

Reutilizar `shortDescription` y `longDescription`. Añadir `descriptionEvidenceId UUID?`, `descriptionInputManifest JSON?`, `descriptionInputHash Texto?`, `descriptionTemplateVersion Texto?` y `descriptionMethod` opcional (`AI`, `EDITORIAL`, `LEGACY`). El manifiesto recoge los hechos aceptados utilizados, con valores normalizados y evidencias. La generación por SKU se ejecuta en lote. La misma huella y plantilla reutilizan el resultado. Una entrada pertinente que cambia abre una propuesta de regeneración. Un texto que pierde sustento deja de exponerse y se reevalúa el mínimo comercial. Al aceptar se escribe el texto junto con su huella y evidencia.

Para la galería, filtrar permiso, alcance y modalidad. Deduplicar por activo, preferir packshot exacto y ordenar de forma estable por representatividad, principal, finalidad, orden e ID. Una foto genérica sirve para ilustrar el envase y una muestra para ilustrar el color. Una asociación representativa debe estar acreditada para el artículo o el conjunto aplicable. La revocación reevalúa a todos los SKU afectados por el activo.

### 6.3 Autorización y elegibilidad

Añadir a `Product` `publishAuthorizedAt Fecha?`, `publishAuthorizedBy Texto?`, `publishRevokedAt Fecha?` y `publishRevokedBy Texto?`. Un `CHECK` exige los pares fecha/actor y que la revocación se refiera a una autorización anterior o simultánea. Otro impone `NOT is_published OR (publish_authorized_at IS NOT NULL AND publish_revoked_at IS NULL)`. Conservar `product_catalog_quality_check` y `product_commercial_publication_check`.

`pim_eligibility(ids)` usa una proyección mínima del resolvedor y devuelve elegibilidad y motivos. Exige autorización vigente, `APPROVED + READY`, precio válido, nombre comercial, marca coherente, tipología, descripción vigente e imagen representativa. La operación de publicación asigna o verifica el slug. Se reconcilia `isPublished` en la misma transacción al autorizar, aceptar cambios, cambiar medios y sincronizar origen. Una pérdida temporal retira la ficha. La recuperación de todos los requisitos la vuelve a exponer si sigue autorizada. La retirada voluntaria revoca y pone `false` en la misma transacción.

La salida automática a `OUT_OF_SCOPE` conserva la autorización y retira la exposición. El retorno exige los mismos requisitos vigentes. En la migración, un `false` histórico no se convierte en autorización. Cualquier `true` previo necesita evidencia de decisión explícita. Los consumidores públicos comprueban `isPublished` y elegibilidad efectiva, incluido un permiso que vence por reloj. Si el piloto incorpora vencimientos, reconciliar también el flag persistido al vencer.

El sincronizador escribe las columnas de origen y los estados de integración que le corresponden. Tras aplicar origen, usa la reconciliación común dentro de su transacción para los SKU modificados, retirados y los afectados por cambios en maestros. Un cambio de nombre o asignación de marca puede invalidar texto o pertenencia. Solo se cierra una discrepancia de origen con evidencia de la corrección recibida de ERP/DW.

## 7. Implementación incremental y piloto

| Incremento | Trabajo y condición de aceptación |
| --- | --- |
| 1. Núcleo aditivo | Añadir relaciones opcionales, diccionario, evidencia, atributos y clasificaciones. Validar esquema Prisma, migración desde cero y actualización desde la base integrada en una instancia desechable. Comprobar conservación de UUID y códigos, y rechazo de dobles propietarios, huérfanos, ejes cruzados, exceso de profundidad, opciones ajenas, intervalos inválidos y doble clasificación cromática. |
| 2. Resolución y aceptación | Implementar resolución por lote, operaciones cerradas y revisión por impacto. Probar concurrencia entre revisores y con DW, repetición sin duplicados, recuperación tras fallo, propuestas obsoletas, corte de herencia, ausencia y conjunto explícitamente vacío. Ejecutar H01 en vista previa antes de habilitar altas automáticas. |
| 3. Medios y publicación | Crear activos y asociaciones. Copiar `ProductImage` usando `legacyImageId` y preservando propietario, clave, orden, principal, alt y procedencia. Conservar en la tabla heredada las filas sin dueño o con metadatos en conflicto hasta resolverlas. Verificar equivalencia, permisos y dependencias antes de cambiar consumidores. Activar autorización y reconciliación junto con el sincronizador. Retirar `ProductImage` en una migración posterior, tras validar equivalencia. |
| 4. Piloto | Usar una fuente de fabricante autorizada. Cubrir Amsterdam 105 en varios formatos y la colisión 708, un par tubo/godet, set POSCA, un pincel 296, Escoda, Fabriano A4 ambiguo y Pigma 005. El 296 y Escoda ejercitan el cauce de incidencias de origen. |

Antes de ampliar, comprobar que extracción y sincronización repetidas conservan identidad, decisiones y datos aceptados. La PDP y sus facetas deben concordar, y ninguna combinación ausente debe llegar al carrito. La pérdida de un recurso compartido debe retirar la exposición de los afectados que pierdan el mínimo. La recuperación solo debe exponer SKU con autorización vigente. Cada afirmación pública de la muestra debe rastrearse a su evidencia. Medir tiempo humano, correcciones por lote y errores de alcance para decidir si compartir reduce el mantenimiento.

Referencias: [casos representativos](discovery/02-representative-cases.md) y [excepciones de prueba](discovery/03-modeling-challenges.md).

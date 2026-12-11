# JaspeArt — Modelo PIM v0.7

> Documento histórico: el diseño conceptual vigente es [PIM v0.8](pim-modelv0.8.md). Esta versión se conserva como contexto del challenge.

**Estado:** candidato de diseño conceptual para challenge arquitectónico independiente (ASTRA).

**Fecha:** 2026-12-11.

**Ubicación histórica:** `docs/product/pim/pim-model.md` en `jaspeart-web`.

**Alcance:** Fase 2B. No constituye autorización de implementación, migración, enriquecimiento masivo ni publicación.

## 1. Objetivo y principios

El PIM (Product Information Management) gestiona el conocimiento técnico y comercial del catálogo de Bellas Artes de JaspeArt. Debe permitir enriquecer el surtido programáticamente, reutilizar conocimiento e imágenes, generar fichas de calidad y alimentar una experiencia de compra flexible y, posteriormente, recomendaciones creativas.

Principios acordados:

1. Identidad estable del SKU: un `Product` existente conserva UUID y `erpCode`. No fusionar artículos por similitud de nombre, color, talla o referencia de fabricante.
2. Cada dato reside en el ámbito real de validez. Crear una entidad compartida solo cuando exista identidad o necesidad propia de gestión; un valor repetido no basta.
3. Riqueza en el conocimiento, simplicidad en las reglas y libertad en la experiencia de usuario.
4. Extracción, normalización, comparación, generación de contenido y controles automáticos por defecto. Los cambios sobre enriquecimiento existente requieren aceptación humana; favorecer lotes y excepciones, no mantenimiento ficha a ficha.
5. Trazabilidad por dato. No inventar propiedades, unidades, equivalencias o composiciones para cubrir ausencias.
6. Separación de conocimiento del producto, selección comercial, calidad ERP, publicación y navegación.
7. Evolución incremental del esquema operativo existente; no sustituir el ERP ni reproducir el DW, ni construir un PIM/DAM empresarial genérico.

### 1.1 Evidencia y límites

Base de contraste: [perfil del catálogo](discovery/01-catalog-profile.md), [casos C01–C08](discovery/02-representative-cases.md), [retos E01–E13](discovery/03-modeling-challenges.md) y [CSV de referencias](discovery/representative-skus.csv), corte 2026-12-09 18:51:14 Europe/Madrid. Referencia de revisión: rama `feat/v1-catalog-integration`; dossier consolidado en commit `d7517af988470441601eda6747af6a6ccfca8658`.

Snapshot: 907 SKU, 776 APPROVED y 131 PROVISIONAL; 867 READY y 40 BLOCKED, ninguno publicado. Los ocho casos abarcan 849 SKU distintos (93,6 %), incluidos los 776 aprobados y 73 provisionales. Quedan 58 provisionales fuera de los casos. Las filas de los ocho casos suman 20 BLOCKED, no 40; los 20 restantes están fuera de ese banco. El perfil global contiene los 40. Los 69 grupos Analytics existentes tienen granularidades distintas y no son claves de gama PIM ni de ficha de compra.

Los hechos de ERP son hechos del dato de origen, no certificaciones técnicas. Las agrupaciones y propuestas Analytics conservan ese carácter; los atributos candidatos y asociaciones de gama de este documento requieren evidencia antes de convertirse en datos aceptados. No se ha realizado un piloto real de extracción de fabricante. La comparación conceptual con PIM del mercado orientó el diseño, pero no demuestra la validez de este esquema específico.

## 2. Límites de dominio e integración

| Dominio | Responsabilidad |
|---|---|
| ERP / DW | Identidad de artículo de origen, denominación, marca, familia, subfamilia, tamaño/formato, precio web y sus controles; stock cuando se integre el contrato correspondiente. |
| Ecommerce operativo | `Product` como SKU, estado comercial, publicación, precio, disponibilidad y futuras operaciones transaccionales. |
| PIM | Interpretación comercial, gamas, color, técnica, tipologías, atributos, contenido, recursos digitales y procedencia. |
| Web COMPRAR | Navegación, categorías, filtros, agrupaciones de compra, fichas, búsqueda y presentación de información efectiva. |
| Web CREAR / DESCUBRIR | Necesidades y etapas creativas, recomendaciones, inspiración y contenido editorial. |

PIM y Ecommerce comparten PostgreSQL y Prisma; no se propone otro servicio o base de datos independiente. El PIM no realiza llamadas ERP en tiempo de navegación o compra. El contrato de sincronización existente y la autorización de Wave 1/preview Wave 2 se preservan; este diseño no cambia los datos de origen.

### 2.1 Punto de partida real

En `prisma/schema.prisma` existen `Brand`, `Family`, `Subfamily`, `Product`, `ProductImage`. `ProductRange` no existe en el esquema integrado actual. `Product` incluye `id`, `erpCode`, `erpName`, `commerceName`, `slug`, `brandId`, `familyId`, `subfamilyId`, `shortDescription`, `longDescription`, `sizeCode`, `format`, `catalogStatus`, `qualityReason`, `commercialStatus`, `isPublished`, precio/IVA, stock y timestamps. `ProductImage` está asociado a `Product` y conserva `storageKey`, fuente, referencia, texto alternativo, orden y principal. Los nombres físicos definitivos se decidirán tras el challenge; no crear un segundo `Product` ni un nuevo maestro de marcas.

El futuro cambio de `brandId` de origen a `erpBrandId` es conceptual: la migración debe preservar el dato, UUID y sincronizador. `commercialBrandId` será una referencia independiente al mismo maestro. No se sobrescribe la marca comercial al sincronizar el ERP. Si Patu corrige la marca en origen durante Wave 2, la siguiente sincronización actualizará la marca ERP. Un futuro control `BRAND_MISMATCH` señalará diferencias cuando ambas estén informadas; su implementación se aplaza. No considerar automáticamente una marca sin validar como marca comercial validada.

## 3. Modelo conceptual

Doce entidades principales (incluidas las dos existentes `Brand` y `Product`), más evolución del mecanismo de recursos digitales y asociaciones. No es un recuento de tablas físicas: quedan las clasificaciones ERP, tablas de enlace y posibles estructuras de aceptación/procedencia.

```mermaid
erDiagram
    BRAND o|--o{ PRODUCT : marca_ERP
    BRAND o|--o{ PRODUCT : marca_comercial
    BRAND ||--o{ PRODUCT_RANGE : identifica
    PRODUCT_RANGE o|--o{ PRODUCT_RANGE : padre
    PRODUCT_RANGE ||--o{ RANGE_PRESENTATION : contiene
    PRODUCT_RANGE ||--o{ RANGE_COLOR : contiene
    PRODUCT_RANGE o|--o{ PRODUCT : gama_principal
    RANGE_PRESENTATION o|--o{ PRODUCT : presentacion
    RANGE_COLOR o|--o{ PRODUCT : color
    COLOR_FAMILY }o--o{ RANGE_COLOR : clasifica
    COLOR_FAMILY }o--o{ PRODUCT : clasifica_sin_color_de_gama
    TECHNIQUE }o--o{ PRODUCT_RANGE : compatible
    TECHNIQUE }o--o{ PRODUCT : compatible
    PRODUCT_TYPE o|--o{ PRODUCT : tipologia
    PRODUCT_TYPE ||--o{ PRODUCT_TYPE_ATTRIBUTE : aplica
    ATTRIBUTE_DEFINITION ||--o{ PRODUCT_TYPE_ATTRIBUTE : define
    ATTRIBUTE_DEFINITION ||--o{ ATTRIBUTE_OPTION : opciones
    ATTRIBUTE_DEFINITION ||--o{ ATTRIBUTE_VALUE : define
    PRODUCT o|--o{ ATTRIBUTE_VALUE : posee
    PRODUCT_RANGE o|--o{ ATTRIBUTE_VALUE : posee
    RANGE_PRESENTATION o|--o{ ATTRIBUTE_VALUE : posee
    RANGE_COLOR o|--o{ ATTRIBUTE_VALUE : posee
```

El diagrama es conceptual. `AttributeValue` tiene exactamente **un** propietario entre las cuatro relaciones dibujadas, no cuatro propietarios simultáneos. Las relaciones N:M necesitan asociaciones físicas; la clasificación cromática incluye rol principal/secundario. Los recursos y sus asociaciones se especifican en §8. No se prescriben FK, índices ni tipos físicos definitivos con este diagrama.

### 3.1 Entidades y cardinalidades propuestas

| Entidad | Grano y responsabilidad |
|---|---|
| `Brand` | Una identidad de marca. Maestro común para origen ERP y marca comercial validada. |
| `Product` | Un SKU de origen único. Identidad y estados operativos propios, datos ERP y comerciales separados; 0..1 gama, presentación, color y tipología durante enriquecimiento. Tipología y marca comercial requeridas para publicar. |
| `ProductRange` | Una gama, subgama o línea comercial de una marca; identidad y conocimiento propio compartido. Una marca, 0..1 gama padre; máximo dos niveles inicialmente. |
| `RangePresentation` | Una presentación comercial de una gama con información propia reutilizable, por ejemplo tubo 120 ml; no es una entidad obligatoria por volumen. |
| `RangeColor` | Una identidad cromática dentro de una gama, con nombre y código de fabricante cuando se acrediten, muestras y características técnicas de alcance común. |
| `ColorFamily` | Vocabulario transversal de familias cromáticas para navegación. Una principal y secundarias opcionales para un color clasificado. |
| `Technique` | Vocabulario transversal de técnicas artísticas y compatibilidad; relación N:M con gama y producto. |
| `ProductType` | Una tipología técnica principal por SKU; define qué conocimiento es aplicable. Sin jerarquía inicial. |
| `ProductTypeAttribute` | Asociación única de tipología y definición de atributo; aplicabilidad y prioridad de enriquecimiento. |
| `AttributeDefinition` | Definición semántica reutilizable, código estable, tipo y unidad canónica cuando proceda. |
| `AttributeOption` | Opción controlada de una definición enumerada; código, etiqueta y alias útiles para normalización. |
| `AttributeValue` | Valor técnico de una definición en un propietario concreto, con procedencia. Un único valor efectivo por definición/propietario (listas como valor conjunto); mecanismo físico de propuestas y aceptación por decidir. |

### 3.2 Invariantes de relación

- Una gama padre y su hija pertenecen a la misma marca; sin ciclos ni más de dos niveles inicialmente. La marca comercial de un SKU asignado a una gama debe ser coherente con la marca de esa gama; un conflicto de marca ERP no impide enriquecimiento.
- Presentación y color son ejes independientes, no una cadena de herencia. El SKU referencia una presentación de su gama y, si está acreditado, un color de su gama o de su padre (caso POSCA). No se referencian colores de gamas ajenas. No se ha acordado reutilización de presentaciones del padre; mantenerla fuera de la propuesta inicial salvo challenge justificado.
- Gama, presentación y color son opcionales; no crear entidades artificiales para productos sencillos. Si hay presentación o color, debe haber una gama coherente.
- Los identificadores internos son estables. Códigos externos y nombres no implican unicidad global ni equivalencia automática. El espacio de códigos de color es la gama, y aun dentro de ella puede haber datos contradictorios pendientes de resolver.
- El sincronizador mantiene identidad y datos de origen, no elimina enriquecimiento ni publica automáticamente. Preservar el tratamiento de OUT_OF_SCOPE y el gate existente APPROVED + READY.

Las restricciones exactas, política de borrado y reubicación de miembros, unicidad de claves comerciales y validación de relaciones cruzadas son cuestiones de diseño lógico pendientes.

## 4. Agrupaciones, variantes y sets

`ProductRange` representa una serie o línea con identidad comercial e información compartida, no una categoría, un grupo de selección Analytics o una ficha vendible. Puede representar una línea con dos capacidades si realmente comparten identidad/formulación. No agrupar por una función genérica ni crear una gama por cada artículo.

`RangePresentation` merece existir si hay conocimiento propio de formato, imágenes de envase o información reutilizable. Se conserva incluso teniendo atributos dinámicos. El volumen y el tipo de envase se expresan como atributos, no como una segunda copia del dato en columnas comerciales y valores dinámicos. Una denominación de presentación puede describirlos; no actúa como otra fuente técnica independiente. Una presentación de un único SKU sin conocimiento propio puede omitirse.

`RangeColor` representa el color comercial de una gama, no un color universal. Una coincidencia de nombre/código permite buscar candidatos, no fusionar. Solo las propiedades acreditadas como comunes a todas las referencias relacionadas se guardan en el color. Las diferencias entre tubo y godet, o ediciones, pueden guardarse en el SKU; no crear una entidad de intersección color × presentación.

**Variantes de compra:** la web obtiene dimensiones y combinaciones a partir de las relaciones y atributos efectivos de SKU reales. No se crean `VariantAxis`, `VariantCombination`, `VariantConfiguration` ni `ProductGroup` inicialmente. Amsterdam puede mostrarse por volumen, por color o mediante selección conjunta; POSCA por modelo y color; Fabriano por tipo de papel y formato. Los SKU bloqueados, fuera de alcance o no publicados no forman opciones comprables; disponibilidad se consulta aparte. No generar el producto cartesiano de opciones. Si hay varias referencias para una combinación aparente, no resolver el SKU arbitrariamente. Una agrupación editorial con identidad, URL o selección propia se diseñará en Web si resulta necesaria.

**Sets (decisión cerrada):** un set es un `Product` con código, precio, stock, contenido e imágenes propios. Mantiene una tipología principal adecuada y se distingue mediante modalidad de venta (individual/set) y atributos descriptivos, p. ej., número de componentes, volumen por unidad, surtido y descripción. No confundir número de hojas o grosores admitidos con número de componentes; no convertir 5 × 120 ml en un único tubo de 600 ml. No se crean entidades de composición, referencias a componentes, packs virtuales ni SKU ficticios. Un set multiserie puede carecer de gama principal y describir las series contenidas; no hereda propiedades de cada componente. No exigir composición completa para publicar. Sets mixtos de tipologías distintas quedan como caso futuro si aparecen.

## 5. Color y técnicas

### 5.1 Color

- Identidad: `RangeColor` con denominación comercial, código de fabricante textual cuando exista, y conocimiento del color acreditado. Identificadores internos, sin equivalencia global por nombre/código.
- Clasificación: `ColorFamily` con familias generales como blanco, amarillo, rojo, azul, verde y marrón. No se cierra ahora el vocabulario exhaustivo. Un color clasificado tiene exactamente una familia principal y cero o más secundarias, distintas de la principal. Puede quedar sin clasificar durante el enriquecimiento. La clasificación puede proponerse programáticamente.
- La familia principal sirve para organización cromática; principal y secundarias pueden participar en filtros. Deduplicar SKU y no confundir conteos de categorías solapadas con total de artículos.
- Un producto sin identidad cromática de gama puede asociarse directamente a familias (goma blanca, papel negro). Aplicar el mismo criterio principal/secundarias. Evitar clasificaciones directas contradictorias con un `RangeColor`; regla definitiva de excepción pendiente.
- Buscar «blanco titanio» por nombre, alias y búsqueda semántica entre marcas y técnicas, sin fusionar identidades ni exigir un filtro específico por cada denominación. Los filtros generales son familias cromáticas. Los selectores de variante pueden usar colores concretos de gama.
- Pigmentos como atributo técnico normalizado, no maestro universal de pigmentos en V1. La muestra digital no garantiza equivalencia de apariencia ni composición. Conservar fuente de muestras y clasificación. No introducir cálculos de proximidad, porcentajes de pertenencia ni ontología cromática compleja.

### 5.2 Técnica

`Technique` representa compatibilidad artística, no una categoría web exclusiva ni una tipología. Un pincel puede servir para óleo y acrílico; un protector para acuarela y gouache. Asociaciones N:M en gama y SKU, con procedencia y aceptación.

Regla inicial: una asignación aceptada propia del SKU sustituye el conjunto heredado de su gama; si no existe, se utiliza el conjunto aceptado más próximo (subgama y después padre, si válido). No unir automáticamente conjuntos ni inferir todas las técnicas por un identificador de Analytics. El modelo lógico debe distinguir conjunto sin informar de conjunto explícitamente vacío cuando sea necesario.

`Category`, `CreativeStage`, `CreativeNeed` y relaciones de recomendación se aplazan a COMPRAR/CREAR. No son requisitos del núcleo PIM. Reutilizar posteriormente el trabajo Analytics de técnicas, etapas y necesidades y evitar etiquetado manual masivo. La categoría no sustituye a la tipología ni a la técnica.

## 6. Tipologías y atributos dinámicos

### 6.1 Tipología y diccionario semilla

Una tipología principal por SKU, inicialmente sin jerarquía. Propuesta de arranque, no catálogo exhaustivo ni asignación ejecutada: `ACRYLIC_PAINT`, `OIL_PAINT`, `WATERCOLOR_PAINT`, `PAINT_MARKER`, `BRUSH`, `ART_PAPER`, `MEDIUM`, `VARNISH`, `SOLVENT`, `PALETTE_KNIFE`, `PALETTE`, `BRUSH_CLEANER`, `ERASER`, `SHARPENER`, `BLENDING_STUMP`. Los 58 SKU restantes y auxiliares como gesso/pocillos podrán precisar ajustes. No crear una tipología por set o por técnica compatible.

Un único diccionario compartido y controlado, gestionable como configuración versionada, no interfaz de administración obligatoria. Una definición se reutiliza solo si tiene el mismo significado. `ProductTypeAttribute` indica aplicabilidad y prioridad; no impone un propietario rígido, reglas condicionales complejas ni filtros de web. No exigir todos los atributos para publicar.

Tipos iniciales: texto, entero, decimal, booleano, enumerado simple, enumerado múltiple y lista de textos. Unidades canónicas por definición, validación de tipos y normalización de alias. Ejemplo: `Matt`, `Matte`, `Mate` → `MATTE` dentro del atributo de acabado. Mantener significado de símbolos y códigos originales; no confundir ausencia con falso/0.

| Grupo | Atributos candidatos (códigos orientativos) | Tipo/unidad |
|---|---|---|
| Presentación | `volume`, `net_mass`, `container_type`, `sale_form`, `unit_count` | Decimal ml; decimal g; enum; enum; entero |
| Dimensiones | `length`, `width`, `diameter` | Decimal mm, con alcance semántico explícito |
| Pintura | `pigments`, `opacity`, `lightfastness`, `binder`, `viscosity`, `granulation`, `finish` | Lista; enum; escala documentada; lista controlada; enum; booleano; enum |
| Papel | `paper_weight`, `paper_size`, `sheet_count`, `orientation`, `cotton_content`, `paper_grain`, `binding` | Decimal g/m²; enum; entero; enum; decimal %; enum; enum |
| Pinceles | `brush_shape`, `brush_fiber`, `brush_size`, `handle_length_class`, `bristle_width` | Enum; enum; texto; enum; decimal mm |
| Rotuladores | `tip_shape`, `stroke_width` | Enum; decimal mm o intervalo por resolver |
| Herramientas/medios | `material`, `blade_shape`, `blade_length`, `blade_width`, `function`, `model_code` | Enum múltiple/lista controlada; enum; decimal mm; decimal mm; vocabulario controlado candidato; texto |

Las dimensiones de hoja, mango, producto y embalaje no deben confundirse por compartir unidad. Los atributos enumerados solo admiten sus propias opciones. La resistencia a la luz no se normaliza entre escalas de fabricante sin correspondencia documentada. Si el fabricante informa un intervalo de grosor, no sustituirlo por una cifra inventada: ASTRA debe contrastar el tratamiento más sencillo (p. ej., dos atributos numéricos min/max frente a un tipo intervalo). Los nombres y tipos anteriores son semilla propuesta, no datos técnicos verificados.

### 6.2 Valores y persistencia candidata

`AttributeValue` asocia definición y exactamente uno de `ProductRange`, `RangePresentation`, `RangeColor`, `Product`. Una sola definición de volumen funciona en el tubo Amsterdam 120 ml (presentación) y el protector Talens 150 ml (SKU). La definición no se duplica por propietario o tipología.

Alternativa inicial: tabla de valores con cuatro FK opcionales y restricción de exactamente una FK informada, unicidad por propietario/definición, valor JSONB validado según diccionario. JSONB no equivale a campo libre; requiere comprobar tipos, unidades y opciones. La persistencia física está **abierta**: comparar JSONB por valor, columnas tipadas y alternativas razonables, incluyendo integridad PostgreSQL/Prisma, consultas, filtros, índices, migraciones y coste de implementación. No crear motor genérico de reglas, fórmulas o herencia parametrizada.

## 7. Resolución única de conocimiento efectivo

Propuesta: servicio/contrato de lectura `ResolvedProduct`, no una nueva tabla persistente por defecto. Una única lógica para ficha, filtros, buscador, automatización y futuras recomendaciones. Proyección/indexación posterior si las medidas de rendimiento lo justifican.

### 7.1 Atributos

Orden conceptual: gama padre → gama/subgama → presentación y color (mismo nivel, ejes independientes) → SKU. Solo valores aceptados, aplicables y válidos para el ámbito pueden participar.

| Situación | Resultado |
|---|---|
| SKU con valor propio aceptado | Prevalece sobre información compartida. |
| Sin valor propio; presentación o color aportan un valor válido | Usar ese valor. |
| Ambos ejes aportan el mismo valor normalizado | Resolverlo como un valor; conservar procedencia recuperable. |
| Ambos ejes aportan valores diferentes y no hay excepción propia aceptada | Conflicto, sin escoger un eje arbitrariamente ni publicar ese atributo como certeza. No usar la gama como ocultación del conflicto. |
| Sin valor en los ejes | Usar subgama y después padre, si válido. |
| Sin datos | No informado. No completar por analogía. |
| No aplicable explícitamente al SKU | No heredar el atributo. |

Una extracción no aceptada no desplaza información aceptada. Un valor desconocido no sobrescribe por sí solo un valor común válido; distinguir desconocimiento de no aplicabilidad. Las listas se sustituyen como conjunto, no se unen implícitamente. No heredar atributos individuales de componentes de un set. Cuando se incorpora un nuevo miembro a una gama o cambia su pertenencia, la validez del conocimiento compartido debe comprobarse; no es garantía automática.

Queda por concretar cómo persistir ausencia explícita, no aplicabilidad, conflicto y excepción; y cómo evitar la propagación de un valor común cuando se sabe que hay una excepción pero su valor todavía no se conoce. Este último caso es una pregunta de challenge, no una regla ya implementada.

### 7.2 Contrato de lectura

Devolver identidad, marcas, tipología, gamas y ejes aplicables, técnicas efectivas, familia(s) cromática(s), atributos efectivos tipados, estado de resolución/procedencia recuperable, contenidos, recursos aplicables, precio y estados operativos. La exposición pública solo incluye información aceptada y publicable; los diagnósticos internos no se exponen como datos de cliente. Precio, stock, estado comercial y publicación provienen siempre del SKU, no de la herencia PIM.

La capa web consulta dimensiones efectivas para construir filtros, independientemente de dónde resida el valor. La PLP carga solo los datos requeridos para tarjetas/listados; la PDP carga el contenido de la ficha. Decidir qué facetas mostrar, orden, URL y agrupación es responsabilidad web. No se decide aquí si la implementación usa SQL, servicio TypeScript, proyección materializada o índice de búsqueda.

## 8. Recursos digitales y contenido comercial

### 8.1 Imágenes compartidas e individuales

Evolucionar `ProductImage` hacia un mecanismo único de `MediaAsset` y asociaciones. Identidad del archivo/clave de almacenamiento, metadatos y fuente; asociación a propietario con finalidad, orden, texto alternativo y alcance cuando proceda. El mismo archivo puede asociarse a varios propietarios sin duplicar bytes. No crear cuatro sistemas de imágenes ni un DAM completo.

```mermaid
flowchart TD
  A[MediaAsset: archivo y metadatos] --> B[Asociaciones: finalidad, orden y alcance]
  B --> C[ProductRange]
  B --> D[RangePresentation]
  B --> E[RangeColor]
  B --> F[Product]
  C --> G[Galería efectiva]
  D --> G
  E --> G
  F --> G
```

| Ámbito | Ejemplo |
|---|---|
| Gama | Imagen general de Amsterdam Standard, carta cromática, uso artístico. |
| Presentación | Imagen común del tubo 120 ml o del envase y dimensiones del formato. |
| Color | Muestra, textura o aplicación acreditada del color. |
| SKU | Packshot exacto del color y formato, foto específica del set. |

Finalidades iniciales propuestas: `PACKSHOT`, `PRESENTATION`, `SWATCH`, `DETAIL`, `LIFESTYLE`, `DOCUMENT`. Las imágenes se acumulan según su validez, no se sustituyen con la misma regla de atributos escalares. Deduplicar recursos y ordenar de manera determinista; una imagen común no debe hacerse pasar por packshot exacto de un SKU de otro color. La imagen representativa para publicar debe describir honestamente el artículo. Las reglas precisas de prioridad, aceptación y deduplicación, y migración de `ProductImage`, quedan abiertas al diseño lógico. Conservar trazabilidad y autorización/licencia de uso de recursos de fabricantes; no asumir que accesibilidad equivale a permiso. No se ha decidido proveedor de almacenamiento/CDN.

### 8.2 Descripciones individualizadas

Decisión cerrada: generar mediante IA una descripción comercial específica por SKU, en lote y de forma previa, persistida (no generada en la petición web). Mantener además el conocimiento y contenidos compartidos de gama, presentación y color, con procedencia. Aprovechar los campos de descripción existentes donde corresponda; no duplicar hechos técnicos como fuentes independientes en texto comercial. La IA trabaja sobre datos aceptados y evidencia, con voz comercial coherente; no inventa propiedades, seguridad, compatibilidad o beneficios técnicos. No copiar automáticamente textos protegidos. Descripciones que cambian pasan por aceptación humana por lotes, como el resto del enriquecimiento existente. La generación inicial y su validación se automatizan en lo posible. No exigir una descripción completamente distinta cuando las características son casi iguales; sí específica y fiel al SKU.

Regeneración al cambiar datos de los que depende una descripción: detectar obsolescencia y proponer actualización, sin sobrescribir silenciosamente contenido aceptado o correcciones humanas. El mecanismo de dependencia/invalidación se decidirá tras el challenge; no construir un sistema de linaje exhaustivo.

## 9. Enriquecimiento, trazabilidad y aceptación

### 9.1 Flujo operativo objetivo

1. Obtener fuentes autorizadas: ERP/DW, Analytics, catálogos y fichas del fabricante, proveedores; por fabricante/gama, no necesariamente una petición por SKU.
2. Conciliar identidades mediante evidencias de referencia y contexto. Código/reglas para estructura, unidades y campos deterministas; IA con salida estructurada para texto y clasificación. No fusionar por aproximación.
3. Normalizar contra diccionario y determinar el ámbito real del dato; comprobar validez común antes de promover un valor a gama, color o presentación.
4. Validar formato, tipo, unidades, vocabulario, identidad, alcance, evidencia y conflictos. Las nuevas definiciones se proponen/deduplican, no se crean libremente desde cada extracción.
5. Incorporar el enriquecimiento inicial conforme a reglas de aceptación automatizada y guardar propuestas de cambios a datos ya aceptados. No sustituir el valor efectivo hasta aceptación humana de esos cambios; presentar diferencias por lotes y destacar conflictos.
6. Aplicar las propuestas aceptadas de forma segura, reproducible e idempotente; preservar correcciones manuales frente a sobrescritura automática, datos de origen e identidad. Una fuente que deja de informar un valor no lo elimina automáticamente.
7. Resolver información efectiva, detectar inconsistencias/obsolescencia y evaluar completitud/publicación por separado.

**Decisión de gobierno:** actualización C, aceptación humana de cambios. No confundir con revisión humana sistemática de cada extracción o atributo ausente. La ausencia de información no genera necesariamente una tarea. No se ha acordado un workflow empresarial ni monitorización continua. Queda por precisar la frontera entre incorporación inicial automática y cambios que necesitan aprobación, incluida la adición de atributos a SKU previamente enriquecidos, las clasificaciones compartidas y los cambios de gran alcance. Propuesta de challenge: ante duda, no modificar información efectiva existente sin aceptación; distinguir dato/propuesta. Mantener lotes comprensibles, con impacto sobre SKU e identificación de diferencias, sin exigir cientos de confirmaciones repetitivas.

### 9.2 Trazabilidad por dato (decisión B)

Guardar automáticamente fuente, referencia/URL, fecha de extracción y método de obtención (código, IA, importación, validación manual según corresponda) por dato técnico, clasificación, contenido y recurso/asociación relevante. La procedencia se debe poder recuperar también cuando el dato se hereda. Si varias fuentes soportan o contradicen un valor, conservar evidencia suficiente para comparar, sin exigir una arquitectura de auditoría histórica exhaustiva. Una puntuación subjetiva de IA no constituye evidencia. No utilizar un registro genérico sin integridad como solución por defecto; ASTRA debe proponer cómo mantener procedencia y aceptación sin duplicaciones excesivas.

### 9.3 Calidad y excepciones

Distinguir aceptado, no informado, no aplicable y conflicto. Resolver automáticamente cuando la evidencia lo permite; elevar a revisión excepcional lo que afecte a identidad, coherencia, publicación o seguridad de información. Conservar los valores originales. No inferir cm de un 16×27 sin unidad; no convertir masa a volumen sin evidencia; no interpretar abreviaturas de pigmento, «inodoro» o nombres históricos como garantía química. Las advertencias e información de seguridad requieren fuentes acreditadas; no se inventan.

Calidad del ERP (`catalogStatus`, `qualityReason`), selección (`commercialStatus`), completitud PIM y publicación son dimensiones independientes. Los bloqueados y provisionales pueden enriquecerse. El futuro control de discrepancia de marcas es una necesidad registrada, no un cambio inmediato del control de precios.

## 10. Requisitos de publicación (decisión B)

Mínimo comercial acordado: nombre comercial, precio válido y aprobación comercial, marca comercial validada, tipología, descripción comercial e imagen representativa válida. No exigir completitud técnica integral ni familia cromática/técnica para todos los SKU. Aplicar verificaciones automáticas y permitir mejorar la ficha después.

Conservar el gate existente: solo APPROVED + READY con precio válido pueden publicarse; `isPublished` sigue representando la decisión de publicación, no se activa automáticamente al enriquecer. Un SKU PROVISIONAL, OUT_OF_SCOPE o BLOCKED no se publica. Un producto sin stock puede permanecer publicado pero no comprable; el stock desconocido o desactualizado se rige por las políticas transaccionales futuras. La aprobación de Wave 2 y los cambios de precio en ERP quedan fuera de este documento.

La implementación exacta del mínimo comercial, su evaluación al aceptar una modificación y qué hacer cuando un SKU publicado pierde un requisito deben decidirse antes de implementar. No degradar la integridad actual durante migraciones.

## 11. Contraste con el catálogo real

| Caso | SKU | Aplicación del modelo | Riesgo o prueba necesaria |
|---|---:|---|---|
| C01 Amsterdam | 270 | Gama Standard, cuatro presentaciones individuales (20/120/500/1000 ml), colores y SKU; dos sets descriptivos. | El token 708 identifica dos nombres incompatibles; 102 tokens no equivalen a 102 colores canónicos. No generar combinaciones ausentes. |
| C02 Óleo | 315 | Van Gogh (200) y Winton (115), gamas independientes; color y volumen. | Colisiones 224/269 y referencias Winton reutilizadas. No fusionar por código externo ni inferir aglutinante común. |
| C03 Acuarela | 151 | Gama Van Gogh, 77 tubos, 72 medios godets, dos sets. | 72 tokens comunes son candidatos a identidad cromática compartida, no acreditan fórmula idéntica. Cinco tubos históricos sin token. Diferencias técnicas se resuelven en SKU. |
| C04 POSCA | 9 | Gama paraguas y modelo PC-3M como subgama candidata; ocho individuales y un estuche. | PC-5M y otros modelos son externos al universo actual. Compartir color desde padre solo con evidencia. No inferir grosor ni contenido exacto del estuche. |
| C05 Fabriano | 21 | Gama 1264 y siete subgamas candidatas; gramaje común por subgama, formato/hojas/orientación en SKU. | `format` y `sizeCode` nulos en los 21. No completar hojas del Bristol A4 ni orientación faltante por analogía. |
| C06 Pinceles | 44 | Cinco series candidatas 191/194/294/295/296, numeración en SKU; tres sets multiserie descriptivos. | Once SKU 296 ERP Amsterdam, hipótesis Van Gogh, todos BLOCKED. Talla 0/2 literal, no mm. Serie 195 sin individual actual. |
| C07 Medios | 27 | Líneas comerciales cuando justificadas; acabado y volumen como atributos; auxiliares independientes. | Jabón Escoda 100 ml ERP frente a 100 g Analytics, no conversión. ID Analytics acrílico para medio de óleo. No asumir formulación común. |
| C08 Herramientas | 12 | Seis espátulas Titan 23xx, gama candidata; seis accesorios independientes. | Modelo 2311 no es dimensión. Geometría no informada. Paleta 16×27 sin unidad; tres grosores del afilalápices no son tres componentes. |
| **Total** | **849** | Cobertura conceptual del 93,6 % del snapshot. | No equivale a validación física, extracción ejecutada ni asignación aceptada. |

### 11.1 Ejemplos de resolución conceptual

**Amsterdam Blanco titanio 105, 120 ml — SKU `8712079158088`:** gama Amsterdam Standard; presentación 120 ml con imagen de formato y atributo de volumen; identidad cromática 105 con muestra y propiedades que se acrediten; SKU con packshot exacto y descripción individual. `ResolvedProduct` obtiene volumen de presentación, color de identidad de gama y precio/stock del SKU. El mismo color candidato se observa en 20, 500 y 1000 ml; no crear otros SKU ni completar combinaciones inexistentes.

**Van Gogh 294 nº 2 — SKU `8712079526450`:** gama candidata serie 294, forma plana y fibra/mango según información de Analytics pendiente de acreditar, técnicas óleo/acrílico candidatas, numeración textual `2` propia del SKU. Sin presentación ni color de gama obligatorios. Un filtro por forma y técnica utiliza la información efectiva.

**Fabriano Esbozo A5 vertical — SKU `8001348212003`:** subgama Esbozo con gramaje 90 g/m² (interpretación Analytics), `paper_size=A5`, `sheet_count=60`, `orientation=VERTICAL` a nivel de SKU. La referencia horizontal `8001348212027` sigue siendo distinta. No inferir composición a partir de un porcentaje sin significado acreditado.

**Talens protector acuarela/gouache 150 ml — SKU `8712079410797`:** línea candidata con conocimiento común a 150 y 400 ml, técnicas asociadas con evidencia, volumen propio de SKU. Comparte definición de volumen con Amsterdam, aunque su propietario sea distinto. No requiere `RangePresentation` por cada capacidad.

**Set PC-3M — SKU `3701614901338`:** un SKU independiente de los ocho rotuladores individuales; modalidad SET, número de unidades 8 y surtido básico literal. No declarar que sus ocho componentes son exactamente los ocho SKU del catálogo. No asignar una identidad cromática individual ni crear artículos componentes.

### 11.2 Pruebas conceptuales que debe superar el diseño lógico

| Prueba | Resultado esperado |
|---|---|
| Sincronización DW repetida | Mismos UUID, enriquecimiento intacto, no publicar ni sobrescribir marca comercial. |
| Marca comercial corregida, ERP discrepante | Conservar ambas; futuro control de discrepancia; corrección ERP no borra el conocimiento PIM. |
| Valor propio válido vs común | Prevalece el propio, con procedencia recuperable. |
| Presentación y color en conflicto | No arbitrar ni exponer el atributo como acreditado; un valor propio aceptado puede resolver la excepción. |
| Valor nuevo de fuente sobre dato aceptado | Propuesta pendiente; efectivo no cambia antes de aprobación. |
| Aceptación de cambio compartido | Conocer SKU afectados y actualizar lectura, sin duplicar datos ni requerir aceptación por cada SKU. |
| Dato ausente en siguiente extracción | No borrar automáticamente; preservar información aceptada. |
| Producto independiente | Puede tener tipología, técnica, atributos, color general, imagen y descripción sin gama ni presentación. |
| Filtro cromático secundario | Un color puede aparecer en dos familias; deduplicar SKU. |
| Filtro técnico combinado | Técnica y atributo heredado/propio producen resultados coherentes. |
| Variante ausente o bloqueada | No generar opción comprable ficticia. |
| Imagen de formato con otro color | No presentarla como packshot exacto; permitir galería de recursos válidos. |
| PROVISIONAL/BLOCKED enriquecido | Sigue sin publicarse por el gate existente. |
| Set sin composición completa | Puede satisfacer mínimo comercial; no inventar componentes ni afectar stock individual. |

Además, contrastar todos los E01–E13 del dossier. Los 58 SKU restantes deben revisarse antes del cierre lógico; no ampliar tipologías artificialmente a partir de casos no inspeccionados.

## 12. Decisiones de simplificación y límites

- Máximo dos niveles de gama. Sin jerarquía genérica ilimitada, sin `ProductModel` universal ni motor de variantes configurable.
- Una tipología principal; color y presentación opcionales. No `RangeSize`, `RangeShape`, `RangeFinish`, `Formulation` ni entidades por cada atributo.
- Un diccionario y un mecanismo de resolución; sin atributos libres, reglas programables arbitrarias o tablas por tipología.
- `RangePresentation` se mantiene por su identidad/conocimiento visual potencial, no por evitar repetir una cifra. No crearla si no aporta valor.
- Un mecanismo común de recursos; sin DAM profesional ni composición relacional de sets en V1.
- No modelo editorial, categorías, etapas o necesidades creativas en este núcleo. No forzar agrupación de compra a través de gamas.
- Sin portal de administración exhaustivo, monitorización continua, linaje histórico integral ni revisión manual sistemática. Sí procedencia por dato y aceptación humana de actualizaciones.
- No crear una tabla persistente `ResolvedProduct` antes de justificarla por consultas y rendimiento. Proyecciones derivadas no constituyen una segunda fuente de verdad.

## 13. Decisiones explícitamente abiertas para ASTRA y cierre lógico

| Cuestión | Criterio de resolución |
|---|---|
| ¿Sobran entidades o existen mejores abstracciones? | Demostrar reducción real de complejidad, manteniendo cuatro ámbitos de conocimiento/imágenes, automatización y navegación. |
| Modelo de atributos | Comparar JSONB tipado, columnas tipadas y alternativas; integridad de FK, unicidad, valores múltiples, tipos/unidades, filtros. |
| Resolución y excepciones | Tratamiento explícito de no aplicable, desconocido específico, conflictos, invalidez por cambios de pertenencia; evitar un motor genérico. |
| Tipologías y sets | Validar una tipología principal y aplicabilidad para SKU compuesto sin duplicar taxonomía. Definir intervalo de trazo y granularidad dimensional. |
| Marca y coherencia de gama | Migración segura del actual `brandId`, compatibilidad del sincronizador y tratamiento de marca pendiente de validar. |
| Clasificación cromática | Integridad de principal/secundarias, color de gama padre, clasificación directa sin identidad de gama y conteo de facetas. |
| Técnica | Representación de asignación ausente/expresa, reemplazo de conjuntos y evidencia. |
| Procedencia y aceptación | Mecanismo mínimo por dato y propuestas por lotes; diferencias entre incorporación inicial y actualización, concurrencia, idempotencia, cambios de gran alcance, rechazo y protección de correcciones. |
| Contenido generado | Dependencias, obsolescencia y regeneración; no propagar afirmaciones erróneas ni sobreescribir contenido aceptado. |
| Medios digitales | Identidad, asociaciones, ámbito, orden/deduplicación, autorización de uso y migración de ProductImage. |
| Lectura y rendimiento | Alternativa práctica para Prisma/PostgreSQL y filtros, sin N+1, combinaciones ficticias ni duplicación de lógica. Medir, no optimizar por anticipado. |
| Publicación | Evaluación automática del mínimo comercial y transición segura si pierde un requisito. Mantener invariantes APPROVED/READY y stock separado. |
| Cobertura | Examinar 58 SKU restantes, revisar E01–E13 y diseñar un piloto real por fabricante/gama antes del enriquecimiento masivo. |
| Evolución | Orden incremental de migraciones y pruebas, sin pérdida de identidad, sincronización o enriquecimiento existente. |

## 14. Secuencia posterior

1. Incorporar este candidato al repositorio, sin cambios de código ni datos.
2. ASTRA: challenge independiente, de solo lectura, sobre este documento, esquema, sincronizador, migraciones y evidencia real; comparar alternativas y priorizar problemas. No implementar ni reescribir decisiones durante la revisión.
3. Resolver con el responsable de producto las objeciones materiales; actualizar el documento canónico, sin mantener documentos redundantes por cada versión.
4. Cerrar diseño lógico, restricciones, estrategia de persistencia, aceptación y migración incremental (Sol High, según asignación del usuario).
5. Implementar por incrementos con pruebas y piloto (Sol Medium, según asignación del usuario). No iniciar sin autorización.

Este documento reemplaza el hilo de iteraciones conceptuales como candidato consolidado, no las fuentes de discovery ni el contrato operativo del ecommerce. En caso de contradicción con el modelo general histórico, identificarla y actualizar referencias tras el challenge; no alterar silenciosamente el esquema ya implementado.

# JaspeArt — Modelo PIM v0.8

**Estado:** diseño conceptual vigente, consolidado tras challenge ASTRA y decisiones de producto; base para cierre lógico y piloto. No implementado.

**Fecha:** 2026-12-11.

**Ubicación canónica:** `docs/product/pim/pim-modelv0.8.md` en `jaspeart-web`.

**Alcance:** Fase 2B. No constituye autorización de implementación, migración, enriquecimiento masivo ni publicación.

## 1. Objetivo y principios

El PIM (Product Information Management) gestiona el conocimiento técnico y comercial del catálogo de Bellas Artes de JaspeArt. Debe permitir enriquecer el surtido programáticamente, reutilizar conocimiento e imágenes, generar fichas de calidad y alimentar una experiencia de compra flexible y, posteriormente, recomendaciones creativas.

Principios acordados:

1. Identidad estable del SKU: un `Product` existente conserva UUID y `erpCode`. No fusionar artículos por similitud de nombre, color, talla o referencia de fabricante.
2. Cada dato reside en el ámbito real de validez. Crear una entidad compartida solo cuando exista identidad o necesidad propia de gestión; un valor repetido no basta.
3. Riqueza en el conocimiento, simplicidad en las reglas y libertad en la experiencia de usuario.
4. Extracción, normalización, comparación, generación de contenido y controles automáticos por defecto. Alta inicial local automatizable con evidencia suficiente; aceptación humana por impacto para cambios de información aceptada, publicada o compartida. Favorecer lotes y excepciones, no mantenimiento ficha a ficha.
5. Trazabilidad por dato. No inventar propiedades, unidades, equivalencias o composiciones para cubrir ausencias.
6. Separación de conocimiento del producto, selección comercial, calidad ERP, publicación y navegación.
7. Evolución incremental del esquema operativo existente; no sustituir el ERP ni reproducir el DW, ni construir un PIM/DAM empresarial genérico.
8. **ERP maestro de sus datos.** La calidad de origen se gobierna al inicio del pipeline; las correcciones se efectúan en ERP y llegan a la web por DW. PIM detecta y aporta evidencia, no sustituye ni corrige datos maestros. No hay un segundo maestro efectivo de marcas, formatos ni precios.

### 1.1 Evidencia y límites

Base de contraste: [perfil del catálogo](discovery/01-catalog-profile.md), [casos C01–C08](discovery/02-representative-cases.md), [retos E01–E13](discovery/03-modeling-challenges.md) y [CSV de referencias](discovery/representative-skus.csv), corte 2026-12-09 18:51:14 Europe/Madrid. Referencia de revisión: rama `feat/v1-catalog-integration`; dossier consolidado en commit `d7517af988470441601eda6747af6a6ccfca8658`.

Snapshot: 907 SKU, 776 APPROVED y 131 PROVISIONAL; 867 READY y 40 BLOCKED, ninguno publicado. Los ocho casos abarcan 849 SKU distintos (93,6 %), incluidos los 776 aprobados y 73 provisionales. Los 58 provisionales fuera del banco C01–C08 han sido contrastados documentalmente por ASTRA (véase §11.2); no se han añadido al CSV original. Las filas de los ocho casos suman 20 BLOCKED, no 40; los 20 restantes están fuera de ese banco. El perfil global contiene los 40. Los 69 grupos Analytics existentes tienen granularidades distintas y no son claves de gama PIM ni de ficha de compra.

ASTRA revisó el candidato v0.7, el esquema integrado, migraciones, sincronizador, CSV, manifiestos y matriz Analytics; confirmó la necesidad del núcleo de gama, presentación, color y resolución única. Recontó los 907 SKU del corte, pero no pudo autenticarse en PostgreSQL local. No se afirma que la BD actual haya sido verificada. El challenge se considera cerrado a nivel funcional; no se solicita una segunda auditoría.

Los hechos de ERP son hechos del dato de origen, no certificaciones técnicas. Las agrupaciones y propuestas Analytics conservan ese carácter; los atributos candidatos y asociaciones de gama de este documento requieren evidencia antes de convertirse en datos aceptados. No se ha realizado un piloto real de extracción de fabricante. La comparación conceptual con PIM del mercado orientó el diseño, pero no demuestra la validez de este esquema específico.

## 2. Límites de dominio e integración

| Dominio | Responsabilidad |
|---|---|
| ERP | Maestro de identidad, denominación de origen, marca y su nombre, asignación de marca, familia, subfamilia, tamaño/formato, precio y stock de origen. Correcciones en origen. |
| DW | Integración, normalización conforme al contrato, conciliación y controles de calidad aguas arriba; comunica incidencias y transmite las correcciones del ERP. Stock cuando se integre su contrato. |
| Ecommerce operativo | `Product` como SKU, estado comercial, publicación, precio, disponibilidad y futuras operaciones transaccionales. |
| PIM | Enriquecimiento comercial y técnico: gamas, color, técnica, tipologías, atributos adicionales, contenido, recursos digitales y procedencia. Detecta discrepancias de origen, sin sustituir el dato maestro. |
| Web COMPRAR | Navegación, categorías, filtros, agrupaciones de compra, fichas, búsqueda y presentación de información efectiva. |
| Web CREAR / DESCUBRIR | Necesidades y etapas creativas, recomendaciones, inspiración y contenido editorial. |

PIM y Ecommerce comparten PostgreSQL y Prisma; no se propone otro servicio o base de datos independiente. El PIM no realiza llamadas ERP en tiempo de navegación o compra. El contrato de sincronización existente y la autorización de Wave 1/preview Wave 2 se preservan; este diseño no cambia los datos de origen.

### 2.1 Punto de partida real

En `prisma/schema.prisma` existen `Brand`, `Family`, `Subfamily`, `Product`, `ProductImage`. `ProductRange` no existe en el esquema integrado actual. `Product` incluye `id`, `erpCode`, `erpName`, `commerceName`, `slug`, `brandId`, `familyId`, `subfamilyId`, `shortDescription`, `longDescription`, `sizeCode`, `format`, `catalogStatus`, `qualityReason`, `commercialStatus`, `isPublished`, precio/IVA, stock y timestamps. `ProductImage` está asociado a `Product` y conserva `storageKey`, fuente, referencia, texto alternativo, orden y principal. Los nombres físicos definitivos se decidirán en el cierre lógico; no crear un segundo `Product` ni un nuevo maestro de marcas.

La columna existente `brand_id` y su referencia a `Brand` se conservan como única asignación efectiva de marca. El nombre lógico puede mantenerse como `brandId` o aclararse como `erpBrandId` sin cambio físico destructivo. No se introduce `commercialBrandId` como dato maestro alternativo ni `Brand.commercialName`; ambas propuestas del v0.7/challenge quedan superadas por la decisión final de maestro ERP. El nombre de marca y su asignación se actualizan desde origen, también cuando Patu corrige errores.

La identificación distinta que se obtenga del fabricante (p. ej., Van Gogh para un artículo ERP Amsterdam) se conserva como evidencia/candidato de incidencia, no como una marca efectiva de la web. Resolver en ERP y transmitir mediante DW; no usar la aceptación PIM para cambiar la marca. Se mantiene la necesidad de detectar discrepancias, pero el control de calidad de origen se sitúa aguas arriba; no se implementa un mecanismo paralelo de corrección ni un nuevo control de precio en este bloque. Una marca conocida como incoherente no satisface el mínimo comercial hasta su corrección. Los atributos PIM no reemplazan `sizeCode`, `format` ni otros campos gobernados por ERP; pueden normalizar o aportar conocimiento adicional respaldado, sin ocultar contradicciones. La asignación de tipología, gama o técnica no es una reclasificación de la familia ERP.

El sincronizador sigue escribiendo exclusivamente columnas de origen y estados de integración que le corresponden. Mantiene UUID, `erpCode` textual exacto, contenido y enriquecimiento; la calidad de precio y selección de Waves existentes se conservan. H01 no somete las correcciones de datos maestros recibidas por el pipeline a una segunda aceptación PIM.

## 3. Modelo conceptual

Doce entidades principales (incluidas las dos existentes `Brand` y `Product`), más evolución del mecanismo de recursos digitales y asociaciones. No es un recuento de tablas físicas: quedan las clasificaciones ERP, tablas de enlace y posibles estructuras de aceptación/procedencia.

```mermaid
erDiagram
    BRAND o|--o{ PRODUCT : marca_ERP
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

El diagrama es conceptual. `AttributeValue` tiene exactamente **un** propietario entre las cuatro relaciones dibujadas, no cuatro propietarios simultáneos. Las relaciones N:M necesitan asociaciones físicas; la clasificación cromática incluye rol principal/secundario. Los recursos y sus asociaciones se especifican en §8. Las garantías físicas e índices concretos se especificarán en el cierre lógico.

### 3.1 Entidades y cardinalidades propuestas

| Entidad | Grano y responsabilidad |
|---|---|
| `Brand` | Una identidad de marca gobernada por ERP/DW. Nombre y asignación efectivos de origen; sin maestro editorial paralelo. |
| `Product` | Un SKU de origen único. Identidad y estados operativos propios, datos ERP y comerciales separados; 0..1 gama, presentación, color y tipología durante enriquecimiento. Tipología y marca ERP coherente requeridas para publicar. |
| `ProductRange` | Una gama, subgama o línea comercial de una marca; identidad y conocimiento propio compartido. Una marca, 0..1 gama padre; máximo dos niveles inicialmente. |
| `RangePresentation` | Una presentación comercial de una gama con información propia reutilizable, por ejemplo tubo 120 ml; no es una entidad obligatoria por volumen. |
| `RangeColor` | Una identidad cromática dentro de una gama, con nombre y código de fabricante cuando se acrediten, muestras y características técnicas de alcance común. |
| `ColorFamily` | Vocabulario transversal de familias cromáticas para navegación. Una principal y secundarias opcionales para un color clasificado. |
| `Technique` | Vocabulario transversal de técnicas artísticas y compatibilidad; relación N:M con gama y producto. |
| `ProductType` | Una tipología técnica principal por SKU; define qué conocimiento es aplicable. Sin jerarquía inicial. |
| `ProductTypeAttribute` | Asociación única de tipología y definición de atributo; aplicabilidad y prioridad de enriquecimiento. |
| `AttributeDefinition` | Definición semántica reutilizable, código estable, tipo y unidad canónica cuando proceda. |
| `AttributeOption` | Opción controlada de una definición enumerada; código, etiqueta y alias útiles para normalización. |
| `AttributeValue` | Valor técnico de una definición en un propietario concreto, con procedencia. Un único valor efectivo por definición/propietario (listas como valor conjunto); mecanismo físico de propuestas y aceptación por cerrar. |

### 3.2 Invariantes de relación

- Una gama padre y su hija pertenecen a la misma marca; sin ciclos ni más de dos niveles inicialmente. La marca ERP de un SKU asignado a una gama efectiva debe concordar con la marca de esa gama. Un conflicto de origen no impide extraer y preparar candidatos de enriquecimiento, pero impide aceptar una pertenencia incompatible; se corrige en ERP antes de resolverla efectivamente.
- Presentación y color son ejes independientes, no una cadena de herencia. El SKU referencia una presentación y/o color de su propia gama. No se referencian ejes de otras gamas. Se aplaza la reutilización directa de colores del padre (POSCA) hasta tener dos modelos reales y evidencia suficiente; tampoco se reutilizan presentaciones del padre en V1.
- Gama, presentación y color son opcionales; no crear entidades artificiales para productos sencillos. Si hay presentación o color, debe haber una gama coherente.
- Los identificadores internos son estables. Códigos externos y nombres no implican unicidad global ni equivalencia automática. El espacio de códigos de color es la gama, y aun dentro de ella puede haber datos contradictorios pendientes de resolver.
- El sincronizador mantiene identidad y datos de origen, no elimina enriquecimiento ni autoriza publicaciones. Preservar OUT_OF_SCOPE y el gate APPROVED + READY; reconciliar elegibilidad efectiva conforme a §10. Un cambio de marca o pertenencia invalida la resolución de asociaciones que dejen de ser coherentes; no borrar información aceptada ni mostrarla como aplicable.

Se eligen FK explícitas, restricciones de exclusividad, unicidad y coherencia de pertenencia/marca (FK compuestas cuando proceda), borrado restringido de entidades compartidas en uso y validación transaccional de cambios de pertenencia, incluidos los hijos y miembros afectados. El diseño lógico concretará las garantías SQL y de aplicación; no duplicar datos para imponer una restricción sin evaluar su coste.

## 4. Agrupaciones, variantes y sets

`ProductRange` representa una serie o línea con identidad comercial e información compartida, no una categoría, un grupo de selección Analytics o una ficha vendible. Puede representar una línea con dos capacidades si realmente comparten identidad/formulación. No agrupar por una función genérica ni crear una gama por cada artículo.

`RangePresentation` merece existir si hay conocimiento propio de formato, imágenes de envase o información reutilizable. Se conserva incluso teniendo atributos dinámicos. El volumen y el tipo de envase se expresan como atributos, no como una segunda copia del dato en columnas comerciales y valores dinámicos. Una denominación de presentación puede describirlos; no actúa como otra fuente técnica independiente. Una presentación de un único SKU sin conocimiento propio puede omitirse.

`RangeColor` representa el color comercial de una gama, no un color universal. Una coincidencia de nombre/código permite buscar candidatos, no fusionar. Solo las propiedades acreditadas como comunes a todas las referencias relacionadas se guardan en el color. Las diferencias entre tubo y godet, o ediciones, pueden guardarse en el SKU; no crear una entidad de intersección color × presentación.

**Variantes de compra:** la web obtiene dimensiones y combinaciones a partir de las relaciones y atributos efectivos de SKU reales. No se crean `VariantAxis`, `VariantCombination`, `VariantConfiguration` ni `ProductGroup` inicialmente. Amsterdam puede mostrarse por volumen, por color o mediante selección conjunta; POSCA por modelo y color; Fabriano por tipo de papel y formato. Los SKU bloqueados, fuera de alcance o no publicados no forman opciones comprables; disponibilidad se consulta aparte. No generar el producto cartesiano de opciones. Si hay varias referencias para una combinación aparente, no resolver el SKU arbitrariamente. Una agrupación editorial con identidad, URL o selección propia se diseñará en Web si resulta necesaria.

**Sets (decisión cerrada):** un set es un `Product` con código, precio, stock, contenido e imágenes propios. Mantiene una tipología principal adecuada y se distingue mediante modalidad de venta (individual/set) y atributos descriptivos, p. ej., número de componentes, volumen por unidad, surtido y descripción. No confundir número de hojas o grosores admitidos con número de componentes; no convertir 5 × 120 ml en un único tubo de 600 ml. No se crean entidades de composición, referencias a componentes, packs virtuales ni SKU ficticios. Un set multiserie puede carecer de gama principal y describir las series contenidas; no hereda propiedades de cada componente. La modalidad individual/set debe estar disponible antes de resolver herencia y selección. Solo heredar hechos acreditados para el set, no propiedades del artículo individual; separar volumen por unidad de volumen de un artículo, y no generar composiciones. No exigir composición completa para publicar. Sets mixtos de tipologías distintas quedan como caso futuro si aparecen.

## 5. Color y técnicas

### 5.1 Color

- Identidad: `RangeColor` con denominación comercial, código de fabricante textual cuando exista, y conocimiento del color acreditado. Identificadores internos, sin equivalencia global por nombre/código.
- Clasificación: `ColorFamily` con familias generales como blanco, amarillo, rojo, azul, verde y marrón. No se cierra ahora el vocabulario exhaustivo. Un color clasificado tiene exactamente una familia principal y cero o más secundarias, distintas de la principal. Puede quedar sin clasificar durante el enriquecimiento. La clasificación puede proponerse programáticamente.
- La familia principal sirve para organización cromática; principal y secundarias pueden participar en filtros. Deduplicar SKU y no confundir conteos de categorías solapadas con total de artículos.
- Un producto sin identidad cromática de gama puede asociarse directamente a familias (goma blanca, papel negro). Aplicar el mismo criterio principal/secundarias. Si existe `RangeColor`, usar exclusivamente su clasificación efectiva; la clasificación directa se reserva para productos sin color de gama. No permitir dos clasificaciones contradictorias.
- Buscar «blanco titanio» por nombre, alias y búsqueda semántica entre marcas y técnicas, sin fusionar identidades ni exigir un filtro específico por cada denominación. Los filtros generales son familias cromáticas. Los selectores de variante pueden usar colores concretos de gama.
- Pigmentos como atributo técnico normalizado, no maestro universal de pigmentos en V1. La muestra digital no garantiza equivalencia de apariencia ni composición. Conservar fuente de muestras y clasificación. No introducir cálculos de proximidad, porcentajes de pertenencia ni ontología cromática compleja.

### 5.2 Técnica

`Technique` representa compatibilidad artística, no una categoría web exclusiva ni una tipología. Un pincel puede servir para óleo y acrílico; un protector para acuarela y gouache. Asociaciones N:M en gama y SKU, con procedencia y aceptación.

Regla inicial: una asignación aceptada propia del SKU sustituye el conjunto heredado de su gama; si no existe, se utiliza el conjunto aceptado más próximo (subgama y después padre, si válido). No unir automáticamente conjuntos ni inferir todas las técnicas por un identificador de Analytics. Distinguir conjunto sin informar (hereda) de conjunto explícito vacío (no hereda), como parte de la misma regla de sustitución.

`Category`, `CreativeStage`, `CreativeNeed` y relaciones de recomendación se aplazan a COMPRAR/CREAR. No son requisitos del núcleo PIM. Reutilizar posteriormente el trabajo Analytics de técnicas, etapas y necesidades y evitar etiquetado manual masivo. La categoría no sustituye a la tipología ni a la técnica.

## 6. Tipologías y atributos dinámicos

### 6.1 Tipología y diccionario semilla

Una tipología principal por SKU, inicialmente sin jerarquía. Propuesta de arranque, no catálogo exhaustivo ni asignación ejecutada: `ACRYLIC_PAINT`, `OIL_PAINT`, `WATERCOLOR_PAINT`, `PAINT_MARKER`, `BRUSH`, `ART_PAPER`, `MEDIUM`, `VARNISH`, `SOLVENT`, `PALETTE_KNIFE`, `PALETTE`, `BRUSH_CLEANER`, `ERASER`, `SHARPENER`, `BLENDING_STUMP`. El contraste adicional de ASTRA justifica ampliar la semilla con lápiz y soporte de pintura (p. ej., tablillas y Canvas Pad), y distinguir rotuladores de dibujo cuando sus atributos lo requieran; los códigos definitivos se fijan en el diseño lógico. Auxiliares como gesso/pocillos podrán precisar ajustes. No crear una tipología por set o por técnica compatible.

Un único diccionario compartido y controlado, gestionable como configuración versionada, no interfaz de administración obligatoria. Una definición se reutiliza solo si tiene el mismo significado. `ProductTypeAttribute` indica aplicabilidad y prioridad; no impone un propietario rígido, reglas condicionales complejas ni filtros de web. No exigir todos los atributos para publicar.

Tipos iniciales: texto, entero, decimal, booleano, enumerado simple, enumerado múltiple y lista de textos. Unidades canónicas por definición, validación de tipos y normalización de alias. Ejemplo: `Matt`, `Matte`, `Mate` → `MATTE` dentro del atributo de acabado. Mantener significado de símbolos y códigos originales; no confundir ausencia con falso/0.

| Grupo | Atributos candidatos (códigos orientativos) | Tipo/unidad |
|---|---|---|
| Presentación | `volume`, `net_mass`, `container_type`, `sale_form`, `unit_count`, `unit_volume`, `assortment` | Decimal ml; decimal g; enum; enum; entero; decimal ml; texto |
| Dimensiones | `length`, `width`, `diameter` | Decimal mm, con alcance semántico explícito |
| Pintura | `pigments`, `opacity`, `lightfastness`, `binder`, `viscosity`, `granulation`, `finish` | Lista; enum; escala documentada; lista controlada; enum; booleano; enum |
| Papel | `paper_weight`, `paper_size`, `sheet_count`, `orientation`, `cotton_content`, `paper_grain`, `binding` | Decimal g/m²; enum; entero; enum; decimal %; enum; enum |
| Pinceles | `brush_shape`, `brush_fiber`, `brush_size`, `handle_length_class`, `bristle_width` | Enum; enum; texto; enum; decimal mm |
| Rotuladores | `tip_shape`, `stroke_width` | Enum; decimal mm o intervalo por resolver |
| Lápices y soportes | `pencil_hardness`, `support_format`, `support_material` | Texto/enum nominal; texto/enum nominal; opción controlada |
| Herramientas/medios | `material`, `blade_shape`, `blade_length`, `blade_width`, `function`, `model_code` | Enum múltiple/lista controlada; enum; decimal mm; decimal mm; vocabulario controlado candidato; texto |

Las dimensiones de hoja, mango, producto y embalaje no deben confundirse por compartir unidad. Los atributos enumerados solo admiten sus propias opciones. La resistencia a la luz no se normaliza entre escalas de fabricante sin correspondencia documentada. Si el fabricante informa un intervalo de grosor, no sustituirlo por una cifra inventada: representar mínimo/máximo numéricos con validación conjunta (mínimo ≤ máximo), sin introducir un motor genérico de intervalos. Conservar calibres nominales y formatos como 3F/3P sin inferir magnitudes. Los nombres y tipos anteriores son semilla propuesta, no datos técnicos verificados.

### 6.2 Valores y persistencia recomendada

`AttributeValue` asocia definición y exactamente uno de `ProductRange`, `RangePresentation`, `RangeColor`, `Product`. Una sola definición de volumen funciona en el tubo Amsterdam 120 ml (presentación) y el protector Talens 150 ml (SKU). La definición no se duplica por propietario o tipología.

**Decisión lógica tras ASTRA:** una tabla común con cuatro FK opcionales, exactamente una informada, unicidad por propietario/definición y columnas escalares tipadas para valores aceptados. Enumerados múltiples mediante miembros vinculados a su definición/opción; listas completas reemplazadas atómicamente. JSONB se reserva preferentemente para literales extraídos, evidencias o propuestas, no para el único almacén efectivo de atributos. No crear cuatro tablas de valores ni un EAV libre. Los cuatro estados de §7 determinan si puede haber valor informado.

PostgreSQL debe garantizar exclusividad, referencias, coherencia local de tipo/estado y unicidad (una restricción UNIQUE conjunta con cuatro FK anulables no es suficiente; usar unicidad por propietario). Garantizar pertenencia de las opciones a su definición y evitar miembros repetidos. La aplicación comprueba normalización, evidencia, aplicabilidad, alcance e impacto. No confiar en CHECK ordinarios para validar hechos de otras filas. Usar migraciones SQL cuando Prisma no exprese una garantía necesaria. Los tipos físicos, representación de listas, claves, restricciones e índices concretos se cierran con Sol High. Indexar según consultas reales; sin motor configurable de reglas.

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
| No aplicable explícitamente | No heredar el atributo; no afirmar un valor. |
| Excepción conocida con valor desconocido | Existe evidencia de que el valor común no es válido en este ámbito; cortar herencia sin inventar el valor correcto. |

**H02 — cuatro estados de escritura:** ausencia de afirmación (sin informar, permite heredar), valor aceptado, no aplicable explícito y excepción acreditada con valor desconocido. Los dos últimos bloquean herencia. El conflicto entre ámbitos se calcula al resolver; no es un quinto estado de valor aceptado. Si un eje bloquea y el otro afirma un dato incompatible, no publicar el atributo hasta resolverlo; no elegir por prioridad arbitraria. Esta regla conservadora concreta la decisión sin añadir una jerarquía entre color y presentación.

Una extracción no aceptada no desplaza información aceptada. Las listas y técnicas se sustituyen como conjuntos. No heredar automáticamente características de los artículos individuales a un set; comprobar modalidad y aplicabilidad antes de resolver. Revalidar hechos, técnicas, imágenes y texto cuando cambien tipología, gama, color, presentación, modalidad o pertenencia. Solo se propaga conocimiento cuyo alcance esté acreditado.

### 7.2 Contrato de lectura

Devolver identidad, marca ERP, tipología, gamas y ejes aplicables, técnicas efectivas, familia(s) cromática(s), atributos efectivos tipados, estado de resolución/procedencia recuperable, contenidos, recursos aplicables, precio y estados operativos. La exposición pública solo incluye información aceptada y publicable; los diagnósticos internos no se exponen como datos de cliente. Precio, stock, estado comercial y publicación provienen siempre del SKU, no de la herencia PIM.

La capa web consulta dimensiones efectivas para construir filtros, independientemente de dónde resida el valor. La PLP carga solo los datos requeridos para tarjetas/listados; la PDP carga el contenido de la ficha. Decidir qué facetas mostrar, orden, URL y agrupación es responsabilidad web. Comenzar con lectura por lotes, consultas por conjunto, paginación y proyecciones pequeñas para PLP; evitar N+1. Las facetas cuentan SKU distintos tras aplicar los demás filtros y consideran familias secundarias; el selector se limita a combinaciones públicas existentes. Medir antes de materializar o indexar por separado. La implementación SQL/TypeScript se concreta en el diseño lógico. Antes de conectar el catálogo real, resolver rutas de altas/bajas y contratos mock que hoy limitan categorías/familias cromáticas, facetas cruzadas y rutas estáticas.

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

Finalidades iniciales propuestas: `PACKSHOT`, `PRESENTATION`, `SWATCH`, `DETAIL`, `LIFESTYLE`, `DOCUMENT`. Las imágenes se acumulan según su validez, no se sustituyen con la misma regla de atributos escalares. Deduplicar recursos y ordenar de manera determinista; una imagen común no debe hacerse pasar por packshot exacto de un SKU de otro color. La imagen representativa para publicar debe describir honestamente el artículo. Primero comprobar alcance y permiso, después deduplicar y ordenar de manera estable; priorizar packshot exacto como representativo. Una foto genérica de otro color solo ilustra el formato, una muestra solo ilustra color; no sustituyen automáticamente una imagen representativa honesta. En sets se evalúa el conjunto. Migrar claves, fuentes, asociaciones, orden, principal y alt de `ProductImage`, y comprobar posibles filas sin propietario. En el corte analizado no había imágenes persistidas: probar con recursos reales autorizados. Los detalles físicos y de prioridad se cierran en el diseño lógico. Conservar trazabilidad y autorización/licencia de uso de recursos de fabricantes; no asumir que accesibilidad equivale a permiso. No se ha decidido proveedor de almacenamiento/CDN.

### 8.2 Descripciones individualizadas

Decisión cerrada: generar mediante IA una descripción comercial específica por SKU, en lote y de forma previa, persistida (no generada en la petición web). Mantener además el conocimiento y contenidos compartidos de gama, presentación y color, con procedencia. Aprovechar los campos de descripción existentes donde corresponda; no duplicar hechos técnicos como fuentes independientes en texto comercial. La IA trabaja sobre datos aceptados y evidencia, con voz comercial coherente; no inventa propiedades, seguridad, compatibilidad o beneficios técnicos. No copiar automáticamente textos protegidos. Descripciones que cambian pasan por aceptación humana por lotes, como el resto del enriquecimiento existente. La generación inicial y su validación se automatizan en lo posible. No exigir una descripción completamente distinta cuando las características son casi iguales; sí específica y fiel al SKU.

Regeneración al cambiar datos de los que depende una descripción: detectar obsolescencia y proponer actualización, sin sobrescribir silenciosamente contenido aceptado o correcciones humanas. Conservar una huella de la ficha efectiva de entrada y versión de plantilla; reejecutar sin cambios no regenera ni crea trabajo. Si cambia un hecho relevante, proponer regeneración. Un texto aceptado que contiene una afirmación ya contradicha no debe seguir expuesto: ocultar la afirmación o el texto hasta su aceptación, reevaluando el mínimo comercial. El mecanismo físico de dependencia/invalidación se cierra sin construir linaje exhaustivo.

## 9. Enriquecimiento, trazabilidad y aceptación

### 9.1 Flujo operativo objetivo

1. Obtener fuentes autorizadas: ERP/DW, Analytics, catálogos y fichas del fabricante, proveedores; por fabricante/gama, no necesariamente una petición por SKU.
2. Conciliar identidades mediante evidencias de referencia y contexto. Código/reglas para estructura, unidades y campos deterministas; IA con salida estructurada para texto y clasificación. No fusionar por aproximación.
3. Normalizar contra diccionario y determinar el ámbito real del dato; comprobar validez común antes de promover un valor a gama, color o presentación.
4. Validar formato, tipo, unidades, vocabulario, identidad, alcance, evidencia y conflictos. Las nuevas definiciones se proponen/deduplican, no se crean libremente desde cada extracción.
5. Calcular impacto efectivo antes de escribir. Incorporar altas locales iniciales elegibles automáticamente y guardar propuestas de los demás cambios según H01; mostrar diferencias, afectados y conflictos por lotes. No sustituir información efectiva protegida antes de aceptación.
6. Aplicar las propuestas aceptadas de forma segura, reproducible e idempotente; preservar correcciones manuales frente a sobrescritura automática, datos de origen e identidad. Una fuente que deja de informar un valor no lo elimina automáticamente.
7. Resolver información efectiva, detectar inconsistencias/obsolescencia y evaluar completitud/publicación por separado.

**H01 — decisión cerrada: aceptación por impacto, no por INSERT/UPDATE.**

| Operación PIM | Tratamiento |
|---|---|
| Primera carga local de un SKU sin enriquecer, determinista y acreditada | Automática, si no modifica información aceptada, publicada ni compartida que afecte a otros SKU. |
| Completar atributo ausente en SKU no publicado | Automática bajo las mismas condiciones; la ausencia de fila no basta para decidir. |
| Sustituir valor aceptado o corrección humana | Aceptación humana. |
| Alterar información efectiva expuesta o un hecho/clasificación/recurso compartido con impacto en varios SKU | Aceptación humana por lote, aunque sea una primera inserción. |
| Repetición idéntica / omisión de la fuente | Sin intervención; no duplicar ni borrar lo aceptado. |
| Cambio maestro recibido del ERP por DW | Aplicar contrato de origen; no someterlo a aprobación PIM. Revalidar consecuencias PIM/publicación. |

Un lote muestra valor anterior, candidato, evidencia, SKU afectados, cambios en facetas, imágenes y texto, y excepciones conservadas. Propuestas con revisión esperada; al aceptar, verificar transaccionalmente que valores y pertenencias no han cambiado; si cambiaron, recalcular impacto antes de aceptar. No duplicar propuestas ni reabrir un rechazo idéntico por repetir extracción. No hay revisión humana sistemática ni workflow empresarial. La representación física mínima de evidencia, propuestas y aceptación queda para el cierre lógico.

### 9.2 Trazabilidad por dato (decisión B)

Guardar automáticamente fuente, referencia/URL o localizador, versión/huella cuando esté disponible, fecha de extracción, literal relevante y método de obtención (código, IA, importación, validación manual según corresponda) por dato técnico, clasificación, contenido y recurso/asociación relevante. La procedencia se debe poder recuperar también cuando el dato se hereda. Si varias fuentes soportan o contradicen un valor, conservar evidencia suficiente para comparar, sin exigir una arquitectura de auditoría histórica exhaustiva. Una puntuación subjetiva de IA no constituye evidencia. No utilizar un registro genérico sin integridad como solución por defecto; Reutilizar evidencias vinculadas a hechos concretos cuando corresponda; cerrar su representación física sin duplicaciones excesivas.

### 9.3 Calidad y excepciones

Distinguir los cuatro estados de escritura de §7 y los conflictos calculados; separar evidencia/propuesta de dato aceptado. Resolver automáticamente cuando la evidencia lo permite; elevar a revisión excepcional lo que afecte a identidad, coherencia, publicación o seguridad de información. Conservar los valores originales. No inferir cm de un 16×27 sin unidad; no convertir masa a volumen sin evidencia; no interpretar abreviaturas de pigmento, «inodoro» o nombres históricos como garantía química. Las advertencias e información de seguridad requieren fuentes acreditadas; no se inventan.

Calidad del ERP (`catalogStatus`, `qualityReason`), selección (`commercialStatus`), completitud PIM y publicación son dimensiones independientes. Los bloqueados y provisionales pueden enriquecerse. Las discrepancias de datos maestros se comunican al gobierno de calidad ERP/DW y se corrigen en origen; no son correcciones PIM. No se cambia el contrato de precios ni se introduce un maestro alternativo. Los conflictos propios del enriquecimiento se resuelven dentro del PIM.

## 10. Requisitos de publicación (decisiones B y H04-C)

Mínimo comercial acordado: nombre comercial, precio válido y aprobación comercial, marca ERP informada y coherente (sin discrepancia material conocida), tipología, descripción comercial vigente e imagen representativa válida. No exigir completitud técnica integral ni familia cromática/técnica para todos los SKU. Aplicar verificaciones automáticas y permitir mejorar la ficha después.

**Separar intención/autorización de publicación de exposición efectiva.** La autorización expresa de publicación no se obtiene por enriquecer un artículo ni equivale a APPROVED. La exposición efectiva requiere autorización vigente + APPROVED + READY + precio válido + mínimo comercial. `isPublished` y las restricciones SQL existentes deben seguir protegiendo la exposición; el cierre lógico concretará cómo conservar la intención cuando la exposición se interrumpe (sin reinterpretar una despublicación histórica como autorización). Una única evaluación de elegibilidad con motivos se usa al publicar, aceptar cambios, sincronizar origen y en lectura pública de listados/fichas.

| Situación | Comportamiento |
|---|---|
| Nunca autorizado para publicar | No publicar automáticamente aunque esté completo. |
| Autorizado y elegible | Exponer. |
| Pierde temporalmente precio válido, imagen representativa u otro mínimo | Retirar exposición automáticamente; conservar autorización mientras siga vigente. |
| Recupera todos los requisitos con autorización vigente | Republicar automáticamente, sin nueva aprobación humana de publicación. |
| Despublicación voluntaria o retirada de autorización | No republicar automáticamente. |
| PROVISIONAL, OUT_OF_SCOPE o BLOCKED | No exponer. La recuperación exige APPROVED + READY, mínimo y autorización aún vigente; nunca inferirla del cambio de Wave. |
| Sin stock | Puede seguir visible, compra deshabilitada. |
| Atributo técnico en conflicto | Ocultar dato y faceta; reevaluar texto, imagen y mínimo si están comprometidos. |

La recuperación automática no evita la aceptación H01 cuando sea necesaria para un cambio de enriquecimiento. Una corrección ERP no requiere aceptación PIM. La retirada de un recurso compartido reevalúa todos los afectados, incluso sin cambios en `Product`. No alterar decisiones de surtido ni datos de origen para publicar. El diseño lógico debe fijar cómo se conserva/revoca la autorización al salir de alcance, respetando la gobernanza existente; no asumir autorización vigente si fue retirada. Stock desconocido o desactualizado se rige por futuras políticas transaccionales.

## 11. Contraste con el catálogo real

| Caso | SKU | Aplicación del modelo | Riesgo o prueba necesaria |
|---|---:|---|---|
| C01 Amsterdam | 270 | Gama Standard, cuatro presentaciones individuales (20/120/500/1000 ml), colores y SKU; dos sets descriptivos. | El token 708 identifica dos nombres incompatibles; 102 tokens no equivalen a 102 colores canónicos. No generar combinaciones ausentes. |
| C02 Óleo | 315 | Van Gogh (200) y Winton (115), gamas independientes; color y volumen. | Colisiones 224/269 y referencias Winton reutilizadas. No fusionar por código externo ni inferir aglutinante común. |
| C03 Acuarela | 151 | Gama Van Gogh, 77 tubos, 72 medios godets, dos sets. | 72 tokens comunes son candidatos a identidad cromática compartida, no acreditan fórmula idéntica. Cinco tubos históricos sin token. Diferencias técnicas se resuelven en SKU. |
| C04 POSCA | 9 | Gama paraguas y modelo PC-3M como subgama candidata; ocho individuales y un estuche. | PC-5M y otros modelos son externos al universo actual. Reutilización directa de color padre aplazada; color local al modelo en V1. No inferir grosor ni contenido exacto del estuche. |
| C05 Fabriano | 21 | Gama 1264 y siete subgamas candidatas; gramaje común por subgama, formato/hojas/orientación en SKU. | `format` y `sizeCode` nulos en los 21. No completar hojas del Bristol A4 ni orientación faltante por analogía. |
| C06 Pinceles | 44 | Cinco series candidatas 191/194/294/295/296, numeración en SKU; tres sets multiserie descriptivos. | Once SKU 296 ERP Amsterdam, hipótesis Van Gogh, todos BLOCKED. Registrar discrepancia de origen, corregir ERP antes de aceptar pertenencia incompatible. Talla 0/2 literal, no mm. Serie 195 sin individual actual. |
| C07 Medios | 27 | Líneas comerciales cuando justificadas; acabado y volumen como atributos; auxiliares independientes. | Jabón Escoda 100 ml ERP frente a 100 g Analytics, no conversión. ID Analytics acrílico para medio de óleo. No asumir formulación común. |
| C08 Herramientas | 12 | Seis espátulas Titan 23xx, gama candidata; seis accesorios independientes. | Modelo 2311 no es dimensión. Geometría no informada. Paleta 16×27 sin unidad; tres grosores del afilalápices no son tres componentes. |
| **Total** | **849** | Cobertura conceptual del 93,6 % del snapshot. | No equivale a validación física, extracción ejecutada ni asignación aceptada. |

### 11.1 Ejemplos de resolución conceptual

**Amsterdam Blanco titanio 105, 120 ml — SKU `8712079158088`:** gama Amsterdam Standard; presentación 120 ml con imagen de formato y atributo de volumen; identidad cromática 105 con muestra y propiedades que se acrediten; SKU con packshot exacto y descripción individual. `ResolvedProduct` obtiene volumen de presentación, color de identidad de gama y precio/stock del SKU. El mismo color candidato se observa en 20, 500 y 1000 ml; no crear otros SKU ni completar combinaciones inexistentes.

**Van Gogh 294 nº 2 — SKU `8712079526450`:** gama candidata serie 294, forma plana y fibra/mango según información de Analytics pendiente de acreditar, técnicas óleo/acrílico candidatas, numeración textual `2` propia del SKU. Sin presentación ni color de gama obligatorios. Un filtro por forma y técnica utiliza la información efectiva.

**Fabriano Esbozo A5 vertical — SKU `8001348212003`:** subgama Esbozo con gramaje 90 g/m² (interpretación Analytics), `paper_size=A5`, `sheet_count=60`, `orientation=VERTICAL` a nivel de SKU. La referencia horizontal `8001348212027` sigue siendo distinta. No inferir composición a partir de un porcentaje sin significado acreditado.

**Talens protector acuarela/gouache 150 ml — SKU `8712079410797`:** línea candidata con conocimiento común a 150 y 400 ml, técnicas asociadas con evidencia, volumen propio de SKU. Comparte definición de volumen con Amsterdam, aunque su propietario sea distinto. No requiere `RangePresentation` por cada capacidad.

**Set PC-3M — SKU `3701614901338`:** un SKU independiente de los ocho rotuladores individuales; modalidad SET, número de unidades 8 y surtido básico literal. No declarar que sus ocho componentes son exactamente los ocho SKU del catálogo. No asignar una identidad cromática individual ni crear artículos componentes.

### 11.2 Contraste complementario ASTRA — 58 SKU

ASTRA cruzó los manifiestos y la matriz Analytics con el CSV: los 58 restantes son provisionales (38 READY, 20 BLOCKED); no se amplió el banco original. El total documental es 907/907, no una prueba física ni una validación de fabricante. El banco principal está sesgado hacia pinturas (736 de 849 SKU en C01–C03).

| Población | SKU | Implicación |
|---|---:|---|
| Tablillas | 22 | 15 ERP Amsterdam y 7 Talens en un grupo Analytics; no copiar la marca de grupo. Formatos 3F/3P nominales. Resolver calidad en ERP. |
| Canvas Pad | 4 | Soporte de tela, formato y hojas; ampliar tipología de soporte sin nueva estructura. |
| Baohong | 6 | Formato y grano de papel. |
| Lápices y estuches | 10 | Durezas HB/2B/2H nominales; sets descriptivos. |
| Promarker/Pigma | 16 | Mezclador BL y set 12+1; no exigir color. Pigma `0084511318410` declara 005 (0.20 mm), otros códigos nominales no acreditan medidas. |
| Total | 58 | Ampliar diccionario semilla; no se ha identificado necesidad de otra entidad de agrupación. |

### 11.3 Pruebas conceptuales que debe superar el diseño lógico

| Prueba | Resultado esperado |
|---|---|
| Sincronización DW repetida | Mismos UUID, enriquecimiento intacto, no autorizar publicación ni duplicar datos. |
| Marca ERP corregida y nombre de marca actualizado | Corrección llega a web desde ERP/DW; ninguna marca PIM prevalece; revalidar gama y contenido incompatibles. |
| Marca de fabricante discrepante | Evidencia de incidencia; no asignar marca alternativa efectiva ni gama incompatible. |
| Valor propio válido vs común | Prevalece el propio, con procedencia recuperable. |
| Excepción acreditada sin valor / no aplicable | Ambos cortan herencia; distinguir causa; no publicar dato falso. |
| Técnica explícitamente vacía | No heredar técnica del padre/gama. |
| Presentación y color en conflicto | No arbitrar ni exponer el atributo como acreditado; un valor propio aceptado puede resolver la excepción. |
| Valor nuevo de fuente sobre dato aceptado | Propuesta pendiente; efectivo no cambia antes de aprobación. |
| Aceptación de cambio compartido | Conocer SKU afectados y actualizar lectura, sin duplicar datos ni requerir aceptación por cada SKU; también si es primera inserción. |
| Propuesta obsoleta por cambio de pertenencia o concurrente | No aplicar hasta recalcular impacto; repetir fuente no duplica ni reabre rechazo idéntico. |
| Dato ausente en siguiente extracción | No borrar automáticamente; preservar información aceptada. |
| Producto independiente | Puede tener tipología, técnica, atributos, color general, imagen y descripción sin gama ni presentación. |
| Filtro cromático secundario | Un color puede aparecer en dos familias; deduplicar SKU. |
| Filtro técnico combinado | Técnica y atributo heredado/propio producen resultados coherentes. |
| Variante ausente o bloqueada | No generar opción comprable ficticia. |
| Imagen de formato con otro color | No presentarla como packshot exacto; permitir galería de recursos válidos. |
| PROVISIONAL/BLOCKED enriquecido | Sigue sin publicarse por el gate existente. |
| Pérdida/recuperación de imagen representativa compartida | Retirar exposición de afectados; recuperar automáticamente solo los elegibles con autorización vigente. |
| Despublicación voluntaria | No reactivar al recuperar elegibilidad. |
| Texto generado contradicho por dato corregido | No exponer afirmación obsoleta; proponer regeneración y reevaluar elegibilidad. |
| Set sin composición completa | Puede satisfacer mínimo comercial; no inventar componentes ni afectar stock individual. |

Además, conservar E01–E13 y los 58 adicionales como casos de prueba; no ampliar tipologías artificialmente a partir de casos no inspeccionados.

## 12. Decisiones de simplificación y límites

- Máximo dos niveles de gama. Sin jerarquía genérica ilimitada, sin `ProductModel` universal ni motor de variantes configurable.
- Una tipología principal; color y presentación opcionales. No `RangeSize`, `RangeShape`, `RangeFinish`, `Formulation` ni entidades por cada atributo.
- Un diccionario y un mecanismo de resolución; sin atributos libres, reglas programables arbitrarias o tablas por tipología.
- `RangePresentation` se mantiene por su identidad/conocimiento visual potencial, no por evitar repetir una cifra. No crearla si no aporta valor.
- Un mecanismo común de recursos; sin DAM profesional ni composición relacional de sets en V1.
- No modelo editorial, categorías, etapas o necesidades creativas en este núcleo. No forzar agrupación de compra a través de gamas.
- Sin portal de administración exhaustivo, monitorización continua, linaje histórico integral ni revisión manual sistemática. Sí procedencia por dato, aceptación por impacto y recuperación automática de publicación autorizada.
- No crear una tabla persistente `ResolvedProduct` antes de justificarla por consultas y rendimiento. Proyecciones derivadas no constituyen una segunda fuente de verdad.

## 13. Cierre del challenge y decisiones de implementación pendientes

### 13.1 Resolución funcional

| Hallazgo ASTRA | Resolución v0.8 |
|---|---|
| H01 — Aceptación por impacto | Acordado: alta inicial local acreditada automática; cambios de información aceptada, publicada o compartida requieren aceptación humana, por lotes. |
| H02 — Cortar herencia | Acordado: cuatro estados de escritura, conflicto calculado, sets con alcance explícito. |
| H03 — Marca y gobierno | Acordado: ERP gobierna maestro y asignación. Sin nombre editorial paralelo ni segunda marca efectiva. Detectar discrepancia, corregir en origen. |
| H04 — Pérdida del mínimo | Acordado: retirada automática y recuperación automática con autorización vigente; no se revierte una retirada voluntaria. |
| Núcleo relacional | Mantener gama, presentación y color opcionales, diccionario único y resolvedor. |
| Atributos | Preferir valores aceptados tipados y JSONB para extracción/propuestas. |
| Color entre subgamas | Aplazado en V1; pertenencia exacta. |
| 58 SKU adicionales | Ampliar semilla; ninguna nueva entidad de agrupación justificada por el contraste documental. |

Las decisiones de producto anteriores prevalecen cuando difieren del informe ASTRA (en particular H03 y H04). No se requiere otro challenge arquitectónico.

### 13.2 Pendientes de cierre lógico/físico, no de decisión conceptual

| Cuestión | Entregable esperado |
|---|---|
| Relaciones, identidad y tipos | ER lógico, claves, FK, exclusividad, unicidades, estados, tipos, unidades y garantías SQL/Prisma; borrado y cambios de pertenencia. |
| Maestro y sincronización | Mantener `brand_id`, reconciliar cambios de marca y pertenencia sin sobrescribir enriquecimiento; conservar UUID y código textual. Encauzar incidencias al pipeline de origen; no crear correcciones efectivas PIM. |
| Atributos, color, técnica y modalidad | Representación de columnas tipadas/listas/opciones, aplicabilidad, intervalo min/max, principal/secundarias, conjunto vacío explícito, sets y casos sin gama. |
| Procedencia, propuestas y aceptación | Evidencia vinculada, lotes, revisión esperada, idempotencia, rechazo y aplicación transaccional. |
| Medios y contenido | Asociaciones, permiso de uso, representación honesta, orden/deduplicación, migración ProductImage y huella de entradas a IA. |
| Publicación | Modelo mínimo de autorización frente a exposición; motivos de elegibilidad, transición y recuperación, efectos de salida/retorno al surtido, controles existentes. |
| Lectura | ResolvedProduct por lotes, consistencia de ficha, facetas, variantes reales, rutas públicas y medición antes de optimizar. |
| Evolución | Migración aditiva, pruebas de integración, preservación de datos y piloto acotado. |

Aplazado: reutilización de color del padre, composición relacional de sets, categorías y CREAR, administración completa, monitorización continua, motor de variantes, índice semántico y materialización hasta que se justifiquen. No se debe incorporar un maestro alternativo ni compensar mala calidad del ERP en el PIM.

## 14. Secuencia posterior y piloto

1. Sustituir el documento canónico v0.7 por este v0.8. No mantener dos diseños normativos; conservar historial mediante Git. Referenciar este documento desde `docs/product/ecommerce-data-model.md` al actualizar el modelo general, sin duplicarlo. El prompt ASTRA ya es un insumo de revisión ejecutado, no una especificación vigente ni un encargo pendiente.
2. **Sol High:** cerrar diseño lógico/físico, restricciones y estrategia de migración, con alcance de diseño y sin ejecutar cambios salvo autorización. No repetir challenge.
3. **Sol Medium:** implementación aditiva e incremental autorizada. Mantener UUID, `erp_code`, `brand_id`, columnas editoriales y controles de integración existentes. Probar sincronización repetida, actualización de marca origen, preservación de enriquecimiento, estados comerciales y recuperación de publicación autorizada. No modificar producción.
4. **Piloto real autorizado antes de escalar:** fuente de fabricante con permiso; una presentación Amsterdam, color 105 en varios formatos y colisión 708; par tubo/godet, set POSCA, pincel 296, Escoda, Fabriano ambiguo y Pigma 005. Probar el ahorro al compartir y la capacidad de detener inferencias. No resolver discrepancia ERP en PIM para superar el piloto.
5. **Criterios de ampliación:** medir aceptación automática sin editar, correcciones por lote, tiempo humano, discrepancias de alcance y concordancia ficha/facetas. Repetir extracción sin duplicar cambios; propuesta obsoleta no se aplica; combinación inexistente no llega al carrito; recurso retirado deja de representar SKU afectados y dispara reevaluación; cada afirmación pública de la muestra conduce a su evidencia; recuperación automática solo con autorización vigente. Si compartir un atributo cuesta más que mantenerlo por SKU, persistirlo en SKU.

El estado actual de PostgreSQL, acceso local y disponibilidad de fuentes/recursos autorizados deberán verificarse en el cierre lógico/piloto; el challenge fue documental. No ejecutar migraciones, enriquecimiento masivo ni publicación con esta aprobación documental.

Este documento reemplaza el hilo de iteraciones conceptuales como diseño conceptual consolidado, no las fuentes de discovery ni el contrato operativo del ecommerce. En caso de contradicción con el modelo general histórico, identificarla y actualizar referencias durante el cierre lógico; no alterar silenciosamente el esquema ya implementado.

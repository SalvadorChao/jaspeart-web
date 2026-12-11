# JaspeArt PIM · 2B.2A · Fuentes internas y propuesta de contrato DW → PIM

**Estado.** Discovery aprobado. Contrato complementario aprobado. SQL implementado en Analytics (`sql/dw/ecommerce/v_pim_articulo_origen_v1.sql`, contrato en `docs/ecommerce/contracts/pim-articulo-origen-v1.md`). Vistas desplegadas y validadas en el DW local `jaspeart` (2026-12-11).

**Referencias.** [Modelo PIM v0.8](../pim-modelv0.8.md), [diseño físico](../pim-physical-design.md) y [contrato operativo DW → Ecommerce](../../../architecture/dw-catalog-sync.md).

**Base.** JaspeArt Web `1935cf5`, Analytics `200dafe` y artefactos locales de discovery. Maestro ERP vigente de octubre de 2026.

## 1. Población y método

El cruce por código ERP textual exacto de `jaspeart_ecommerce.public.product` con `jaspeart.dw.v_ecommerce_producto_preview_v1` dio los mismos **907 SKU**, **867 READY** y **40 BLOCKED**. Coincidieron también descripción, marca, tamaño, formato y motivo de calidad en el discovery. OFFICIAL reúne **776** SKU, **775 READY** y **1 BLOCKED**. Los **131** SKU adicionales de PREVIEW son **92 READY** y **39 BLOCKED**. Los 40 bloqueos se reparten entre 39 `PRICE_WEB_MISSING` y un `PVP_INVALID`.

**Población de la primera carga real.** Solo los **776 SKU aprobados de Wave 1**, incluidos los bloqueos de precio. El SKU aprobado y bloqueado es `8712079417796` (acuarela Van Gogh, `PVP_INVALID`). La igualdad de conjuntos entre Wave 1 aprobada y OFFICIAL se verificó en este corte. Los **131 CANDIDATE de Wave 2** aún esperan revisión y actualización comercial del ERP. Sus resultados y el agregado de 907 miden potencial para diseño y pruebas. El lote real se fija por membresía aprobada y corte de origen revisado. Una ampliación de OFFICIAL en el futuro requiere revisar el nuevo lote antes de incorporarlo.

Se usaron transacciones locales `REPEATABLE READ READ ONLY`, con verificación del destino y `ROLLBACK` al finalizar. Para cada uno de los CSV de septiembre y octubre se contrastaron **908 filas de 907 SKU** contra landing por fichero y número de fila. Coincidieron los campos descriptivos y de identificación examinados. Octubre es el corte vigente. Véanse el [procedimiento local](../../../architecture/wave1-dev-load.md#conexión-postgresql-local-de-solo-lectura), el [perfil](01-catalog-profile.md), el [banco de casos](02-representative-cases.md) y sus [excepciones](03-modeling-challenges.md).

## 2. Inventario y fiabilidad de fuentes

| Capa | Cobertura sobre los 907 SKU | Tratamiento e interpretación |
| --- | ---: | --- |
| ERP original · `202609/arti852.CSV` y `202610/arti646.CSV` | 907 SKU y 908 filas en cada corte | Código, denominación, marca, familia, subfamilia, tamaño, referencia, literal `art_clacol`. El fichero y la fila localizan la observación original. |
| Landing · `landing.articulo_maestro_raw` | 908 filas del corte de octubre, con fichero, línea, mes y huella | Conserva los literales del ERP y ambas filas del duplicado. Se usa para verificar una observación cuando hace falta ver el valor original. |
| Staging · `stg.articulo_maestro_clean` | 907 descripciones y códigos de marca, familia y subfamilia. 906 referencias, 746 `clacol`, 757 tamaños | Trim, blancos a `NULL` y tipado de precios. Conserva todas las filas y su procedencia. `color_cod` y `afines` están vacíos en la muestra. |
| DW · `d_producto`, `d_marca`, `d_familia`, `d_subfamilia`, `d_tamano` | 907 descripciones, marcas, familias y subfamilias vigentes. 757 tamaños con formato | Consenso y clasificación canónica, con equivalencias de padding aprobadas. El formato se deriva de `d_tamano`. |
| ERP de stock y DW · `sto_arti`, `stg.producto_clean`, `dw.f_stock_snapshot` | 896 SKU presentes en el último snapshot de octubre | Presencia y stock de un corte fechado. Su uso operativo pertenece a un contrato de disponibilidad separado. |
| Analytics · matriz comercial, `Gama SKU`, `Gamas seleccionables`, `Gama necesidad` | 69 grupos, 907 SKU con candidatos de serie, variante y técnica, 89 con más de una técnica | Conocimiento derivado. La pertenencia de grupo puede mezclar modalidades y capacidades. Las 906 referencias coinciden con staging. En 14 grupos la matriz indica un localizador comercial. |
| Analytics · investigación histórica de coherencia | 780 SKU cubiertos por 5.187 relaciones de detalle. 733 en contexto Wave 1, 48 en candidatos integrados | Patrones, alertas y candidatos por referencia. Un vínculo puede expresar similitud, complementariedad o posible duplicidad. |

Referencias de Analytics en su repositorio: `etl/load_landing.py`, `sql/staging/stgclean_articulo_maestro_insert.sql`, `sql/dw/dimensions/d_producto_insert.sql`, `bi/ad_hoc/ecommerce_completitud/matriz_completitud_catalogo.xlsx` y `bi/ad_hoc/wave2/coherence/10_resumen_coherencia.md`.

Los 40 bloqueados tienen descripción y referencia. Uno tiene formato estructurado y uno tiene `clacol`. En la base Ecommerce del discovery no había tipologías, gamas, presentaciones, colores, atributos, evidencias ni imágenes PIM cargados.

## 3. Potencial de enriquecimiento

Los denominadores por tipología son candidatos del discovery, a partir de denominaciones y agrupaciones de Analytics. «Literal» indica que el dato se pudo reconocer dentro de un contexto acotado. «Candidato» requiere validar su significado o alcance. Estos recuentos se solapan entre atributos.

| Tipología o serie candidata | SKU · grupos Analytics | Evidencia y límites |
| --- | ---: | --- |
| Amsterdam Standard · acrílico | 270 · 5 | 268 individuales con volumen y código cromático en `clacol`. Capacidades de 20, 120, 500 y 1.000 ml con 101, 102, 59 y 6 SKU respectivamente. Dos sets. Un artículo de litro carece de tamaño en origen. |
| Van Gogh · óleo | 200 · 5 | 199 individuales con volumen y 198 con código cromático en `clacol`. Cuatro capacidades y un set. Dos discrepancias de código cromático entre nombre y campo. |
| Winton · óleo | 115 · 2 | 115 volúmenes y 115 `clacol`; 111 incluyen un código de tres cifras reconocido por el patrón. Dos pares con referencias de fabricante reutilizadas. |
| Van Gogh · acuarela | 151 · 4 | 77 tubos con volumen, 72 medios godets explícitos y 149 individuales con código cromático en `clacol`. Dos sets. La identidad cromática entre formatos sigue siendo candidata. |
| Papel · Fabriano 1264 y Baohong Masters’ | 27 · 9 | 27 formatos A, 20 recuentos de hojas, 21 literales `nG` de Fabriano. Analytics propone 27 gramajes. Seis Baohong distinguen el grano por abreviatura y contexto. |
| Pinceles Van Gogh 191, 194, 294, 295, 296 | 44 · 7 | 41 tallas nominales individuales, 23 formas literales. Analytics aporta 41 formas y fibras candidatas y 34 mangos largos. Tres sets. Los 11 de la serie 296 tienen marca ERP Amsterdam. |
| POSCA PC-3M | 9 · 1 | Nueve modelos literales, ocho colores individuales y un estuche. La línea no acredita la geometría ni la anchura de punta. |
| Promarker y Pigma | 16 · 2 | Nueve `clacol` Promarker, incluido el mezclador `BL`. Cinco calibres Pigma y una medida literal de trazo. Dos sets. |
| Tablillas 9321 y Canvas Pad | 26 · 2 | 22 formatos F/P con pares de medidas sin unidad, 4 tamaños A con hojas y el literal `560GR`. Hay 18 bloqueados en tablillas. |
| Lápices Faber-Castell | 10 · 3 | Siete durezas nominales y tres estuches con recuento en texto. |
| Médiums, barnices/protectores, disolventes y limpiadores | 25 · 20 | Tipologías candidatas 11, 6, 6 y 2. Veinticuatro volúmenes corroborados literalmente y ocho acabados expresos. El jabón Escoda queda en conflicto de magnitud. |
| Herramientas, accesorios y tipología abierta | 14 · 13 | Seis espátulas, dos paletas, una goma, un afilalápices, un difumino, gesso, enmascarador y pocillo. Seis modelos de espátula. Gesso y enmascarador aportan dos volúmenes. |

### Cobertura separada para la primera carga real

La columna Wave 2 es exploratoria. Los recuentos se expresan como SKU, salvo donde se indica grupos.

| Fuente o campo | Wave 1 aprobada · 776 | Wave 2 candidata · 131 |
| --- | ---: | ---: |
| Identidad, descripción, marca, familia y subfamilia ERP · cada campo | 776 | 131 |
| Tamaño con formato DW | 754 | 3 |
| Referencia de fabricante / `clacol` | 776 / 737 | 130 / 9 |
| `color_cod` / `afines` | 0 / 0 | 0 / 0 |
| Presencia en el snapshot ERP de stock de octubre | 776 | 120 |
| Grupos Analytics representados / grupos con localizador comercial | 38 / 7 | 31 / 7 |
| Candidatos de técnica / candidatos multitécnica | 776 / 9 | 131 / 80 |
| Contexto de coherencia por SKU · CSV 07 | 733 | 47 |
| Candidato de tipología disponible / tipología abierta | 775 / 1 | 129 / 2 |
| Discrepancias de marca frente a Analytics | 0 | 28 |
| BLOCKED dentro de la Wave | 1 | 39 |

| Atributos o reglas probadas | Wave 1 · 776 | Wave 2 · 131 |
| --- | ---: | ---: |
| Volumen de individuales · total (corroborado por DW + literal, o solo literal) | **683** (682 + 1) | **2** (1 + 1) |
| Medio godet literal / envase candidato asociado a volumen | 72 / 683 | 0 / 2 |
| `clacol` en pintura individual / código de tres cifras reconocido / literal alfabético | 730 / 726 / 620 | 0 / 0 / 0 |
| Indicios de familia cromática en nombres de pinturas / códigos añadidos por `clacol` / contradicciones de código | 564 / 20 / 2 | 0 / 0 / 0 |
| Sets detectados / recuento acotado / volumen exacto por tubo / descriptor de surtido | 0 / 0 / 0 / 0 | 15 / 9 / 3 / 5 |
| Formato de papel / recuento de hojas de papel | 21 / 20 | 6 / 0 |
| Hojas de Canvas Pad y paleta desechable | 0 | 5 |
| Gramaje de papel por Analytics / literal abreviado del maestro | 21 / 21 | 6 / 0 |
| Grano contextual / orientación explícita / indicio `ENC` / `25%` de significado abierto | 0 / 3 / 2 / 3 | 6 / 0 / 0 / 0 |
| Talla de pincel / forma literal / forma y fibra candidatas / mango largo candidato | 0 / 0 / 0 / 0 | 41 / 23 / 41 / 34 |
| Calibre Pigma / anchura de trazo / modelo POSCA o Titan / dureza de lápiz | 0 / 0 / 0 / 0 | 5 / 1 / 15 / 7 |
| Formato o indicio de soporte textil / pares dimensionales sin unidad / menciones de materiales de herramienta | 0 / 0 / 0 | 26 / 22 / 2 |
| Función de auxiliar / acabado literal / indicio de opacidad en nombre | 24 / 8 / 11 | 3 / 0 / 0 |

El primer lote tiene **731 pinturas individuales**, **21 papeles Fabriano** y **24 auxiliares**. El volumen individual cubre 30 grupos completos de Wave 1 frente a dos de Wave 2. `clacol` aparece en 17 grupos de Wave 1, 13 completos, y un grupo de Wave 2. La referencia principal se observa en los 38 grupos de Wave 1, 37 completos, y en 29 grupos de Wave 2, 27 completos. Las pruebas sobre pinceles, sets, rotuladores, lápices y soportes dimensionan la reutilización futura. Sus SKU pertenecen a Wave 2 en este corte.

### Cobertura por entidad y atributos · universo exploratorio de 907

| Entidad o atributos | Cobertura y método |
| --- | --- |
| `Product`, `Brand`, clasificación ERP | 907 identidades, denominaciones, marcas, familias y subfamilias directas. 906 referencias con 904 valores distintos. Preservar el identificador ERP exacto y los ceros iniciales. |
| `ProductType`, modalidad, `ProductRange` | 904 candidatos dentro del vocabulario y tres abiertos. 14 sets literales y un Promarker adicional por expresión `12+1` y clasificación Analytics. Hay 69 agrupaciones candidatas. Revisar su ámbito, marca y modalidad antes de aceptar una gama. |
| `RangePresentation`, `volume`, `container_type` | 685 volúmenes individuales, 683 respaldados por formato DW y dos procedentes del texto. 72 medios godets literales. Analytics caracteriza el envase en los 685 casos de volumen, con alcance pendiente. |
| `RangeColor`, `ColorClassification`, `ColorFamily` | `clacol` informa a 746 SKU, 730 de los 731 individuales de pintura. En pintura se reconocen 726 códigos de tres cifras, 620 literales con letras y 564 nombres candidatos de familia cromática en descripción. El campo aporta 20 códigos frente a una regla limitada al sufijo de la descripción. Revisar identidad y familias cromáticas por marca, serie y SKU. |
| `TechniqueAssignment`, `TechniqueAssignmentMember` | 907 candidatos por grupo, 89 multitécnica. El texto respalda menciones en 41 pinceles individuales y 11 de los 27 auxiliares de C07 bajo el patrón acotado. `Gama necesidad` conserva la variante y evidencia que delimitan su alcance. |
| `unit_count`, `unit_volume`, `assortment` | Nueve recuentos de set acotados, tres expresiones pendientes de interpretar y tres sets de pinceles sin cantidad acreditada por la regla. Tres volúmenes por tubo y un `10M` ambiguo. Cinco descriptores de surtido. |
| `paper_size`, `sheet_count`, `paper_weight`, `paper_grain`, `orientation`, `binding`, `cotton_content` | 27 tamaños de papel. 25 recuentos de hojas en total: 20 papel, cuatro Canvas Pad y una paleta desechable. 21 literales de gramaje de Fabriano y 27 interpretados por Analytics. Seis granos por contexto documentado, tres orientaciones, dos `ENC` candidatos y tres `25%` de significado sin acreditar. |
| `brush_size`, `brush_shape`, `brush_fiber`, `handle_length_class`, `bristle_width` | 41 tallas y 23 formas por código. 41 formas y fibras, y 34 mangos largos como candidatos de Analytics. Sin anchura de pelo acreditada. |
| `tip_size`, `stroke_width`, `tip_shape`, `model_code`, `pencil_hardness` | Cinco calibres Pigma y un trazo medido, nueve modelos POSCA, seis códigos de espátula y siete durezas. Forma de punta candidata en Promarker por grupo, pendiente por SKU. |
| `support_format`, `support_material`, `support_length`, `support_width`, `material`, `blade_shape`, `blade_length`, `blade_width` | 26 formatos e indicios de soporte textil. 22 pares de medidas sin unidad y dos menciones de materiales en herramientas. Forma y medidas de las seis palas sin acreditar. |
| `finish`, `function`, `net_mass`, `opacity`, `pigments`, `binder`, `viscosity`, `granulation`, `lightfastness` | Ocho acabados y 27 funciones reconocibles; ninguna masa neta inequívoca bajo la regla aplicada. Once nombres de pintura contienen indicios de opacidad. Las propiedades técnicas de pintura requieren documentación adicional. |
| `PimEvidence` y contenido | Procedencia localizable para cada observación de maestro. Preparar contenido a partir de hechos aceptados. |

Medidas transversales: 32 grupos completos con volumen individual utilizable, 18 grupos con algún `clacol` y 13 completos. Los atributos analizados corresponden a las 39 definiciones del [diccionario instalado](../../../../prisma/migrations/20261211130100_pim_dictionaries/migration.sql). La extracción textual es el mínimo medido con reglas acotadas por tipo.

### Incidencias y secuencia interna

- **Color.** `8712079159559` tiene «MAGENTA PRIMARIO» en la descripción y «MAGENTA PRIMARIO 369» en `clacol`. Gris Payne y Rojo Metálico comparten **708** en ambas fuentes. Van Gogh `8712079220556` declara **224** frente a **244** y `8712079220587` declara **269** frente a **268**. El campo es heterogéneo y también contiene códigos de medios y del mezclador Promarker `BL`.
- **Referencia.** Winton reutiliza **1437422** y **1414456** en pares de SKU con colores distintos. El afilalápices `4005402838998` es el único SKU sin referencia y conserva dos filas del maestro con su procedencia.
- **Unidades y modalidad.** Escoda llega como **100 ML** desde tamaño gobernado, con descripción sin cantidad y candidato Analytics de **100 g**. En el set Van Gogh **5 × 40 ml**, el formato DW es volumen por componente. Las expresiones F/P y `0/2` son nominales o textuales.
- **Marca.** La marca del grupo Analytics discrepa de la marca ERP de **28** SKU, incluidos los **11** de la serie 296. El PIM registra las discrepancias con evidencia. La corrección corresponde a ERP/DW.

Orden propuesto para la primera carga: fijar los 776 SKU aprobados de Wave 1 con el corte revisado, capturar evidencia ERP por SKU y campo, probar volumen individual, color y atributos de papel, y derivar candidatos de agrupación con sus fuentes. Incorporar Analytics solo mediante vistas contractuales gobernadas cuando se autorice. Reservar IA para segmentar nombres abreviados, sugerir tipologías, familias cromáticas y surtidos, y redactar desde hechos aceptados. Pedir a fabricantes y proveedores especificaciones técnicas y composición de estuches. La obtención de imágenes pertenece al enriquecimiento externo descrito en la sección 5.

**Puerta de entrada reutilizable para cada nueva Wave.** Tras la revisión comercial y actualización del maestro ERP, comprobar el corte recibido y la membresía aprobada por código exacto, incluidos los bloqueos de precio. Contrastar campos nuevos o modificados, cobertura, nulos, duplicidad, conflictos, patrones descriptivos y oportunidades adicionales de extracción. Revisar una muestra de resultados y excepciones antes de habilitar la carga de esa Wave. Los cambios de reglas y mapeos se versionan por significado y tipología. Las discrepancias de origen vuelven a ERP/DW. Los candidatos derivados conservan su propio estado y procedencia.

## 4. Propuesta de contrato complementario DW → PIM

`dw.v_pim_articulo_origen_v1` expone **una fila por `prod_cod` de `dw.d_producto`**. El corte es el mes global más reciente de `stg.articulo_maestro_clean`, sin retroceder a meses anteriores por SKU. El consumidor recibe una interfaz con columnas y evidencias estables mientras el DW puede cambiar las dependencias físicas detrás de la vista. Los campos comerciales y de calidad se siguen leyendo del contrato operativo.

La vista complementaria es una pieza interna del DW y carece de autorización comercial propia. El acceso del consumidor se hace **solo mediante vistas contractuales**. Se proponen dos proyecciones a partir del núcleo interno: `dw.v_pim_articulo_origen_official_v1` y `dw.v_pim_articulo_origen_preview_v1`. Cada una parte de su vista operativa y hace un `LEFT JOIN` al núcleo, que queda sin acceso directo para el consumidor. OFFICIAL depende únicamente de la vista oficial existente y del núcleo. PREVIEW es de desarrollo. Ambas conservan `BLOCKED`. El contrato de 12 columnas, sus filtros y la autorización de Waves siguen en sus vistas actuales.

La lógica del núcleo y de las reglas de extracción es independiente de la Wave. Para la primera carga real se congela la membresía aprobada de Wave 1 del corte validado. Si la selección oficial cambia entre la verificación y la carga, se delimita el lote mediante una vista contractual de membresía aprobada por Wave antes de ejecutar. Cualquier otro dato adicional del DW, incluida esa membresía si se necesita como dato de consumo, se publica por una vista gobernada. El consumidor PIM trabaja solo con interfaces contractuales.

| Campo | Tipo | Semántica, procedencia y calidad |
| --- | --- | --- |
| `prod_cod` | `text`, único | Identidad ERP exacta de `d_producto`. Join textual con el contrato operativo. |
| `source_extract_month` | `date` nullable | Mes global del maestro aplicado al lote completo. `NULL` cuando todavía no hay snapshot. |
| `source_row_count`, `master_state` | `integer`, `text` | Número de observaciones del SKU en el corte. `NO_SNAPSHOT`, `ABSENT`, `SINGLE` o `MULTIPLE`. `MULTIPLE` exige examinar calidad por campo. |
| `referencia_fabricante` | `text` nullable | Literal de `art_refer → referencia`. El nombre del campo describe su uso candidato. Puede faltar o repetirse entre SKU. |
| `clacol` | `text` nullable | Literal de `art_clacol → clacol`. Se mantiene como texto opaco. Puede expresar nombre cromático, código o denominación interna del artículo. |
| `field_states` | `jsonb` | Para `referencia_fabricante` y `clacol`, `PRESENT` si todas las filas informan el mismo valor, `ABSENT` si todas están vacías, `PARTIAL` si hay un único valor informado y filas vacías, `CONFLICT` si hay varios valores no nulos diferentes. Sin filas devuelve `{}`. |
| `source_rows` | `jsonb` | Una entrada por observación, con fichero, número de fila y huella de origen. Incluye los dos literales, descripción, marca, familia, subfamilia y tamaño del maestro limpio para contrastar con los valores canónicos del DW. Sin filas devuelve `[]`. |

`referencia_fabricante` y `clacol` solo tienen valor de primer nivel en estado `PRESENT`. Un duplicado concordante conserva valor y procedencias. Un campo parcial o contradictorio conserva observaciones y devuelve `NULL`. La comparación de literales distingue mayúsculas y acentos. Los blancos ya han sido convertidos a `NULL` en staging. Para recuperar espacios o blancos originales se consulta la fila de landing mediante fichero, mes, número y huella. Una procedencia incompleta debe impedir la aceptación del dato por el PIM aunque se pueda leer el literal. La referencia de fabricante nunca se usa para fusionar SKU automáticamente. `CONFLICT` describe desacuerdo dentro de un campo del mismo SKU y corte. Las contradicciones entre campos, como `clacol` frente a la descripción, o las referencias repetidas entre SKU se registran como incidencias del análisis PIM con ambos literales. No alteran los valores del contrato y se resuelven en origen cuando corresponda.

Las inferencias de Analytics quedan fuera de esta vista. Si se incorporan después, se proponen vistas gobernadas de candidatos que entreguen `prod_cod` o identificador de grupo, tipo de candidato, origen, versión o huella, localizador y alcance. Su consumo se cruza por modo con el mismo universo autorizado.

### SQL propuesto

La cabecera de creación está comentada. La validación ejecutó el cuerpo `SELECT` en solo lectura.

```sql
-- CREATE VIEW dw.v_pim_articulo_origen_v1 AS
WITH corte AS (
    SELECT max(_extract_month)::date AS source_extract_month
    FROM stg.articulo_maestro_clean
),
filas AS MATERIALIZED (
    SELECT
        s.prod_cod, s.prod_desc, s.mar_cod, s.fam_cod, s.subfam_cod, s.tamano,
        s.referencia AS referencia_fabricante, s.clacol,
        s._source_file AS source_file, s._source_row_num AS source_row,
        s._row_hash AS source_row_hash
    FROM stg.articulo_maestro_clean AS s
    JOIN corte AS c ON s._extract_month = c.source_extract_month
    WHERE s.prod_cod IS NOT NULL
),
por_campo AS (
    SELECT
        f.prod_cod,
        campo.nombre,
        CASE
            WHEN count(campo.valor) = 0 THEN 'ABSENT'
            WHEN count(DISTINCT campo.valor COLLATE "C") > 1 THEN 'CONFLICT'
            WHEN count(campo.valor) < count(*) THEN 'PARTIAL'
            ELSE 'PRESENT'
        END AS estado,
        min(campo.valor COLLATE "C") AS candidato
    FROM filas AS f
    CROSS JOIN LATERAL (VALUES
        ('referencia_fabricante', f.referencia_fabricante),
        ('clacol',                f.clacol)
    ) AS campo(nombre, valor)
    GROUP BY f.prod_cod, campo.nombre
),
atributos AS (
    SELECT
        prod_cod,
        max(candidato) FILTER (WHERE nombre = 'referencia_fabricante' AND estado = 'PRESENT') AS referencia_fabricante,
        max(candidato) FILTER (WHERE nombre = 'clacol' AND estado = 'PRESENT') AS clacol,
        jsonb_object_agg(nombre, estado) AS field_states
    FROM por_campo
    GROUP BY prod_cod
),
evidencias AS (
    SELECT
        prod_cod,
        count(*)::integer AS source_row_count,
        jsonb_agg(
            jsonb_build_object(
                'source_file', source_file, 'source_row', source_row,
                'source_row_hash', source_row_hash,
                'descripcion', prod_desc, 'marca_cod', mar_cod,
                'familia_cod', fam_cod, 'subfamilia_cod', subfam_cod, 'tamano_cod', tamano,
                'referencia_fabricante', referencia_fabricante, 'clacol', clacol
            )
            ORDER BY source_file COLLATE "C", source_row, source_row_hash COLLATE "C",
                     prod_desc COLLATE "C", referencia_fabricante COLLATE "C",
                     clacol COLLATE "C",
                     mar_cod COLLATE "C", fam_cod COLLATE "C", subfam_cod COLLATE "C", tamano COLLATE "C"
        ) AS source_rows
    FROM filas
    GROUP BY prod_cod
)
SELECT
    p.prod_cod,
    c.source_extract_month,
    coalesce(e.source_row_count, 0) AS source_row_count,
    CASE
        WHEN c.source_extract_month IS NULL THEN 'NO_SNAPSHOT'
        WHEN e.source_row_count IS NULL THEN 'ABSENT'
        WHEN e.source_row_count = 1 THEN 'SINGLE'
        ELSE 'MULTIPLE'
    END AS master_state,
    a.referencia_fabricante, a.clacol,
    coalesce(a.field_states, '{}'::jsonb) AS field_states,
    coalesce(e.source_rows, '[]'::jsonb) AS source_rows
FROM dw.d_producto AS p
CROSS JOIN corte AS c
LEFT JOIN atributos AS a ON a.prod_cod = p.prod_cod
LEFT JOIN evidencias AS e ON e.prod_cod = p.prod_cod;
```

Proyección contractual OFFICIAL. La vista `dw.v_pim_articulo_origen_preview_v1` aplica la misma proyección y usa `dw.v_ecommerce_producto_preview_v1` como relación `op`.

```sql
-- CREATE VIEW dw.v_pim_articulo_origen_official_v1 AS
SELECT
    op.prod_cod, op.catalog_status, op.quality_reason,
    o.source_extract_month, o.source_row_count, o.master_state,
    o.referencia_fabricante, o.clacol,
    o.field_states, o.source_rows
FROM dw.v_ecommerce_producto_v1 AS op
LEFT JOIN dw.v_pim_articulo_origen_v1 AS o USING (prod_cod);
```

## 5. Imágenes en el enriquecimiento externo

Las referencias de imágenes del ERP (`imagen1`, `imagen2`, `imagen3`) quedan fuera del enriquecimiento interno y del contrato complementario DW → PIM, incluidas las columnas, los estados de campo y las observaciones JSON. Se da por cerrada la búsqueda de sus archivos originales dentro de este alcance.

Se conserva el [diseño de `MediaAsset` y `MediaLink` del PIM v0.8](../pim-modelv0.8.md#81-imágenes-compartidas-e-individuales) para la fase de enriquecimiento externo. La obtención priorizará fuentes oficiales de fabricantes, calidad visual, correspondencia exacta con el producto y autorización de uso comercial. Cada recurso conservará su procedencia y el alcance acreditado de su asociación.

## 6. Validación de solo lectura y aprobación

| Comprobación | Resultado |
| --- | --- |
| Cardinalidad y estados OFFICIAL | 776 filas y 776 códigos únicos, los 776 aprobados de Wave 1 en este corte. 775 READY y 1 BLOCKED. Coinciden claves, calidad y motivo con la vista operativa. |
| Cardinalidad y estados PREVIEW | 907 filas y 907 códigos únicos. 867 READY y 40 BLOCKED. Coinciden claves, calidad y motivo con la vista operativa y Ecommerce local. Los 776 oficiales tienen la misma evidencia dentro de PREVIEW. |
| Corte y trazabilidad PREVIEW | Octubre de 2026. 906 SKU con una fila y uno con dos. 908 observaciones y los 907 SKU con fichero, fila y huella en todas sus observaciones. |
| Valores OFFICIAL | Referencia 776 presentes. `clacol` 737 presentes y 39 ausentes. |
| Valores PREVIEW | Referencia 906 presentes y 1 ausente. `clacol` 746 presentes y 161 ausentes. |
| Casos de calidad | Probados con CTE `VALUES`: una observación, duplicado concordante, valor parcial, conflicto con blanco, conflicto por mayúsculas, campo ausente, SKU sin fila en el corte y ausencia de snapshot. |
| Ejecución | Cuerpo SQL y joins de la propuesta sin referencias de imagen probados en PostgreSQL local mediante `SELECT`. No se creó la vista. |

Se solicita aprobar la forma contractual, sus proyecciones de consumo por modalidad y el tratamiento de campos parciales y contradictorios. La incorporación de candidatos Analytics queda como propuesta separada.

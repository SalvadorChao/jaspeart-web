# Fase 2B · Paso 1 · Perfil del catálogo

Caracterización para las siguientes sesiones de diseño PIM. Fecha: **2026-12-09**, Europe/Madrid. Estado: evidencias y preguntas; ninguna decisión de esquema físico. Documento principal: [02-representative-cases.md](02-representative-cases.md). Contraste: [03-modeling-challenges.md](03-modeling-challenges.md).

## 1. Población y método

**HECHO VERIFICADO:** PostgreSQL local `jaspeart_ecommerce`, snapshot consistente `2026-12-09T18:51:14.758094+01:00`: **907 Product**, 907 códigos distintos, 776 APPROVED, 131 PROVISIONAL, 867 READY, 40 BLOCKED y **0 publicados**. Desviación respecto al encargo: **0**. Ningún filtro de precio, aprobación o calidad ha reducido la población. La calidad del precio no condiciona este discovery.

La sesión abrió `default_transaction_read_only=on` y `BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY`; `transaction_read_only=on` fue consultado y verificado. Se leyeron Product, Brand, Family, Subfamily y el recuento de ProductImage; se terminó con ROLLBACK. La consulta PostgreSQL no extrajo importes, stock ni datos de ventas; tampoco se incluyen m?tricas financieras en los entregables.

Esquema de referencia: `prisma/schema.prisma` del worktree `../jaspeart-web-integrated`, rama `feat/v1-catalog-integration`, commit **1786ac3**. Product identifica el SKU ERP individual; el esquema leído carece de ProductRange. Analytics: rama `feature/pipeline-maestro-articulos`, base **200dafefae442dc6353284e0fdf7c1e2dac7d682**, con cambios locales preexistentes en WORKLOG y simulador, que se han leído como fuentes vigentes. No se ha modificado Analytics.

**Convenciones:** HECHO = valor de base o literal de fuente; HECHO DE FUENTE ANALYTICS = la fuente afirma una agrupación/atributo, sin nueva verificación de fabricante; HIPÓTESIS = clasificación o posible interpretación PIM; NO INFORMADO = fuente insuficiente; NOT_VERIFIED = no comprobado. Una propuesta histórica de Analytics no equivale a aprobación comercial ni a una agrupación PIM.

## 2. Fuentes y trazabilidad

Fuentes locales prioritarias, sin navegación externa ni nuevas consultas a fabricantes:

| Fuente local Analytics | SHA-256 |
| --- | --- |
| bi/ad_hoc/ecommerce_completitud/matriz_completitud_catalogo.xlsx | 10068ad06a4bcb201097ed8312f6bb5c37335409b820921d6bcdbdb83be1b2ec |
| bi/ad_hoc/ecommerce_completitud/informes/revision_comercial_wave02.html | e3bc6d19e13e0324b7386a053e391bcc697451b5d07d1e3ae5152d15c1a3695d |
| bi/ad_hoc/wave2/coherence/06_gamas_comerciales.csv | 8aa1a4dc458f84235bdf86a8e872b986242a82b73457e3f51fa105179127a03d |
| bi/ad_hoc/wave2/coherence/07_relaciones_comerciales.csv | fac290a5618c77e3f5bbe48d3d0ffdbf5f7d54b2b442ad0d1c552154e25a75e0 |
| bi/ad_hoc/wave2/coherence/08_candidatos_integrados.csv | c50adb46a75f03160869e5e2fd40185caef07d6589ab5548266e59967a42c95f |
| bi/ad_hoc/wave2/coherence/09_contexto_wave1.csv | f91fc2646086a7592742507bbfd624fa06756b7db38b4fa8ed2f5f0afd6e193b |


La matriz tiene 826 filas de «Gamas seleccionables». No son 826 gamas presentes ni todas seleccionables: el simulador indica 789 activables. Su JSON incrustado identifica `W2-SIM-10068ad06a4b` y referencia el SHA-256 real del Excel, coincidente. Se contrastaron los pares `(gama_id, prod_cod)` entre «Gama SKU» y el JSON del HTML. Las descripciones ERP de los 907 códigos coinciden exactamente entre PostgreSQL y esa hoja.

La hoja «Gama SKU» relaciona **cada uno de los 907 códigos con exactamente una agrupación vigente de matriz**, sin huérfanos; son **69 agrupaciones representadas**. Los CSV históricos de coherence añaden vínculos por código con **14 gamas históricas para 780 SKU**; 127 no tienen vínculo con una gama definida en `06_gamas_comerciales.csv`. La paleta desechable `8712079504007` figura como candidato independiente, con `gama_id` vacío: no se le ha inventado un grupo histórico. Ninguna relación histórica añade SKU al universo de trabajo.

Además se consultaron `10_resumen_coherencia.md`, «Tallas pinceles», «Alternativa Van Gogh», «Auditoría de cierre», «Gama necesidad» y las entradas recientes de WORKLOG de ambos repositorios. Las URLs de fabricantes contenidas en estas fuentes no se han abierto; sus afirmaciones se atribuyen a Analytics.

## 3. Aprobación, calidad y relaciones

| Aprobación comercial | READY | BLOCKED | Total |
| --- | --- | --- | --- |
| APPROVED | 775 | 1 | 776 |
| PROVISIONAL | 92 | 39 | 131 |
| Total | 867 | 40 | 907 |


`quality_reason`: READY 867; PRICE_WEB_MISSING 39; PVP_INVALID 1. No se equiparan estos estados con completitud técnica o editorial. Brand, Family y Subfamily informadas en los 907; tamaño y formato nulos en los mismos **150**. **0 ProductImage** vinculadas en este snapshot. Esto no demuestra ausencia de imágenes en ERP o Analytics.

**90 códigos empiezan por cero**. Se conservaron como texto exacto, sin recortar, completar, normalizar ni convertir a números. Tampoco se fusionaron códigos con descripciones o referencias de fabricante coincidentes.

## 4. Distribuciones objetivas

### Marca ERP

| Marca ERP | SKU |
| --- | --- |
| VAN GOGH | 384 |
| AMSTERDAM | 309 |
| WINSOR AND NEWTON | 125 |
| FABRIANO | 21 |
| TITAN ARTS | 20 |
| FABER-CASTELL | 12 |
| TALENS | 10 |
| POSCA | 9 |
| SAKURA | 6 |
| BAOHONG | 6 |
| RAW ART MATERIALS | 4 |
| ESCODA | 1 |


La marca ERP se conserva incluso cuando Analytics identifica otra marca comercial: los 11 pinceles 296 siguen contando bajo AMSTERDAM. El dato de marca no decide por sí solo la pertenencia a los casos.

### Familia ERP

| Código exacto | Familia | SKU |
| --- | --- | --- |
| 1 | OLEO | 315 |
| 2 | ACRILICO | 297 |
| 3 | ACUARELA GOUACHE | 151 |
| 8 | PINCELES | 33 |
| 10 | PAPEL Y BLOCS | 31 |
| 6 | MAT AUX DE PINTURA (MEDIOS) | 27 |
| 21 | ROTULADORES | 25 |
| 15 | ACCESORIOS | 11 |
| 9 | LAPIZ - TECNICA SECA | 10 |
| 11 | BASTIDORES Y ROLLOS DE TELA | 7 |


### Subfamilia ERP, desglosada por familia

Los códigos se muestran como texto y se cuenta el par de clasificación vigente; no se supone que una subfamilia determine la futura taxonomía web.

| Familia (código) | Subfamilia (código exacto) | Subfamilia | SKU |
| --- | --- | --- | --- |
| 1 | 0050 | OLEO | 314 |
| 1 | 0055 | ESTUCHES OLEO | 1 |
| 10 | 0120 | PAPEL ESBOZO | 5 |
| 10 | 0121 | PAPEL DIBUJO | 6 |
| 10 | 0122 | PAPEL ACUARELA | 9 |
| 10 | 0123 | PAPEL ILUSTRACION | 4 |
| 10 | 0128 | PAPEL MIX MEDIA | 3 |
| 10 | 0130 | PAPEL OLEO Y ACRILICO | 4 |
| 11 | 0026 | TABLILLAS | 7 |
| 15 | 0091 | ACCESORIOS OLEO Y ACRILICO | 8 |
| 15 | 0092 | ACCESORIOS ACUARELA Y GOUACHE | 1 |
| 15 | 0401 | ACCESORIOS LAPIZ Y TECNICA SEC | 1 |
| 15 | 9999 | ARTICULOS VARIOS | 1 |
| 2 | 0026 | TABLILLAS | 15 |
| 2 | 0061 | ACRILICO | 268 |
| 2 | 0065 | ACRILICO ESTUCHES | 2 |
| 2 | 9999 | ARTICULOS VARIOS | 12 |
| 21 | 0079 | ESTUCHES ROTULADORES | 2 |
| 21 | 0082 | ROTULADORES ILUSTRACION | 13 |
| 21 | 0083 | ROTULADORES SAKURA | 1 |
| 21 | 0084 | ROTULADORES ACRÍLICOS Y OLEO | 8 |
| 21 | 9999 | ARTICULOS VARIOS | 1 |
| 3 | 0070 | ACUARELA EN GODET | 72 |
| 3 | 0071 | ACUARELA EN TUBO | 77 |
| 3 | 0077 | CAJAS ACUARELA Y GOUACHE | 2 |
| 6 | 0088 | AUXILIARES ACUARELA Y GOUACHE | 5 |
| 6 | 0089 | AUXILIARES OLEO Y ACRILICO | 22 |
| 8 | 0155 | PINCELES ACUARELA VAN GOGH | 7 |
| 8 | 0164 | PINCELES OLEO ACRIL PACKS | 3 |
| 8 | 0166 | PINCELES OYA VAN GOGH | 23 |
| 9 | 0003 | CAJAS DE LAPICES | 1 |
| 9 | 0005 | GRAFITO | 1 |
| 9 | 9999 | ARTICULOS VARIOS | 8 |


### Tamaño y formato estructurados

| size_code exacto | format exacto | SKU |
| --- | --- | --- |
| 0020 | 20 ML | 167 |
| NULL | NULL | 150 |
| 0120 | 120 ML | 102 |
| 0200 | 200 ML | 100 |
| 0010 | 10 ML | 77 |
| 0001 | 1/2 GODET | 72 |
| 0060 | 60 ML | 66 |
| 0039 | 37 ML | 61 |
| 0500 | 500 ML | 59 |
| 0040 | 40 ML | 22 |
| 0075 | 75 ML | 10 |
| 0100 | 100 ML | 9 |
| 1000 | 1 LITRO | 5 |
| 0250 | 250 ML | 5 |
| 0150 | 150 ML | 1 |
| 0400 | 400 ML | 1 |


`size_code=0039` corresponde literalmente a `37 ML`; se conserva esa correspondencia y no se deriva la capacidad del código. Los 72 `0001` son medios godets, no 1 ml. NULL no significa que la descripción carezca de medidas: C05 contiene A3/A4/A5, gramajes y hojas en texto; C06 contiene tallas. En C01, `8712079159139` dice «1 LITRO» aunque ambos campos estructurados sean NULL. Los volúmenes dentro de sets describen componentes y no se suman ni se convierten en el formato del SKU.

## 5. Patrones de descripción y tipologías preliminares

| Patrón observado | Evidencia | Posible dimensión; cautela |
| --- | --- | --- |
| Pintura + serie + capacidad + color + número | C01, C02 | Color y volumen; abreviaturas y números contradictorios |
| VGnnn + 1/2 GODET + color | C03 | Presentación y referencia cromática de la misma serie |
| Modelo PC-3M + nombre de color | C04 | Modelo y color; el modelo no describe por sí solo la geometría de punta |
| 1264 + uso + A5/A4/A3 + nG + nH | C05 | Papel, gramaje, dimensiones, hojas; G como g/m² procede de Analytics |
| SERIE / S. / TIPO + número + Nº / NO. | C06 | Serie, forma y talla; 0/2 requiere interpretación |
| Función + acabado + referencia + capacidad | C07 | Distinguir fórmula, función, acabado y volumen |
| ESPATULA TITAN + 23xx | C08 | Número de modelo; no prueba forma o dimensiones |
| SET / ESTUCHE / BOX / cantidades compuestas | Varios casos | Presentación compuesta; componentes no siempre identificados |


**HIPÓTESIS DE CLASIFICACIÓN FUNCIONAL**, basada en pertenencias de matriz por código, sin sustituir familias ni crear atributos:

| Tipología preliminar (incluye sus sets) | SKU |
| --- | --- |
| Pintura acrílica Amsterdam Standard | 270 |
| Pintura al óleo Van Gogh / Winton | 315 |
| Acuarela Van Gogh | 151 |
| Rotuladores de pintura e ilustración / perfiladores | 25 |
| Papel Fabriano y Baohong | 27 |
| Pinceles de las agrupaciones Van Gogh | 44 |
| Auxiliares de pintura, acabado y mantenimiento | 27 |
| Herramientas y accesorios | 12 |
| Lápices y sets de técnica seca | 10 |
| Soportes: tablillas y canvas pad | 26 |
| Total | 907 |


Presentaciones identificables: **15 SKU** pertenecen a agrupaciones de sets/estuches o al set de difuminos. De ellos, 14 incluyen un marcador literal `SET|SETS|ESTUCHE|POCKET|PACK|BOX|CAJA` en la descripción; el restante es `884955070673`, «W&N PROMARKER 12+1 MANGA FANTASY», con agrupación mixta de Analytics. El complemento de 892 SKU no se declara automáticamente «unidad individual confirmada». Hay tubos, botes, medios godets, blocs, herramientas y auxiliares con envase por confirmar. Un bloc de 30 hojas no es un set de 30 productos.

Ambigüedades prioritarias: marca/familia ERP frente a identificación comercial; descripciones truncadas; códigos de color repetidos con nombres distintos; referencia de fabricante reutilizada en Winton; 100 ML ERP frente a 100 g comercial en jabón Escoda; orientación y encuadernación parcial del papel; componentes de estuches sin lista exacta. Detalle y códigos en C01–C08.

## 6. Agrupaciones Analytics presentes

Esta lista es evidencia del método de selección comercial. No fija entidades, padres, variantes ni número de fichas de compra web.

| gama_id vigente en matriz | Nombre comercial Analytics | SKU actuales |
| --- | --- | --- |
| G-ACABADO-Y-MANTENIMIENTO-AMSTERDAM-BARNIZ-ACRILICO-FINAL-FRASCO-75-ML | Amsterdam · Barniz acrílico final · Frasco 75 ml | 4 |
| G-ACABADO-Y-MANTENIMIENTO-AMSTERDAM-LIMPIADOR-DE-PINCELES-FRASCO-75-ML | Amsterdam · Limpiador de pinceles · Frasco 75 ml | 1 |
| G-ACABADO-Y-MANTENIMIENTO-ESCODA-JABON-ACONDICIONADOR-CREMA-100-G-COMERCIAL | Escoda · Jabón acondicionador · Crema · 100 g comercial | 1 |
| G-ACABADO-Y-MANTENIMIENTO-TALENS-PROTECTOR-DE-ACUARELA-Y-GOUACHE-FRASCO-150-ML | Talens · Protector de acuarela y gouache · Frasco 150 ml | 1 |
| G-ACABADO-Y-MANTENIMIENTO-TALENS-PROTECTOR-DE-ACUARELA-Y-GOUACHE-FRASCO-400-ML | Talens · Protector de acuarela y gouache · Frasco 400 ml | 1 |
| G-ACRILICO-COLOR-AMSTERDAM-STANDARD-SERIES-BOTE-1000-ML | Amsterdam · Standard Series · Bote 1000 ml | 6 |
| G-ACRILICO-COLOR-AMSTERDAM-STANDARD-SERIES-BOTE-500-ML | Amsterdam · Standard Series · Bote 500 ml | 59 |
| G-ACRILICO-COLOR-AMSTERDAM-STANDARD-SERIES-SETS-DE-COLOR | Amsterdam · Standard Series · Sets de color | 2 |
| G-ACRILICO-COLOR-AMSTERDAM-STANDARD-SERIES-TUBO-120-ML | Amsterdam · Standard Series · Tubo 120 ml | 102 |
| G-ACRILICO-COLOR-AMSTERDAM-STANDARD-SERIES-TUBO-20-ML | Amsterdam · Standard Series · Tubo 20 ml | 101 |
| G-ACUARELA-COLOR-VAN-GOGH-VAN-GOGH-1-2-GODET | Van Gogh · Van Gogh · ½ godet | 72 |
| G-ACUARELA-COLOR-VAN-GOGH-VAN-GOGH-SETS-DE-GODETS-Y-MIXTOS | Van Gogh · Van Gogh · Sets de godets y mixtos | 1 |
| G-ACUARELA-COLOR-VAN-GOGH-VAN-GOGH-SETS-DE-TUBOS | Van Gogh · Van Gogh · Sets de tubos | 1 |
| G-ACUARELA-COLOR-VAN-GOGH-VAN-GOGH-TUBO-10-ML | Van Gogh · Van Gogh · Tubo 10 ml | 77 |
| G-DIBUJO-FABER-CASTELL-ALBRECHT-DURER-LAPIZ-DE-COLOR-ACUARELABLE | Faber-Castell · Albrecht Dürer · Lápiz de color acuarelable | 1 |
| G-DIBUJO-FABER-CASTELL-CASTELL-9000-DUREZAS-Y-ESTUCHES-DE-GRAFITO | Faber-Castell · Castell 9000 · Durezas y estuches de grafito | 8 |
| G-DIBUJO-FABER-CASTELL-POLYCHROMOS-LAPIZ-DE-COLOR-PERMANENTE | Faber-Castell · Polychromos · Lápiz de color permanente | 1 |
| G-HERRAMIENTAS-Y-AUXILIARES-FABER-CASTELL-DUST-FREE-BORRADO-DE-GRAFITO | Faber-Castell · Dust Free · Borrado de grafito | 1 |
| G-HERRAMIENTAS-Y-AUXILIARES-FABER-CASTELL-GRIP-TRIO-CON-DEPOSITO | Faber-Castell · GRIP Trio · Con depósito | 1 |
| G-HERRAMIENTAS-Y-AUXILIARES-TALENS-DIFUMINOS-992900-PAPEL-PRENSADO-GROSORES | Talens · Difuminos 992900 · Papel prensado · grosores | 1 |
| G-HERRAMIENTAS-Y-AUXILIARES-TALENS-PALETA-LAVABLE-90612548-POCILLOS-DE-PLASTICO | Talens · Paleta lavable 90612548 · Pocillos de plástico | 1 |
| G-HERRAMIENTAS-Y-AUXILIARES-TALENS-POCILLOS-PARA-MEDIOS-METALICO-CON-TAPA | Talens · Pocillos para medios · Metálico con tapa | 1 |
| G-HERRAMIENTAS-Y-AUXILIARES-TITAN-ARTS-ESPATULAS-23XX-MEZCLA-Y-APLICACION | Titan Arts · Espátulas 23xx · Mezcla y aplicación | 6 |
| G-HERRAMIENTAS-Y-AUXILIARES-TITAN-ARTS-PALETA-DE-PAPEL-DESECHABLE-PAPEL-DESPRENDIBLE | Titan Arts · Paleta de papel desechable · Papel desprendible | 1 |
| G-MEDIOS-Y-PREPARACION-AMSTERDAM-GESSO-1001-BLANCO-FRASCO-250-ML | Amsterdam · Gesso 1001 blanco · Frasco 250 ml | 1 |
| G-MEDIOS-Y-PREPARACION-AMSTERDAM-MEDIO-DE-VELADURA-FRASCO-75-ML | Amsterdam · Medio de veladura · Frasco 75 ml | 2 |
| G-MEDIOS-Y-PREPARACION-AMSTERDAM-MEDIOS-ACRILICOS-FLUIDOS-FRASCO-75-ML | Amsterdam · Medios acrílicos fluidos · Frasco 75 ml | 2 |
| G-MEDIOS-Y-PREPARACION-AMSTERDAM-RETARDADOR-ACRILICO-FRASCO-75-ML | Amsterdam · Retardador acrílico · Frasco 75 ml | 1 |
| G-MEDIOS-Y-PREPARACION-TITAN-ARTS-ACEITE-DE-LINAZA-FRASCO-100-ML | Titan Arts · Aceite de linaza · Frasco 100 ml | 1 |
| G-MEDIOS-Y-PREPARACION-TITAN-ARTS-ACEITE-DE-LINAZA-FRASCO-250-ML | Titan Arts · Aceite de linaza · Frasco 250 ml | 1 |
| G-MEDIOS-Y-PREPARACION-TITAN-ARTS-ACEITE-DE-PINTURA-FRASCO-100-ML | Titan Arts · Aceite de pintura · Frasco 100 ml | 1 |
| G-MEDIOS-Y-PREPARACION-TITAN-ARTS-DILUYENTE-INODORO-FRASCO-100-ML | Titan Arts · Diluyente inodoro · Frasco 100 ml | 1 |
| G-MEDIOS-Y-PREPARACION-TITAN-ARTS-DILUYENTE-INODORO-FRASCO-250-ML | Titan Arts · Diluyente inodoro · Frasco 250 ml | 1 |
| G-MEDIOS-Y-PREPARACION-TITAN-ARTS-DISOLVENTES-PARA-OLEO-FRASCO-100-ML | Titan Arts · Disolventes para óleo · Frasco 100 ml | 1 |
| G-MEDIOS-Y-PREPARACION-TITAN-ARTS-DISOLVENTES-PARA-OLEO-FRASCO-250-ML | Titan Arts · Disolventes para óleo · Frasco 250 ml | 1 |
| G-MEDIOS-Y-PREPARACION-TITAN-ARTS-GOMA-ARABIGA-FRASCO-100-ML | Titan Arts · Goma arábiga · Frasco 100 ml | 1 |
| G-MEDIOS-Y-PREPARACION-TITAN-ARTS-LIQUIDO-ENMASCARADOR-FRASCO-100-ML | Titan Arts · Líquido enmascarador · Frasco 100 ml | 1 |
| G-MEDIOS-Y-PREPARACION-TITAN-ARTS-MEDIOS-ACRILICOS-FLUIDOS-FRASCO-100-ML | Titan Arts · Medio para óleo · Frasco 100 ml | 1 |
| G-MEDIOS-Y-PREPARACION-TITAN-ARTS-MEDIOS-ACRILICOS-FLUIDOS-FRASCO-250-ML | Titan Arts · Medio para óleo · Frasco 250 ml | 1 |
| G-MEDIOS-Y-PREPARACION-TITAN-ARTS-TREMENTINA-FRASCO-100-ML | Titan Arts · Trementina · Frasco 100 ml | 1 |
| G-MEDIOS-Y-PREPARACION-TITAN-ARTS-TREMENTINA-FRASCO-250-ML | Titan Arts · Trementina · Frasco 250 ml | 1 |
| G-OLEO-COLOR-VAN-GOGH-VAN-GOGH-SETS-DE-TUBOS | Van Gogh · Van Gogh · Sets de tubos | 1 |
| G-OLEO-COLOR-VAN-GOGH-VAN-GOGH-TUBO-20-ML | Van Gogh · Van Gogh · Tubo 20 ml | 66 |
| G-OLEO-COLOR-VAN-GOGH-VAN-GOGH-TUBO-200-ML | Van Gogh · Van Gogh · Tubo 200 ml | 46 |
| G-OLEO-COLOR-VAN-GOGH-VAN-GOGH-TUBO-40-ML | Van Gogh · Van Gogh · Tubo 40 ml | 21 |
| G-OLEO-COLOR-VAN-GOGH-VAN-GOGH-TUBO-60-ML | Van Gogh · Van Gogh · Tubo 60 ml | 66 |
| G-OLEO-COLOR-WINSOR-AND-NEWTON-WINTON-TUBO-200-ML | Winsor And Newton · Winton · Tubo 200 ml | 54 |
| G-OLEO-COLOR-WINSOR-AND-NEWTON-WINTON-TUBO-37-ML | Winsor And Newton · Winton · Tubo 37 ml | 61 |
| G-PAPEL-Y-BLOCS-BAOHONG-MASTERS-ACUARELA-BLOCS-300-G-M2-GRANO-FINO | Baohong · Masters’ · Acuarela · Blocs · 300 g/m² · grano fino | 3 |
| G-PAPEL-Y-BLOCS-BAOHONG-MASTERS-ACUARELA-BLOCS-300-G-M2-GRANO-GRUESO | Baohong · Masters’ · Acuarela · Blocs · 300 g/m² · grano grueso | 3 |
| G-PAPEL-Y-BLOCS-FABRIANO-1264-ACUARELA-ACUARELA-BLOCS-300-G-M2 | Fabriano · 1264 Acuarela · Acuarela · Blocs · 300 g/m² | 3 |
| G-PAPEL-Y-BLOCS-FABRIANO-1264-BRISTOL-BRISTOL-BLOCS-200-G-M2 | Fabriano · 1264 Bristol · Bristol · Blocs · 200 g/m² | 2 |
| G-PAPEL-Y-BLOCS-FABRIANO-1264-DRAWING-BLACK-DIBUJO-NEGRO-BLOCS-200-G-M2 | Fabriano · 1264 Drawing Black · Dibujo negro · Blocs · 200 g/m² | 3 |
| G-PAPEL-Y-BLOCS-FABRIANO-1264-DRAWING-DIBUJO-BLOCS-180-G-M2 | Fabriano · 1264 Drawing · Dibujo · Blocs · 180 g/m² | 3 |
| G-PAPEL-Y-BLOCS-FABRIANO-1264-ESBOZO-ESBOZO-BLOCS-90-G-M2 | Fabriano · 1264 Esbozo · Esbozo · Blocs · 90 g/m² | 5 |
| G-PAPEL-Y-BLOCS-FABRIANO-1264-MARKER-ILUSTRACION-BLOCS-70-G-M2 | Fabriano · 1264 Marker · Ilustración · Blocs · 70 g/m² | 2 |
| G-PAPEL-Y-BLOCS-FABRIANO-1264-MIX-MEDIA-TECNICA-MIXTA-BLOCS-300-G-M2 | Fabriano · 1264 Mix Media · Técnica mixta · Blocs · 300 g/m² | 3 |
| G-PERFILADORES-SAKURA-PIGMA-MICRON-TINTA-PIGMENTADA-CALIBRES | Sakura · Pigma Micron · Tinta pigmentada · calibres | 6 |
| G-PINCELES-VAN-GOGH-191-194-195-SETS-DE-ACUARELA | Van Gogh · 191/194/195 · Sets de acuarela | 1 |
| G-PINCELES-VAN-GOGH-191-REDONDO-EN-PUNTA-SINTETICA-TORAY | Van Gogh · 191 · Redondo en punta · sintética Toray | 5 |
| G-PINCELES-VAN-GOGH-194-PLANO-PARA-AGUADAS-SINTETICA-TORAY | Van Gogh · 194 · Plano para aguadas · sintética Toray | 2 |
| G-PINCELES-VAN-GOGH-294-295-296-SETS-DE-MANGO-LARGO | Van Gogh · 294/295/296 · Sets de mango largo | 2 |
| G-PINCELES-VAN-GOGH-294-PLANO-SINTETICA-DORADA | Van Gogh · 294 · Plano · sintética dorada | 11 |
| G-PINCELES-VAN-GOGH-295-REDONDO-SINTETICA-DORADA | Van Gogh · 295 · Redondo · sintética dorada | 12 |
| G-PINCELES-VAN-GOGH-296-LENGUA-DE-GATO-SINTETICA-DORADA | Van Gogh · 296 · Lengua de gato · sintética dorada | 11 |
| G-ROTULADORES-DE-ILUSTRACION-WINSOR-AND-NEWTON-PROMARKER-ALCOHOL-FINA-Y-BISEL | Winsor And Newton · Promarker · Alcohol · fina y bisel | 10 |
| G-ROTULADORES-DE-PINTURA-POSCA-PC-3M-PUNTA-PC-3M | Posca · PC-3M · Punta PC-3M | 9 |
| G-SOPORTES-ACRILICO-Y-OLEO-RAW-ART-MATERIALS-CANVAS-PAD-BLOC-DE-TELA-560-G-M2 | Raw Art Materials · Canvas Pad · Bloc de tela · 560 g/m² | 4 |
| G-SOPORTES-ACRILICO-Y-OLEO-TALENS-TABLILLAS-ENTELADAS-9321-RIGIDAS-TAMANOS | Talens · Tablillas enteladas 9321 · Rígidas · tamaños | 22 |


## 7. Banco de casos y contrato del CSV

| Caso | SKU | APPROVED | PROVISIONAL | READY | BLOCKED |
| --- | --- | --- | --- | --- | --- |
| C01 | 270 | 268 | 2 | 270 | 0 |
| C02 | 315 | 314 | 1 | 315 | 0 |
| C03 | 151 | 149 | 2 | 150 | 1 |
| C04 | 9 | 0 | 9 | 9 | 0 |
| C05 | 21 | 21 | 0 | 21 | 0 |
| C06 | 44 | 0 | 44 | 33 | 11 |
| C07 | 27 | 24 | 3 | 26 | 1 |
| C08 | 12 | 0 | 12 | 5 | 7 |


Unión de casos: **849 SKU únicos**, sin solapes entre C01–C08 en esta versión. Los **58 restantes** son 22 tablillas, 4 canvas pad, 6 Baohong, 10 lápices/sets y 16 Promarker/Pigma; están incluidos en las distribuciones globales. La amplitud de las series de pintura explica que el CSV contenga 849 referencias; no es una muestra estadística ni una exportación de las 907 filas completas.

`representative-skus.csv`: UTF-8, coma, todos los campos entre comillas, una fila por `(case_id, erp_code)`, orden de caso y código. Los 17 campos son los pedidos. `erp_code`, códigos de familia/subfamilia y tamaño se importan **como texto**; abrir un CSV por doble clic en Excel puede convertirlos pese a las comillas: usar Importar texto/CSV y asignar tipo texto. No se añaden apóstrofos ni fórmulas que alteren el código.

`analytics_group_id` y `analytics_group_name` son **arrays JSON paralelos** dentro de la celda CSV. Primer elemento: agrupación vigente de matriz. Elementos restantes, ordenados por ID: grupos históricos de coherence con vínculo explícito por código. No se ha elegido arbitrariamente un único grupo entre fuentes. **752 filas tienen dos grupos (uno por cada fuente); 97 tienen solo el de matriz**. Los namespaces históricos y vigentes se distinguen en `notes`; no se mezclan las métricas de selección. La cardinalidad potencial no se limita a uno; si aparecieran solapes entre casos se repetiría el SKU por caso y el global se calcularía con `DISTINCT erp_code`.

`proposed_product_type` y `proposed_presentation` siempre llevan `HIPOTESIS:`. Las notas aportan fila exacta de «Gama SKU», fuente histórica cuando existe, referencia de fabricante, token cromático textual cuando procede y advertencias. Los campos Brand/Family/Subfamily/format/size/status provienen de PostgreSQL, sin sobreescribirlos con Analytics. Vacío en campos estructurados significa NULL, no «no aplicable». Sin precios, finanzas, credenciales ni datos de clientes.

## 8. Reproducción y validaciones

Consulta de población y estados (ejecutar con conexión configurada fuera del repositorio):

```sql
BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;
SELECT current_database(), current_setting('transaction_read_only');
SELECT count(*) AS productos, count(DISTINCT erp_code) AS codigos,
       count(*) FILTER (WHERE is_published) AS publicados
FROM product;
SELECT commercial_status, catalog_status, count(*)
FROM product GROUP BY 1, 2 ORDER BY 1, 2;
SELECT p.erp_code, p.erp_name, b.name AS brand,
       f.source_family_id AS family_code, f.name AS family_name,
       s.source_subfamily_id AS subfamily_code, s.name AS subfamily_name,
       p.size_code, p.format, p.commercial_status::text,
       p.catalog_status::text
FROM product p
LEFT JOIN brand b ON b.id = p.brand_id
LEFT JOIN family f ON f.id = p.family_id
LEFT JOIN subfamily s ON s.id = p.subfamily_id
ORDER BY p.erp_code;
ROLLBACK;
```

Reglas exactas de pertenencia aplicadas al `gama_id` de la hoja «Gama SKU» (cabecera fila 5; datos desde fila 6), **después** del inner join de `prod_cod == Product.erp_code`, sin conversión ni normalización:

| Caso | Regla de ID de matriz |
| --- | --- |
| C01 | contiene ACRILICO-COLOR-AMSTERDAM-STANDARD-SERIES |
| C02 | empieza G-OLEO-COLOR- y contiene VAN-GOGH o WINTON |
| C03 | empieza G-ACUARELA-COLOR-VAN-GOGH |
| C04 | contiene ROTULADORES-DE-PINTURA-POSCA |
| C05 | contiene PAPEL-Y-BLOCS-FABRIANO-1264 |
| C06 | contiene PINCELES-VAN-GOGH (incluye serie 296 con marca ERP Amsterdam) |
| C07 | empieza G-MEDIOS-Y-PREPARACION- o G-ACABADO-Y-MANTENIMIENTO- |
| C08 | empieza G-HERRAMIENTAS-Y-AUXILIARES- |


Comprobación independiente de recuentos y cardinalidad del dataset (Python estándar, desde este directorio):

```python
import csv, json
from collections import Counter
from pathlib import Path
with Path('representative-skus.csv').open(encoding='utf-8', newline='') as f:
    rows = list(csv.DictReader(f))
assert len(rows) == len({(r['case_id'], r['erp_code']) for r in rows}) == 849
assert len({r['erp_code'] for r in rows}) == 849
for case in sorted({r['case_id'] for r in rows}):
    part = [r for r in rows if r['case_id'] == case]
    print(case, len(part), Counter(r['commercial_status'] for r in part),
          Counter(r['catalog_status'] for r in part))
for r in rows:
    ids, names = json.loads(r['analytics_group_id']), json.loads(r['analytics_group_name'])
    assert len(ids) == len(names) == len(set(ids))
    assert r['proposed_product_type'].startswith('HIPOTESIS:')
    assert r['proposed_presentation'].startswith('HIPOTESIS:')
```

Las matrices C01/C02/C03 se reproducen tomando solo SKU individuales, leyendo el token de tres dígitos al final de `erp_name`, o `VGnnn` si no existe el primero. Se agrupan por `(caso, marca, token)` y por volumen **literal de descripción**; en godets se usa el `format` estructurado. Se cuentan filas, incluidos los valores 2 cuando hay colisiones. Nunca se genera el producto cartesiano de colores y capacidades. Las filas sin token se contabilizan aparte; una referencia de fabricante no se descodifica para completar colores.

Una segunda lectura PostgreSQL READ ONLY al cerrar el trabajo devolvió exactamente las mismas filas y campos seleccionados que el snapshot inicial.

Validaciones ejecutadas: conteo y estados exactos del snapshot; unicidad de código; códigos de texto y ceros iniciales; correspondencia de los 907 códigos y descripciones con matriz; igualdad de pares matriz/HTML; concordancia del hash del Excel con el HTML; pertenencia exacta de los 849 SKU y todos los ejemplos internos; preservación campo a campo de los datos estructurados exportados; alineación de arrays y recuentos por caso; distinción de contexto externo; sumas de distribuciones y matrices. Las huellas de fuentes fijan el corte reproducible. Una futura variación de la base o de la matriz requiere un nuevo snapshot, sin reinterpretar este informe como estado vivo.

## 9. Límites

No se ha comprobado stock actual, vigencia de fabricante, composición exacta de estuches, pigmentos, resistencia a la luz, opacidad ni equivalencia de códigos. Las técnicas de «Gama necesidad» expresan aporte o compatibilidad potencial según Analytics; no certifican que todos los SKU sirvan para todas ellas. Los documentos históricos de coherence cubren un universo más amplio y anterior; sus candidatos ausentes se usan solo como contraste. No hay imágenes cargadas para validar visualmente formatos, formas o envases. No se realizaron nuevas auditorías de integración, sincronizaciones, migraciones, enriquecimiento editorial, cambios frontend, commit ni push.

### Recuento independiente desde PostgreSQL y Excel

Desde `docs/product/pim/discovery/`, con `ECOMMERCE_DATABASE_URL` configurada fuera del repositorio y Python con psycopg/openpyxl disponibles. Este fragmento solo lee; permite contrastar los casos contra las fuentes, además de volver a contar el CSV:

```python
import os, csv
from pathlib import Path
from collections import Counter
import openpyxl, psycopg
from psycopg.rows import dict_row

discovery = Path.cwd()
web = discovery.parents[3]
source = web.parent / 'jaspeart-analytics/bi/ad_hoc/ecommerce_completitud/matriz_completitud_catalogo.xlsx'
def cases(g):
    rules = {
        'C01': 'ACRILICO-COLOR-AMSTERDAM-STANDARD-SERIES' in g,
        'C02': g.startswith('G-OLEO-COLOR-') and ('VAN-GOGH' in g or 'WINTON' in g),
        'C03': g.startswith('G-ACUARELA-COLOR-VAN-GOGH'),
        'C04': 'ROTULADORES-DE-PINTURA-POSCA' in g,
        'C05': 'PAPEL-Y-BLOCS-FABRIANO-1264' in g,
        'C06': 'PINCELES-VAN-GOGH' in g,
        'C07': g.startswith(('G-MEDIOS-Y-PREPARACION-', 'G-ACABADO-Y-MANTENIMIENTO-')),
        'C08': g.startswith('G-HERRAMIENTAS-Y-AUXILIARES-'),
    }
    return [case for case, include in rules.items() if include]
with psycopg.connect(os.environ['ECOMMERCE_DATABASE_URL'],
                     options='-c default_transaction_read_only=on', row_factory=dict_row) as conn:
    conn.execute('BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY')
    assert conn.execute("SELECT current_setting('transaction_read_only') ro").fetchone()['ro'] == 'on'
    current = {r['erp_code']: r for r in conn.execute(
        'SELECT erp_code, commercial_status::text, catalog_status::text FROM product')}
    conn.rollback()
workbook = openpyxl.load_workbook(source, read_only=True, data_only=True)
links = set()
for row in workbook['Gama SKU'].iter_rows(min_row=6, values_only=True):
    group, code = row[:2]
    if group and code in current:
        assert isinstance(code, str)
        for case in cases(group):
            links.add((case, code))
with (discovery / 'representative-skus.csv').open(encoding='utf-8', newline='') as f:
    exported = list(csv.DictReader(f))
assert links == {(r['case_id'], r['erp_code']) for r in exported}
assert len(current) == 907
for case in sorted({c for c, code in links}):
    products = [current[code] for c, code in links if c == case]
    print(case, len(products), Counter(p['commercial_status'] for p in products),
          Counter(p['catalog_status'] for p in products))
```

Si la población, la matriz o las huellas han cambiado, una aserción fallida indica que hay que caracterizar otro corte; no autoriza a completar combinaciones o a modificar automáticamente este banco.

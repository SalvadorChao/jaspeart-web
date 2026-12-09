# Fase 2B · Banco permanente de casos C01–C08

**Corte: 2026-12-09**, snapshot PostgreSQL de las 18:51:14 Europe/Madrid. Universo: 907 Product. Este dossier estudia **849 SKU reales**, incluidos PROVISIONAL y BLOCKED. La regla de selección por ID de matriz, las fuentes con huellas, la consulta SQL y el contrato del CSV están en [01-catalog-profile.md](01-catalog-profile.md). Dataset: [representative-skus.csv](representative-skus.csv). Preguntas transversales: [03-modeling-challenges.md](03-modeling-challenges.md).

**Lectura de evidencias:** los códigos y las descripciones de las tablas de ejemplos son exactos de Ecommerce. La referencia de fabricante y los nombres comerciales de las agrupaciones provienen de Analytics, por cruce exacto de código. Las gamas de Analytics no constituyen una propuesta de entidades PIM. Toda posible dimensión o herencia es HIPÓTESIS pendiente de diseño. Un dato literal puede ser contradictorio y no se transforma en verdad técnica por aparecer en ERP. Los datos marcados **EXTERNO** no pertenecen a los 907 ni se exportan al CSV.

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

## C01 · Amsterdam Standard Series

### 1. Descripción y relevancia

Pintura acrílica individual y sets de la misma serie. Permite contrastar color × volumen × recipiente, combinaciones incompletas y contenido común con excepciones por presentación.

### 2. Población real y 3. Estados

| Caso | SKU | APPROVED | PROVISIONAL | READY | BLOCKED |
| --- | --- | --- | --- | --- | --- |
| C01 | 270 | 268 | 2 | 270 | 0 |

### 4. Gamas y agrupaciones existentes en Analytics

| ID Analytics (matriz) | Nombre comercial Analytics | SKU actuales |
| --- | --- | --- |
| G-ACRILICO-COLOR-AMSTERDAM-STANDARD-SERIES-BOTE-1000-ML | Amsterdam · Standard Series · Bote 1000 ml | 6 |
| G-ACRILICO-COLOR-AMSTERDAM-STANDARD-SERIES-BOTE-500-ML | Amsterdam · Standard Series · Bote 500 ml | 59 |
| G-ACRILICO-COLOR-AMSTERDAM-STANDARD-SERIES-SETS-DE-COLOR | Amsterdam · Standard Series · Sets de color | 2 |
| G-ACRILICO-COLOR-AMSTERDAM-STANDARD-SERIES-TUBO-120-ML | Amsterdam · Standard Series · Tubo 120 ml | 102 |
| G-ACRILICO-COLOR-AMSTERDAM-STANDARD-SERIES-TUBO-20-ML | Amsterdam · Standard Series · Tubo 20 ml | 101 |

Agrupaciones históricas complementarias, vinculadas por código y conservadas como propuestas de otra fuente:

| ID histórico coherence | Nombre en Analytics | SKU actuales vinculados |
| --- | --- | --- |
| amsterdam-acrilico | Amsterdam · acrílico Standard | 270 |

### 5. Ejemplos reales

| Código ERP exacto | Descripción ERP exacta | Ref. fabricante en matriz | Aprobación / calidad |
| --- | --- | --- | --- |
| `8712079044091` | ACRILICO AMSTERDAM 500ML BLANCO TITANIO 105 | 17721052 | APPROVED / READY |
| `8712079044367` | ACRILICO AMSTERDAM 1 LITRO BLANCO TITANIO 105 | 17711052 | APPROVED / READY |
| `8712079158088` | ACRILICO AMSTERDAM 120ML BLANCO TITANIO 105 | 17091052 | APPROVED / READY |
| `8712079342753` | ACRILICO AMSTERDAM 20ML BLANCO TITANIO 105 | 17041050 | APPROVED / READY |
| `8712079159139` | ACRILICO AMSTERDAM 1 LITRO AMARILLO NAPOLES OSCURO 223 | 17712232 | APPROVED / READY |
| `8712079395209` | ACRILICO AMSTERDAM 20ML GRIS PAYNE 708 | 17047080 | APPROVED / READY |
| `8712079533137` | ACRILICO AMSTERDAM 20ML ROJO METALICO 708 | 17048320 | APPROVED / READY |
| `8712079451158` | ACRILICO AMSTERDAM SET 6 TUBOS X 20ML | 17820500 | PROVISIONAL / READY |
| `8712079468323` | ACRÍLCIO AMSTERDAM SET PRIMARIOS 5 TUBOS X 120ML | 17791905 | PROVISIONAL / READY |

### 6. Presentaciones existentes

La matriz distingue 101 tubos de 20 ml, 102 tubos de 120 ml, 59 botes de 500 ml, 6 botes de 1000 ml y 2 sets: **268 individuales + 2 sets = 270**. «Tubo» y «bote» son identificaciones de Analytics; la descripción ERP de muchos individuales dice solo ACRILICO + capacidad. Cinco botes de litro tienen formato estructurado `1 LITRO`; el sexto (`8712079159139`) solo lo expresa en el nombre. No hay tubos de 250 ml en este caso actual, aunque aparecen en la investigación histórica.

Los sets expresan 6 × 20 ml y 5 × 120 ml. Esas cantidades no prueban la identidad de todos sus componentes ni permiten sustituirlos por una variante de volumen agregado.

### 7. Dimensiones de variante y combinaciones reales

**HIPÓTESIS:** color, capacidad, presentación y eventualmente surtido para sets, con alcance distinto. La disponibilidad no es cartesiana. Matriz resumida por **token numérico literal del color**, sin descodificar referencias de fabricante:

| 20 ml | 120 ml | 500 ml | 1000 ml | Tokens numéricos distintos |
| --- | --- | --- | --- | --- |
| 2 | 1 | 0 | 0 | 1 |
| 1 | 1 | 1 | 1 | 5 |
| 1 | 1 | 1 | 0 | 49 |
| 1 | 1 | 0 | 1 | 1 |
| 1 | 1 | 0 | 0 | 41 |
| 0 | 1 | 1 | 0 | 3 |
| 0 | 1 | 0 | 0 | 2 |

Total: 268 SKU individuales; 263 con token numérico explícito; 102 tokens distintos; 5 SKU sin token. Cada celda es un número de SKU, no una combinación generada. Un 0 significa ausencia en esta lectura textual; puede existir una referencia sin token o con conflicto.

Lectura: una fila `1 | 1 | 1 | 1` significa que esos tokens tienen un SKU en cada uno de los cuatro volúmenes. El valor 2 en 20 ml corresponde a una colisión textual y no a dos variantes cromáticas confirmadas. **263 SKU** tienen token explícito y **5 no lo tienen**. Los 102 tokens no deben presentarse como 102 colores canónicos: el token 708 está en GRIS PAYNE y ROJO METALICO, con referencias de fabricante diferentes.

Ejemplo inequívoco en las fuentes: BLANCO TITANIO 105 tiene las cuatro capacidades, con los cuatro códigos de la tabla. El token 369 aparece explícito en 20/120/1000 ml; el bote de 500 ml `8712079159559` dice MAGENTA PRIMARIO sin número. Emparejarlo con 369 es una **hipótesis por nombre y patrón de referencia**; no se ha rellenado la celda con una asociación inferida. CYAN/CIAN/AZUL CIAN del token 572 son nombres distintos que las fuentes asocian al mismo número; la normalización comercial sigue pendiente.

### 8. Atributos técnicos observables

Capacidad literal, nombre cromático y token de tres dígitos cuando existe; presentación de Analytics; número de tubos en los dos sets. Los nombres METALICO, PERLA u otros efectos, cuando están escritos, son descriptores de esos SKU, no garantías de pigmento, opacidad o resistencia. No hay carta de color estructurada ni ficha técnica verificada en esta sesión.

### 9. Información potencialmente compartida

**HIPÓTESIS:** descripción de la serie, usos, instrucciones y denominación de un color entre capacidades. Envase, fotografías, medidas logísticas y contenido de sets requieren tratamiento específico. El mismo nombre de color no autoriza compartir todos los atributos técnicos con otras marcas o técnicas.

### 10. Ambigüedades, excepciones y límites

Conflicto explícito: `8712079395209` GRIS PAYNE 708 / ref. `17047080` frente a `8712079533137` ROJO METALICO 708 / ref. `17048320`. Se preservan ambos; no se corrige el segundo a partir de la referencia. Cinco individuales sin token cromático y un litro sin formato estructurado impiden usar solo el campo estructurado para formar la matriz. El error literal «ACRÍLCIO» del set se conserva.

### 11. Preguntas para el PIM

¿Una serie comercial agrupará varios recipientes y fichas de compra? ¿Qué evidencia se exigirá para que un color sea compartido entre capacidades? ¿Cómo expresar combinaciones ausentes, desconocidas o en conflicto? ¿Qué contenido hereda un set y cómo se acredita su composición? ¿Cómo conserva el dato original una futura corrección comercial?

## C02 · Óleo Van Gogh y Winton

### 1. Descripción y relevancia

Dos series comerciales de marcas ERP distintas, con profundidad desigual de capacidad y nombres cromáticos. Contraste de variantes multidimensionales, referencias de fabricante y atributos que no deben trasladarse entre marcas.

### 2. Población real y 3. Estados

| Caso | SKU | APPROVED | PROVISIONAL | READY | BLOCKED |
| --- | --- | --- | --- | --- | --- |
| C02 | 315 | 314 | 1 | 315 | 0 |

### 4. Gamas y agrupaciones existentes en Analytics

| ID Analytics (matriz) | Nombre comercial Analytics | SKU actuales |
| --- | --- | --- |
| G-OLEO-COLOR-VAN-GOGH-VAN-GOGH-SETS-DE-TUBOS | Van Gogh · Van Gogh · Sets de tubos | 1 |
| G-OLEO-COLOR-VAN-GOGH-VAN-GOGH-TUBO-20-ML | Van Gogh · Van Gogh · Tubo 20 ml | 66 |
| G-OLEO-COLOR-VAN-GOGH-VAN-GOGH-TUBO-200-ML | Van Gogh · Van Gogh · Tubo 200 ml | 46 |
| G-OLEO-COLOR-VAN-GOGH-VAN-GOGH-TUBO-40-ML | Van Gogh · Van Gogh · Tubo 40 ml | 21 |
| G-OLEO-COLOR-VAN-GOGH-VAN-GOGH-TUBO-60-ML | Van Gogh · Van Gogh · Tubo 60 ml | 66 |
| G-OLEO-COLOR-WINSOR-AND-NEWTON-WINTON-TUBO-200-ML | Winsor And Newton · Winton · Tubo 200 ml | 54 |
| G-OLEO-COLOR-WINSOR-AND-NEWTON-WINTON-TUBO-37-ML | Winsor And Newton · Winton · Tubo 37 ml | 61 |

Agrupaciones históricas complementarias, vinculadas por código y conservadas como propuestas de otra fuente:

| ID histórico coherence | Nombre en Analytics | SKU actuales vinculados |
| --- | --- | --- |
| vangogh-oleo | Van Gogh · sets de óleo | 199 |
| wn-winton | Winsor & Newton · Winton | 115 |

### 5. Ejemplos reales

| Código ERP exacto | Descripción ERP exacta | Ref. fabricante en matriz | Aprobación / calidad |
| --- | --- | --- | --- |
| `8712079217785` | OLEO VAN GOGH 20ML BLANCO TITANIO LINAZA 118 | 02041183 | APPROVED / READY |
| `8712079217792` | OLEO VAN GOGH 20ML BLANCO DE CINC 104 | 02041043 | APPROVED / READY |
| `8712079217808` | OLEO VAN GOGH 20ML BLANCO TITANIO 105 | 02041053 | APPROVED / READY |
| `8712079220525` | OLEO VAN GOGH 60ML AMARILLO NAPOLES ROJO 224 | 02062243 | APPROVED / READY |
| `8712079220556` | OLEO VAN GOGH 60ML AMARILLO INDIO  224 | 02062443 | APPROVED / READY |
| `8712079220587` | OLEO VAN GOGH 60ML AMARILLO AZO CLARO 269 | 02062683 | APPROVED / READY |
| `8712079220594` | OLEO VAN GOGH 60ML AMARILLO AZO MEDIO 269 | 02062693 | APPROVED / READY |
| `8712079498429` | VAN GOGH OLEO SET PRIMARIOS 5 TUBOS X 40ML | 02820505 | PROVISIONAL / READY |
| `0094376711257` | W&N OLEO WINTON 37ML TIERRA DE SIENA TOSTADA 074 | 1414074 | APPROVED / READY |
| `0094376910759` | W&N OLEO WINTON 200ML OXIDO DE CROMO 459 | 1437422 | APPROVED / READY |
| `0094376910810` | W&N OLEO WINTON 200ML TONO DE AMARILLO NAPOLES 422 | 1437422 | APPROVED / READY |
| `884955099834` | W&N OLEO WINTON 37ML AMARILLO FLUORESCENTE 456 | 1414456 | APPROVED / READY |
| `884955099841` | W&N OLEO WINTON 37ML ROSA FLUORESCENTE 457 | 1414456 | APPROVED / READY |

### 6. Presentaciones existentes

Van Gogh: **199 individuales** (66 × 20 ml, 21 × 40 ml, 66 × 60 ml, 46 × 200 ml) y **1 set** PRIMARIOS de 5 tubos × 40 ml: 200 SKU. Winton: **115 individuales**, 61 × 37 ml y 54 × 200 ml; no hay sets Winton en los 907.

La marca de Winton en Product es WINSOR AND NEWTON; Winton es la serie según Analytics y el nombre ERP. Van Gogh utiliza VAN GOGH como marca ERP y nombre de serie en Analytics. No se convierte esa coincidencia de nombre en una regla universal marca=serie.

### 7. Dimensiones de variante y matrices reales

**HIPÓTESIS:** color × capacidad dentro de cada serie; surtido del set por separado. Estas matrices registran tokens numéricos literales, no equivalencias químicas ni cromáticas entre marcas.

**Van Gogh**, excluido el set:

| 20 ml | 40 ml | 60 ml | 200 ml | Tokens numéricos distintos |
| --- | --- | --- | --- | --- |
| 1 | 1 | 2 | 1 | 1 |
| 1 | 1 | 1 | 1 | 15 |
| 1 | 1 | 1 | 0 | 3 |
| 1 | 1 | 0 | 1 | 1 |
| 1 | 0 | 2 | 1 | 1 |
| 1 | 0 | 1 | 1 | 21 |
| 1 | 0 | 1 | 0 | 19 |
| 1 | 0 | 0 | 1 | 2 |
| 0 | 1 | 0 | 1 | 1 |
| 0 | 0 | 1 | 1 | 1 |
| 0 | 0 | 1 | 0 | 1 |

Total: 199 SKU individuales; 191 con token numérico explícito; 66 tokens distintos; 8 SKU sin token. Cada celda es un número de SKU, no una combinación generada. Un 0 significa ausencia en esta lectura textual; puede existir una referencia sin token o con conflicto.

**Winton**, excluidos candidatos externos:

| 37 ml | 200 ml | Tokens numéricos distintos |
| --- | --- | --- |
| 1 | 1 | 49 |
| 1 | 0 | 11 |
| 0 | 1 | 5 |

Total: 115 SKU individuales; 114 con token numérico explícito; 65 tokens distintos; 1 SKU sin token. Cada celda es un número de SKU, no una combinación generada. Un 0 significa ausencia en esta lectura textual; puede existir una referencia sin token o con conflicto.

Hay **49 tokens Winton compartidos** entre 37 y 200 ml; 11 solo en 37 ml y 5 solo en 200 ml, más un SKU de 37 ml sin token. Van Gogh tiene 8 individuales sin número cromático explícito; Winton tiene 1. No se les asigna un número deducido del código de fabricante. Los valores 2 en Van Gogh 60 ml se explican en las excepciones siguientes y no certifican identidad de color.

### 8. Atributos técnicos observables

En Van Gogh se distinguen literalmente BLANCO TITANIO LINAZA 118 y BLANCO TITANIO 105; LINAZA es una mención del SKU 118, sin extenderla a toda la serie ni afirmar el aglutinante de 105. En Winton «T.» se conserva como abreviatura, sin afirmar presencia real de cadmio. FLUORESCENTE, cuando aparece, es un descriptor ERP. Referencias de fabricante como `02041183` y `1414074` se guardan como texto, con ceros iniciales.

### 9. Información potencialmente compartida

**HIPÓTESIS:** información general de técnica, instrucciones de una serie y nombres de color entre capacidades de esa misma serie cuando se valide. No se comparte identidad de color por coincidencia de número o nombre entre Van Gogh y Winton. Pigmentos, secado, toxicidad y permanencia no están acreditados por estos datos.

### 10. Ambigüedades, excepciones y límites

Dos colisiones de token en Van Gogh 60 ml: AMARILLO NAPOLES ROJO **224** frente a AMARILLO INDIO **224**, y AMARILLO AZO CLARO **269** frente a AMARILLO AZO MEDIO **269**. Las referencias de fabricante difieren; la matriz conserva las dos filas por token.

Dos conflictos adicionales de fabricante en Winton: `1437422` enlaza OXIDO DE CROMO 459 (`0094376910759`) y TONO DE AMARILLO NAPOLES 422 (`0094376910810`); `1414456` enlaza AMARILLO FLUORESCENTE 456 (`884955099834`) y ROSA FLUORESCENTE 457 (`884955099841`). La referencia de fabricante no es una clave segura para fusionar.

### 11. Preguntas para el PIM

¿Cómo se gobiernan los espacios de códigos de color por marca/serie? ¿Cómo se conserva una referencia de fabricante contradictoria? ¿Qué une una familia comercial de varios volúmenes y qué exige fichas separadas? ¿Cómo se almacena evidencia de atributos técnicos sin convertir una abreviatura en certificación? ¿Cómo se trata el set PRIMARIOS frente a sus tubos individuales?

## C03 · Acuarela Van Gogh

### 1. Descripción y relevancia

La misma serie aparece en tubos, medios godets y dos estuches. Caso para comparar referencia cromática compartida, presentación, surtido y convivencia de códigos históricos.

### 2. Población real y 3. Estados

| Caso | SKU | APPROVED | PROVISIONAL | READY | BLOCKED |
| --- | --- | --- | --- | --- | --- |
| C03 | 151 | 149 | 2 | 150 | 1 |

### 4. Gamas y agrupaciones existentes en Analytics

| ID Analytics (matriz) | Nombre comercial Analytics | SKU actuales |
| --- | --- | --- |
| G-ACUARELA-COLOR-VAN-GOGH-VAN-GOGH-1-2-GODET | Van Gogh · Van Gogh · ½ godet | 72 |
| G-ACUARELA-COLOR-VAN-GOGH-VAN-GOGH-SETS-DE-GODETS-Y-MIXTOS | Van Gogh · Van Gogh · Sets de godets y mixtos | 1 |
| G-ACUARELA-COLOR-VAN-GOGH-VAN-GOGH-SETS-DE-TUBOS | Van Gogh · Van Gogh · Sets de tubos | 1 |
| G-ACUARELA-COLOR-VAN-GOGH-VAN-GOGH-TUBO-10-ML | Van Gogh · Van Gogh · Tubo 10 ml | 77 |

Agrupaciones históricas complementarias, vinculadas por código y conservadas como propuestas de otra fuente:

| ID histórico coherence | Nombre en Analytics | SKU actuales vinculados |
| --- | --- | --- |
| vangogh-acuarela | Van Gogh · acuarela | 151 |

### 5. Ejemplos reales

| Código ERP exacto | Descripción ERP exacta | Ref. fabricante en matriz | Aprobación / calidad |
| --- | --- | --- | --- |
| `8712079046538` | ACUARELA VAN GOGH 10ML AMARILLO AZO OSCU | 20012700 | APPROVED / READY |
| `8712079417659` | ACUARELA VAN GOGH 10ML AMARILLO AZO OSCURO 270 | 20012701 | APPROVED / READY |
| `8712079419097` | VG270 1/2 GODET VAN GOGH AMARILLO AZO OSCURO 270 | 20862701 | APPROVED / READY |
| `8712079046569` | ACUARELA VAN GOGH 10ML GOMAGUTA | 20012380 | APPROVED / READY |
| `8712079417598` | ACUARELA VAN GOGH 10ML GOMAGUTA 238 | 20012381 | APPROVED / READY |
| `8712079419035` | VG238 1/2 GODET VAN GOGH GOMAGUTA 238 | 20862381 | APPROVED / READY |
| `8712079419172` | VG331 1/2 GODET VAN GOGH LACA GRANZA OSCURA | 20863311 | APPROVED / READY |
| `8712079344955` | POCKET BOX VAN GOGH 12+3 1/2 GODET | 20808632 | PROVISIONAL / READY |
| `8712079498450` | ACUARELA VAN GOGH ESTUCHE PRIMARIO 5TUBOS X 10M | 20820115 | PROVISIONAL / READY |

### 6. Presentaciones existentes

**77 tubos de 10 ml**, **72 medios godets** y **2 estuches**: POCKET BOX 12+3 1/2 GODET y ESTUCHE PRIMARIO 5TUBOS X 10M. El último nombre está truncado en «10M»; no se reescribe como un dato ERP de 10 ml. Ambos estuches tienen `format` NULL.

### 7. Dimensiones y combinaciones reales

**HIPÓTESIS:** color × presentación, con volumen en tubos y tamaño de godet como dimensiones distintas; surtido para estuches. Matriz de los individuales:

| 10 ml | 1/2 GODET | Tokens numéricos distintos |
| --- | --- | --- |
| 1 | 1 | 72 |

Total: 149 SKU individuales; 144 con token numérico explícito; 72 tokens distintos; 5 SKU sin token. Cada celda es un número de SKU, no una combinación generada. Un 0 significa ausencia en esta lectura textual; puede existir una referencia sin token o con conflicto.

Los **72 tokens explícitos** aparecen exactamente una vez en cada presentación: **144 SKU**. El token 331 se toma de `VG331` porque el nombre de ese medio godet no acaba en el número. Los **5 tubos restantes** carecen de token explícito en el nombre y no se añaden como nuevos colores confirmados.

Ejemplo: GOMAGUTA 238 tiene tubo `8712079417598` y medio godet `8712079419035`; además existe el tubo `8712079046569` GOMAGUTA sin número. Es un posible código histórico equivalente, no una tercera presentación acreditada. El tubo antiguo tiene referencia `20012380` y el numerado `20012381`: diferencia real, sin criterio documentado suficiente para fusionar. Otros antiguos: AMARILLO AZO OSCU, LACA GRANZA CLARA, VERDE FTALO y AZUL FTALO; se conservan los cinco.

### 8. Atributos técnicos observables

Nombre y token cromático, 10 ml cuando está escrito/informado, medio godet, expresiones METALICO/PERLA/INTERFERENCIA cuando están en el nombre y cantidades declaradas de los estuches. «12+3» se conserva como expresión de surtido; no prueba por sí sola el contenido exacto ni el carácter de los tres adicionales. No se ha deducido pigmentación ni composición de las pastillas.

### 9. Información potencialmente compartida

**HIPÓTESIS:** nombre comercial y referencia de un color de la serie entre tubo y godet, sujeto a validar su alcance técnico. Capacidad, envase, preparación para uso e imagen corresponden a presentaciones distintas. Una descripción de serie podría acompañar las dos agrupaciones de compra y los estuches sin convertirlos en un único producto seleccionable.

### 10. Ambigüedades, excepciones y límites

Un tubo es **APPROVED/BLOCKED**, `8712079417796` (motivo PVP_INVALID); participa en todo el análisis. Los cinco códigos antiguos más 72 numerados no prueban 77 colores. La duplicidad potencial se conserva. Los sets son PROVISIONAL/READY y sus componentes exactos no se han vinculado a los individuales. No hay godets enteros incorporados en este caso.

### 11. Preguntas para el PIM

¿Agrupación de compra por presentación o selección conjunta de tubo/godet? ¿Cómo se representa un color compartido manteniendo capacidades no comparables? ¿Cómo se registra un posible equivalente sin retirar un SKU? ¿Qué información hereda un estuche frente a un surtido propio? ¿Cómo se distingue ausencia de variante de información pendiente?

## C04 · POSCA

### 1. Descripción y relevancia

Distingue marca/serie comercial, modelos de rotulador, selección de color y estuches independientes. Su representación actual es pequeña: nueve SKU, todos del ámbito PC-3M, aunque las fuentes contienen numerosos modelos externos.

### 2. Población real y 3. Estados

| Caso | SKU | APPROVED | PROVISIONAL | READY | BLOCKED |
| --- | --- | --- | --- | --- | --- |
| C04 | 9 | 0 | 9 | 9 | 0 |

### 4. Gamas y agrupaciones existentes en Analytics

| ID Analytics (matriz) | Nombre comercial Analytics | SKU actuales |
| --- | --- | --- |
| G-ROTULADORES-DE-PINTURA-POSCA-PC-3M-PUNTA-PC-3M | Posca · PC-3M · Punta PC-3M | 9 |

Agrupaciones históricas complementarias, vinculadas por código y conservadas como propuestas de otra fuente:

| ID histórico coherence | Nombre en Analytics | SKU actuales vinculados |
| --- | --- | --- |
| posca-3m | POSCA · PC-3M | 9 |

### 5. Ejemplos reales

| Código ERP exacto | Descripción ERP exacta | Ref. fabricante en matriz | Aprobación / calidad |
| --- | --- | --- | --- |
| `3701614901338` | ESTUCHE POSCA 8 ROTULADORES PC3M BASICOS | 302422318 | PROVISIONAL / READY |
| `4902778915776` | POSCA PC-3M NEGRO | 263673000 | PROVISIONAL / READY |
| `4902778915783` | POSCA PC-3M AZUL | PC-3M-33 | PROVISIONAL / READY |
| `4902778915790` | POSCA PC-3M ROJO | PC-3M-15 | PROVISIONAL / READY |
| `4902778915806` | POSCA PC-3M VERDE | PC-3M-6 | PROVISIONAL / READY |
| `4902778915820` | POSCA PC-3M AMARILLO | PC-3M-2 | PROVISIONAL / READY |
| `4902778915837` | POSCA PC-3M ROSA | PC-3M-13 | PROVISIONAL / READY |
| `4902778915868` | POSCA PC-3M AZUL CLARO | 263590000 | PROVISIONAL / READY |
| `4902778915912` | POSCA PC-3M BLANCO | 263533000 | PROVISIONAL / READY |

### 6. Presentaciones existentes y contraste externo

**8 rotuladores individuales PC-3M**, colores literales NEGRO, AZUL, ROJO, VERDE, AMARILLO, ROSA, AZUL CLARO y BLANCO; **1 estuche de 8 PC3M BASICOS**. La agrupación vigente de Analytics reúne los nueve bajo PC-3M, incluso cuando la subfamilia ERP del estuche es diferente. La cifra 8 del estuche no demuestra que sus componentes sean exactamente los ocho individuales actuales.

Contexto **EXTERNO A LOS 907**: referencias de la hoja «Gama SKU», contadas por grupo de matriz, sin altas ni nueva consulta al maestro:

| Ámbito/modelo en Analytics | Referencias en matriz | Presentes en Ecommerce |
| --- | --- | --- |
| Posca · PC-17K · Punta PC-17K | 11 | 0 |
| Posca · PC-1M · Punta PC-1M | 35 | 0 |
| Posca · PC-1MR · Punta PC-1MR | 25 | 0 |
| Posca · PC-3M · Punta PC-3M | 50 | 9 |
| Posca · PC-3ML · Punta PC-3ML | 6 | 0 |
| Posca · PC-5M · Punta PC-5M | 70 | 0 |
| Posca · PC-7M · Punta PC-7M | 8 | 0 |
| Posca · PC-8K · Punta PC-8K | 34 | 0 |
| Posca · PCF-350 · Punta PCF-350 | 9 | 0 |
| Posca · Posca · Estuches con punta por confirmar | 4 | 0 |


Ejemplos **EXTERNOS**, no exportados: `3701614900683`, «SET POSCA 8 ROTULADORES 5M + BOLSA REGALO»; `3701614901215`, «PACK POSCA PC5M/8 SOFT COLORS». La investigación histórica cita también `3701614901253` PACK POSCA PC5M/8 BASIC y `3701614901260` PACK POSCA PC5M/4 SOFT COLORS. Esos ejemplos no acreditan presencia actual de PC-5M. El modelo PC-3ML permanece distinto de PC-3M en las fuentes.

### 7. Dimensiones de variante

**HIPÓTESIS:** modelo y color para individuales; modelo(s), surtido y número de unidades para estuches, cuya agrupación de compra puede ser independiente. Solo se observan ocho combinaciones color × PC-3M. No se genera una cuadrícula PC-3M × PC-5M con colores asumidos ni se ofrece el estuche como un noveno color.

### 8. Atributos técnicos observables

Modelo PC-3M y nombres de color; cantidad 8 y surtido BASICOS del estuche. Las referencias de fabricante mezclan códigos `PC-3M-33` y códigos numéricos como `263673000`. La etiqueta de Analytics «Punta PC-3M» identifica el modelo, pero **no informa geometría ni anchura en mm** en los nueve nombres ERP. No se deduce «cónica» o un calibre por conocimiento externo. Otros estuches del universo de Analytics sí dicen 1MM/0.7MM, pero esos datos externos no se heredan al PC-3M actual.

### 9. Información potencialmente compartida

**HIPÓTESIS:** información general de POSCA, contenido específico del modelo y denominación cromática cuando se documente entre modelos. El estuche necesita su propio contenido, fotos, logística y composición. Una serie comercial puede reunir varios modelos sin que esa agrupación sea por sí sola una ficha comprable.

### 10. Ambigüedades, excepciones y límites

La base actual no permite probar variantes por punta entre modelos porque solo tiene PC-3M. El corpus externo permite mantener esa pregunta de diseño abierta. El histórico de coherence señala dos códigos de estuche PC-1M con nombre normalizado igual (`8435009951442` y `3701614901437`); **ambos son externos**, sin fusión ni extrapolación a los nueve PC-3M. Las 50 referencias del grupo PC-3M de la matriz no equivalen a 50 SKU actuales.

### 11. Preguntas para el PIM

¿Dónde termina la serie POSCA y empieza el modelo PC-3M? ¿Se compra por modelo, por color o mediante un selector transversal? ¿Cómo se representa un estuche de un modelo o de varios? ¿Qué evidencia se exigirá para declarar su composición? ¿Cómo se distingue número de unidades de calibre de punta y de referencia de fabricante?

## C05 · Fabriano 1264

### 1. Descripción y relevancia

Siete usos o subseries con gramajes distintos, formatos de página, hojas y orientación parcialmente informada. Prueba que una única familia comercial puede exigir atributos específicos y combinaciones irregulares.

### 2. Población real y 3. Estados

| Caso | SKU | APPROVED | PROVISIONAL | READY | BLOCKED |
| --- | --- | --- | --- | --- | --- |
| C05 | 21 | 21 | 0 | 21 | 0 |

### 4. Gamas y agrupaciones existentes en Analytics

| ID Analytics (matriz) | Nombre comercial Analytics | SKU actuales |
| --- | --- | --- |
| G-PAPEL-Y-BLOCS-FABRIANO-1264-ACUARELA-ACUARELA-BLOCS-300-G-M2 | Fabriano · 1264 Acuarela · Acuarela · Blocs · 300 g/m² | 3 |
| G-PAPEL-Y-BLOCS-FABRIANO-1264-BRISTOL-BRISTOL-BLOCS-200-G-M2 | Fabriano · 1264 Bristol · Bristol · Blocs · 200 g/m² | 2 |
| G-PAPEL-Y-BLOCS-FABRIANO-1264-DRAWING-BLACK-DIBUJO-NEGRO-BLOCS-200-G-M2 | Fabriano · 1264 Drawing Black · Dibujo negro · Blocs · 200 g/m² | 3 |
| G-PAPEL-Y-BLOCS-FABRIANO-1264-DRAWING-DIBUJO-BLOCS-180-G-M2 | Fabriano · 1264 Drawing · Dibujo · Blocs · 180 g/m² | 3 |
| G-PAPEL-Y-BLOCS-FABRIANO-1264-ESBOZO-ESBOZO-BLOCS-90-G-M2 | Fabriano · 1264 Esbozo · Esbozo · Blocs · 90 g/m² | 5 |
| G-PAPEL-Y-BLOCS-FABRIANO-1264-MARKER-ILUSTRACION-BLOCS-70-G-M2 | Fabriano · 1264 Marker · Ilustración · Blocs · 70 g/m² | 2 |
| G-PAPEL-Y-BLOCS-FABRIANO-1264-MIX-MEDIA-TECNICA-MIXTA-BLOCS-300-G-M2 | Fabriano · 1264 Mix Media · Técnica mixta · Blocs · 300 g/m² | 3 |

Agrupaciones históricas complementarias, vinculadas por código y conservadas como propuestas de otra fuente:

Sin vínculos a una gama definida de coherence para estos SKU. Esto no invalida sus vínculos en la matriz vigente.

### 5. Ejemplos reales

| Código ERP exacto | Descripción ERP exacta | Ref. fabricante en matriz | Aprobación / calidad |
| --- | --- | --- | --- |
| `8001348212003` | BLOC FAB1264 ESBOZO A5 90G 60H VERT | F19100634 | APPROVED / READY |
| `8001348212010` | BLOC FAB 1264 ESBOZO A4 90G 120H VERT | F19100635 | APPROVED / READY |
| `8001348212027` | BLOC FAB 1264 ESBOZO A5 90G 60H HORZ | F19100636 | APPROVED / READY |
| `8001348212058` | BLOC FAB 1264 ESBOZO A3 90G 120H | F19100639 | APPROVED / READY |
| `8001348212065` | BLOC FAB 1264 MARKER A4 70G 100H ENC | F19100640 | APPROVED / READY |
| `8001348212089` | BLOC FAB 1264 MIX MEDIA A5 300G 15H | F19100642 | APPROVED / READY |
| `8001348212126` | BLOC FAB 1264 DRAWING A4 180G 50H | F19100646 | APPROVED / READY |
| `8001348212140` | BLOC FAB 1264 ACUARELA A5 25% 300G 30H | F19100648 | APPROVED / READY |
| `8001348212171` | BLOC FAB 1264 DRAWING BLACK A5 200G 20H | F19100651 | APPROVED / READY |
| `8001348212201` | BLOC FAB 1264 BRISTOL A4 200G | F19100654 | APPROVED / READY |
| `8001348212218` | BLOC FAB 1264 BRISTOL A3 200G 50H | F19100655 | APPROVED / READY |

### 6. Presentaciones existentes

Los 21 nombres dicen BLOC. `format` y `size_code` son NULL en los 21: el contenido técnico está en el nombre y en las agrupaciones de Analytics. Desglose de combinaciones efectivas:

| Tipo/subserie | Gramaje según Analytics; literal ERP | Formatos y hojas literales presentes | SKU |
| --- | --- | --- | --- |
| Esbozo | 90 g/m²; 90G | A5 60H VERT; A5 60H HORZ; A4 120H VERT; A4 120H sin orientación; A3 120H | 5 |
| Marker | 70 g/m²; 70G | A4 100H ENC; A3 100H ENC | 2 |
| Mix Media | 300 g/m²; 300G | A5 15H; A4 30H; A3 30H | 3 |
| Drawing | 180 g/m²; 180G | A5 30H; A4 50H; A3 50H | 3 |
| Acuarela | 300 g/m²; 300G | A5 30H; A4 30H; A3 30H; todos con 25% | 3 |
| Drawing Black | 200 g/m²; 200G | A5 20H; A4 40H; A3 30H | 3 |
| Bristol | 200 g/m²; 200G | A4 sin hojas informadas; A3 50H | 2 |

### 7. Dimensiones de variante

**HIPÓTESIS:** tipo de papel, gramaje, formato nominal, hojas, orientación y encuadernación/grano si se confirman. No se supone independencia entre dimensiones: no existen todos los tamaños para todos los tipos, y las hojas varían entre tamaños. En Esbozo existen dos A5, diferenciados explícitamente por VERT/HORZ; los dos A4 no están completamente diferenciados en texto. No se declara HORZ para el A4 que omite orientación.

### 8. Atributos técnicos: confirmado frente a inferido

**HECHOS DE TEXTO:** A3/A4/A5, nG, nH, VERT/HORZ cuando aparecen, ENC en los dos Marker y 25% en los tres Acuarela. **HECHOS DE FUENTE ANALYTICS:** los nombres de grupo interpretan nG como g/m² y distinguen Esbozo, Dibujo, Dibujo negro, Acuarela, Ilustración, Técnica mixta y Bristol. No se han calculado centímetros de los formatos A ni se ha deducido composición a partir de «25%».

**NO INFORMADO/NO CONFIRMADO:** grano en estos 21 nombres; sistema exacto de encuadernación, espiral o encolado; número de hojas del Bristol A4; significado completo de ENC; naturaleza del porcentaje. El uso técnico de cada subserie está identificado por Analytics y/o el nombre, sin afirmar compatibilidad universal. Un eventual dato de fabricante ya citado en Analytics no se convierte aquí en una nueva verificación técnica.

### 9. Información potencialmente compartida

**HIPÓTESIS:** contenido general 1264, propiedades de cada tipo de papel y usos; los tamaños, hojas y orientación son de la referencia. El gramaje puede ser común en una subserie y distinto entre subseries, sin necesidad de decidir aún dónde se almacenaría.

### 10. Ambigüedades, excepciones y límites

Mismo formato y gramaje no identifican un SKU: Esbozo A5 tiene dos orientaciones; los dos A4 necesitan aclaración. Las hojas de Drawing Black no crecen uniformemente con el formato (20/40/30), por lo que no se interpolan. No se hereda 50H del Bristol A3 al A4. No hay suficientes datos para hacer una matriz fiable de grano o encuadernación.

### 11. Preguntas para el PIM

¿1264 será una serie paraguas con varias agrupaciones por papel/uso? ¿Qué atributos son comunes, variables o no aplicables por tipo? ¿Cómo se seleccionan dimensiones dependientes y cómo se muestra un dato no informado? ¿Qué distingue orientación de encuadernación? ¿Cómo se expresa compatibilidad con varias técnicas con su evidencia?

## C06 · Pinceles Van Gogh

### 1. Descripción y relevancia

Conjunto definido por agrupaciones comerciales de Analytics, no por una única marca o familia ERP. Estudia series, tallas, formas, sets y equivalencias pendientes, conservando cada identidad ERP.

### 2. Población real y 3. Estados

| Caso | SKU | APPROVED | PROVISIONAL | READY | BLOCKED |
| --- | --- | --- | --- | --- | --- |
| C06 | 44 | 0 | 44 | 33 | 11 |

### 4. Gamas y agrupaciones existentes en Analytics

| ID Analytics (matriz) | Nombre comercial Analytics | SKU actuales |
| --- | --- | --- |
| G-PINCELES-VAN-GOGH-191-194-195-SETS-DE-ACUARELA | Van Gogh · 191/194/195 · Sets de acuarela | 1 |
| G-PINCELES-VAN-GOGH-191-REDONDO-EN-PUNTA-SINTETICA-TORAY | Van Gogh · 191 · Redondo en punta · sintética Toray | 5 |
| G-PINCELES-VAN-GOGH-194-PLANO-PARA-AGUADAS-SINTETICA-TORAY | Van Gogh · 194 · Plano para aguadas · sintética Toray | 2 |
| G-PINCELES-VAN-GOGH-294-295-296-SETS-DE-MANGO-LARGO | Van Gogh · 294/295/296 · Sets de mango largo | 2 |
| G-PINCELES-VAN-GOGH-294-PLANO-SINTETICA-DORADA | Van Gogh · 294 · Plano · sintética dorada | 11 |
| G-PINCELES-VAN-GOGH-295-REDONDO-SINTETICA-DORADA | Van Gogh · 295 · Redondo · sintética dorada | 12 |
| G-PINCELES-VAN-GOGH-296-LENGUA-DE-GATO-SINTETICA-DORADA | Van Gogh · 296 · Lengua de gato · sintética dorada | 11 |

Agrupaciones históricas complementarias, vinculadas por código y conservadas como propuestas de otra fuente:

| ID histórico coherence | Nombre en Analytics | SKU actuales vinculados |
| --- | --- | --- |
| vangogh-pincel-191 | Van Gogh · pincel de acuarela serie 191 | 5 |

### 5. Ejemplos reales

| Código ERP exacto | Descripción ERP exacta | Ref. fabricante en matriz | Aprobación / calidad |
| --- | --- | --- | --- |
| `8712079526160` | PINCEL ACUARELA VAN GOGH SERIE 191 Nº0/2 | 91919198 | PROVISIONAL / READY |
| `8712079526207` | PINCEL ACUARELA VAN GOGH SERIE 191 Nº6 | 91919106 | PROVISIONAL / READY |
| `8712079526368` | PINCEL ACUARELA VAN GOGH SERIE 194 Nº12 | 91919412 | PROVISIONAL / READY |
| `8712079526450` | PINCEL VAN GOGH PLANO O/A S.294 Nº2 | 91929402 | PROVISIONAL / READY |
| `8712079526573` | PINCEL VAN GOGH REDONDO O/A S.295 Nº0 | 91929599 | PROVISIONAL / READY |
| `8712079174545` | PINCEL O/A TIPO 296 NO.2# | 90929602 | PROVISIONAL / BLOCKED |
| `8712079174743` | PINCEL O/A TIPO 296 NO.24# | 90929624 | PROVISIONAL / BLOCKED |
| `8712079298159` | GOC/GAC BRUSH SET S/294-95-96 | 90929433 | PROVISIONAL / READY |
| `8712079330446` | GWC SET PINC.S/191-195-194 L | 90919440 | PROVISIONAL / READY |
| `8712079330514` | GOC/GAC SET PINC.295-296-294 L | 90929441 | PROVISIONAL / READY |

### 6. Presentaciones y series presentes

**41 individuales + 3 sets = 44**. Los 33 READY tienen marca ERP VAN GOGH y familia PINCELES; los 11 BLOCKED son los 296, con marca ERP AMSTERDAM, familia ACRILICO y subfamilia ARTICULOS VARIOS. No se ha corregido esa clasificación.

| Serie | Forma / pelo según Analytics | Tallas literales actuales | SKU individuales |
| --- | --- | --- | --- |
| 191 | Redondo en punta / sintética Toray | 0/2, 2, 6, 10, 14 | 5 |
| 194 | Plano para aguadas / sintética Toray | 12, 20 | 2 |
| 294 | Plano Gussow / sintética dorada fina, mango largo | 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 24 | 11 |
| 295 | Redondo de punta fina / sintética dorada fina, mango largo | 0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 24 | 12 |
| 296 | Lengua de gato / sintética dorada fina, mango largo | 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 24 | 11 |

Además, dos sets 294/295/296 de mango largo y un set 191/195/194 de acuarela. **No existe un pincel individual 195 entre los 907**. El texto «S/294-95-96» del primer set se conserva; la expansión a 294/295/296 procede de Analytics, no de alterar la descripción ERP. No se han deducido tallas de sus componentes.

### 7. Dimensiones de variante

**HIPÓTESIS:** talla dentro de serie/forma; serie y forma como posible selector transversal; presentación individual/set. La numeración no es una longitud en mm ni una escala comparable entre series o fabricantes. El número 0/2 de `8712079526160` permanece literal; la fuente comercial habla de 2/0, sin normalización destructiva. No hay nº000 de 295 incorporado: el Excel declara que no tiene correspondencia inequívoca.

### 8. Atributos técnicos observables y procedencia

Los nombres ERP informan serie y talla, PLANO/REDONDO en 294/295 y ACUARELA u O/A en parte del conjunto. La forma lengua de gato de 296, material Toray/dorada y mango largo son **afirmaciones de Analytics**, consultadas en nombres de gama y «Alternativa Van Gogh»; no son campos confirmados de Product. Las técnicas acuarela y óleo/acrílico proceden del texto y/o la propuesta de Analytics, sin probar rendimiento equivalente al de otra serie. No hay dimensiones físicas del pelo ni diámetro de férula.

### 9. Información potencialmente compartida

**HIPÓTESIS:** técnica compatible, material, forma y cuidados por serie, con excepciones por edición/presentación si aparecen. Cada talla conservaría sus dimensiones reales cuando se documenten. El set podría referenciar componentes sin absorber ni reemplazar los SKU individuales.

### 10. Equivalencias pendientes, excepciones y contraste externo

Se revisó la investigación anterior de Analytics; no se repitió desde cero. El Excel advierte que **191/194 conservan el surtido inicial mientras se resuelven equivalencias**. El histórico de coherence registra el par C10 `8712079169480` / `8712079526238`, ambos con descripción normalizada de serie 191 nº12: **los dos son EXTERNOS** a los 907. Esa alerta no autoriza fusionar ni añadir referencias actuales.

La matriz registra en `posible_equivalente` **11 códigos externos 909 de 294** apuntando a los 11 códigos 919 actuales, y **13 externos de 295** apuntando a códigos actuales. Ejemplo externo `8712079174101` / ref. `90929402` apunta al actual `8712079526450` / ref. `91929402`. Para la talla 6 de 295, el externo `8712079169527` ya comparte ref. `91929506` con el actual `8712079526610`, además de existir una alternativa histórica 909. Se conserva la dirección de la evidencia; no se establece sinonimia transitiva.

Los 11 de 296 con marca ERP Amsterdam ya están explicados por la hoja «Alternativa Van Gogh», incluido su bloqueo de precio; no son una nueva gama acrílica de pintura. Sets de acuarela están en subfamilia ERP PINCELES OLEO ACRIL PACKS: la subfamilia no acredita técnica exclusiva. Vigencia, edición y cambio de código requieren interpretación comercial futura.

### 11. Preguntas para el PIM

¿Cómo se separa identidad ERP de identificación comercial y de posibles equivalencias? ¿Qué demuestra que dos ediciones son el mismo artículo comprable? ¿Cómo se evita fusionar por talla, nombre o fabricante? ¿La forma pertenece a serie, modelo o variante? ¿Cómo se vinculan sets mixtos y componentes ausentes del catálogo sin crear SKU ficticios? ¿Cómo se gobierna una corrección de marca comercial conservando el original ERP?

## C07 · Médiums, barnices y auxiliares vinculados

### 1. Descripción y relevancia

Analiza función, acabado y volumen sin convertir toda la familia de medios en una sola gama. Se incluyen explícitamente preparación, protección y mantenimiento, para contrastar productos independientes y posibles agrupaciones funcionales.

### 2. Población real y 3. Estados

| Caso | SKU | APPROVED | PROVISIONAL | READY | BLOCKED |
| --- | --- | --- | --- | --- | --- |
| C07 | 27 | 24 | 3 | 26 | 1 |

### 4. Gamas y agrupaciones existentes en Analytics

| ID Analytics (matriz) | Nombre comercial Analytics | SKU actuales |
| --- | --- | --- |
| G-ACABADO-Y-MANTENIMIENTO-AMSTERDAM-BARNIZ-ACRILICO-FINAL-FRASCO-75-ML | Amsterdam · Barniz acrílico final · Frasco 75 ml | 4 |
| G-ACABADO-Y-MANTENIMIENTO-AMSTERDAM-LIMPIADOR-DE-PINCELES-FRASCO-75-ML | Amsterdam · Limpiador de pinceles · Frasco 75 ml | 1 |
| G-ACABADO-Y-MANTENIMIENTO-ESCODA-JABON-ACONDICIONADOR-CREMA-100-G-COMERCIAL | Escoda · Jabón acondicionador · Crema · 100 g comercial | 1 |
| G-ACABADO-Y-MANTENIMIENTO-TALENS-PROTECTOR-DE-ACUARELA-Y-GOUACHE-FRASCO-150-ML | Talens · Protector de acuarela y gouache · Frasco 150 ml | 1 |
| G-ACABADO-Y-MANTENIMIENTO-TALENS-PROTECTOR-DE-ACUARELA-Y-GOUACHE-FRASCO-400-ML | Talens · Protector de acuarela y gouache · Frasco 400 ml | 1 |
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

Agrupaciones históricas complementarias, vinculadas por código y conservadas como propuestas de otra fuente:

| ID histórico coherence | Nombre en Analytics | SKU actuales vinculados |
| --- | --- | --- |
| amsterdam-acrilico | Amsterdam · acrílico Standard | 1 |
| titan-diluyente | Titan · diluyente inodoro | 2 |

### 5. Ejemplos reales

| Código ERP exacto | Descripción ERP exacta | Ref. fabricante en matriz | Aprobación / calidad |
| --- | --- | --- | --- |
| `8712079379605` | MEDIO RETARDADOR DE SECADO 071 75ML | 24283071 | APPROVED / READY |
| `8712079379827` | MEDIO PARA VELADURAS MATE 75 ML | 24283017 | APPROVED / READY |
| `8712079379841` | MEDIO PARA VELADURAS BRILLANTE 018 75 ML | 24283018 | APPROVED / READY |
| `8712079380243` | MEDIO PARA ACRÍLICO MATE 117 75ML | 24173117 | APPROVED / READY |
| `8712079410452` | BARNIZ ACRÍLICO ALTO BRILLO 113 75 ML | 24288113 | APPROVED / READY |
| `8712079410476` | BARNIZ ACRÍLICO MATE 115 75 ML | 24288115 | APPROVED / READY |
| `8712079410483` | BARNIZ ACRÍLICO SATINADO 116 75 ML | 24288116 | APPROVED / READY |
| `8712079410797` | PROTECTOR ACUARELA GOUACHE TALENS 150ML | 95165680 | APPROVED / READY |
| `8712079410803` | PROTECTOR ACUARELA GOUACHE TALENS 400ML | 95166680 | APPROVED / READY |
| `8712079490782` | MEDIUM PARA OLEO TITAN 100ML | 191005910 | APPROVED / READY |
| `8712079491031` | MEDIUM PARA OLEO TITAN 250ML | 191005914 | APPROVED / READY |
| `8712079379865` | AMSTERDAM GESSO BLANCO 250ML | 24173001 | PROVISIONAL / BLOCKED |
| `8426296010103` | JABON PARA PINCELES ESCODA | 790600000 | PROVISIONAL / READY |

### 6. Presentaciones existentes y función

Los 27 coinciden con la familia ERP MAT AUX DE PINTURA (MEDIOS), pero se seleccionaron por agrupaciones Analytics. «Frasco» es identificación de Analytics para la mayoría, sin verificación visual del envase. El jabón tiene otra presentación comercial por confirmar.

| Función / producto observable | Capacidades presentes | Acabados u observaciones | SKU |
| --- | --- | --- | --- |
| Amsterdam medio acrílico fluido | 75 ml | MATE y BRILLANTE | 2 |
| Amsterdam medio para veladuras | 75 ml | MATE y BRILLANTE | 2 |
| Amsterdam retardador | 75 ml | Función en nombre | 1 |
| Amsterdam gesso blanco | 250 ml literal; format NULL | Preparación, PROVISIONAL/BLOCKED | 1 |
| Amsterdam limpiador acrílico | 75 ml | Mantenimiento; producto independiente | 1 |
| Amsterdam barniz acrílico | 75 ml | ALTO BRILLO 113 / BRILLANTE 114 / MATE 115 / SATINADO 116 | 4 |
| Talens protector acuarela/gouache | 150 y 400 ml | Dos formatos del protector | 2 |
| Titan aceite universal | 100 ml | Analytics: aceite de pintura | 1 |
| Titan aceite de linaza | 100 y 250 ml | PURIFICADO/PURIFICADA en texto | 2 |
| Titan esencia de trementina | 100 y 250 ml | RECTIFICADA explícito solo en el de 100 ml | 2 |
| Titan esencia de petróleo | 100 y 250 ml | RECTIFICADA en texto | 2 |
| Titan médium para óleo | 100 y 250 ml | No asumir función acrílica por ID heredado de Analytics | 2 |
| Titan diluyente inodoro | 100 y 250 ml | INODORO literal, sin inferir seguridad | 2 |
| Titan goma arábiga | 100 ml | PROVISIONAL/READY | 1 |
| Titan líquido enmascarador | 100 ml | Función en nombre | 1 |
| Escoda jabón para pinceles | 100 ML en ERP; 100 g comercial Analytics | Unidades discrepantes, no convertir | 1 |

### 7. Dimensiones de variante

**HIPÓTESIS:** acabado dentro de una misma función/formulación; volumen dentro de un mismo producto; forma de aplicación/envase cuando se acredite. Los cuatro barnices solo tienen **75 ml actuales**, cada uno con un acabado. Los cinco pares Titan de 100/250 ml pertenecen a linaza, trementina, petróleo, médium y diluyente; no se crean variantes de 100 ml de todas las funciones ni de 250 ml de todas las marcas. El protector Talens sí aporta el par 150/400 ml.

La matriz de Analytics ya separa muchos volúmenes como gamas diferentes. Es evidencia de un posible reagrupar para compra web, sin concluir que todos los productos funcionalmente parecidos sean variantes de una misma formulación.

### 8. Atributos técnicos observables

Función nombrada, acabado, volumen literal o estructurado, códigos 113/114/115/116 de barniz y descriptores como BLANCO, LINAZA, INODORO y RECTIFICADA cuando están presentes. ACUARELA/GOUACHE, ACRÍLICO y ÓLEO están escritos en parte del conjunto. La compatibilidad de aceites/disolventes con óleo o de gesso con varias técnicas está planteada por Analytics: **no se certifica aquí** su uso en cada SKU, soporte o acabado.

Las técnicas de «Gama necesidad» pueden ser múltiples. Por ejemplo, la fuente asocia el grupo de barniz acrílico con Acrílico y Óleo; esto se conserva como relación potencial de Analytics y no se transforma en garantía química. No se asignan tiempo de secado, composición, dilución, toxicidad ni restricciones de transporte.

### 9. Información potencialmente compartida

**HIPÓTESIS:** instrucciones y función de una formulación entre capacidades; información de acabado si es realmente la misma línea; advertencias por presentación cuando se documenten. El limpiador, el jabón y el líquido enmascarador son productos funcionalmente distintos y pueden permanecer independientes aunque apoyen la misma técnica.

### 10. Ambigüedades, excepciones y límites

El ID `G-MEDIOS-Y-PREPARACION-TITAN-ARTS-MEDIOS-ACRILICOS-FLUIDOS-...` tiene nombre comercial «Medio para óleo» y SKU «MEDIUM PARA OLEO TITAN». No se toma el texto del ID como atributo técnico. El jabón Escoda tiene `format=100 ML`, sin cantidad en `erp_name`, mientras Analytics dice crema 100 g; ambos datos se conservan con procedencia, sin conversión masa/volumen. El gesso nombra 250 ml pero mantiene NULL estructurado. La falta de otros tamaños de barniz no indica que no existan en el universo externo de Analytics.

### 11. Preguntas para el PIM

¿Cuándo acabado o volumen son variantes y cuándo distinguen formulaciones/productos? ¿Se agrupan volúmenes que Analytics separó por selección? ¿Cómo se registra compatibilidad multitécnica con evidencia y excepciones? ¿Cómo resolver unidades contradictorias sin sobreescribir ERP? ¿Qué contenido se comparte entre envases y qué restricciones son específicas?

## C08 · Espátulas y herramientas

### 1. Descripción y relevancia

Incluye las seis espátulas Titan Arts incorporadas por la ampliación de Wave 2 y seis accesorios/herramientas adicionales. Contrasta numeración de modelo con forma funcional, dimensiones y productos independientes.

### 2. Población real y 3. Estados

| Caso | SKU | APPROVED | PROVISIONAL | READY | BLOCKED |
| --- | --- | --- | --- | --- | --- |
| C08 | 12 | 0 | 12 | 5 | 7 |

### 4. Gamas y agrupaciones existentes en Analytics

| ID Analytics (matriz) | Nombre comercial Analytics | SKU actuales |
| --- | --- | --- |
| G-HERRAMIENTAS-Y-AUXILIARES-FABER-CASTELL-DUST-FREE-BORRADO-DE-GRAFITO | Faber-Castell · Dust Free · Borrado de grafito | 1 |
| G-HERRAMIENTAS-Y-AUXILIARES-FABER-CASTELL-GRIP-TRIO-CON-DEPOSITO | Faber-Castell · GRIP Trio · Con depósito | 1 |
| G-HERRAMIENTAS-Y-AUXILIARES-TALENS-DIFUMINOS-992900-PAPEL-PRENSADO-GROSORES | Talens · Difuminos 992900 · Papel prensado · grosores | 1 |
| G-HERRAMIENTAS-Y-AUXILIARES-TALENS-PALETA-LAVABLE-90612548-POCILLOS-DE-PLASTICO | Talens · Paleta lavable 90612548 · Pocillos de plástico | 1 |
| G-HERRAMIENTAS-Y-AUXILIARES-TALENS-POCILLOS-PARA-MEDIOS-METALICO-CON-TAPA | Talens · Pocillos para medios · Metálico con tapa | 1 |
| G-HERRAMIENTAS-Y-AUXILIARES-TITAN-ARTS-ESPATULAS-23XX-MEZCLA-Y-APLICACION | Titan Arts · Espátulas 23xx · Mezcla y aplicación | 6 |
| G-HERRAMIENTAS-Y-AUXILIARES-TITAN-ARTS-PALETA-DE-PAPEL-DESECHABLE-PAPEL-DESPRENDIBLE | Titan Arts · Paleta de papel desechable · Papel desprendible | 1 |

Agrupaciones históricas complementarias, vinculadas por código y conservadas como propuestas de otra fuente:

Sin vínculos a una gama definida de coherence para estos SKU. Esto no invalida sus vínculos en la matriz vigente.

### 5. Ejemplos reales

| Código ERP exacto | Descripción ERP exacta | Ref. fabricante en matriz | Aprobación / calidad |
| --- | --- | --- | --- |
| `8712079503925` | ESPATULA TITAN 2311 | 127542311 | PROVISIONAL / BLOCKED |
| `8712079503932` | ESPATULA TITAN 2312 | 127542312 | PROVISIONAL / BLOCKED |
| `8712079503949` | ESPATULA TITAN 2314 | 127542314 | PROVISIONAL / BLOCKED |
| `8712079503956` | ESPATULA TITAN 2316 | 127542316 | PROVISIONAL / BLOCKED |
| `8712079503963` | ESPATULA TITAN 2323 | 127542323 | PROVISIONAL / BLOCKED |
| `8712079503970` | ESPATULA TITAN 2324 | 127542324 | PROVISIONAL / BLOCKED |
| `8712079339500` | POCILLO METAL 40MM DOBLE TAPA | 92500842 | PROVISIONAL / READY |
| `8712079343163` | PALETA PLASTICO RECTANGULAR 16X27 | 90612548 | PROVISIONAL / READY |
| `8712079504007` | TITAN PALETA DESECHABLE 40H 22.5X30CM | 127545070 | PROVISIONAL / READY |
| `8712079299606` | SET DIFUMINOS X 3 | 99290033 | PROVISIONAL / BLOCKED |
| `4005402838998` | AFILALAPICES FABER CASTELL GRIP 3 GROSOR | No informada | PROVISIONAL / READY |
| `9556089871204` | GOMA DUST FREE BLANCA | 09187120 | PROVISIONAL / READY |

### 6. Presentaciones existentes

**6 espátulas individuales Titan 23xx**, referencias de modelo 2311, 2312, 2314, 2316, 2323 y 2324. Referencias de fabricante en matriz: `127542311`, `127542312`, `127542314`, `127542316`, `127542323`, `127542324`. Todos los modelos están realmente en Ecommerce y son PROVISIONAL/BLOCKED; no se limita el caso a las dos seleccionadas originalmente.

Otros seis SKU: set de tres difuminos; pocillo metálico de 40 mm doble tapa; paleta plástica rectangular 16×27; paleta desechable de 40H y 22.5×30CM; afilalápices GRIP 3 GROSOR; goma Dust Free blanca. Son seis productos distintos, no seis variantes de espátula. El afilalápices «3 GROSOR» no se interpreta como pack de tres afilalápices, y un bloc de paleta de 40 hojas no es un set de 40 herramientas.

### 7. Posibles dimensiones de variante

**HIPÓTESIS:** forma y función dentro de las espátulas; tamaño cuando exista evidencia; grosor para difuminos si se documenta; dimensiones y material para paletas. Los números 2311/2312/etc. son modelos, **no dimensiones ni un orden de anchura**. Con los datos actuales no se puede formar una matriz modelo × forma × tamaño. Para el set de difuminos se conoce la cantidad 3, sin identificar sus tallas ni códigos individuales.

### 8. Atributos técnicos observables

Número/modelo y referencia de fabricante de las espátulas; no hay forma geométrica, longitud de hoja, anchura, material o flexibilidad en esos nombres. La agrupación «Mezcla y aplicación» es una descripción funcional de Analytics que se atribuye como tal, sin asignar a cada modelo una función distinta.

En otros SKU: METAL, 40MM, DOBLE TAPA, PLASTICO RECTANGULAR, 16X27 sin unidad explícita, 40H y 22.5X30CM cuando están escritos. La falta de unidad en 16X27 no se completa por analogía. «Papel prensado», «con depósito» y otras propiedades de los nombres comerciales Analytics se mantienen como afirmaciones de esa fuente, no como atributos observados físicamente.

### 9. Información potencialmente compartida

**HIPÓTESIS:** contenido general de la serie de espátulas, cuidados y técnicas compatibles si se documentan; información específica de forma/medidas por referencia. Los accesorios independientes podrían relacionarse por etapa creativa o técnica sin compartir una jerarquía obligatoria ni un selector de variante.

### 10. Ambigüedades, excepciones y límites

La propuesta histórica priorizaba 2312 y 2323; la matriz vigente amplió a **gama completa de seis**, criterio documentado en «Auditoría de cierre». Se analiza la representación actual completa, sin reaplicar la selección antigua. Hay siete BLOCKED: las seis espátulas y `8712079299606` SET DIFUMINOS X 3; todos siguen participando en diseño.

Las espátulas están en familia ACCESORIOS y no HERRAMIENTAS. Los difuminos están en LAPIZ - TECNICA SECA/ARTICULOS VARIOS; la goma también tiene subfamilia genérica. El afilalápices carece de referencia de fabricante en esta matriz. La paleta desechable aparece sin gama histórica de coherence, pero tiene grupo explícito en la matriz vigente. No se añaden otras espátulas externas para completar formas desconocidas.

### 11. Preguntas para el PIM

¿Son las espátulas modelos funcionales distintos o variantes dentro de una agrupación de compra? ¿Qué mínimo de forma/dimensiones exige un selector útil? ¿Cómo representar accesorios independientes y sets sin componentes identificados? ¿Cómo vincular herramientas a varias técnicas sin confundir esa relación con ser variantes? ¿Cómo mantener un producto provisional bloqueado disponible para enriquecimiento?

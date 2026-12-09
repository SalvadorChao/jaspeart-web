# Fase 2B · Patrones, excepciones y preguntas de modelización

Fecha: **2026-12-09**. Evidencia: snapshot de 907 Product y [banco C01–C08](02-representative-cases.md), con 849 SKU distintos. Fuentes, reglas y validaciones: [perfil global](01-catalog-profile.md). Este documento no diseña entidades ni el esquema físico; fija problemas que se contrastarán en los siguientes bloques.

## 1. Gamas comerciales y agrupaciones de compra: evidencia prioritaria

**HECHO:** las 69 agrupaciones vigentes de Analytics representadas en Ecommerce son unidades utilizadas para selección y completitud comercial, con granularidades distintas. C01 está dividido por capacidad y presentación; C04 mezcla ocho individuales y un estuche en el grupo PC-3M; C06 distingue series y sets; C07 separa capacidades de productos relacionados. Por ello, copiar automáticamente un grupo de Analytics a una única ficha comprable o a una única gama PIM no está respaldado por la evidencia.

**HIPÓTESIS A CONTRASTAR:** una serie podría servir de paraguas a varias agrupaciones de compra; una agrupación de Analytics podría necesitar separarse para compra, o varias agrupaciones de capacidades podrían necesitar reunirse. Son alternativas de comportamiento, sin decidir aún representación de datos.

| Patrón | Casos y evidencia actual | Necesidad que debe contrastarse |
| --- | --- | --- |
| Serie comercial amplia | C01 Standard Series: 268 individuales + 2 sets; C05 siete tipos 1264 | Contenido común con varias formas de selección |
| Modelo dentro de una serie | C04 solo PC-3M actual; PC-5M y otros modelos son externos | Distinguir familia comercial, modelo y ficha de compra sin generar SKU externos |
| Una dimensión principal de variante | C06 talla dentro de 191/194/294/295/296; C07 acabado en barnices 75 ml | La dimensión útil depende de función/serie y de evidencia |
| Variantes multidimensionales | C01/C02 color × volumen; C03 color × presentación; C05 tipo × formato × hojas/orientación | Expresar solo combinaciones observadas y dependencias |
| Combinaciones inexistentes o no identificadas | C01 profundidad desigual; C02 Winton 49 tokens compartidos, 11/5 exclusivos; nombres sin token | Diferenciar no presente en snapshot, sin dato y conflicto |
| Productos independientes | C07 limpiador, jabón, enmascarador; C08 goma, afilalápices, pocillo | Permitir productos sin selector de variantes |
| Sets y estuches | C01/C02/C03 sets; C04 estuche; C06 tres sets; C08 difuminos ×3 | Identidad y contenido propios, composición a veces incompleta |
| Información común entre SKU | C01 técnica/serie, C06 forma/pelo según Analytics, C05 tipo de papel | Definir alcance, excepción y procedencia antes de heredar |
| Color reutilizado entre formatos | C03 72 tokens en tubo y medio godet; C01 105 en cuatro capacidades | Validar identidad cromática sin confundirla con pigmento o equivalencia entre marcas |
| Atributos específicos por tipo | C05 gramaje/hojas/grano; C06 talla/forma/pelo; C04 punta/modelo; C08 medidas de herramienta | Distinguir dato desconocido, no aplicable y en conflicto |
| Compatibilidad multitécnica | C06 óleo/acrílico; C05 Mix Media; C07 relaciones de Analytics con Acrílico/Óleo | Relación con evidencia y alcance por producto, sin exclusividad de taxonomía |
| Jerarquía comercial insuficiente | C06 296 bajo marca ERP Amsterdam; sets mezclan series; tablillas cruzan marcas/familias ERP | Conservar identidad y clasificaciones originales junto con interpretación comercial |
| Varias fuentes de agrupación | 752 SKU de los casos tienen matriz + coherence; 97 solo matriz | No aplanar relaciones históricas y vigentes ni equiparar selección con modelización |


## 2. Qué permite afirmar cada nivel de evidencia

Los valores de Product y sus relaciones son hechos del snapshot, no necesariamente verdades comerciales corregidas. Las agrupaciones, técnicas y atributos de Analytics son hechos de esa fuente, con su carácter de propuesta y sus advertencias. El etiquetado funcional del CSV es una hipótesis explícita. Ni la pertenencia a APPROVED, ni READY, ni el precio prueban completitud PIM, coherencia cromática o vigencia de fabricante.

Ejemplos de diferencia entre desconocimiento y ausencia: `format` NULL en todo Fabriano 1264 no elimina sus tamaños literales; la falta de PC-5M en Ecommerce no elimina el modelo del contexto externo; un color sin token no demuestra que falte su combinación; una serie 195 dentro de un set no incorpora su pincel individual. La futura decisión de diseño debe preservar estas distinciones.

## 3. Excepciones que deben permanecer como casos de prueba de diseño

| ID de evidencia | Caso / código(s) | Hecho o límite | Pregunta que protege |
| --- | --- | --- | --- |
| E01 | C01: 8712079395209 / 8712079533137 | GRIS PAYNE y ROJO METALICO comparten token 708 en 20 ml, con ref. fabricante distintas | ¿Cómo evitar que un token literal fusione colores? |
| E02 | C02: 8712079220525 / 8712079220556; 8712079220587 / 8712079220594 | Dos pares de nombres distintos comparten 224 y 269 en 60 ml | ¿Cómo conservar conflicto y cantidades de SKU en una matriz? |
| E03 | C02: 0094376910759 / 0094376910810; 884955099834 / 884955099841 | Dos referencias de fabricante reutilizadas con nombres distintos | ¿Puede una referencia de fabricante ser alias sin ser clave de identidad? |
| E04 | C03: 8712079046569 / 8712079417598 | Dos tubos GOMAGUTA; antiguo sin token y moderno 238; refs. 20012380 / 20012381 | ¿Cómo registrar posible equivalencia sin fusión automática? |
| E05 | C06: 11 SKU 296 desde 8712079174545 | Marca ERP AMSTERDAM; agrupación comercial Van Gogh; todos BLOCKED | ¿Cómo corregir interpretación comercial sin perder original ERP ni excluir enriquecimiento? |
| E06 | C06: 8712079526160 y 8712079330446 | 0/2 literal; set 191/195/194; sin 195 individual actual | ¿Cómo representar numeración y composición incompleta? |
| E07 | C06, EXTERNO: 8712079169480 / 8712079526238 | Alerta C10 histórica de 191 nº12; ninguno actual | ¿Cómo conservar contexto sin contaminar el universo de SKU? |
| E08 | C01: 8712079159139; C07: 8712079379865 | 1 LITRO y 250ML en nombre con format NULL | ¿Qué fuente prevalece y qué se conserva al proponer una normalización? |
| E09 | C07: 8426296010103 | 100 ML estructurado ERP frente a 100 g comercial Analytics | ¿Cómo registrar desacuerdo de unidades sin conversión infundada? |
| E10 | C05: 8001348212201 y los Esbozo A4 | Bristol A4 sin hojas; dos A4 Esbozo sin diferenciación completa de orientación | ¿Cómo impedir completar atributos por analogía? |
| E11 | C04: 3701614901338 | Estuche 8 PC3M junto a 8 individuales en el mismo grupo de Analytics | ¿Cómo separar surtido, composición y variante color? |
| E12 | C08: Titan 2311/2312/2314/2316/2323/2324 | Seis modelos presentes; forma y dimensiones no informadas | ¿Hay base suficiente para variantes funcionales o solo para una agrupación? |
| E13 | C07: IDs Titan MEDIOS-ACRILICOS-FLUIDOS | ID y contenido comercial discrepan: el producto dice óleo | ¿Cómo evitar derivar semántica técnica de un identificador histórico? |


## 4. Preguntas para las próximas decisiones, por orden del encargo

### Gamas y agrupaciones comerciales

1. ¿Qué significa gama en JaspeArt: una serie del fabricante, una propuesta de surtido Analytics, un paraguas editorial o una unidad de compra? ¿Qué evidencia y denominación necesita cada uso?
2. Para Standard Series, ¿se desea una compra conjunta de color/capacidad o fichas por presentación? Para POSCA, ¿el punto de entrada es modelo, color o estuche? Para Fabriano 1264, ¿por tipo de papel/uso o por la serie paraguas?
3. ¿Cómo conservar relaciones entre fuentes cuando una agrupación vigente reúne individuales y sets, o cuando otra separa todos los volúmenes? ¿Cómo se registra una decisión comercial sin alterar una relación histórica?
4. ¿Qué artículos se muestran como productos independientes y cuáles admiten un selector? C08 necesita esa decisión sin contar todavía con formas de espátula verificadas.

### Variantes

5. ¿Cuándo un eje expresa una variante intercambiable del mismo producto y cuándo diferencia un modelo o función? C07 acabado/volumen y C06 serie/forma/talla aportan contraejemplos útiles.
6. ¿Cómo se identifican y seleccionan combinaciones reales con valores faltantes, conflictos y códigos históricos paralelos? El selector no debe sugerir todas las combinaciones posibles.
7. ¿Qué pruebas permiten declarar identidad de color entre presentaciones? C03 ofrece 72 tokens compartidos, pero C01/C02 demuestran que un número repetido no basta. ¿Cómo se mantiene el alcance marca/serie sin equivalencias cromáticas automáticas entre marcas?
8. ¿Cómo se distinguen SKU compuesto, número de componentes y variantes de presentación? ¿Puede describirse un estuche antes de conocer sus componentes exactos?

### Atributos, cromática, contenido y taxonomía

9. ¿Qué atributos son aplicables por tipología y cuáles pueden quedar sin informar? ¿Qué controles impedirán que hojas, talla, calibre y número de modelo se confundan?
10. ¿Cómo se atribuyen al SKU, a una serie o a un color los datos que parecen compartidos, y cómo se expresan excepciones? Sin imágenes actuales no se han probado reglas de herencia visual.
11. ¿Cómo se conserva dato ERP, interpretación de Analytics, hipótesis y corrección aprobada, con fuente y fecha? ¿Qué decisión resuelve conflictos como Escoda o referencias Winton repetidas?
12. ¿Cómo se relacionan taxonomía comercial, técnica artística y etapa creativa sin forzar una jerarquía exclusiva? «Gama necesidad» expresa aporte potencial y no certificación técnica universal.

### Gobierno y enriquecimiento posterior

13. ¿Quién valida equivalencias de códigos, unidades, composición y atributos técnicos? ¿Qué datos mínimos exige cada decisión y qué queda pendiente?
14. ¿Cómo se mantiene disponible para trabajo PIM un PROVISIONAL o BLOCKED, conservando independiente el gate de publicación? Este discovery ya incluye los 40 BLOCKED, sin aprobar ni publicar ninguno.
15. ¿Cómo se registra una actualización del banco cuando crezca el catálogo, manteniendo el corte original, reglas reproducibles y contexto externo separado?

## 5. Uso del banco y criterio de continuidad

El banco es reutilizable por código ERP exacto y por C01–C08. Para contrastar una alternativa futura se debe comprobar al menos: una serie multivolumen incompleta (C01/C02), una presentación cromática cruzada (C03), un modelo con set independiente (C04), atributos dependientes del tipo de papel (C05), una identidad comercial que cruza marca ERP y equivalencias externas (C06), función/acabado/capacidad (C07) y modelos funcionales con atributos ausentes (C08).

**Propuestas pendientes, no decisiones:** usar esas preguntas como agenda de los bloques 2 y 3; solicitar interpretación comercial de los conflictos cuando esos bloques lo requieran. No se inicia ahora investigación externa, validación de fabricante ni enriquecimiento con IA. Tampoco se propone aún un número de entidades, tablas, claves, relaciones de herencia, migraciones o esquema Prisma.

La caracterización termina aquí. Los cuatro entregables y WORKLOG son el resultado autorizado; aprobación de productos, sincronización, cambios en Analytics, frontend, base de datos, commit y push quedan fuera de esta sesión.

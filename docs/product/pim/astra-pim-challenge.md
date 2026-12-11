# Prompt para Codex — ASTRA · Challenge arquitectónico PIM JaspeArt

> Encargo histórico aplicado al candidato v0.7. El diseño conceptual vigente es [PIM v0.8](pim-modelv0.8.md).

Actúa como arquitecto senior independiente de PIM, modelización de datos, PostgreSQL/Prisma y ecommerce. Tu misión es **cuestionar**, no validar por cortesía, el diseño candidato v0.7 de JaspeArt. No eres su implementador en esta sesión.

## Contexto y fuentes

Repo `SalvadorChao/jaspeart-web`, worktree de `feat/v1-catalog-integration`. Lee `docs/product/pim/pim-model.md` completo, `docs/product/pim/discovery/01-catalog-profile.md`, `02-representative-cases.md`, `03-modeling-challenges.md`, `representative-skus.csv`, `prisma/schema.prisma`, migraciones y sincronizador actuales, y las secciones relevantes de `docs/product/ecommerce-data-model.md` y WORKLOG si existe. Comprueba el estado real de la rama. No supongas que el esquema conceptual está implementado. Si falta una fuente, indícalo; no simules haberla leído. Si detectas inconsistencias documentales, distingue evidencia, hipótesis y decisiones.

## Encargo

Realiza un challenge exigente pero proporcional a una pyme y al catálogo actual (907 SKU, 849 representados por ocho casos). Propón una alternativa más sencilla cuando sea realmente mejor, explicando qué capacidad conserva y qué coste desplaza. No defiendas una tecnología por moda ni construyas un PIM empresarial genérico. No hagas un rediseño completo por el mero número de entidades.

Contrasta especialmente:

1. Necesidad de ProductRange, RangePresentation, RangeColor y atributos dinámicos; imágenes comunes por presentación/color y packshot SKU. Ejes ortogonales frente a jerarquía de variantes o atributos planos.
2. Invariantes de identidad, relaciones, marca ERP/comercial, coherencia de gama y padre, color principal/secundario y técnica N:M. Protección del sincronizador, UUID y gate de publicación.
3. Persistencia de atributos: tabla común con cuatro FK, JSONB tipado frente a columnas tipadas u otra alternativa simple; validación, restricciones reales de PostgreSQL/Prisma, listas, unidades, índices, facetas y consultas. Identifica qué debe garantizar BD frente a aplicación.
4. Herencia y ResolvedProduct: prioridades, conflictos de ejes, no aplicable, excepción específica desconocida, sets descriptivos y cambio de pertenencia. Pon contraejemplos concretos.
5. Automatización y gobierno: extracción en bloque, trazabilidad por dato, aceptación humana de cambios por lotes, protección de correcciones, concurrencia/idempotencia, cambios compartidos, falta de datos. Propuesta mínima, no workflow complejo. Delimita primera carga vs actualización sin inventar una decisión de negocio.
6. Contenido e imágenes: descripción IA individual persistida, recursos compartidos con asociaciones y procedencia, obsolescencia, alcance y galería efectiva. Mínimo comercial para publicar, sin exigir completitud técnica.
7. Flexibilidad web: selector de variantes basado en SKU reales, filtros por familia cromática/técnica/atributos, navegación no acoplada a gama. Rendimiento razonable para 907 y crecimiento de catálogo, sin benchmarks inventados.
8. Revisa C01–C08 y E01–E13. Comprueba los 58 SKU fuera del banco cuando estén accesibles con evidencia de solo lectura; si no puedes, indica la limitación. No inventes datos de fabricante, equivalencias ni composiciones. Señala contradicciones en los recuentos documentales si existen.
9. Evolución incremental: impacto sobre esquema/migraciones existentes, secuencia mínima de diseño lógico y piloto que reduzca el riesgo.

## Entregable

Devuelve un único informe de challenge en la respuesta, ordenado por relevancia:

- Veredicto global: conservar, ajustar o replantear, y por qué.
- Hallazgos críticos/altos/medios, con referencia concreta a documento/código/caso, contraejemplo, consecuencia y propuesta de resolución. Distingue defectos reales de riesgos hipotéticos y decisiones aún abiertas. No infles la lista con preferencias estéticas.
- Alternativas de arquitectura solo si mejoran el equilibrio; comparación de complejidad, integridad, automatización y navegación. Recomienda una.
- Decisiones que debemos tomar antes de implementar y qué puede aplazarse; si no hay problema material en un bloque, dilo.
- Diseño lógico mínimo candidato (sin código ni migraciones ejecutables) y estrategia de validación/piloto, si la evidencia lo permite.

No escribas el mismo informe en varios archivos. No implementes, no modifiques archivos, no ejecutes migraciones, no apliques cambios en BD, no consultes producción, no hagas commit/push ni cambies estados comerciales. Si consultas datos locales, exclusivamente lecturas autorizadas; no expongas credenciales. No hagas una cadena de auditorías adicionales: entrega un challenge único, accionable y suficientemente fundamentado para decidir y avanzar.

# WORKLOG — JaspeArt Web

Registro cronológico de actividad de los agentes que trabajan en el repositorio. Complementa el historial de Git; no lo sustituye.

- Reglas y campos: ver [AGENTS.md](./AGENTS.md) → *Agent Working Agreement*.
- Append-only: añadir entradas al final. No reescribir entradas anteriores salvo corrección explícita y marcada.
- Convenciones: `N/A` = no aplica; `NOT_VERIFIED` = no verificable con Git ni evidencias disponibles; `RETROSPECTIVE` = reconstruida desde Git.

---

## WL-001 · RETROSPECTIVE · Baseline del proyecto

- **Fecha:** 2026-09-04 (fecha del commit)
- **Agente y modelo:** NOT_VERIFIED
- **TX:** N/A
- **Modo:** RETROSPECTIVE (modo original NOT_VERIFIED)
- **Commit base:** 13e46e9
- **Objetivo:** Según mensaje del commit, establecer la base del proyecto.
- **Acciones relevantes:** Añade `.github/copilot-instructions.md`, `backlog/28_08_2026_backlogweb.docx`, documentación en `docs/` (discovery, OQ, producto, UX, arquitectura) y placeholders en `reference/`.
- **Decisiones aprobadas:** NOT_VERIFIED
- **Propuestas pendientes:** NOT_VERIFIED
- **Pruebas y evidencias:** `git show --stat 2b64d8a`
- **Resultados:** Documentación y configuración base incorporadas.
- **Bloqueos:** N/A
- **Estado:** Completado (commit existente)
- **Siguiente paso:** N/A
- **Commit resultante:** 2b64d8a

---

## WL-002 · RETROSPECTIVE · Base de datos ecommerce con Prisma

- **Fecha:** 2026-09-08 (fecha del commit)
- **Agente y modelo:** NOT_VERIFIED
- **TX:** N/A
- **Modo:** RETROSPECTIVE (modo original NOT_VERIFIED)
- **Commit base:** 2b64d8a
- **Objetivo:** Según mensaje del commit, configurar la base de datos ecommerce con Prisma.
- **Acciones relevantes:** Añade `prisma/schema.prisma`, la migración `prisma/migrations/20260904191452_init_core_catalog_v0/migration.sql`, `package.json`, `package-lock.json` y `.env.example`.
- **Decisiones aprobadas:** NOT_VERIFIED
- **Propuestas pendientes:** NOT_VERIFIED
- **Pruebas y evidencias:** `git show --stat ebede18`
- **Resultados:** Esquema y migración inicial del catálogo core v0 incorporados.
- **Bloqueos:** N/A
- **Estado:** Completado (commit existente)
- **Siguiente paso:** N/A
- **Commit resultante:** ebede18

---

## WL-003 · RETROSPECTIVE · Sincronización reutilizable desde el DW

- **Fecha:** 2026-09-08 (fecha del commit)
- **Agente y modelo:** NOT_VERIFIED
- **TX:** N/A
- **Modo:** RETROSPECTIVE (modo original NOT_VERIFIED)
- **Commit base:** ebede18
- **Objetivo:** Según mensaje del commit, añadir una sincronización reutilizable del catálogo desde el DW.
- **Acciones relevantes:** Añade `integrations/dw_catalog_sync/` (código en `src/`, tests en `tests/`), `docs/architecture/dw-catalog-sync.md`.
- **Decisiones aprobadas:** NOT_VERIFIED
- **Propuestas pendientes:** NOT_VERIFIED
- **Pruebas y evidencias:** Tests presentes en `integrations/dw_catalog_sync/tests/` (`test_idempotency_logic.py`, `test_load_logic.py`). Ejecución NOT_VERIFIED.
- **Resultados:** Integración incorporada al repositorio.
- **Bloqueos:** N/A
- **Estado:** Completado (commit existente)
- **Siguiente paso:** N/A
- **Commit resultante:** d21f2a0

---

## WL-004 · RETROSPECTIVE · Esqueleto de la aplicación Next.js

- **Fecha:** 2026-09-08 (fecha del commit)
- **Agente y modelo:** NOT_VERIFIED
- **TX:** N/A
- **Modo:** RETROSPECTIVE (modo original NOT_VERIFIED)
- **Commit base:** d21f2a0
- **Objetivo:** Según mensaje del commit, crear el esqueleto de la aplicación Next.js.
- **Acciones relevantes:** Añade `next.config.ts`, `tsconfig.json`, `eslint.config.mjs`, `postcss.config.mjs` y `src/app/` (layout, page, globals.css).
- **Decisiones aprobadas:** NOT_VERIFIED
- **Propuestas pendientes:** NOT_VERIFIED
- **Pruebas y evidencias:** `git show --stat 6c4b4b3`
- **Resultados:** Aplicación base creada.
- **Bloqueos:** N/A
- **Estado:** Completado (commit existente)
- **Siguiente paso:** N/A
- **Commit resultante:** 6c4b4b3

---

## WL-005 · RETROSPECTIVE · Dirección visual V1

- **Fecha:** 2026-09-30 (fecha del commit)
- **Agente y modelo:** NOT_VERIFIED
- **TX:** N/A
- **Modo:** RETROSPECTIVE (modo original NOT_VERIFIED)
- **Commit base:** 6c4b4b3
- **Objetivo:** Según mensaje del commit, definir la dirección visual V1.
- **Acciones relevantes:** Añade `reference/design-v1/DESIGN_DIRECTION.md` e imágenes de referencia (`line-e/`, `lovable/`).
- **Decisiones aprobadas:** NOT_VERIFIED
- **Propuestas pendientes:** NOT_VERIFIED
- **Pruebas y evidencias:** `git show --stat ab1e632`
- **Resultados:** Documento de dirección visual incorporado como referencia.
- **Bloqueos:** N/A
- **Estado:** Completado (commit existente)
- **Siguiente paso:** N/A
- **Commit resultante:** ab1e632

---

## WL-006 · RETROSPECTIVE · Implementación visual ecommerce V1

- **Fecha:** 2026-09-30 (fecha del commit)
- **Agente y modelo:** NOT_VERIFIED
- **TX:** N/A
- **Modo:** RETROSPECTIVE (modo original NOT_VERIFIED)
- **Commit base:** 5d68363 (commit previo `chore: ignore historical visual prototypes`, solo ajusta `.gitignore`)
- **Objetivo:** Según mensaje del commit, implementar la experiencia visual ecommerce V1.
- **Acciones relevantes:** Añade páginas `src/app/` (home, `categoria/[slug]`, `producto/[slug]`, not-found), componentes de `catalog/`, `home/`, `layout/` y `product/`, y `src/lib/catalog/` con `mock-data.ts` (datos ficticios de desarrollo).
- **Decisiones aprobadas:** NOT_VERIFIED
- **Propuestas pendientes:** NOT_VERIFIED
- **Pruebas y evidencias:** `git show --stat 6ffed1b`. Ejecución NOT_VERIFIED.
- **Resultados:** Catálogo y páginas V1 con datos mock incorporados. Los datos mock no son datos reales de JaspeArt.
- **Bloqueos:** N/A
- **Estado:** Completado (commit existente)
- **Siguiente paso:** N/A
- **Commit resultante:** 6ffed1b

---

## WL-007 · RETROSPECTIVE · Carrito y checkout demo

- **Fecha:** 2026-09-30 (fecha del commit)
- **Agente y modelo:** NOT_VERIFIED
- **TX:** N/A
- **Modo:** RETROSPECTIVE (modo original NOT_VERIFIED)
- **Commit base:** 6ffed1b
- **Objetivo:** Según mensaje del commit, añadir carrito y flujo de checkout demo.
- **Acciones relevantes:** Añade `src/app/cesta/`, `src/app/checkout/`, `src/app/pedido/confirmado/`, `src/components/cart/`, `src/components/checkout/`, `src/lib/cart/cart.ts` y `src/lib/checkout/demo-order.ts`. Elimina `src/components/product/QuantityStepper.tsx`.
- **Decisiones aprobadas:** NOT_VERIFIED
- **Propuestas pendientes:** NOT_VERIFIED
- **Pruebas y evidencias:** `git show --stat c27be95`. Ejecución NOT_VERIFIED.
- **Resultados:** Flujo demo de carrito y checkout incorporado en la rama `feat/v1-cart-checkout`.
- **Bloqueos:** N/A
- **Estado:** Completado (commit existente)
- **Siguiente paso:** NOT_VERIFIED
- **Commit resultante:** c27be95

---

## WL-008 · Gobernanza: Agent Working Agreement y WORKLOG

- **Fecha:** 2026-11-24
- **Agente y modelo:** Asistente de IA con Copilot SDK en VS Code. Modelo NOT_VERIFIED.
- **TX:** N/A (sin identificador de tarea asignado)
- **Modo:** WRITE autorizado (solo `AGENTS.md` y `WORKLOG.md`)
- **Commit base:** c27be95 (HEAD de `feat/v1-cart-checkout`)
- **Objetivo:** Establecer un registro de actividad persistente y compartido para los agentes, con reglas de trabajo en `AGENTS.md`.
- **Acciones relevantes:**
  - `AGENTS.md`: añadida la sección *Agent Working Agreement* después del bloque `nextjs-agent-rules`, que se preserva sin cambios.
  - `WORKLOG.md`: creado con cabecera, convenciones y entradas WL-001 a WL-008.
  - No se ha ejecutado `git add`, `commit` ni `push`.
- **Decisiones aprobadas:** Estructura del WORKLOG, campos obligatorios y modos READ ONLY / WRITE autorizado, según la solicitud del usuario.
- **Propuestas pendientes:** Revisión humana de `AGENTS.md` y `WORKLOG.md`, y de las entradas RETROSPECTIVE antes de cualquier commit.
- **Pruebas y evidencias:** Verificación de rutas y commits citados con `git log` y `git show --stat`. Comprobación de que el bloque `nextjs-agent-rules` permanece intacto.
- **Resultados:** Ambos archivos listos para revisión.
- **Bloqueos:**
  - `PLAN.md`, `KNOWN_ISSUES.md`, `.vscode/` y el script pendiente de T14 no existen en el repositorio. No se han referenciado en el WORKLOG.
  - No hay identificadores TX/T-xx en commits ni en la documentación. Las entradas históricas usan N/A.
  - `AGENTS.md` y `CLAUDE.md` no están versionados (`??`). Su commit requiere decisión del usuario.
  - Cambios ajenos sin incluir: `M README.md`, `M docs/architecture/dw-catalog-sync.md`, `M docs/architecture/ecommerce-core-v0.md`, `M docs/oq/oq-ecommerce-data-model.md`, `M docs/product/ecommerce-data-model.md`, `?? docs/architecture/dw-ecommerce-catalog-contract-v1.md`, `?? docs/propuesta-negociov1/`, `?? tsconfig.tsbuildinfo`.
- **Estado:** Pendiente de revisión. Sin commit ni push.
- **Siguiente paso:** Revisar ambos archivos. Si se aprueba, indicar expresamente qué archivos incluir en el commit (solo `AGENTS.md` y `WORKLOG.md`) y autorizar commit y push.
- **Commit resultante:** N/A (pendiente de autorización)

---

## WL-009 · Fase 1B · Integración del catálogo contractual

- **Fecha** — 2026-12-09, Europe/Madrid.
- **Agente y modelo** — Codex, GPT-6.
- **TX** — FASE 1B.
- **Modo** — WRITE autorizado en el worktree de implementación y PostgreSQL aislado de pruebas.
- **Commit base** — `d21f2a0`, comprobado contra `origin/main`. Rama `feat/wave1-catalog-sync` en `../jaspeart-web-wave1`.
- **Objetivo** — Preparar la integración recurrente del catálogo aprobado y el procedimiento local para la primera carga.
- **Acciones relevantes** — Añadidos el contrato ejecutable en `integrations/dw_catalog_sync/`, la migración `20261209120000_wave1_catalog_contract` y la limpieza transaccional DEV por conjunto revisado. Conservados el checksum inicial y las líneas de trabajo de las otras ramas.
- **Decisiones aprobadas** — Identidad opaca por código, clasificaciones independientes, precio `numeric(18,4)`, gate en PostgreSQL, retirada de ProductRange y snapshot permanente con la unión de aprobados. Gamas, agrupaciones y variantes quedan en Fase 2 · PIM.
- **Propuestas pendientes** — N/A. La primera carga queda documentada en `docs/architecture/wave1-dev-load.md`.
- **Pruebas y evidencias** — 56 pruebas pytest correctas, incluidas transacciones y restricciones PostgreSQL. `prisma validate`, `migrate deploy`, `migrate status` y diff sin diferencias en la instancia de prueba. Copia custom de V0 restaurada con sus 96 UUID. Ensayo sintético con 92 bajas DEV, 772 altas, 4 UUID conservados, 775 READY, 1 BLOCKED y repetición sin actualizaciones.
- **Resultados** — Preflight local READ ONLY con 776 aprobados, 4 coincidencias y 92 residuos sin datos comerciales o dependencias detectadas. Prisma autenticó mediante introspección de solo lectura con la credencial local vigente cargada en memoria.
- **Bloqueos** — Autorización de Fase 1C pendiente para migrar, limpiar y cargar en DEV. La configuración original conserva la credencial anterior y el procedimiento documenta la inyección segura para la sesión autorizada.
- **Estado** — Implementación y pruebas completadas. Operaciones de Fase 1C pendientes.
- **Siguiente paso** — Revisar el worktree y ejecutar el procedimiento de Fase 1C tras autorización.
- **Commit resultante** — N/A.

---

## WL-010 · Fase 1C · Carga real Wave 1 en DEV

- **Fecha** — 2026-12-09, Europe/Madrid.
- **Agente y modelo** — Codex, GPT-6.
- **TX** — FASE 1C.
- **Modo** — WRITE autorizado para migración, limpieza y carga en `jaspeart_ecommerce` local y actualización de WORKLOG; DW en solo lectura.
- **Commit base** — `d21f2a0e370923074e9cba579b8b4738d8635c8a`; rama `feat/wave1-catalog-sync`, worktree `../jaspeart-web-wave1`.
- **Objetivo** — Migrar y cargar el catálogo contractual Wave 1 en DEV y verificar su reconciliación e idempotencia.
- **Acciones relevantes** — Verificadas conexiones, estado y checksum de migración inicial; aplicada `20261209120000_wave1_catalog_contract`; previsualizados y eliminados los 92 residuos DEV por las huellas revisadas; ejecutados dry-run, carga real y segunda carga real; efectuadas comprobaciones SQL y comparación de timestamps.
- **Decisiones aprobadas** — El propietario autorizó omitir la copia de seguridad previa exclusivamente para esta operación DEV. No se ejecutó `pg_dump` ni otro respaldo previo. Esta excepción no establece una política general.
- **Propuestas pendientes** — N/A.
- **Pruebas y evidencias** — Huella contractual `b48a44927586b6d47602d518e42a548cc8cbb55f182e5a2c54d42d1c89bf1840`; huella de los 92 residuos `6a4d93ff372dcc745fbe71043c720f5cd1b7a3bca47fff976ec7fd628ae36579`. Sin dependencias ni enriquecimiento protegidos detectados. `prisma migrate status` actualizado y `prisma migrate diff` sin diferencias. Dry-run: 772 altas, 4 actualizaciones, 0 errores. Reconciliación SQL: 0 discrepancias y 4 UUID conservados. Repetición real: 0 altas, 0 actualizaciones, 776 sin cambios; `price_synced_at`, `imported_from_dw_at` y `updated_at` sin cambios. Dry-run final: 776 sin cambios y 0 fuera de contrato. El DW se consultó con `default_transaction_read_only=on` y la huella contractual permaneció igual.
- **Resultados** — 776 productos, 775 READY, 1 BLOCKED con precio NULL y sin publicación, 0 publicados, 0 residuos, 754 pares tamaño/formato informados, 22 ausentes, 776 códigos únicos y 85 con ceros iniciales. Carga inicial: 772 altas y 4 actualizaciones.
- **Bloqueos** — N/A. La ausencia de modificaciones globales ajenas en DW fuera del snapshot contractual es NOT_VERIFIED.
- **Estado** — Fase 1C completada; migración, limpieza y cargas confirmadas en DEV. Sin commit ni push.
- **Siguiente paso** — Fase 1D solo cuando se solicite expresamente.
- **Commit resultante** — N/A.


---

## WL-011 · Fase 1D · Cierre técnico y consolidación

- **Fecha** — 2026-12-09, Europe/Madrid.
- **Agente y modelo** — Codex, GPT-6.
- **TX** — FASE 1D.
- **Modo** — WRITE autorizado para revisión, commits e integración en worktrees separados.
- **Commit base** — Catálogo en d21f2a0 y desarrollo visual en 7f23134.
- **Objetivo** — Cerrar la Fase 1 y combinar el catálogo contractual con el prototipo visual, carrito y checkout demo.
- **Acciones relevantes** — Revisión breve de integridad, solo lectura en DW, secretos, atomicidad, repetición y Wave múltiple. Consolidación en feat/wave1-catalog-sync e integración desde el historial visual publicado en feat/v1-catalog-integration. El único conflicto fue WORKLOG y se resolvió conservando la bitácora visual como prefijo íntegro y añadiendo las entradas de catálogo.
- **Decisiones aprobadas** — Preservar el trabajo local del árbol visual. Mantener el catálogo mock en frontend. El respaldo previo de la carga real se omitió por decisión del propietario, registrada en WL-010.
- **Propuestas pendientes** — Fase 2: gamas comerciales, agrupaciones de compra, variantes, atributos especializados, enriquecimiento PIM, imágenes reales y administración comercial. La adaptación del frontend a datos reales queda para el siguiente bloque de trabajo.
- **Pruebas y evidencias** — 56 pruebas Python correctas con PostgreSQL aislado. Prisma validate y generate, build Next.js 16.3.4 y comprobación TypeScript correctos en la integración. Migración inicial preservada byte a byte; los archivos de frontend, configuración y dependencias coinciden con el commit visual.
- **Resultados** — Fase 1C reconciliada según WL-010: 776 productos, 775 READY, 1 BLOCKED, 0 publicados y segunda carga sin cambios. En Fase 1D no se repitió la migración ni la carga real.
- **Bloqueos** — N/A para el cierre técnico.
- **Estado** — Fase 1 completada. Prototipo visual y catálogo contractual disponibles juntos.
- **Siguiente paso** — Adaptación posterior del frontend, previa autorización.
- **Commit resultante** — d550a60 en feat/wave1-catalog-sync y el merge que contiene esta entrada en feat/v1-catalog-integration.

---

## WL-012 · Fase 2A · Catálogo de trabajo OFFICIAL / PREVIEW

- **Fecha** — 2026-12-09, Europe/Madrid.
- **Agente y modelo** — Codex, GPT-6.
- **TX** — FASE 2A.
- **Modo** — WRITE autorizado para el sincronizador, las pruebas y Ecommerce DEV. Analytics consultado en READ ONLY.
- **Commit base** — `31a2ed8`, rama `feat/v1-catalog-integration`, worktree `../jaspeart-web-integrated`. La integración visual y transaccional se preservó.
- **Objetivo** — Incorporar la selección de trabajo de Wave 2 conservando la separación de aprobación, calidad y publicación.
- **Acciones relevantes** — Migración `20261209180000_catalog_commercial_status` aplicada en `jaspeart_ecommerce`. Implementados OFFICIAL, PREVIEW, validación de la lista gobernada en la vista Analytics, guardas de destino y reconciliación OUT_OF_SCOPE. Actualizado el manejo del tamaño sin formato según ADR-008.
- **Decisiones aprobadas** — OFFICIAL predeterminado. PREVIEW solo local DEV/test. El propietario autorizó explícitamente usar la credencial local existente en Analytics para lectura ante la ausencia de un rol dedicado. Se usaron `default_transaction_read_only=on` y `REPEATABLE READ, READ ONLY`, sin cambios de permisos.
- **Pruebas y evidencias** — 71 pruebas correctas con PostgreSQL aislado. `prisma validate` correcto y `migrate status` actualizado. PREVIEW SHA-256 `3d9a60eca42e6b6ba1e309d464f8e1f0c893e20139480efbd305a7335caa44fe`. OFFICIAL conservó su huella de Fase 1C. Comparados los doce campos comunes, los atributos de destino, los estados y los UUID.
- **Resultados** — Dry-run: 131 altas y 776 actualizaciones comerciales. Carga: 907 productos, 776 APPROVED, 131 PROVISIONAL, 0 OUT_OF_SCOPE, 867 READY, 40 BLOCKED, 0 publicados, 0 discrepancias y 776 UUID previos conservados. Segunda carga: 907 sin cambios, 0 altas, 0 actualizaciones y filas y timestamps idénticos.
- **Propuestas pendientes** — Diseño del modelo comercial PIM fuera de esta fase.
- **Bloqueos** — N/A.
- **Estado** — Fase 2A completada en DEV. Cambios del repositorio pendientes de revisión.
- **Siguiente paso** — Revisión del cambio y autorización posterior para versionarlo.
- **Commit resultante** — N/A.

---

## WL-013 · Cierre y versionado de Fase 2A

- **Fecha** — 2026-12-09, Europe/Madrid.
- **Agente y modelo** — Codex, GPT-6.
- **TX** — FASE 2A · Cierre.
- **Modo** — WRITE autorizado para WORKLOG, commit y push en `feat/v1-catalog-integration`.
- **Commit base** — `31a2ed824efbf353a3b3e502b1bdc5c367663518`, worktree `../jaspeart-web-integrated`.
- **Objetivo** — Consolidar el catálogo OFFICIAL / PREVIEW ya validado en DEV.
- **Acciones relevantes** — Revisión del diff, selección explícita de archivos de Fase 2A y comprobación de espacios, credenciales y artefactos en el conjunto a versionar.
- **Decisiones aprobadas** — Cierre mediante commit y push exclusivamente en `feat/v1-catalog-integration`. Se reutilizan las validaciones registradas en WL-012.
- **Pruebas y evidencias** — `git diff --check` sobre el commit preparado. Las 71 pruebas y la reconciliación de 907 productos corresponden a la ejecución de WL-012.
- **Resultados** — OFFICIAL/PREVIEW y la migración de estado comercial quedan consolidados con las pruebas y la documentación de Fase 2A.
- **Propuestas pendientes** — N/A.
- **Bloqueos** — N/A.
- **Estado** — Fase 2A cerrada.
- **Siguiente paso** — Fase 2B pendiente de autorización expresa.
- **Commit resultante** — El commit que contiene esta entrada.


---

## WL-014 · Fase 2B · Paso 1 · Caracterización del catálogo PIM

- **Fecha** — 2026-12-09, Europe/Madrid.
- **Agente y modelo** — Codex, GPT-6.
- **TX** — FASE 2B · Paso 1 · Discovery PIM.
- **Modo** — WRITE autorizado exclusivamente en `docs/product/pim/discovery/` y WORKLOG del worktree de integración. PostgreSQL y Analytics en READ ONLY.
- **Commit base** — `1786ac3757c7110ec19c86e25547a4909dd5ecf0`, rama `feat/v1-catalog-integration`, worktree `../jaspeart-web-integrated`. Analytics base `200dafefae442dc6353284e0fdf7c1e2dac7d682`, con fuentes locales vigentes y cambios preexistentes preservados.
- **Objetivo** — Preparar evidencias y ocho casos reutilizables para diseñar gamas, agrupaciones de compra, variantes y atributos sin cerrar el esquema PIM.
- **Acciones relevantes** — Lectura del esquema Prisma actual, WORKLOG y artefactos comerciales locales. Snapshot PostgreSQL con `default_transaction_read_only=on` y `REPEATABLE READ READ ONLY`; conciliación exacta de códigos con Excel, JSON incrustado del simulador y grupos históricos de coherence. Generados tres documentos y un CSV de 17 campos, sin precios ni exportación completa del catálogo. Procesamiento temporal fuera del repositorio.
- **Decisiones aprobadas** — Alcance documental autorizado por el encargo. No hay nuevas decisiones de entidades, agrupaciones PIM, variantes, equivalencias o aprobación comercial. Se incluyen PROVISIONAL y BLOCKED sin restricción de precio.
- **Propuestas pendientes** — Preguntas de los bloques de diseño posteriores en `03-modeling-challenges.md`; interpretación comercial futura de conflictos de color, referencia de fabricante, marca y unidades.
- **Pruebas y evidencias** — `01-catalog-profile.md` registra fuentes con SHA-256, SQL READ ONLY, reglas de casos y fragmentos de reproducción. Snapshot 18:51:14+01:00 y segunda lectura idénticos en los campos consultados. Coinciden los 7.219 pares gama/código entre Excel y HTML y el hash del Excel referenciado por el simulador. Los 907 códigos/descripciones coinciden con la matriz; 849 filas CSV únicas con valores de origen intactos, arrays de grupos alineados y recuentos por caso comprobados. Códigos citados contrastados con catálogo o fuentes externas identificadas. Validación documental y `git diff --check`.
- **Resultados** — 907 Product: 776 APPROVED, 131 PROVISIONAL, 867 READY, 40 BLOCKED, 0 publicados. Casos C01–C08: 270 / 315 / 151 / 9 / 21 / 44 / 27 / 12 SKU, sin solapes; 58 SKU restantes incluidos en perfil global. 69 grupos vigentes representados; 752 SKU del CSV tienen además grupo histórico de coherence y 97 solo grupo de matriz. Destacan 72 tokens cromáticos compartidos tubo/godet, mezcla de estuche e individuales POSCA, 11 pinceles 296 con marca ERP Amsterdam, colisiones de tokens y referencias de fabricante.
- **Bloqueos** — N/A para completar la caracterización. Formas de espátula, atributos técnicos ausentes, componentes exactos de sets y equivalencias siguen NO INFORMADOS/NOT_VERIFIED según el dossier; no impiden este entregable. Sin consultas externas a fabricantes ni enriquecimiento con IA.
- **Estado** — Caracterización completada; documentos preparados para revisión. Sin cambios en bases, Prisma, sincronización, Analytics o frontend; sin git add, commit ni push.
- **Siguiente paso** — Detenerse tras este discovery. El diseño de gamas y agrupaciones corresponde al siguiente encargo.
- **Commit resultante** — N/A.


---

## WL-015 ? Cierre y versionado de Fase 2B ? Paso 1

- **Fecha** ? 2026-12-09, Europe/Madrid.
- **Agente y modelo** ? Codex, GPT-6.
- **TX** ? FASE 2B ? Paso 1 ? Cierre.
- **Modo** ? WRITE autorizado para WORKLOG, commit y push exclusivamente de los cuatro entregables de discovery y su registro.
- **Commit base** ? `1786ac3757c7110ec19c86e25547a4909dd5ecf0`, rama `feat/v1-catalog-integration`, worktree `../jaspeart-web-integrated`.
- **Objetivo** ? Versionar y publicar la caracterizaci?n completada en WL-014.
- **Acciones relevantes** ? Revisi?n del alcance y del diff; comprobaci?n del CSV y de patrones sensibles; selecci?n expl?cita de los cinco archivos autorizados.
- **Decisiones aprobadas** ? El usuario autoriz? expresamente commit y push. No se ampl?a el alcance de dise?o ni implementaci?n PIM.
- **Propuestas pendientes** ? Preguntas de dise?o documentadas en `03-modeling-challenges.md`.
- **Pruebas y evidencias** ? Se mantienen las evidencias de WL-014. Revalidados 849 c?digos ?nicos, recuentos C01?C08, arrays de grupos y marcadores de hip?tesis. Comprobaci?n de espacios y alcance del conjunto preparado mediante Git. Sin nuevas consultas ni cambios de base de datos.
- **Resultados** ? Tres documentos y un CSV de discovery listos para versionado junto con las entradas WL-014 y WL-015; sin archivos ajenos.
- **Bloqueos** ? N/A.
- **Estado** ? Cierre autorizado; el resultado del commit y del push se comunica tras la verificaci?n remota.
- **Siguiente paso** ? Detenerse tras publicar esta caracterizaci?n; el dise?o posterior requiere otro encargo.
- **Commit resultante** ? El commit que contiene esta entrada.

---

## Consolidación de worktrees: preparación y bloqueo

- **Fecha:** 2026-12-11, Europe/Madrid.
- **Agente y modelo:** Codex, GPT-6.
- **TX:** Consolidación JaspeArt Web.
- **Modo:** WRITE autorizado; sin commit ni push.
- **Commit base:** `7f231341e82628f81d681bcabf951e3eb347c75d`, rama `feat/v1-cart-checkout`.
- **Objetivo:** Consolidar el desarrollo en `jaspeart-web`, rama `feat/v1-catalog-integration`, sin pérdida de trabajo.
- **Acciones relevantes:** Comprobación de Git, referencias y procesos; copia de cambios locales y recursos no reproducibles, verificada con SHA-256, fuera de los worktrees. No se retiraron worktrees ni se cambiaron ramas.
- **Decisiones aprobadas:** Consolidación autorizada por el usuario, condicionada a preservar el trabajo y verificar que no hay sesiones usando los worktrees auxiliares.
- **Propuestas pendientes:** Comprobar el cierre de sesiones y combinar con cuidado los cambios documentales locales con la rama de integración.
- **Pruebas y evidencias:** Copia en `C:\Users\slope.OMENZELDA\Documents\ProyectosCascada\automatic1111\jaspeart-backup-20261211-120107`; manifiesto SHA-256 de 26 archivos, incluidos ambos documentos PIM, configuración local y prototipos. GitHub confirmó las ramas y commits durante la inspección previa.
- **Resultados:** Copia verificada; ramas, stash y referencias conservados. La consolidación no se ha ejecutado.
- **Bloqueos:** `openfiles` informa de que la lista local de objetos abiertos no está habilitada y la consulta de recursos remotos devuelve acceso denegado. No se puede garantizar que ninguna sesión use los worktrees auxiliares. Un documento Word de la carpeta principal está abierto.
- **Estado:** Detenido antes de retirar worktrees o cambiar de rama.
- **Siguiente paso:** Confirmar que no hay sesiones usando los worktrees auxiliares y completar la consolidación, preservando también esta entrada.
- **Commit resultante:** N/A.
---

## Consolidación de worktrees: ejecución

- **Fecha:** 2026-12-11, Europe/Madrid.
- **Agente y modelo:** Codex, GPT-6.
- **TX:** Consolidación JaspeArt Web.
- **Modo:** WRITE autorizado; sin commit ni push.
- **Commit base:** `7f231341e82628f81d681bcabf951e3eb347c75d`; destino `d7517af988470441601eda6747af6a6ccfca8658`.
- **Objetivo:** Trabajar en `jaspeart-web` desde `feat/v1-catalog-integration`, preservando el trabajo local.
- **Acciones relevantes:** El usuario confirmó el cierre de las sesiones de los worktrees auxiliares. Copiados y verificados los recursos ignorados auxiliares y el nuevo `pim-modelv0.8.md`. Retirados ambos worktrees mediante Git; trasladadas las dependencias y el cliente generado de integración; cambiada la rama principal con combinación de cambios locales.
- **Decisiones aprobadas:** Conservar aparte los cambios ambiguos y mantener las versiones más recientes de integración, según el alcance autorizado.
- **Propuestas pendientes:** Revisar los cambios locales guardados para `docs/architecture/dw-catalog-sync.md` y `docs/oq/oq-ecommerce-data-model.md` antes de incorporarlos.
- **Pruebas y evidencias:** Copia y manifiestos en `C:\Users\slope.OMENZELDA\Documents\ProyectosCascada\automatic1111\jaspeart-backup-20261211-120107`; los tres documentos PIM locales coinciden por SHA-256 con la copia; 22 referencias coinciden con el inventario previo; `git fsck --full --no-reflogs`, `git diff --check`, lint y TypeScript sin errores. `git fsck` informó de objetos no referenciados, sin errores de integridad.
- **Resultados:** Un worktree en `feat/v1-catalog-integration`; ramas y stash conservados. Versiones anteriores de las dependencias principales conservadas en la copia. Sin cambios preparados para commit.
- **Bloqueos:** N/A.
- **Estado:** Consolidación completada; revisión documental pendiente.
- **Siguiente paso:** Revisar los documentos ambiguos y los cambios locales antes de cualquier commit.
- **Commit resultante:** N/A.
---

## Cierre documental de la consolidación

- **Fecha:** 2026-12-11, Europe/Madrid.
- **Agente y modelo:** Codex, GPT-6.
- **TX:** Cierre de consolidación JaspeArt Web.
- **Modo:** WRITE autorizado; commit y push autorizados a `feat/v1-catalog-integration`.
- **Commit base:** `d7517af988470441601eda6747af6a6ccfca8658`.
- **Objetivo:** Versionar la documentación PIM y el registro de consolidación sin incluir recursos locales ni cambios ambiguos.
- **Acciones relevantes:** Revisión de cambios; PIM v0.8 marcado como diseño conceptual vigente, v0.7 y el encargo ASTRA identificados como contexto histórico. Selección explícita de los tres documentos PIM y WORKLOG.
- **Decisiones aprobadas:** El usuario establece PIM v0.8 como documento de diseño vigente; sin cambios funcionales ni de bases de datos.
- **Propuestas pendientes:** Revisar el contrato DW y su alineación documental, así como los cambios locales no seleccionados y las versiones ambiguas conservadas en la copia de seguridad.
- **Pruebas y evidencias:** Inspección del diff y archivos seleccionados; búsqueda de patrones de credenciales sin mostrar valores; comprobaciones de Git antes de publicación.
- **Resultados:** Documentación conceptual y registro preparados para versionado selectivo; archivos locales y recursos no relacionados excluidos.
- **Bloqueos:** N/A.
- **Estado:** Cierre documental autorizado.
- **Siguiente paso:** Revisar la alineación del contrato DW y continuar el cierre lógico del PIM por separado.
- **Commit resultante:** El commit que contiene esta entrada.

---

## Cierre del diseño lógico y físico del PIM v0.8

- **Fecha:** 2026-12-11, Europe/Madrid.
- **Agente y modelo:** Codex, GPT-6.2 Sol.
- **TX:** Fase 2B · Cierre lógico y físico del PIM.
- **Modo:** WRITE autorizado para documentación. El preflight previo se realizó en READ ONLY.
- **Commit base:** `14f42f9376c14af27a1b2910ff97f7729a45b648`, rama `feat/v1-catalog-integration`.
- **Objetivo:** Persistir el diseño aprobado y el acceso local validado, y preparar la implementación incremental.
- **Acciones relevantes:** [Diseño lógico y físico](docs/product/pim/pim-physical-design.md) consolidado con el preflight, intervalo numérico definido por magnitud y unidad, y aceptación por impacto con operaciones cerradas. [Procedimiento local de solo lectura](docs/architecture/wave1-dev-load.md#conexión-postgresql-local-de-solo-lectura) referenciado desde `AGENTS.md`.
- **Decisiones aprobadas:** `pim-modelv0.8.md` como referencia funcional. ERP como maestro de origen. Las discrepancias de los pinceles 296 y demás datos maestros se resuelven en ERP y llegan a Ecommerce por DW.
- **Pruebas y evidencias:** Preflight local de PostgreSQL 17.7 en `REPEATABLE READ READ ONLY`, con `transaction_read_only=on` y `ROLLBACK`. Coinciden cinco tablas y 50 columnas con Prisma. Las tres migraciones tienen checksum coincidente. Se validaron 11 índices, cuatro FK y dos controles de calidad y publicación.
- **Resultados:** 907 SKU y códigos exactos del corte, 776 APPROVED, 131 PROVISIONAL, 867 READY, 40 BLOCKED, cero publicados, cero imágenes y cero relaciones huérfanas. Los 849 del CSV coinciden con la base en los campos comprobados.
- **Propuestas pendientes:** N/A para el cierre documental.
- **Bloqueos:** N/A para el cierre documental.
- **Estado:** Diseño aprobado y documentado. Implementación pendiente de autorización.
- **Siguiente paso:** Iniciar el incremento aditivo y probarlo en una instancia desechable cuando se autorice.
- **Commit resultante:** N/A.

---

## Fase 2B.1 · Núcleo PIM

- **Fecha:** 2026-12-11, Europe/Madrid.
- **Agente y modelo:** Codex, GPT-6.2 Sol.
- **TX:** Fase 2B.1.
- **Modo:** WRITE autorizado para código, migraciones y pruebas. Base principal consultada en READ ONLY. Aplicación solo en PostgreSQL desechable y aislado.
- **Commit base:** `14f42f9376c14af27a1b2910ff97f7729a45b648`, rama `feat/v1-catalog-integration`.
- **Objetivo:** Implementar el núcleo relacional del PIM conforme al [modelo v0.8](docs/product/pim/pim-modelv0.8.md) y al [diseño físico](docs/product/pim/pim-physical-design.md).
- **Acciones relevantes:** [Migración de núcleo](prisma/migrations/20261211130000_pim_core/migration.sql) con gamas, presentaciones, colores, diccionarios, valores tipados, técnicas, clasificación cromática y evidencia. [Migración de semillas](prisma/migrations/20261211130100_pim_dictionaries/migration.sql) reejecutable por claves naturales, sin asignar referencias del catálogo.
- **Decisiones aprobadas:** Se conserva `brand_id` como única marca efectiva. PIM solo acepta pertenencias nuevas coherentes con el ERP. Si el ERP corrige una marca, el sincronizador puede actualizarla y conservar la pertenencia almacenada y su evidencia para su posterior reconciliación efectiva.
- **Desviaciones justificadas:** `AttributeOption.kind` permite una FK compuesta y un `CHECK` que restringen las opciones a definiciones enumeradas. El registro de incidencias de origen queda para el incremento que implemente su tratamiento. Los datos se corrigen en ERP y llegan por DW.
- **Pruebas y evidencias:** 77 pruebas de pytest, 6 nuevas. Cubren reejecución, preservación de enriquecimiento tras sincronizar, integridad de gamas y clasificaciones, valores inválidos y rollback de datos y de DDL. Prisma validate, lint, comprobación TypeScript y build completados.
- **Resultados:** Las cinco migraciones se validaron desde cero y desde una copia aislada del esquema anterior. La comparación verificó las filas y columnas previas de las cinco tablas de catálogo, incluidos los 907 SKU, UUID y códigos. Prisma no detectó deriva en ninguna de las dos bases desechables. No se aplicaron migraciones en `jaspeart_ecommerce`.
- **Propuestas pendientes:** Incluir reconciliación de pertenencias y pruebas de concurrencia de escritores con la futura resolución y aceptación por impacto.
- **Bloqueos:** N/A.
- **Estado:** Fase 2B.1 implementada y validada en PostgreSQL aislado.
- **Siguiente paso:** Revisar el incremento antes de aplicarlo a la base principal o avanzar a la siguiente fase.
- **Commit resultante:** N/A.

---

## Puesta en servicio DEV de 2B.1 · Verificación detenida

- **Fecha:** 2026-12-11, Europe/Madrid.
- **Agente y modelo:** Codex, GPT-6.2 Sol.
- **TX:** Fase 2B.1 · Puesta en servicio DEV.
- **Modo:** WRITE autorizado para las dos migraciones sobre `jaspeart_ecommerce`, documentación y publicación selectiva condicionada a la verificación.
- **Commit base:** `14f42f9376c14af27a1b2910ff97f7729a45b648`, rama `feat/v1-catalog-integration`. La punta remota coincidía al inicio.
- **Objetivo:** Respaldar el catálogo y aplicar el núcleo PIM aprobado, conservando los datos previos.
- **Acciones relevantes:** Se obtuvo un snapshot local de solo lectura bajo el bloqueo del escritor DW. Se creó una copia custom fuera del repositorio y se leyó completa con `pg_restore`. Prisma aplicó `20261211130000_pim_core` y `20261211130100_pim_dictionaries`.
- **Copia:** `../jaspeart-local-backups/jaspeart_ecommerce-pre-pim-2b1-20261211-131648.dump`, 55.190 bytes. SHA-256 `5e6d395c7dd1d5201e82d5d64fdc8107c9e04fb927ae9e5ea47a292b25c9f00f`.
- **Pruebas y evidencias:** Tras aplicar, coincidieron todas las filas y columnas previas de las cinco tablas de catálogo, incluidos 907 SKU, UUID, códigos y estados. Se verificaron el historial y los checksums, el inventario de tablas, la conservación de restricciones e índices anteriores y la presencia y validez de las garantías físicas nuevas.
- **Incidencia:** El verificador se detuvo en `product_type_attribute` al encontrar 137 asociaciones frente a una expectativa manual de 138. El recuento estático del SQL de semillas confirma 137 pares únicos. El grupo específico de `ART_PAPER` tiene siete atributos. La comprobación usaba una expectativa errónea.
- **Resultados:** Las dos migraciones quedaron aplicadas en DEV. Se preservó el respaldo. Por la condición de parada, no se reanudó el despliegue después de identificar el error del verificador.
- **Propuestas pendientes:** Completar la verificación de los diccionarios con el recuento derivado de la semilla, ejecutar el diff y el estado de Prisma y, tras verificar, publicar el conjunto selectivo.
- **Bloqueos:** Puesta en servicio detenida según la instrucción de parada ante una comprobación fallida.
- **Estado:** Migraciones aplicadas, verificación final pendiente.
- **Siguiente paso:** Retomar las comprobaciones pendientes antes de preparar el commit. Fase 2B.2 sin iniciar.
- **Commit resultante:** N/A.

---

## Puesta en servicio DEV de 2B.1 · Cierre verificado

- **Fecha:** 2026-12-11, Europe/Madrid.
- **Agente y modelo:** Codex, GPT-6.2 Sol.
- **TX:** Fase 2B.1 · Cierre de verificación y publicación selectiva.
- **Modo:** Verificación en READ ONLY. Documentación, commit y push autorizados para el conjunto 2B.1.
- **Commit base:** `14f42f9376c14af27a1b2910ff97f7729a45b648`, rama `feat/v1-catalog-integration`.
- **Objetivo:** Completar la verificación de las dos migraciones DEV y resolver la incidencia de recuento registrada en la entrada anterior.
- **Acciones relevantes:** Comparación exacta del SQL versionado con PostgreSQL. Se corrigió de 138 a 137 la expectativa del verificador local después de comprobar los pares de tipología y definición, incluida su prioridad. Las semillas y los datos permanecen intactos.
- **Pruebas y evidencias:** Coincidencia exacta de 18 tipologías, 7 técnicas, 11 familias cromáticas, 39 definiciones, 46 opciones y 137 asociaciones. Verificadas 16 tablas nuevas, 74 restricciones nuevas validadas, 52 índices nuevos válidos y 5 triggers PIM activos. `prisma migrate diff --exit-code` sin diferencias y `prisma migrate status` con las 5 migraciones al día.
- **Resultados:** Se confirmó el cierre de la puesta en servicio DEV. La verificación anterior acreditó la conservación de los 907 SKU, UUID, códigos, estados y datos previos. Se conserva el respaldo previo fuera del repositorio.
- **Propuestas pendientes:** N/A para 2B.1.
- **Bloqueos:** N/A.
- **Estado:** Fase 2B.1 cerrada en desarrollo.
- **Siguiente paso:** Fase 2B.2 pendiente de autorización, sin iniciar.
- **Commit resultante:** El commit que contiene esta entrada.

---

## Fase 2B.2A · Discovery interno aprobado y contrato complementario propuesto

- **Fecha:** 2026-12-11, Europe/Madrid.
- **Agente y modelo:** Codex, GPT-6.2 Sol.
- **TX:** 2B.2A · Persistencia del discovery y propuesta DW → PIM.
- **Modo:** WRITE autorizado para documentación Web. PostgreSQL y Analytics en READ ONLY.
- **Commit base:** Web `1935cf5`, Analytics `200dafe`, sobre las ramas y artefactos ya presentes.
- **Objetivo:** Documentar la cobertura de las fuentes internas y validar una propuesta que conserve literales ERP y evidencia por fila.
- **Acciones relevantes:** [Discovery y SQL propuesto](docs/product/pim/discovery/04-internal-sources.md). Se compararon OFFICIAL y PREVIEW y se investigaron los nombres de imagen en staging, landing, documentación y árboles locales de ambos repositorios.
- **Decisiones aprobadas:** Discovery interno 2B.2A aprobado. El universo exploratorio es PREVIEW 907. La primera carga real se limita a los 776 aprobados de Wave 1, incluido su bloqueado. Wave 2 queda para diseño y pruebas antes de su revisión comercial y actualización ERP. Todo dato adicional del DW se entrega mediante vistas contractuales.
- **Propuestas pendientes:** Aprobar la vista complementaria, el aislamiento de acceso por modalidad y los estados de campo. La fuente física de imágenes requiere confirmación por el responsable del ERP.
- **Pruebas y evidencias:** Coberturas de fuentes y atributos separadas por Wave. SELECT en transacciones locales `REPEATABLE READ READ ONLY` con `ROLLBACK`. OFFICIAL 776 SKU y PREVIEW 907, con claves y estados idénticos al contrato operativo; PREVIEW coincide con Ecommerce local. Ocho casos de calidad ejecutados con CTE de prueba.
- **Resultados:** 908 observaciones de maestro para PREVIEW. El afilalápices `4005402838998` genera tres conflictos de imagen y conserva ambos juegos. Las referencias son nombres base sin rutas. La búsqueda local no localizó binarios correspondientes.
- **Bloqueos:** N/A para la propuesta. Repositorio original de imágenes pendiente de confirmación.
- **Estado:** Discovery persistido y propuesta preparada para aprobación. Vistas y datos intactos.
- **Siguiente paso:** Revisar el contrato antes de autorizar su implementación.
- **Commit resultante:** N/A.

---

## Fase 2B.2A · Alcance de referencias de imagen

- **Fecha:** 2026-12-11, Europe/Madrid.
- **Agente y modelo:** Codex, GPT-6.2 Sol.
- **TX:** 2B.2A · Ajuste del contrato DW → PIM.
- **Modo:** WRITE autorizado para documentación Web. PostgreSQL en READ ONLY.
- **Commit base:** Web `1935cf5`.
- **Objetivo y decisión aprobada:** Excluir `imagen1`, `imagen2` e `imagen3` del enriquecimiento interno y del [contrato propuesto](docs/product/pim/discovery/04-internal-sources.md). Se cierra la búsqueda de archivos referenciados por el ERP.
- **Acciones relevantes:** Retiradas las referencias de las columnas, los estados y las evidencias del SQL. Se conserva el diseño v0.8 de `MediaAsset` y `MediaLink`. La obtención queda en enriquecimiento externo y prioriza fuentes oficiales de fabricantes, calidad visual, correspondencia exacta y autorización de uso comercial.
- **Pruebas y evidencias:** SQL actualizado en `REPEATABLE READ READ ONLY`, con verificación de destino y `ROLLBACK`. OFFICIAL conservó 776 SKU y un bloqueado. PREVIEW conservó 907 SKU, 40 bloqueados y 908 observaciones. Las coberturas de referencia y `clacol` coinciden con la comprobación anterior.
- **Propuestas pendientes:** Aprobación del contrato complementario actualizado.
- **Resultados y estado:** Alcance actualizado en documentación. Vistas y datos intactos.
- **Bloqueos:** N/A.
- **Siguiente paso:** Revisar el contrato complementario antes de autorizar su implementación.
- **Commit resultante:** N/A.

---

## Fase 2B.2A · Recuperación del contrato DW → PIM tras interrupción

- **Fecha:** 2026-12-11, Europe/Madrid.
- **Agente y modelo:** Copilot (asistente de IA en Copilot SDK para VS Code); modelo NOT_VERIFIED.
- **TX:** 2B.2A · Recuperación y continuación de la implementación DW → PIM.
- **Modo:** WRITE autorizado para documentación Web y para SQL y vistas en el DW local. PostgreSQL consultado en `REPEATABLE READ READ ONLY` con el procedimiento de `pgpass.conf`.
- **Commit base:** Web `1935cf5`, Analytics `200dafe`.
- **Objetivo:** Retomar el encargo interrumpido de Codex e implementar en Analytics el núcleo de evidencia ERP y las proyecciones OFFICIAL y PREVIEW.
- **Estado encontrado (hecho verificado):** Codex solo llegó a persistir esta documentación (discovery y entradas 2B.2A) en Web, sin commit. En Analytics no existía SQL del contrato PIM. En `jaspeart` solo existían las cuatro vistas operativas y ninguna `dw.v_pim_*`. OFFICIAL devolvía 776 filas y PREVIEW 907. Sin commits ni pushes posteriores a `1935cf5` y `200dafe`.
- **Acciones relevantes:** Creados [v_pim_articulo_origen_v1.sql](../jaspeart-analytics/sql/dw/ecommerce/v_pim_articulo_origen_v1.sql) y [pim-articulo-origen-v1.md](../jaspeart-analytics/docs/ecommerce/contracts/pim-articulo-origen-v1.md) en Analytics. Referencia desde [dw-catalog-sync.md](docs/architecture/dw-catalog-sync.md) y estado actualizado en el [discovery](docs/product/pim/discovery/04-internal-sources.md).
- **Pruebas y evidencias:** `SELECT` de solo lectura del cuerpo aprobado: OFFICIAL 776 SKU (775 READY, 1 BLOCKED, 776 referencias, 737 `clacol`). PREVIEW 907 SKU (867 READY, 40 BLOCKED, 906 referencias, 746 `clacol`, 908 observaciones con fichero, fila y huella). Núcleo con 35.645 filas, una por `prod_cod` de `d_producto`.
- **Bloqueos:** La ejecución del script de despliegue en el DW local (incluido su ensayo con `ROLLBACK`) fue denegada por el sistema de permisos. No se creó ninguna vista y no se reintentó.
- **Estado:** SQL y documentación preparados. Despliegue, comprobación de idempotencia y validación sobre las vistas persistidas pendientes.
- **Siguiente paso:** Ejecutar el script con autorización, repetir los recuentos sobre las vistas, comprobar la reejecución y publicar de forma selectiva.
- **Commit resultante:** N/A. No se realizó commit ni push.

---

## Fase 2B.2A · Cierre del contrato DW → PIM

- **Fecha:** 2026-12-11, Europe/Madrid.
- **Agente y modelo:** Copilot (asistente de IA en Copilot SDK para VS Code); modelo NOT_VERIFIED.
- **TX:** 2B.2A · Cierre y despliegue del contrato DW → PIM.
- **Modo:** WRITE autorizado únicamente para crear las tres vistas PIM en PostgreSQL local `jaspeart`, documentación y publicación selectiva. Sin cambios en tablas ni datos maestros.
- **Commit base:** Web `1935cf5`, Analytics `200dafe`.
- **Objetivo:** Desplegar y validar las vistas del contrato y publicar de forma selectiva.
- **Acciones relevantes:** Ensayo con `ROLLBACK` y despliegue con `COMMIT` del script de Analytics, más reejecución. El primer ensayo abortó por un tipo esperado erróneo de `prod_cod` (`character varying(50)` en el ERP, no `text`). Se corrigió en el SQL y en el contrato. No quedó ninguna vista tras el ensayo fallido.
- **Pruebas y evidencias:** OFFICIAL 776 SKU (1 BLOCKED) y PREVIEW 907 SKU (40 BLOCKED), con 0 diferencias de código, estado y motivo frente a las vistas operativas. Dependencias directas exactas y sin Waves. Reejecución idempotente. Vistas operativas idénticas antes y después. Detalle en [pim-articulo-origen-v1.md](../jaspeart-analytics/docs/ecommerce/contracts/pim-articulo-origen-v1.md).
- **Resultados:** Contrato desplegado y validado en el DW local. `wave2_preview_v1_prepare.sql` incorporado al control de versiones en Analytics tras comprobar su correspondencia con el despliegue, sin reejecutarlo.
- **Propuestas pendientes:** Rol de consumo de mínimo privilegio en el DW. Consumidor PIM y primera carga de enriquecimiento limitada a Wave 1, fuera de este alcance.
- **Bloqueos:** N/A.
- **Estado:** Cerrado.
- **Siguiente paso:** Implementar el consumidor PIM sobre las proyecciones contractuales.
- **Commit resultante:** ver historial Git de la rama `feat/v1-catalog-integration`.

---

## Fase 2B.2B.1 · Ingestión de evidencias ERP

- **Fecha:** 2026-12-11, Europe/Madrid.
- **Agente y modelo:** Copilot (asistente de IA en Copilot SDK para VS Code); modelo NOT_VERIFIED.
- **TX:** 2B.2B.1 · Ingestión de evidencias internas.
- **Modo:** WRITE autorizado para la implementación, pruebas en PostgreSQL aislado, documentación y consultas de solo lectura sobre el DW real. Sin `git add`, commit ni push. Sin escrituras en el DW real ni en `jaspeart_ecommerce`.
- **Commit base:** Web `e7af568`, Analytics `6a91e67`.
- **Objetivo:** Primera etapa del pipeline de enriquecimiento: ingerir en `pim_evidence` las evidencias ERP de las proyecciones contractuales OFFICIAL y PREVIEW.
- **Acciones relevantes:** Nuevos módulos `pim_origin.py` (extracción en `REPEATABLE READ READ ONLY` y validación del contrato), `pim_evidence.py` (generación e ingestión) y `pim_evidence_cli.py` (`dw-pim-evidence`) en `integrations/dw_catalog_sync`. Reutilizan la transacción, el lock y la validación de destino PREVIEW existentes. Script de rol de mínimo privilegio `jaspeart_pim_dw_reader` preparado en Analytics (`sql/dw/ecommerce/pim_articulo_origen_consumer_role.sql`), sin ejecutar. Documentación en `docs/architecture/dw-catalog-sync.md`, `integrations/dw_catalog_sync/README.md` y el contrato de Analytics.
- **Decisiones de diseño (derivadas de lo aprobado):** una evidencia `erp_observation` por observación y una `sku_state` por SKU; huella SHA-256 sin `extracted_at` ni estado operativo; escritura `INSERT ... ON CONFLICT (fingerprint) DO NOTHING` porque `pim_evidence` es inmutable; conciliación por `product.erp_code` exacto; los códigos desconocidos se informan y se omiten sin crear `Product`; la procedencia incompleta se conserva con `provenance_complete=false`.
- **Pruebas y evidencias:** 108 pruebas superadas (15 unitarias nuevas y las de integración, incluidas dry-run, idempotencia, rollback a mitad, conflictos y ausencias, BLOCKED, códigos desconocidos y ceros iniciales, preservación de datos existentes, fuentes inválidas, PREVIEW solo en entorno local y rol de mínimo privilegio) con PostgreSQL 17 desechable en el puerto 55432. DW real, solo lectura: OFFICIAL 776 SKU (775 READY, 1 BLOCKED, 776 observaciones, sha256 `4d9afc6c7fdc00f56938483fda9c43255b04653caedf3f37642e92da80ab08fa`, 1552 evidencias únicas) y PREVIEW 907 SKU (867 READY, 40 BLOCKED, 908 observaciones, sha256 `0ee56126eff183ac4d4f1be5ce57399b4dea026a6aa9679c6bd1df28731cf946`, 1815 evidencias únicas). 0 observaciones con procedencia incompleta.
- **Resultados:** Etapa implementada y verificada. Pendiente solo la carga real, no autorizada en este encargo.
- **Propuestas pendientes:** Aprobación específica para crear el rol `jaspeart_pim_dw_reader` y su contraseña en el DW real. Carga de evidencias en `jaspeart_ecommerce` y siguientes incrementos (extracción, resolución de atributos, aceptación).
- **Bloqueos:** N/A. La instancia de pruebas se detuvo una vez por una interrupción de la herramienta y se reinició sin impacto.
- **Estado:** Implementado, sin versionar.
- **Siguiente paso:** Revisión, commit selectivo autorizado y primera ejecución real en dry-run contra `jaspeart_ecommerce`.
- **Commit resultante:** N/A.

---

## Fase 2B.2B.1 · Puesta en servicio DEV: primera carga de evidencias OFFICIAL

- **Fecha:** 2026-12-11, Europe/Madrid.
- **Agente y modelo:** Copilot (asistente de IA en Copilot SDK para VS Code); modelo NOT_VERIFIED.
- **TX:** 2B.2B.1 · Puesta en servicio en desarrollo.
- **Modo:** WRITE autorizado únicamente para crear el rol `jaspeart_pim_dw_reader` en el DW local y persistir las evidencias OFFICIAL en `jaspeart_ecommerce`. Sin ejecutar PREVIEW en apply. Sin modificar tablas ni datos maestros.
- **Commit base:** Web `e7af568` (implementación 2B.2B.1 aprobada y versionada en este mismo cierre), Analytics `6a91e67`.
- **Objetivo:** Crear el rol de consumo, validarlo y cargar por primera vez las evidencias ERP de los 776 SKU aprobados de Wave 1.
- **Acciones relevantes:** Línea base de `jaspeart_ecommerce` (huella de contenido por tabla). Creación del rol con credencial aleatoria en `pgpass.conf`. Verificación de privilegios conectando como el rol. Dry-run OFFICIAL, `--apply` fijado con `--expect-count 776` y `--expect-sha256 4d9afc6c…08fa`, y repetición del apply. La ingestión usó el rol nuevo para el DW; la URL no contiene contraseña.
- **Pruebas y evidencias:** Rol: lee las dos proyecciones (776 y 907) y es denegado en las otras 32 relaciones, sin DDL. Dry-run: 776 conocidos, 0 desconocidos, 1552 nuevas. Apply: 1552 nuevas (776 `erp_observation`, 776 `sku_state`). Repetición: 0 nuevas, 1552 existentes. Tras la carga, `pim_evidence` = 1552 filas con 1552 huellas distintas, `source_ref=dw:pim-articulo-origen-v1`, `method=IMPORT`, 2 evidencias por SKU, 776 SKU distintos (85 con cero inicial), todos `APPROVED` (775 READY y 1 BLOCKED). Los 131 `PROVISIONAL`: 0 evidencias. Los 907 `Product` y todas las demás tablas conservan idéntica huella de contenido y recuento; solo cambió `pim_evidence` (0 → 1552).
- **Resultados:** Primera carga real completada e idempotente. Sin generación de conocimiento comercial ni reglas de extracción.
- **Propuestas pendientes:** Siguientes incrementos del pipeline (extracción, resolución de atributos, aceptación). Cualquier carga de PREVIEW queda limitada a `development`/`test`.
- **Bloqueos:** Un duplicado de `\r` en `pgpass.conf` por la escritura desde Python se detectó antes de usar el rol y se corrigió sin imprimir valores.
- **Estado:** Cerrado. Roles y credenciales fuera del control de versiones.
- **Siguiente paso:** Incremento de extracción/resolución sobre las evidencias cargadas.
- **Commit resultante:** ver historial Git de la rama `feat/v1-catalog-integration`.

---

## 2B.2B.2 / 2B.2B.3 / 2B.2C · Enriquecimiento interno ERP E2E

- **Fecha:** 2026-12-11, Europe/Madrid.
- **Agente y modelo:** Copilot SDK para VS Code, GPT-6.2-Sol.
- **Modo y base:** WRITE autorizado en DEV; Web `b94dfbd`, Analytics `4f32590`.
- **Objetivo y acciones:** integrar extracción determinista ERP, resolución por lote, propuestas y decisiones H01 con el escritor existente. Migración `20261211153000_pim_internal_resolution`, `dw-pim-enrich` y `dw-pim-review`.
- **Decisión aprobada:** admitir normalización contextual fiable (por ejemplo, `90G` y `60H` en papel), conservar el literal, revisar inferencias ambiguas y excluir Analytics derivado, fuentes externas, IA, contenido y publicación.
- **Pruebas y evidencias:** 115 pruebas en PostgreSQL aislado; Prisma válido. Respaldo custom de 327.102 bytes, SHA-256 `9c3efd9a2ea3bb35e6d5cf0e52ce7ecdefc5a5c4a871ffb14f607950ef61d94f`, restaurado y migrado en entorno aislado con ensayo y repetición exitosos antes de migrar DEV. Dry-run real idéntico al ensayo.
- **Resultado:** lote `3f109c1e-9199-4f18-8961-4c95a647c887`, 776 aprobados incluido el BLOCKED, 1.552 evidencias reutilizadas, 3.668 decisiones automáticas y 803 pendientes. Repetición sin inserciones. Los 131 provisionales sin cambios ni propuestas; campos no PIM de los 907 productos conservados por huella.
- **Pendientes:** revisión de gamas/ejes, contradicciones cromáticas y diagnósticos de papel y tipología. No se aceptaron hechos compartidos. [Resultados y diferencias frente al discovery](docs/architecture/dw-catalog-sync.md#enriquecimiento-interno-erp-y-revisión).
- **Bloqueos:** N/A.
- **Estado y siguiente paso:** lote interno desplegado; revisar propuestas por impacto antes de promover pertenencias compartidas.
- **Commit resultante:** ver historial Git de `feat/v1-catalog-integration`.

---

## Arquitectura PIM multifuente

- **Fecha** 2026-12-14, Europe/Madrid.
- **Agente y modelo** Codex, GPT-6.
- **TX** JASPEART · Arquitectura de conocimiento multifuente.
- **Modo** WRITE autorizado para modelado y documentación de arquitectura.
- **Commit base** Web `d43e12d`, Analytics `a6472af`.
- **Objetivo** Diseñar la adquisición independiente, la reconciliación y la incorporación de conocimiento aceptado al PIM v0.8.
- **Acciones relevantes** Contrastados los contratos DW, el diseño v0.8, Prisma, las migraciones, el pipeline ERP y el lote Wave 1 documentado. Redactado [PIM multifuente](docs/product/pim/pim-multifuente.md).
- **Decisiones aprobadas** Preservación del PIM v0.8, sus mecanismos de herencia y el historial de Wave 1. Alcance actual de diseño documental.
- **Propuestas pendientes** Validar fuentes, identificadores, cobertura y autoridad por atributo en discovery. Revisar el delta aditivo y la recuperación verificable del manifiesto histórico.
- **Pruebas y evidencias** Revisados los commits base, enlaces locales y estructura del documento. Los recuentos se citan del despliegue documentado. Estado actual de DEV `NOT_VERIFIED` en esta sesión.
- **Resultados** Documento de arquitectura con tres recorridos E2E y plan en dos incrementos. El escenario externo Amsterdam `832` queda como hipótesis por verificar.
- **Bloqueos** N/A.
- **Estado** Diseño propuesto y documentado.
- **Siguiente paso** Validar las preguntas del discovery externo cuando se autorice su ejecución.
- **Commit resultante** N/A.

---

## Cierre documental de PIM multifuente

- **Fecha** 2026-12-14, Europe/Madrid.
- **Agente y modelo** Codex, GPT-6.
- **TX** JASPEART · Cierre de arquitectura de conocimiento multifuente.
- **Modo** WRITE autorizado para el documento, WORKLOG y versionado selectivo.
- **Commit base** Web `d43e12d`, Analytics `a6472af`.
- **Objetivo** Incorporar las decisiones de adquisición por gama y gestión de imágenes en [PIM multifuente](docs/product/pim/pim-multifuente.md).
- **Acciones relevantes** Integrados los criterios de adquisición, la procedencia y los derechos de medios, la derivación y la aprobación de galerías en el modelo y el plan de implementación.
- **Decisiones aprobadas** Adquisición guiada por ERP y cobertura de gamas completas reutilizable en futuras Waves. Captura de atributos, contenido original e imágenes. Conservación de originales, derechos y derivaciones. Galerías multimagen aprobadas mediante `MediaAsset` y `MediaLink` para consumo exclusivo de ecommerce.
- **Propuestas pendientes** Validar cobertura y condiciones de uso y transformación de recursos durante el discovery externo.
- **Pruebas y evidencias** Validación de enlaces, estructura del documento y alcance del diff.
- **Resultados** Arquitectura actualizada y documentación preparada para versionado selectivo.
- **Bloqueos** N/A.
- **Estado** Cierre documental.
- **Siguiente paso** Discovery externo tras autorización.
- **Commit resultante** El commit que contiene esta entrada.

---

## Wave 1 · Adquisición multifuente en DEV

- **Fecha** 2026-12-14, Europe/Madrid.
- **Agente y modelo** Codex, GPT-6.
- **TX** JASPEART · Capa 1 de adquisición Wave 1.
- **Modo** WRITE autorizado para implementación, migración y carga de adquisición en DEV, documentación y versionado selectivo.
- **Commit base** Web `9d9b91d`, contrato Analytics `a6472af`.
- **Objetivo** Implementar y ejecutar adquisición ERP y externa reproducible para los 776 SKU OFFICIAL.
- **Acciones relevantes** Añadidos el esquema aditivo, la importación determinista CSV/JSON, el almacén por huella, la CLI y el informe HTML. Restaurada una copia de DEV en PostgreSQL aislado. Aplicada `20261214120000_pim_acquisition` a DEV tras las pruebas. Ejecutados dry-run, apply, repetición y replay ERP.
- **Decisiones aprobadas** Usar fuentes públicas que permitan recopilación. Registrar como candidatas las referencias de imágenes con permisos pendientes y distinguir conservación, transformación y publicación. Negocio indicó que no hay feeds ni permisos escritos verificados.
- **Propuestas pendientes** Confirmar el posible acuerdo de Royal Talens y obtener las fuentes completas autorizadas para ampliar cobertura comercial e imágenes.
- **Pruebas y evidencias** Prisma válido y diff vacío sobre la restauración migrada. 117 pruebas en PostgreSQL aislado. Respaldo local custom de 1.084.332 bytes con SHA-256 `255de35e1370c23612e7c599fcc8001b60c121df086bb4d2278c9bc03d9c332d`. Coincidencia de 25 tablas previas por huella y recuento. Informe local `.pim-acquisition/cobertura.html`. [Detalle de ejecución](docs/architecture/dw-catalog-sync.md#adquisición-multifuente-de-wave-1-en-dev)
- **Resultados** Lote `cf6be5e7-a8a2-4232-ae59-071be75ec73a`, 776 SKU, 4.471 afirmaciones y diagnósticos ERP, seis fuentes, quince capturas o referencias de consulta, cuatro registros externos históricos de Winton, diez imágenes candidatas y cero originales de imágenes. Repetición idempotente. Coste externo 0 €.
- **Bloqueos** Las condiciones de las fuentes prioritarias impiden la extracción comercial completa sin permiso verificado. Datakick no aportó indicios en los 776 SKU. El catálogo externo persistido tiene cobertura parcial.
- **Estado** Adquisición ERP y carga externa permitida ejecutadas en DEV. Cobertura por referencia comercial pendiente.
- **Siguiente paso** Incorporar catálogos y originales cuando exista un canal autorizado para el ámbito correspondiente.
- **Commit resultante** El commit que contiene esta entrada.

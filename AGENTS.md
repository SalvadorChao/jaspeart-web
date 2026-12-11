<!-- BEGIN:nextjs-agent-rules -->

# This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->

## Agent Working Agreement

Acuerdo de trabajo para todos los agentes (y personas) que trabajan en este repositorio. Complementa las instrucciones existentes; no las sustituye.

### Registro de actividad

- Toda sesión de trabajo relevante registra una entrada en [WORKLOG.md](./WORKLOG.md). Una entrada por sesión, no por interacción.
- El WORKLOG es append-only: se añaden entradas al final y no se reescriben las anteriores, salvo corrección explícita y marcada.
- Campos: fecha; agente y modelo; TX o identificador de tarea; modo (READ ONLY o WRITE autorizado); commit base; objetivo; acciones relevantes; decisiones aprobadas; propuestas pendientes; pruebas y evidencias; resultados; bloqueos; estado; siguiente paso; commit resultante.
- Usar `N/A` cuando un campo no aplique y `NOT_VERIFIED` cuando no pueda verificarse.
- Distinguir hechos verificados, hipótesis, propuestas y decisiones aprobadas.
- Las entradas reconstruidas desde Git se marcan como `RETROSPECTIVE` e incluyen solo lo verificable. No se atribuyen a agentes decisiones, pruebas ni actuaciones no documentadas.
- Referenciar rutas, commits y evidencias. No duplicar ADR, planes ni logs técnicos completos.
- No registrar secretos, credenciales, datos financieros privados ni información sensible.
- El WORKLOG no concede permisos de escritura ni modifica las restricciones de los agentes.

### Modos de trabajo

- **READ ONLY**: no modificar el repositorio. La entrada del WORKLOG se entrega en el chat y el agente escritor autorizado la consolida.
- **WRITE autorizado**: solo con autorización expresa para el alcance indicado. Modificar únicamente los archivos del alcance.

### Control de Git

- No ejecutar `git add`, `commit` ni `push` sin autorización expresa. Detenerse y esperar aprobación antes de publicar.
- No incluir en commits archivos de otras tareas pendientes, `.vscode/` ni scripts pendientes de revisión, salvo indicación explícita.
- No realizar operaciones destructivas (force push, reset, borrado de ramas o descarte de cambios ajenos) sin instrucción expresa.

### Inicio de sesión

- Leer este archivo y las entradas recientes o relacionadas con la tarea activa en [WORKLOG.md](./WORKLOG.md). No cargar todo el historial si no es necesario.
- Para consultas autorizadas a PostgreSQL local, seguir [Conexión PostgreSQL local de solo lectura](./docs/architecture/wave1-dev-load.md#conexión-postgresql-local-de-solo-lectura). La configuración identifica el destino y el rol. La credencial se obtiene en memoria desde el fichero local de PostgreSQL, sin imprimirla.

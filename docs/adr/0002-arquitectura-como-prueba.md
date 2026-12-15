# ADR-0002: Verificar la arquitectura hexagonal como prueba automática

- **Estado:** aceptada
- **Fecha:** 2026-12-15
- **Decisores:** Responsable de calidad de `citas-api`

## Contexto
Tras refactorizar `citas-api` a puertos y adaptadores (`ADR-0001`), la separación entre `dominio`, `aplicacion`, `adaptadores` y `api` depende de que nadie añada un *import* prohibido (por ejemplo, importar `sqlalchemy`, `fastapi` o `smtplib` dentro del dominio o de los casos de uso). El requisito `RC-2` del Plan de ACS `v0.1` exige `0` contratos de arquitectura rotos en `main`.

## Opciones consideradas
1. **Contratos ejecutables con `import-linter` en `pyproject.toml`:** definir contratos de capas y módulos prohibidos (`include_external_packages = true`) y ejecutarlos en G0 (`pre-commit`) y G1 (CI).
2. **Revisión manual en Pull Requests:** confiar en que el autor o el revisor detecten *imports* indebidos mirando el *diff*.
3. **Escribir una prueba propia con el módulo `ast` de Python:** mantener un script propio en `tests/` que recorra el árbol sintáctico buscando *imports* prohibidos.

## Decisión
Elegimos la **opción 1 (`import-linter`)** porque analiza el grafo completo de dependencias (incluidas dependencias transitivas de paquetes externos), es estándar en Python y falla en segundos en el *pre-commit* y en CI sin tener que mantener código propio de análisis (`ast`).

## Consecuencias
- **Positivas:** cualquier violación arquitectónica directa o transitiva bloquea el commit y el PR automáticamente; se cumple `RC-2`.
- **Negativas (lo que aceptamos pagar):** añade un paso más al *pre-commit* y al pipeline, y requiere mantener al día la lista de módulos prohibidos si se introducen nuevas librerías de infraestructura.
- **Riesgo aceptado y cómo controlarlo:** que alguien añada excepciones `ignore_imports` en `pyproject.toml` sin justificación. Para evitarlo, toda excepción debe aprobarse en revisión (G3) y justificarse en una ADR.

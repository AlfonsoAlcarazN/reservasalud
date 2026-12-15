# ADR-0001: Refactorizar citas-api a arquitectura hexagonal (puertos y adaptadores)

- **Estado:** aceptada
- **Fecha:** 2026-12-13
- **Decisores:** Responsable de calidad de `citas-api`

## Contexto
En el diagnóstico de la Parte C vimos que `src/citas_api/servicio_citas.py` es el mayor *hotspot* del proyecto (`10` cambios, suma de $V(G) = 24$, puntuación `240` frente a `15` de `main.py`) y tiene un *bus factor* de `1` (`80 %` de los cambios son de Marta Ruiz). Además, `reservar` tiene $V(G) = 13$ y la clase `ServicioCitas` mezcla reglas de negocio, SQL directo, envío SMTP, `datetime.now()` y excepciones `HTTPException`. Por eso no se pueden ejecutar pruebas unitarias sin Docker ni probar de forma determinista la regla de las 24 horas al cancelar.

## Opciones consideradas
1. **Arquitectura hexagonal (puertos y adaptadores):** separar `dominio` (modelos, errores de negocio y puertos `Protocol`), `aplicacion` (casos de uso), `adaptadores` (SQLAlchemy, SMTP, reloj) y una raíz de composición en `api/app.py`.
2. **Capas clásicas sin inversión de dependencias:** repartir el código en archivos (`rutas`, `servicios`, `datos`), pero dejando que el servicio siga creando directamente la conexión SQL, SMTP y `datetime.now()`.
3. **No refactorizar y probar solo de extremo a extremo:** dejar `ServicioCitas` como está y probar únicamente contra los contenedores Docker.

## Decisión
Elegimos la **opción 1 (puertos y adaptadores)** porque aísla las reglas de negocio y los casos de uso de la base de datos, el correo, HTTP y el reloj. Así podemos sustituir los adaptadores por dobles en memoria en las pruebas unitarias, cumpliendo `RC-2` y `RC-4`. La opción 2 seguiría obligando a usar Docker o parches frágiles para probar, y la opción 3 haría la suite lenta y dependiente del reloj real.

## Consecuencias
- **Positivas:** pruebas unitarias rápidas sin Docker y deterministas en las fechas; menor complejidad por función; arquitectura comprobable con `import-linter`.
- **Negativas (lo que aceptamos pagar):** más archivos y algo más de código inicial para definir puertos y la raíz de composición.
- **Cómo sabremos si nos equivocamos:** si tras refactorizar las pruebas de `tests/unit/` siguen necesitando Docker, tardan más de `5 s` en ejecutarse o `import-linter` detecta dependencias del dominio hacia infraestructura.

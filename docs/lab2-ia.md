He leído la política de uso de IA de la asignatura.

# Declaración de uso de IA · Lab 2 · E001

## Entrada 1

- **Herramienta:** GitHub Copilot (chat en VS Code)
- **Prompt (literal, copiado tal cual):**
  Actúa como revisor senior de código Python. Revisa este archivo como si fuera un Pull Request. Para cada problema indica: línea, principio o regla que incumple, gravedad (alta, media, baja) y una propuesta concreta de cambio. Incluye diseño (SOLID), seguridad, pruebas y estilo.
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `docs/evidencias/lab2/E8_revision-ia.md` (revisión de `src/citas_api/servicio_citas.py`)
- **Dónde lo usé (parte, archivo o pregunta):** Parte F, Paso F.2 y auditoría en `docs/revision-estructural.md`
- **Propósito (para qué lo necesitaba):** obtener la revisión asistida por IA exigida en la Parte F para compararla con mi revisión estructural y detectar aciertos, opiniones discutibles y alucinaciones.
- **Qué hace (con mis palabras; línea a línea si es corto):** lista ocho problemas sobre `servicio_citas.py` (solapamiento, autenticación, SMTP tras transacción, hora de fin, zonas horarias, `DURACIONES`, SRP y tipos). Al auditarla comprobé dos alucinaciones de número de línea (`test_reservar.py:67` y `main.py:28`), tres puntos discutibles y cuatro correctos.
- **Evidencia de ejecución:** `docs/evidencias/lab2/E8_revision-ia.md` y PR #14 (`docs: revisión estructural y auditoría de la revisión con IA`).

## Entrada 2

- **Herramienta:** Gemini (Antigravity)
- **Prompt (literal, copiado tal cual):**
  He hecho el commit de Dependabot en main en lugar de la rama ci/dependabot y gh pr create me pregunta dónde subir main, ¿cómo lo arreglo?
- **Código recibido (el fragmento, o la ruta del archivo donde está):** no aplica
- **Dónde lo usé (parte, archivo o pregunta):** Parte A, Paso A.6 (flujo de ramas en Git)
- **Propósito (para qué lo necesitaba):** mover el commit a la rama `ci/dependabot` y dejar `main` local limpia sin hacer *force-push*.
- **Qué hace (con mis palabras; línea a línea si es corto):** explica cómo hacer `git switch ci/dependabot && git merge main` para llevarse el commit a la rama correcta y luego `git reset --hard origin/main` en `main` local para dejarla igual que en GitHub.
- **Evidencia de ejecución:** no aplica

## Entrada 3

- **Herramienta:** Gemini (Antigravity)
- **Prompt (literal, copiado tal cual):**
  http://localhost:8000/docs no responde
- **Código recibido (el fragmento, o la ruta del archivo donde está):** no aplica
- **Dónde lo usé (parte, archivo o pregunta):** Parte B, Paso B.2 (puesta en marcha local con Docker Compose)
- **Propósito (para qué lo necesitaba):** diagnosticar por qué la API arrancada con `make arrancar` no respondía en el puerto 8000.
- **Qué hace (con mis palabras; línea a línea si es corto):** actúa como tutor revisando `docker compose ps` y `compose.yaml`: el proyecto publica los puertos con +10000 (`18000` para la API, `18025` para Mailpit y `15432` para PostgreSQL) para no chocar con otros servicios locales.
- **Evidencia de ejecución:** no aplica

## Entrada 4

- **Herramienta:** Gemini (Antigravity)
- **Prompt (literal, copiado tal cual):**
  No encuentro dónde está Security Advisories en GitHub ni la opción de Automatic Analysis en SonarQube Cloud.
- **Código recibido (el fragmento, o la ruta del archivo donde está):** no aplica
- **Dónde lo usé (parte, archivo o pregunta):** Parte C, Pasos C.1 y C.5
- **Propósito (para qué lo necesitaba):** localizar dónde crear el borrador privado de aviso de seguridad y confirmar cómo funciona el primer análisis automático de SonarQube Cloud.
- **Qué hace (con mis palabras; línea a línea si es corto):** aclara que *Advisories* está en la pestaña principal *Security* (no dentro de *Settings*) y que *Automatic Analysis* se activa por defecto al crear el proyecto en SonarQube Cloud y solo se desactiva después en *Administration → Analysis Method* (Parte I).
- **Evidencia de ejecución:** no aplica

## Entrada 5

- **Herramienta:** Gemini (Antigravity)
- **Prompt (literal, copiado tal cual):**
  Necesito ayuda para montar las pruebas de caracterización de reserva, horario (con parametrize e ids legibles) y cancelación/historial de la Parte E.
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `tests/caracterizacion/test_reservar.py`, `tests/caracterizacion/test_horario.py` y `tests/caracterizacion/test_cancelar_historial.py`
- **Dónde lo usé (parte, archivo o pregunta):** Parte E, Pasos E.2, E.3 y E.4
- **Propósito (para qué lo necesitaba):** construir la red de seguridad de pruebas de caracterización antes de refactorizar `ServicioCitas`, cubriendo particiones de equivalencia y valores límite del horario.
- **Qué hace (con mis palabras; línea a línea si es corto):** usa `pytest.mark.parametrize` con `ids=` legibles (`"07:45"`, `"08:00"`, `"19:30"`, `"19:45"`, etc.) para probar cada caso con una sola función de prueba, verificando código HTTP, mensaje `detail` y que las peticiones rechazadas no envían SMS a Mailpit.
- **Evidencia de ejecución:** evidencia E6 (`pytest -m caracterizacion -v`: 31 passed) y PR #10.

## Entrada 6

- **Herramienta:** Gemini (Antigravity)
- **Prompt (literal, copiado tal cual):**
  ¿Cómo completo los adaptadores RepositorioCitasSQL, NotificadorSMTP (usando with para cerrar la conexión) y RelojSistema siguiendo el Paso G.4?
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `src/citas_api/adaptadores/repositorio_sql.py`, `src/citas_api/adaptadores/notificador_smtp.py` y `src/citas_api/adaptadores/reloj_sistema.py`
- **Dónde lo usé (parte, archivo o pregunta):** Parte G, Paso G.4
- **Propósito (para qué lo necesitaba):** implementar las clases concretas que cumplen los puertos `Protocol` del dominio manteniendo todas las consultas SQL parametrizadas.
- **Qué hace (con mis palabras; línea a línea si es corto):** `RepositorioCitasSQL` ejecuta consultas fijas `text(...)` con parámetros con nombre (`:v`, `:t`, `:id`) y transforma cada fila en objetos `Cita` y `Profesional` mediante `_fila_a_cita`; `NotificadorSMTP` envía el correo-SMS dentro de `with smtplib.SMTP(...)` para cerrar siempre la conexión; `RelojSistema` devuelve `datetime.now()`.
- **Evidencia de ejecución:** evidencia E9 (`pytest -m caracterizacion -q`: 31 passed sin `servicio_citas.py`) y PR #17.

## Entrada 7

- **Herramienta:** Gemini (Antigravity)
- **Prompt (literal, copiado tal cual):**
  Ayúdame a escribir las pruebas unitarias con dobles en tests/unit/, sobre todo cómo probar los límites de las 24 horas con RelojFijo sin Docker.
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `tests/unit/test_casos_de_uso.py` y `tests/unit/test_api.py`
- **Dónde lo usé (parte, archivo o pregunta):** Parte G, Paso G.7
- **Propósito (para qué lo necesitaba):** probar los casos de uso y la traducción de errores HTTP (404 y 422) sin arrancar Docker y hacer determinista la regla de las 24 horas al cancelar.
- **Qué hace (con mis palabras; línea a línea si es corto):** inyecta los tres dobles en los casos de uso y en `crear_app(Dependencias(...))`; para la regla de 24 h crea un `RelojFijo(cita.inicio - antelacion)` parametrizado con `24h 01m` (permitida), `24h 00m` (permitida porque la regla usa `<`) y `23h 59m` (lanza `OperacionNoPermitida` sin enviar SMS).
- **Evidencia de ejecución:** evidencias E10a y E10b (`11 passed` con Docker parado) y PR #19.

## Entrada 8

- **Herramienta:** Gemini (Antigravity)
- **Prompt (literal, copiado tal cual):**
  ¿Cómo configuro import-linter en pyproject.toml para que controle las capas y también las librerías externas como sqlalchemy o fastapi?
- **Código recibido (el fragmento, o la ruta del archivo donde está):** sección `[tool.importlinter]` al final de `pyproject.toml`
- **Dónde lo usé (parte, archivo o pregunta):** Parte H, Pasos H.1 y H.2
- **Propósito (para qué lo necesitaba):** convertir la arquitectura hexagonal en una comprobación automática ejecutable en G0 y G1.
- **Qué hace (con mis palabras; línea a línea si es corto):** declara `include_external_packages = true` para que `import-linter` incluya librerías externas en el grafo, define la jerarquía de capas (`api > adaptadores > aplicacion > dominio`) y prohíbe que `dominio` o `aplicacion` importen frameworks o infraestructura directa o transitivamente.
- **Evidencia de ejecución:** evidencias E11a (2 contratos rotos en prueba de fuego) y E11b (`3 kept, 0 broken`), y PR #21.

## Entrada 9

- **Herramienta:** Gemini (Antigravity)
- **Prompt (literal, copiado tal cual):**
  ¿Cómo escribo la regla propia de Semgrep para detectar SQL dinámico en text() y cómo regenero requirements.txt sin python-multipart?
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `.semgrep/reservasalud.yml`
- **Dónde lo usé (parte, archivo o pregunta):** Parte I, Pasos I.3 y I.4
- **Propósito (para qué lo necesitaba):** impedir que vuelva a entrar una inyección SQL en `sqlalchemy.text()` y resolver las 4 CVE altas de `python-multipart 0.0.17` que bloqueaban Trivy.
- **Qué hace (con mis palabras; línea a línea si es corto):** la regla `sql-construida-con-cadenas` busca cualquier llamada `sqlalchemy.text($CONSULTA, ...)` y excluye con `pattern-not` las que reciben un literal fijo `"..."`, fallando el job SAST con `severity: ERROR` si alguien construye SQL con cadenas dinámicas.
- **Evidencia de ejecución:** evidencias E13a, E13b y E14a, y PR #23 (`4 successful checks`).

## Entrada 10

- **Herramienta:** Gemini (Antigravity)
- **Prompt (literal, copiado tal cual):**
  Al hacer commit me falla el hook de import-linter con "Executable lint-imports not found", ¿por qué pasa?
- **Código recibido (el fragmento, o la ruta del archivo donde está):** no aplica
- **Dónde lo usé (parte, archivo o pregunta):** Parte I, Paso I.6 (prueba de fuego de G1)
- **Propósito (para qué lo necesitaba):** resolver el error del hook local de `pre-commit` al abrir una terminal nueva de Ubuntu.
- **Qué hace (con mis palabras; línea a línea si es corto):** explica que `lint-imports` está instalado dentro del entorno virtual `.venv` y el hook local usa `language: system`, por lo que hay que ejecutar `source .venv/bin/activate` en cada terminal nueva antes de hacer commit.
- **Evidencia de ejecución:** no aplica

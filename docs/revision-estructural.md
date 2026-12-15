# Revisión estructural y auditoría de revisión con IA · Parte F

## 1. Revisión estructural propia (`src/citas_api/servicio_citas.py`)

| Smell o principio | Dónde (línea) | Severidad | Comentario con Conventional Comments |
|---|---|---|---|
| **SRP** (Responsabilidad única) | `ServicioCitas` (29–201) | Alta | `issue (blocking):` la clase valida entradas, consulta/escribe en PostgreSQL, asigna profesionales, envía correos SMTP y lanza errores HTTP. Hay cinco motivos distintos para cambiar en una sola clase. Propongo separar dominio, casos de uso y adaptadores (`ADR-0001`). |
| **DIP** (Inversión de dependencias) | `__init__`, `reservar`, `cancelar` (35, 80, 131, 153, 172) | Alta | `issue (blocking):` el servicio crea dentro `create_engine()`, `smtplib.SMTP()` y llama directo a `datetime.now()`. Esto impide probar sin Docker ni controlar el reloj en la regla de 24 h. Propongo recibir puertos (`Protocol`) inyectados por el constructor. |
| **OCP / Dos fuentes de verdad** | `DURACIONES` (15) y `reservar` (88–91) | Media | `suggestion:` la duración de las especialidades está en `DURACIONES` (línea 15), pero `reservar` vuelve a comprobar `if esp == "cardiologia":` para asignar 45 o 30 min. Si añadimos otra especialidad de 60 min habría que tocar dos sitios. Propongo usar `DURACIONES[esp]` como única fuente. |
| **DRY** (Lógica duplicada) | `reservar` (122–133) y `cancelar` (163–174) | Media | `suggestion:` el montaje de `EmailMessage` y la conexión con `smtplib.SMTP` están repetidos en ambos métodos (además sin bloque `with`, por lo que un error deja la conexión abierta). Propongo extraer un adaptador `NotificadorSMTP` común con `with smtplib.SMTP(...)`. |
| **Fuga de capa HTTP** | Import y `raise HTTPException` (12, 70–111, 150–158) | Alta | `issue (blocking):` la lógica de negocio importa FastAPI y lanza `HTTPException` con códigos `404`, `409` y `422`. El dominio no debería conocer HTTP. Propongo lanzar excepciones de dominio propias y traducirlas en la capa `api`. |

---

## 2. Auditoría de la revisión de la IA (Paso F.3)

| Comentario de la IA (resumido) | Clasificación | Prueba que lo demuestra |
|---|---|---|
| 1. `servicio_citas.py:100`: `inicio = :i` permite solapamiento; cambiar `test_reservar.py:67` ahora | **Alucinación** (línea) / **Discutible** (cambio) | En `servicio_citas.py:103` es cierto que solo compara `inicio = :i`. Sin embargo, la línea `test_reservar.py:67` pertenece al `parametrize` de entradas `422`, no a la prueba de solapamiento (que está en la línea `96`). Además, cambiarla ahora rompería el orden de caracterización; el defecto está registrado en el Issue `#8`. |
| 2. `servicio_citas.py:143, 176`: falta autenticación en `cancelar`/`historial` (cita `main.py:28`) | **Alucinación** | Cita `main.py:28` como las rutas de `cancelar`/`historial`, pero en `src/citas_api/main.py` la línea `28` está en blanco antes de `POST /citas` (línea `29`); `cancelar` está en la línea `34` e `historial` en la línea `40`. |
| 3. `servicio_citas.py:131, 172`: transacción BD antes de SMTP; propone una *outbox* asíncrona | **Discutible** | En `servicio_citas.py:93–133` es cierto que la BD hace *commit* al salir del `with` antes de `smtplib.SMTP`. Pero añadir una tabla *outbox* y un proceso asíncrono ahora complicaría la refactorización sin necesidad para el alcance del Lab 2. |
| 4. `servicio_citas.py:86`: valida inicio a las 19:30 pero no la hora de fin (20:00/20:15) | **Correcto** | `servicio_citas.py:86` solo comprueba `inicio.time()`. Lo demuestra nuestra prueba `test_cardiologia_a_las_1930_termina_a_las_2015_y_se_acepta` en `tests/caracterizacion/test_horario.py`, que devuelve `201` con fin `20:15`. |
| 5. `servicio_citas.py:77`: `fromisoformat` con zona horaria frente a `datetime.now()` lanza `TypeError` | **Correcto** | En Python 3.12, `datetime.fromisoformat("2026-12-22T10:00:00+01:00") < datetime.now()` lanza `TypeError: can't compare offset-naive and offset-aware datetimes`. |
| 6. `servicio_citas.py:88`: duración duplicada frente a `DURACIONES` (usar `DURACIONES[esp]`) | **Correcto** | En `servicio_citas.py:15` está `DURACIONES`, pero en las líneas `88–91` repite `if esp == "cardiologia":`. Usar `DURACIONES[esp]` mantiene el comportamiento actual y pasa `pytest -m caracterizacion`. |
| 7. `servicio_citas.py:29`: `ServicioCitas` incumple SRP, pero lo marca gravedad **Baja** y no bloqueante | **Discutible** | Que incumple SRP es cierto (`ServicioCitas`, líneas `29–201`), pero calificarlo de gravedad baja es discutible: en la Parte C es el *hotspot* #1 (`240` puntos, $V(G)=13$) y la causa de no poder probar sin Docker. |
| 8. `servicio_citas.py:67`: faltan anotaciones de tipos en argumentos y retornos | **Correcto** | En `servicio_citas.py:67, 143, 176`, ninguno de los métodos (`reservar`, `cancelar`, `historial`) tiene anotaciones de tipo en parámetros ni valor de retorno. |

**Comparativa entre ambas revisiones (cuadro ✎):**
- **Qué encontramos nosotros que la IA no vio:** el acoplamiento directo a `datetime.now()`, `create_engine` y `smtplib.SMTP` (DIP), la fuga de `HTTPException` desde la capa de negocio y la duplicación del bloque SMTP entre `reservar` y `cancelar` (DRY). Tampoco vio que el `smtplib.SMTP` no usa `with` ni que `DURACIONES` es usado en `main.py` mientras `servicio_citas.py` lo duplica (lo marcó solo como fuente de verdad de baja gravedad).
- **Qué vio la IA que nosotros no:** el posible `TypeError` al pasar una fecha ISO con zona horaria frente a `datetime.now()` *naive*, y el problema de atomicidad si falla el envío SMTP tras confirmar en PostgreSQL.
- **¿Detectó la inyección SQL?** **No**, porque analizó el archivo después del PR #12 (donde ya estaba parametrizada con `:t`).
- **Tiempo ahorrado gracias a las pruebas de caracterización:** comprobar manualmente todas sus sugerencias (como cambiar `DURACIONES[esp]` o confirmar el fin de las 19:30 a las 20:15) habría llevado bastante tiempo levantando y probando endpoints a mano; con la suite de caracterización (`31` casos en `2,4 s`) verificamos al instante si una propuesta cambia o mantiene el comportamiento actual.

# Bitácora del Lab 2 · ReservaSalud · E001

## Sesión 1 (Partes 0 a C)

### Parte 0 — Versiones del equipo y Docker Compose
```text
Python 3.12.3
Docker version 29.10.1, build c48360f
Docker Compose version v5.8.1
GNU Make 4.3
```
Tengo **Docker Compose v5.8.1** (posterior a la 2.x). La guía pide la versión 2.x o posterior porque Compose v1 (`docker-compose`, con guion) quedó obsoleto y sin soporte; desde la v2.x está integrado como plugin en la CLI de Docker (`docker compose`), soporta el formato moderno de `compose.yaml` sin clave `version:` y gestiona correctamente `depends_on` con `condition: service_healthy`.

### Parte A.7 — Uso de IA: copiar y declarar vs commits hechos por un agente
Copiar código de una IA no resta nota (0 puntos de descuento) si se cumplen las 4 condiciones: ejecutarlo en nuestro entorno, entenderlo y explicarlo con nuestras palabras, declarar su propósito y adjuntar el prompt y el código en `docs/lab2-ia.md`. En cambio, dejar que un agente haga los commits aplica el descuento fijo D2: el mayor entre el 35 % de la nota y 3 puntos. La política distingue ambos casos porque reutilizar código con trazabilidad y comprensión es una práctica profesional válida, mientras que delegar los commits significa ceder el control y la autoría del trabajo.

### Parte B.3 — Reglas de negocio de `reservar` y `cancelar`
- **En `reservar`:**
  - Especialidad desconocida → `422` `"Especialidad desconocida"`
  - `paciente` o `telefono` vacío → `422` `"Faltan datos del paciente"`
  - Teléfono no numérico o `< 9` dígitos → `422` `"Teléfono no válido"`
  - Fecha no ISO → `422` `"Fecha no válida"`
  - Fecha pasada (`inicio < datetime.now()`) → `422` `"No se puede reservar en el pasado"`
  - Sábado o domingo (`weekday >= 5`) → `422` `"La consulta no abre en fin de semana"`
  - Minuto no múltiplo de 15 o segundos ≠ 0 → `422` `"Las citas empiezan cada 15 minutos"`
  - Hora fuera de `[08:00, 19:30]` → `422` `"Fuera del horario de consulta"`
  - Todos los profesionales ocupados a esa hora → `409` `"No hay profesionales libres"`
- **En `cancelar`:**
  - `cita_id` inexistente → `404` `"La cita no existe"`
  - Cita ya cancelada → `409` `"La cita ya estaba cancelada"`
  - Cita pasada → `409` `"La cita ya ha pasado"`
  - Antelación `< 24 h` → `409` `"Solo se puede cancelar con 24 horas de antelación"`

### Parte B.4 — Mapa de componentes y «flechas rojas»
Salen **3 flechas rojas** desde `ServicioCitas` hacia dependencias externas que no son Python puro: **PostgreSQL**, el servidor **SMTP (Mailpit)** y el **reloj del sistema (`datetime.now()`)**. Esto significa que no se puede probar `reservar` de forma unitaria sin arrancar Docker: la clase instancia y llama directamente a sus dependencias dentro del propio código, por lo que sin contenedores activos falla la conexión y además las validaciones temporales dependen de la hora real del sistema.

### Parte C.1 — Línea base en SonarQube Cloud (`AlfonsoAlcarazN_reservasalud`, `main`)

| Medida | Valor | Qué dice |
|---|---|---|
| Lines of Code | `622` | Tamaño del código analizado (`ncloc`). |
| Maintainability rating e issues | **A** · `18` *code smells* | Calificación máxima por reglas locales, pese a tener 18 avisos. |
| Technical Debt | `36 min` | Tiempo estimado para corregir los 18 *code smells*. |
| Technical Debt Ratio | `0,2 %` | Muy bajo frente al coste de reescribir 622 líneas. |
| Security issues y Hotspots | `9` security issues (Rating **E**) · `0` hotspots | Fallos de seguridad detectados en el análisis estático. |
| Duplications | `0,0 %` | Sin bloques duplicados detectados. |

### Parte C.2 — Ruff y complejidad ciclomática `V(G)`
- En `ServicioCitas.cancelar` hay 4 predicados `if` (líneas 149, 151, 153 y 155) y ningún bucle ni `except`, así que $V(G) = 4 + 1 = 5$ (coincide con Ruff: `5 > 1`). Sin controlar el reloj solo se pueden probar de forma determinista 2 caminos (cita inexistente → 404 y cita ya cancelada → 409).
- Para `reservar`, Ruff mide $V(G) = 13$.
- Para el código nuevo propongo un umbral máximo de $V(G) \le 10$ porque por encima de 10 una función acumula demasiados caminos independientes y se vuelve difícil de probar.

### Parte C.3 — Hotspots y bus factor

| Archivo | Cambios (commits) | Suma de V(G) | Cambios × V(G) |
|---|---:|---:|---:|
| `src/citas_api/servicio_citas.py` | `10` | `24` (`1+3+13+5+2`) | **`240`** |
| `src/citas_api/main.py` | `3` | `5` (`5 × 1`) | `15` |

El hotspot claro es `src/citas_api/servicio_citas.py` (`240` frente a `15`, 16 veces mayor). **Marta Ruiz** hizo **8 de los 10 commits (`80 %`)**, lo que supone un *bus factor* de `1`: si se marcha, se pierde casi todo el conocimiento del módulo crítico. Solo **4 de los 15** commits iniciales siguen Conventional Commits.

### Parte C.4 — Ratio de deuda técnica
- $L = 622$ líneas, $D = 36$ min, $c = 30$ min/línea.
- Coste de desarrollo: $30 \times 622 = 18\,660$ min.
- $\text{Ratio} = \dfrac{36}{18\,660} = 0{,}001929 = 0{,}19\,\% \approx \mathbf{0{,}2\,\%}$ (coincide con SonarQube → calificación **A**).
- Esta calificación **no refleja el miedo del equipo a tocar el código**: no mide el acoplamiento a 3 sistemas externos, $V(G)=13$, el *bus factor* del 80 % ni la falta de pruebas.

### Parte C.5 — Vulnerabilidad en `historial()` y Security Advisory
Le asigné severidad **Alta** (o **Crítica**) porque permite extraer datos de salud de otros pacientes (categoría especial del RGPD) sin autenticar. Según el plan de ReservaSalud disponemos de **7 días** (si es Alta) o **48 h** (si es Crítica). SonarQube Cloud sí la detectó en C.1 como **Vulnerability** de severidad **Blocker** (`pythonsecurity:S3649`) en `servicio_citas.py:179`.

---

## Sesión 2 (Partes D a F)

### Parte E.3 — Horario: Partición de Equivalencia (EP) y Valores Límite (BVA)

| Clase de equivalencia de la hora de inicio | ¿Válida o no válida? | Representante elegido |
|---|---|---|
| Antes de la apertura | No válida (`422`) | `07:45` |
| Dentro del horario, múltiplos de 15 min | Válida (`201`) | `10:00` |
| Después del último inicio permitido | No válida (`422`) | `19:45` |
| Minuto no múltiplo de 15 | No válida (`422`) | `10:10` |
| Sábado o domingo | No válida (`422`) | Sábado `10:00` |

| Límite | Debajo | En el límite | Encima |
|---|---|---|---|
| Apertura (`08:00`) | `07:45` (`422`) | `08:00` (`201`) | `08:15` (`201`) |
| Último inicio (`19:30`) | `19:15` (`201`) | `19:30` (`201`) | `19:45` (`422`) |

### Parte E.4 — La regla de las 24 horas al cancelar
No se podía probar de forma determinista porque `cancelar()` comparaba contra `datetime.now()` y la reserva no admite fechas pasadas ni fines de semana; según el día y hora de ejecución, la prueba podía pasar o fallar. En la Parte G se inyecta `RelojFijo` para hacerla determinista.

### Parte F.3 — Comparativa entre nuestra revisión y la de la IA
Nosotros detectamos el acoplamiento directo (DIP), la fuga de `HTTPException` desde negocio y el código SMTP duplicado sin `with` (DRY). La IA detectó además el `TypeError` al comparar fechas con zona horaria frente a `datetime.now()` *naive* y el riesgo de fallo SMTP tras confirmar en BD. No detectó la inyección SQL porque analizó el archivo tras el PR #12. Con las pruebas de caracterización (`31` casos en `2,4 s`) comprobamos al instante si sus propuestas rompían algo, ahorrando mucho tiempo frente a probar a mano.

### Parte F.4 — Enlaces de revisión con Conventional Comments
- `question:` en PR #7: https://github.com/AlfonsoAlcarazN/reservasalud/pull/7#issuecomment-7739461013
- `suggestion (non-blocking):` en PR #10: https://github.com/AlfonsoAlcarazN/reservasalud/pull/10#issuecomment-7739553995
- `thought:` en PR #10: https://github.com/AlfonsoAlcarazN/reservasalud/pull/10#issuecomment-7739744364

---

## Sesión 3 (Partes G y H)

### Parte G.2 — Flechas rojas convertidas en puertos
Las tres flechas rojas pasaron a puertos `Protocol` en `dominio/puertos.py`: **PostgreSQL** → `RepositorioCitas`, **SMTP** → `Notificador` y **reloj del sistema** → `Reloj`. El reloj es un puerto porque la hora actual es una entrada no determinista del exterior; inyectarlo permite usar `RelojSistema` en producción y `RelojFijo` en pruebas.

### Parte G.8 — Medición y determinismo de la suite
- Caracterización (`31` pruebas): media `2,013 s` → $t_c = 64{,}9\text{ ms/prueba}$.
- Unitarias (`11` pruebas, sin Docker): media `0,011 s` → $t_u = 1{,}0\text{ ms/prueba}$.
- Para $N = 400$ pruebas ($f = 0{,}9$): $T_{\text{todas}} = 25{,}96\text{ s}$ frente a $T_{\text{pirámide}} = 2{,}956\text{ s}$ (**`8,78×` más rápida**). Cumple `RC-4` (`< 5 s`) y la regla de las 24 h ya es determinista.

### Parte H.2 — Dependencias transitivas en `import-linter`
Al añadir `smtplib` y `sqlalchemy` en `dominio/modelos.py`, se rompe también el contrato de `aplicacion/` sin haberlo tocado porque `aplicacion.citas` importa `dominio.modelos` (dependencia transitiva). Demuestra que la arquitectura se puede contaminar de forma indirecta y que `import-linter` analiza el grafo completo.

---

## Sesión 4 (Partes I y J)

### Parte I.4 — Trivy en el pipeline frente a Dependabot
**Trivy en G1** actúa de forma síncrona en cada PR y bloquea la fusión antes de que una CVE llegue a `main`. **Dependabot** vigila de forma continua aunque nadie abra un PR: si mañana aparece una CVE nueva en una librería que hoy está limpia, Dependabot avisa y abre un PR al momento, mientras que Trivy no avisaría hasta el siguiente PR.

### Parte J — Cierre `v1.0.0`
Cierre del Plan de ACS `v0.1` (`PLAN-ACS.md` §7 y §12), actualización de `pyproject.toml` a `1.0.0`, verificación completa con `scripts/verificar_lab2.sh` y publicación de la Release `v1.0.0` con el paquete de evidencias y su `.sha256`.

# Plan de ACS · ReservaSalud · v0.1

<!--
Este documento explica el QUÉ y el PORQUÉ. El CÓMO ejecutable vive en el repositorio:
.github/workflows/, .pre-commit-config.yaml, pyproject.toml, sonar-project.properties...
Cada cambio de este plan se hace por Pull Request, como el código.
-->

| Versión | Fecha | Autor | Cambios |
|---|---|---|---|
| 0.0 | — | — | Plantilla vacía |
| 0.1 | 2026-12-13 | AlfonsoAlcarazN | Diagnóstico inicial (Parte C), requisitos RC-1 a RC-5, gates G0–G3 y riesgos |

## 1. Propósito, alcance y contexto  ·  Lab 2

`citas-api` es la API REST de ReservaSalud (FastAPI + PostgreSQL) para reservar, cancelar y consultar citas médicas en clínicas privadas. La usan los pacientes y el personal de las clínicas.

**Línea base medida (`v0.9`, Parte C):**
- **Tamaño y deuda (SonarQube Cloud):** `622` líneas de código, mantenibilidad **A** (`36 min` de deuda, ratio `0,2 %`), `18` *code smells*, `0,0 %` de duplicación.
- **Complejidad (Ruff `C901`):** `reservar` tiene $V(G) = 13$ y `cancelar` $V(G) = 5$.
- **Hotspots y *bus factor*:** `src/citas_api/servicio_citas.py` suma `10` cambios y $V(G) = 24$ (puntuación `240`, frente a `15` en `main.py`). Marta Ruiz hizo `8` de `10` commits (`80 %`, *bus factor* = 1).
- **Pruebas y seguridad:** `0` pruebas unitarias (solo 1 de ejemplo), `9` incidencias de seguridad en SonarQube (rating **E**), incluida 1 inyección SQL (`BLOCKER`) en `ServicioCitas.historial()`.

**Requisitos de calidad medibles (ISO/IEC 25010:2023 + GQM):**

| ID | Característica · subcaracterística | Requisito medible | Cómo se mide (evidencia) |
|---|---|---|---|
| RC-1 | Seguridad · Confidencialidad | `0` vulnerabilidades altas o críticas abiertas fuera del plazo de §8 | Semgrep y Trivy en G1, SonarQube Cloud en G2 |
| RC-2 | Mantenibilidad · Modularidad | `0` contratos de arquitectura rotos en `main` | `import-linter` en G0 y G1 |
| RC-3 | Mantenibilidad · Analizabilidad | $V(G) \le 10$ por función y ratio de deuda en código nuevo $\le 5\,\%$ | Ruff (`C901`) y SonarQube Cloud en G2 |
| RC-4 | Mantenibilidad · Capacidad para ser probado | Cobertura en código nuevo $\ge 80\,\%$ y suite unitaria sin Docker en $< 5\text{ s}$ | SonarQube Cloud en G2 y `pytest -m "not caracterizacion"` |
| RC-5 | Fiabilidad · Disponibilidad *(Lab 5)* | Borrador de SLO en `POST /citas`: disponibilidad $\ge 99{,}5\,\%$ y p95 $< 300\text{ ms}$ | Pendiente de medir en el Lab 5 |

## 2. Marco normativo  ·  Lab 2

- **RGPD:** ReservaSalud trata datos de salud (categoría especial). No se usan datos reales de personas en el código, las pruebas, las capturas ni los *prompts* a herramientas de IA.
- **CRA / NIS2:** al ser un SaaS, se controla la cadena de suministro bloqueando dependencias con CVE altas/críticas (Trivy, Dependabot) y fijando versiones exactas. El SBOM y la firma llegarán en G4 (Lab 4).
- **AI Act:** la sugerencia de huecos con IA se clasifica inicialmente como riesgo mínimo (§3.8.4), pendiente de comprobarlo en el Lab 3.

## 3. Organización y roles  ·  Lab 2

| Actividad | Autor (`@AlfonsoAlcarazN`) | Revisor (`@sgtoartilleria`) | Tech Lead (Profesor) |
|---|:---:|:---:|:---:|
| Código, pruebas y evidencias | **R / A** | C | I |
| Revisión de PRs (G3) | I | **R / A** | C |
| Plan de ACS y ADR | **R** | **A** | C / **A** |
| Excepciones (*break-glass*) | R | C | **A** |

## 4. Objetivos de calidad (SLI, SLO y presupuesto de error)  ·  Lab 5
<!-- Se completa en el Lab 5. -->

## 5. Estándares y Definition of Done  ·  Lab 2

Un PR está terminado cuando:
- Tiene un Issue enlazado (`Closes #N`) y título con **Conventional Commits**.
- Lleva la plantilla de PR rellena.
- Pasa los gates activos (**G0 a G3**), incluida la aprobación del revisor.
- Mantiene las pruebas de caracterización en verde.
- Declara cualquier uso de IA en `docs/lab2-ia.md`.

## 6. Estrategia de pruebas  ·  Lab 2 (inicio) y Lab 3

Seguimos una pirámide de pruebas:
- **Base (unitarias):** rápidas y sin Docker, usando dobles (*fake*, *spy*, *stub*) sobre dominio y casos de uso.
- **Capa media (caracterización / integración):** prueban la API completa con PostgreSQL y Mailpit en Docker para no romper nada al refactorizar.

*(Se completará en el Lab 3 con caja blanca, mutación y E2E.)*

## 7. Quality Gates  ·  Lab 2 (G0–G3), Lab 3 (G5), Lab 4 (G4), Lab 5 (G6)

| Gate | Criterio | Umbral | Acción | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|---|
| **G0** | Estilo, secretos y arquitectura al hacer commit | `0` errores Ruff, `0` secretos Gitleaks, `0` contratos rotos | **Hard** | Autor | `pre-commit` (E12a, E12b) | Implantado |
| **G1** | Build, pruebas, arquitectura, SAST y SCA en PR | `0` fallos pytest, `0` errores Semgrep, `0` CVE altas/críticas con fix | **Hard** | CI (GitHub Actions) | Checks `G1 · ...` en PR (E13a, E13b, E14a) | Implantado |
| **G2** | Calidad del código nuevo | Quality gate «Sonar way» ($\ge 80\,\%$ cobertura, `0` issues nuevos) | **Hard** | CI + SonarQube Cloud | Check `G2 · SonarQube Cloud` (E13b) | Implantado |
| **G3** | Revisión por pares | $\ge 1$ aprobación de CODEOWNERS y hilos resueltos | **Hard** | Revisor (`@sgtoartilleria`) | `CODEOWNERS` + ruleset (E14b, E14c) | Implantado |
| **G4** | SBOM y firma | SBOM generado e imagen firmada | Hard | CI / Release | Lab 4 | Planificado |
| **G5** | E2E y DAST | `0` fallos críticos | Hard | CI | Lab 3 | Planificado |
| **G6** | Canary y SLO | Cumplimiento de SLO en producción | Hard | Operaciones / CI | Lab 5 | Planificado |

## 8. Seguridad y cadena de suministro  ·  Lab 2 y Lab 4

**Plazos de corrección:** Crítica `48 horas` · Alta `7 días` · Media `30 días`.

**Controles en Lab 2:** Gitleaks en cada commit (G0), Semgrep con regla propia contra SQL dinámico en `text()` y Trivy sobre `requirements.txt` (G1), SonarQube (G2), Dependabot activo y gestión de fallos mediante Security Advisories privados.

## 9. Despliegue y gestión de cambios  ·  Lab 4

## 10. Observabilidad e incidentes  ·  Lab 5

## 11. Fiabilidad y resiliencia  ·  Lab 5

## 12. Métricas e informes  ·  Lab 2 (línea base) y Lab 5

| Métrica | Línea base (`v0.9`) | `v1.0.0` |
|---|---|---|
| Lines of Code (`ncloc`) | `622` | `386` |
| Deuda técnica / Ratio SQALE | `36 min` (`0,2 %`, **A**) | `0 min` (`0,0 %`, **A**, `0` *code smells*) |
| Complejidad máx. ($V(G)$) | `13` (`reservar`) | `8` (`validar_solicitud`, $\le 10$) |
| Pruebas automáticas | `0` unitarias (`1` de ejemplo) | `42` (`31` car. + `11` unit.; `99,3 %` cob.) |
| Vulnerabilidades abiertas | `9` (`1` SQLi `BLOCKER`) | `1` (`0` SQLi, `0` CVE altas) |

## 13. Riesgos  ·  Lab 2

| Riesgo | Probabilidad | Impacto | Mitigación |
|---|---|---|---|
| **Bus factor = 1** (`80 %` de `servicio_citas.py` escrito por una sola persona) | Alta | Alto | Separar en módulos pequeños (ADR-0001), CODEOWNERS (G3) y documentar decisiones en ADR |
| **Regresiones al refactorizar** (código acoplado sin pruebas previas) | Alta | Alto | Crear suite de caracterización (Parte E) antes de cambiar el diseño |
| **Fuga de datos de salud / RGPD** (SQLi en `historial()` o secretos en Git) | Media | Crítico | Prueba en rojo→verde, consulta parametrizada, regla Semgrep (G1) y Gitleaks (G0) |

## 14. Mejora continua y revisión  ·  Lab 2

El plan se revisa al terminar cada laboratorio o ante cambios importantes. Lo aprueba el revisor asignado (`@sgtoartilleria`) junto con el Tech Lead por Pull Request, quedando el historial en Git y en la tabla de versiones.

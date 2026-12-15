# ADR-0003: Eliminar la dependencia no usada python-multipart frente a actualizarla

- **Estado:** aceptada
- **Fecha:** 2026-12-15
- **Decisores:** Responsable de calidad de `citas-api`

## Contexto
El gate G1 (`G1 · SCA (Trivy)`) bloqueó el Pull Request #23 al detectar 4 vulnerabilidades de severidad alta con corrección disponible en `python-multipart 0.0.17` (la más antigua de 2024, `CVE-2024-53981`). Al revisar el código (`grep -rn "multipart\|Form(\|UploadFile" src/`), el historial (`af6ec61 wip justificantes`) y `pip show python-multipart`, comprobamos que ningún módulo la utiliza y que ninguna otra dependencia depende de ella.

## Opciones consideradas
1. **Eliminar `python-multipart` de `requirements.in` y regenerar `requirements.txt`:** retirar por completo la dependencia sin uso.
2. **Actualizar `python-multipart` a una versión corregida** (propuesta automática de Dependabot).
3. **Aceptar el riesgo temporalmente** y documentarlo sin eliminar ni actualizar la librería.

## Decisión
Elegimos la **opción 1 (eliminarla)**. Una dependencia que no se utiliza solo aporta superficie de ataque y ruido de mantenimiento sin dar ningún beneficio. Si en el futuro se implementa la subida de justificantes médicos, se volverá a añadir en la última versión segura en su propio PR.

## Consecuencias
- **Positivas:** desaparecen las 4 CVE altas en el *lockfile*, `G1 · SCA (Trivy)` pasa a verde y se reduce el tamaño de la imagen y de las dependencias.
- **Negativas (lo que aceptamos pagar):** si se necesita `Form` o `UploadFile` más adelante, habrá que volver a incluir `python-multipart` en `requirements.in`.
- **Cómo sabremos si nos equivocamos:** si alguna ruta nueva o existente fallara al arrancar o en pruebas por necesitar `python-multipart` (en `pytest -q` tras desinstalarla del `.venv`, todas las pruebas siguen pasando).

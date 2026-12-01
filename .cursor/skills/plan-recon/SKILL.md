---
name: plan-recon
description: Reconoce el terreno antes de empezar un plan — qué código toca, qué deuda hay ahí, qué acoplamientos existen y si sus bloqueadores siguen vivos. Úsala al abrir un plan de `.pacto/plans`, antes de resolver sus decisiones o escribir nada.
---
<!-- harness:managed:start -->
<!-- harness:managed:meta source=harness/skills/plan-recon/SKILL.md sha256=a09fa6100a6003f3 -->
<!-- NO EDITAR A MANO. Generado desde harness/skills/plan-recon/SKILL.md por scripts/harness-sync.py -->
# Reconocer antes de empezar

Un plan se escribe desde fuera. Estimar qué hay en el código sin mirarlo produce
planes que se rompen al abrirlos: números que no cuadran, features a medias que
nadie recordaba, acoplamientos que no estaban documentados.

Esto convierte esas sorpresas en alcance conocido **antes** de decidir nada.

La tasa medida el 2026-08-19, en el proyecto donde nació este harness: nueve
problemas reales en una sesión donde apenas se tocó código de producción.
Encontrarlos al abrir cuesta una hora; encontrarlos a mitad de la Fase 3 cuesta
días y obliga a rehacer decisiones ya tomadas.

## 1. Lo mecánico

```bash
python3 scripts/plan-recon.py <slug>
```

Devuelve, para las zonas del proyecto que el plan menciona: archivos
sobredimensionados, densidad de deuda declarada, si hay tests, qué subagentes
pide el plan por lo que toca, y si sus bloqueadores siguen vivos.

Y el estado del entorno, que condiciona todo lo demás: comprobar que el proyecto
arranca y que los tests corren con los comandos que declara la sección
«Comandos» del `AGENTS.md` del proyecto (tests incluidos).

## 2. Lo que exige leer

El script señala dónde mirar; no sabe qué va a sorprender. Según lo que reporte:

| Si el plan toca | Lanza | Para saber |
| --- | --- | --- |
| Código existente | `code-explorer` | Qué hay ya, y si alguna pieza está a medias |
| Un plan hermano | `plan-explorer` | Si algo de esto ya está planificado |

En herramientas sin subagentes, inline las restricciones — leer su definición en
`.claude/agents/` y aplicarla en el hilo principal.

## 3. Qué hacer con lo que aparezca

Un hallazgo que no cambia el plan es tiempo perdido. Cada uno acaba en un sitio:

- **Invalida una decisión** → corregir el `design.md` antes de resolverla
- **Amplía el alcance** → tarea nueva, o fuera de alcance explícito si no toca
- **Impide empezar** → a la sección de bloqueadores
- **Contradice el plan** → arreglar el plan; se escribió desde fuera y ahora hay
  datos

Los nueve hallazgos de aquella sesión cambiaron algo los nueve: dos correcciones
de guía, tres comprobaciones nuevas, un bug de producción y bloqueadores
obsoletos en dos planes.

## Lo que esto no encuentra

Acoplamientos que nadie escribió. En aquel proyecto, un entorno compartido por
tres componentes, que un healthcheck destruía cada treinta segundos, no estaba
documentado en ningún sitio: apareció al perseguir otro fallo.

Reconocer reduce las sorpresas. No las elimina. Un plan que asume cero sorpresas
está mal estimado.
<!-- harness:managed:end -->

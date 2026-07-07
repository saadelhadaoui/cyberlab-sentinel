# Diagrammes UML / architecture

Ce dossier contient les sources PlantUML pretes a convertir en images.

## Fichiers

- [Architecture globale](diagrams/architecture-globale.puml)
- [Base de donnees / ERD](diagrams/base-de-donnees-erd.puml)
- [Cas d'utilisation](diagrams/cas-utilisation.puml)
- [Classes principales](diagrams/classes.puml)
- [Sequence - authentification JWT](diagrams/sequence-authentification.puml)
- [Sequence - analyse de logs SSH](diagrams/sequence-analyse-logs-ssh.puml)
- [Sequence - audit Linux](diagrams/sequence-audit-linux.puml)
- [Sequence - audit web](diagrams/sequence-audit-web.puml)

## Conversion sous Linux

Avec PlantUML installe:

```sh
plantuml docs/diagrams/*.puml
```

Pour generer en SVG:

```sh
plantuml -tsvg docs/diagrams/*.puml
```

Si tu utilises l'image Docker officielle:

```sh
docker run --rm -v "$PWD:/work" plantuml/plantuml -tsvg /work/docs/diagrams/*.puml
```

## Integration dans le cahier des charges LaTeX

Deux fragments sont disponibles:

- [Macros LaTeX pour inclure les SVG](latex_diagram_macros.tex)
- [Sections LaTeX avec les diagrammes integres](latex_sections_diagrammes.tex)

Dans le preambule du document, apres le bloc "DIAGRAMMES", ajouter:

```tex
\input{docs/latex_diagram_macros.tex}
```

Puis remplacer les sections suivantes par:

```tex
\input{docs/latex_sections_diagrammes.tex}
```

Si le fichier `.tex` est dans `docs/`, utiliser plutot:

```tex
\input{latex_diagram_macros.tex}
\input{latex_sections_diagrammes.tex}
```

Compilation depuis le dossier `docs/`:

```sh
latexmk -pdf cahier_des_charges.tex
```

Pour LaTeX, exporter localement chaque SVG en PDF dans `docs/diagrams/` avec le meme nom de base.

## Notes de conception

- Les diagrammes suivent le code actuel: backend FastAPI, frontend React/Vite, PostgreSQL et Docker Compose.
- `log_events.machine_id` et `linux_audits.machine_id` existent en base, mais les routes actuelles ne les renseignent pas encore.
- L'authentification JWT existe pour `login/register`; les routes metier ne sont pas encore protegees par une dependance utilisateur validee.

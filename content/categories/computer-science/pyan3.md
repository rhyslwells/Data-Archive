---
aliases: []
category: CS
tags:
  - documentation
  - python
description: "Static call graph generator for Python"
type: tool
hub:
  - "[[Computer Science]]"
status: draft
related:
  - "[[PyGraphviz]]"
  - "[[Graph Theory]]"
---
Pyan3 is a **static call graph generator for Python**. It analyses source code (AST-level) and produces a directed graph of function/method relationships.

pyan3

For a specific file:
```bash
pyan3 src/components/competitor.py --uses --dot > competitor.dot
```

vscode extension "Graphviz interactive" to save to svg

For the full graph of the repo:
```bash
pyan3 src/**/*.py --dot > repo.dot
```

multiple: 
```bash
pyan3 src/components/competitor.py src/predictor.py --uses --dot > competitor_predictor.dot
```

instead of --uses do --defines


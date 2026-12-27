---
aliases: []
category: CS
updated: 2025-09-27
tags:
- graph
description: "Python interface to Graphviz"
type: tool
hub:
  - "[[Computer Science]]"
status: draft
related:
  - "[[pyan3]]"
  - "[[Graph Theory]]"
---
PyGraphviz
Interface: Thin wrapper around the C Graphviz API.
Better integration with NetworkX, especially with graphviz_layout.

Advantages:

Native Graphviz object model (AGraph).

Seamless conversion between NetworkX graphs and Graphviz objects.

Supports advanced Graphviz features and layout options.

Limitations:

Requires Graphviz development libraries to be installed (can be hard to set up on Windows).

Slightly more complex installation due to C bindings.

Example with NetworkX:

```python
from networkx.drawing.nx_agraph import graphviz_layout
pos = graphviz_layout(G, prog="dot")
```
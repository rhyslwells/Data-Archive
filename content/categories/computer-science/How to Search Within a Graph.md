---
aliases: []
category: CS
updated: 2025-09-27
tags:
- graph
- querying
description: "Using graph traversal and embeddings to add context to search"
type: method
hub:
  - "[[Language Models]]"
status: draft
related:
  - "[[Knowledge Graph]]"
  - "[[GraphRAG]]"
  - "[[neomodel]]"
---
### Vector Search with Graph Context

[[Vector Embedding]] plays a crucial role in enhancing search capabilities:

Comparison of Vector-Only vs. Graph-RAG: 
  - Vector-only searches may lack context, while Graph-RAG utilizes graph traversal to provide richer, multi-step context.
  - This leads to more complex and informative responses.

Contextual Prompts: 
  - Context is used to answer prompts (in JSON format). With graph traversal, this context involves more steps, allowing for more elaborate retrieval queries.

[[Text2Cypher]]

[[How to Search Within a Graph]]
#### Node Embedding

Useful in [[GraphRAG]] is understanding the relationships of nodes in a [[Knowledge Graph]] using node embeddings.

![[Pasted image 20241004074458.png]]
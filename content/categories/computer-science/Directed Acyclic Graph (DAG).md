---
aliases:
  - DAG
category: CS
updated: 2025-09-27
tags:
- math
- orchestration
description: "A directed graph with no loops, used to build data pipelines"
type: concept
hub:
  - "[[Mathematics]]"
  - "[[Data Engineering Portal]]"
status: draft
related:
  - "[[Apache Airflow]]"
  - "[[dagster]]"
---
DAG stands for **Directed Acyclic Graph**. 

A DAG is a graph where information must travel along with a finite set of nodes connected by directed edges. There is no particular start or end node and also no way for data to travel through the graph in a loop that circles back to the starting point.

It's a popular way of building data pipelines in tools like [[Apache Airflow]], [[dagster]], [[Prefect]]. It clearly defines the data lineage. It is also made for a functional approach where you have the idempotency to restart pipelines without side-effects.

![](dag.png)
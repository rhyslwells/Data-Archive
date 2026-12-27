---
aliases: []
category: INDUSTRY
updated: 2026-04-03
tags: [energy, measurement]
description: "Estimating normal demand to measure the effect of demand response"
type: method
hub:
  - "[[Energy Sector Portal]]"
status: draft
related:
  - "[[Demand Response]]"
  - "[[Demand Response Economics]]"
  - "[[Regression]]"
---
# Demand Response Baselines

DR requires estimating a **baseline demand** to measure the impact of interventions.

$$
R(t) = D_{baseline}(t) - D_{actual}(t)
$$

where $R(t)$ is the delivered demand reduction.

## Purpose

- Quantify delivered demand reduction
- Enable financial settlement

## Challenges

- Baseline estimation error
- Potential for strategic manipulation

## Methods

- Historical averaging
- Regression models (weather, occupancy, production)
- Control groups
---
aliases: []
category: DL
updated: 2025-09-27
tags:
- deep_learning
description: "Why the ReLU activation function helps gradients flow"
type: concept
hub:
  - "[[Deep Learning]]"
status: draft
related:
  - "[[Activation Function]]"
  - "[[vanishing and exploding gradients problem]]"
---
How does the ReLU [[Activation Function]] help overcome the vanishing gradient problem?

The rectified linear unit (ReLU) activation function helps overcome the vanishing gradient problem by avoiding ==gradient saturation== for positive inputs, where its gradient is 1. This promotes better gradient flow and enables effective learning in deep neural networks. For negative inputs the output and gradient are zero, so units can stop learning and "die".
[[vanishing and exploding gradients problem]]
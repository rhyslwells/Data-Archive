---
aliases: []
category: OTHER
updated: 2025-09-27
tags:
  - code_snippet
  - deep_learning
description: "Reusing a pretrained network by replacing its final layers"
type: method
hub:
  - "[[Deep Learning]]"
status: draft
related:
  - "[[Transfer Learning]]"
  - "[[Neural network]]"
---
https://github.com/rhyslwells/ML_Tools/blob/main/Explorations/Build/Neural_Network/transfer_learning.py

For deep learning, to do [[Transfer Learning]] we take out and replace a few end layers of the network. We can then train just the last layer of weights of a neural network. 

The number of layers to remove from the pretrained network and then add depends on the similarity between tasks. Higher layers in networks are able to recognise higher detail components. 
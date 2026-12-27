---
aliases:
  - Exploratory Data Analysis
category: DATA_ANALYSIS
updated: 2025-09-27
tags:
- analysis
- exploration
- transformation
description: "Exploring a dataset to understand it before modelling"
type: method
hub:
  - "[[Data Transformation]]"
  - "[[Preprocessing]]"
related:
  - "[[Data Mining - CRISP]]"
  - "[[Data Understanding]]"
status: draft
---
EDA is an approach to analyzing datasets to summarize their main characteristics, often through visual and statistical methods. It helps with:
* Understanding data structure and organization
* Detecting patterns and trends
* [[Data Preparation]]
* Choosing appropriate statistical techniques
* Selecting and assessing variables
* Addressing [[Data Quality]] issues
* Identifying [[Outliers]] and [[Outliers|anomalies]]
* Formulating and testing hypotheses
* Verifying assumptions prior to modelling

Related to:
- [[Data Mining - CRISP]]
- [[Data Understanding]]

## Understanding Variable Behaviour

[[Univariate vs Multivariate|univariate vs multivariate]] Analysis
* Univariate: Focuses on single variable distributions, central tendency, and spread.
* Multivariate: Explores interactions between variables and their collective behaviour.

Techniques:
* Descriptive statistics: mean, median, mode, percentiles, [[Standard Deviation]]
* [[Data Visualisation]]: histograms, box plots, bar charts
* Pair plots: for relationships between multiple numerical variables
* Correlation matrices: to assess linear relationships
* [[Distributions|Distribution]] shapes
* Box plots: numeric vs categorical comparison

[[Feature Importance]]: determine which variables matter most:
* Check distributional shape and variance
* Assess predictive separation (e.g. class imbalance in categorical predictors)
* Compute correlation with the target variable
## Distributions and [[Data Transformation]]

Understand the shape and scale of each variable:
* Use [[Log Transformation]] to reduce skewness and approximate normal distributions
* For imbalanced categorical features (e.g. 90% in one class), assess usefulness (see [[Imbalanced Datasets]])
* Always interpret [[Distributions]] in domain context, not just statistical form

## Data Relationships and [[Correlation]]
Explore dependencies and associations between variables:
* Use scatter plots and correlation coefficients
* Investigate how multiple features interact with the target variable
* Be mindful of spurious correlations - use domain knowledge to guide interpretation
## Purpose-Driven Exploration

EDA should be goal-oriented:
* What modelling or analysis task will follow?
* Are you preparing for [[Feature Engineering]], selecting variables, or cleaning data?
* Tailor your EDA accordingly to inform future modelling or decision-making
## Evaluating Limitations and Risk

Be explicit about the constraints of your analysis:
* Log issues such as missing data, small subgroup sizes, measurement bias
* Check assumptions ([[Statistical Assumptions]]) where relevant (e.g., normality, linearity)
## Summary and Action

Always conclude with a clear summary:
* Key patterns, outliers, and relationships
* Variables to engineer, discard, or investigate further
* Questions or hypotheses to carry into the modelling phase

## Continuous Development

EDA is iterative - refine your insights as your understanding of the data deepens.

Use implementation tools in [[ML_Tools]], e.g.:
* [[EDA_Pandas.py]]

## Counterexamples

Anscombe's quartet Example: ILO: Cautionary example about EDA: Don't pay attention to only descriptive stats without any graphics.
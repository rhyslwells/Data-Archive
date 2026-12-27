---
aliases: []
category: STATISTICS
updated: 2025-09-27
tags:
- statistics
hub:
  - "[[Statistics]]"
status: draft
description: "The share of variance a regression model explains"
type: concept
---
R², or the coefficient of determination, ==measures the proportion of variance in the dependent variable that is explained by the independent variables== in a [[Regression]] model.

**Interpretation**:  
- R² usually ranges from 0 to 1 on the training data of a linear model with an intercept. It can be negative, for example on new data, when the model predicts worse than the mean.
- A value of 1 indicates perfect predictions, meaning the model explains all the variability of the response data around its mean.
- Higher R² values signify a better fit of the model to the data. However, it can be misleading when adding more predictors, as R² will never decrease when more variables are added to a model. See [[Adjusted R squared]].

**Formula**:  
$$R^2 = 1 - \frac{\sum_{i=1}^{n} (y_i - \hat{y}_i)^2}{\sum_{i=1}^{n} (y_i - \bar{y})^2}$$

Where:
- $y_i$ = actual values
- $\hat{y}_i$ = predicted values
- $\bar{y}$ = mean of the actual values

**Example**:  
An R² of 0.60 indicates that 60% of the variability observed in the target variable is explained by the regression model.

#### Follow up Questions
- [[R-Squared Is Not Always a Good Indicator of Regression Performance|R-squared metric not always a good indicator of model performance in regression]]
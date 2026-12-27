---
aliases: []
category: STATISTICS
updated: 2025-09-27
tags:
  - statistics
  - ML_Tools
hub:
  - "[[Statistics]]"
status: draft
description: "Using PCA to reduce multicollinearity in regression models"
type: method
---
Multicollinearity can impact the performance and [[Interpretability]] of regression models by causing instability in coefficient estimates and complicating the analysis of variable significance. Techniques like PCA can help by transforming correlated variables into uncorrelated principal components, thereby improving model stability and interpretability.

[[Principal Component Analysis]] (PCA) is a [[Dimensionality Reduction]] technique that can help address [[Multicollinearity]] in regression models.

1. **Combining Correlated Variables**: PCA transforms the correlated independent variables into a set of uncorrelated variables called principal components. These components capture the majority of the variance in the data while reducing redundancy.

2. **[[Dimensionality Reduction]]**: By selecting a smaller number of principal components that explain most of the variance, PCA can simplify the model. This reduces the complexity and potential overfitting associated with having too many correlated predictors.

3. **Improving Model Stability**: By using principal components instead of the original correlated variables, the regression model can achieve greater stability and reliability in coefficient estimates, as the issues caused by multicollinearity are mitigated.

4. **Enhanced Interpretability**: While the principal components may not have a direct interpretation in terms of the original variables, they can still provide insights into the underlying structure of the data and the relationships among variables.
### Example Code

```python
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.tools.tools import add_constant

features = data_cleaned[['var1', 'var2', 'var3']]

# Diagnose: VIF above about 10 suggests multicollinearity
X = add_constant(features)
vif = pd.DataFrame({
    "feature": features.columns,
    "VIF": [variance_inflation_factor(X.values, i) for i in range(1, X.shape[1])],
})

# Address: replace the correlated features with uncorrelated principal components
scaled = StandardScaler().fit_transform(features)
pca = PCA(n_components=0.95)  # keep 95% of the variance
components = pca.fit_transform(scaled)
```


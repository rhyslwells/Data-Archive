---
aliases: []
category: STATISTICS
updated: 2025-09-27
tags:
- statistics
hub:
  - "[[Statistics]]"
status: draft
description: "A box plot extended to show the data distribution"
type: method
---
An extension of a [[Boxplot]] showing the data distribution. Useful when comparing distributions and skewness.

```python
data = [...]  # Your data
sns.violinplot(data=data, color="purple", fill="lightblue", scale="area")
plt.show()
```


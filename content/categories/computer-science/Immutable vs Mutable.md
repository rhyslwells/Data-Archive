---
aliases: []
category: CS
updated: 2025-09-27
tags:
- data_structure
- python
description: "How mutating a list inside a function causes side effects"
type: concept
hub:
  - "[[Computer Science]]"
status: draft
related:
  - "[[Python]]"
  - "[[Heap Memory]]"
---
[[Python]]

list being mutable

Side effect
```python
def get_largest_numbers(numbers, n):
    numbers.sort()

    return numbers[-n:]

nums = [2, 3, 4, 1, 34, 123, 321, 1]

print(nums)
largest = get_largest_numbers(nums, 2)
print(nums)
```

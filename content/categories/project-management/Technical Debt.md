---
aliases: []
category: PM
updated: 2025-09-27
tags:
- business
- documentation
- software
description: "The future cost of development shortcuts, and how to reduce it"
type: concept
hub:
  - "[[Project Management Portal]]"
status: draft
related:
  - "[[Testing]]"
  - "[[How to Do Git Commit Messages Properly]]"
---
Technical debt refers to the concept in software development where developers take shortcuts or make suboptimal decisions to speed up the delivery of a project. 

These shortcuts can lead to increased complexity and potential issues in the codebase, which may require additional effort to address in the future.

Just like financial debt, technical debt incurs "interest," meaning that the longer it remains unaddressed, the more costly it becomes to fix.

### How Can Businesses Reduce Technical Debt?

1. Automate [[Testing]] and Code Quality Checks: 
   - Implement automated tests to ensure code quality and catch issues early. Tools like [[tool.ruff]], mypy, and fixit can help enforce coding standards and identify potential problems.
   - Use type checkers and automated checks for coding conventions to maintain consistency and reduce errors.

1. Track Technical Debt:
   - Use dashboards to monitor and visualize technical debt. This helps in identifying areas that need attention and prioritizing them accordingly.

1. Code Refactoring and "Spa Days":
   - Schedule regular "spa days" for the codebase, where the focus is on cleaning and refactoring specific areas. This helps in gradually reducing technical debt without impacting ongoing development.

1. Empower Developers:
   - Allow developers to identify and address technical debt as they work on the codebase. They are often best positioned to recognize areas that need improvement.

1. Prioritize and Plan:
   - Make technical debt reduction a part of the project planning process. Prioritize tasks that address high-impact debt and allocate time for refactoring in each development cycle.
# Branch and Merge

Multi-branch data workflows with Blacklake.

## Overview

This tutorial demonstrates how to use branching and merging in Blacklake for collaborative data workflows.

## Branching Workflow

### 1. Create Feature Branch

```bash
# Create and switch to feature branch
blacklake branch feature/new-analysis
blacklake checkout feature/new-analysis
```

**Expected Output:**
```
Switched to branch 'feature/new-analysis'
```

### 2. Add Data to Branch

```bash
# Add analysis data
blacklake meta add analysis-results.csv \
  --title "Sales Analysis Results" \
  --creator "Analytics Team" \
  --description "Statistical analysis of sales data"

blacklake add analysis-results.csv
blacklake commit -m "Add sales analysis results"
```

### 3. Merge Back to Main

```bash
# Switch to main branch
blacklake checkout main

# Merge feature branch
blacklake merge feature/new-analysis
```

**Expected Output:**
```
✓ Merged feature/new-analysis into main
```

## Collaborative Workflow

### 1. Clone Repository

```bash
# Clone remote repository
blacklake clone https://github.com/company/data-repo.git
cd data-repo
```

### 2. Create Personal Branch

```bash
# Create personal branch
blacklake branch user/john-doe
blacklake checkout user/john-doe
```

### 3. Make Changes

```bash
# Add your data
blacklake meta add my-analysis.csv \
  --title "My Analysis" \
  --creator "John Doe" \
  --email "john@company.com"

blacklake add my-analysis.csv
blacklake commit -m "Add my analysis"
```

### 4. Push Changes

```bash
# Push to remote
blacklake push origin user/john-doe
```

## Advanced Branching

### Branch Management

```bash
# List branches
blacklake branch

# List remote branches
blacklake branch -r

# Delete branch
blacklake branch -d feature/old-analysis
```

### Branch Comparison

```bash
# Show differences between branches
blacklake diff main feature/new-analysis

# Show commit history
blacklake log --graph --oneline
```

## Next Steps

- **[Ingest Dataset](ingest-dataset.md)** - Basic data ingestion
- **[CLI Reference](../cli/index.md)** - Complete command documentation
- **[Architecture](../architecture/overview.md)** - System overview

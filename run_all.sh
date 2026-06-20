#!/bin/bash
echo "Running evaluator on all training instances..."

mkdir -p solutions

for f in train/*.json; do
  echo "----------------------------------------"
  echo "Processing $f"
  conda run -n ogc2026 python evaluator.py "$f" 60
done

echo "All evaluations complete."

#!/bin/bash
# Product Owner AI - Zero API Usage Version
# Instant strategic guidance for solo founders

REPOS=${1:-""}
if [ -z "$REPOS" ]; then
    echo "🤖 Product Owner AI - Strategic guidance for solo founders"
    echo "Usage: $0 username/repo1,username/repo2,username/repo3"
    echo "Example: $0 itozija/testrepo,itozija/product-owner-test"
    exit 1
fi

IFS=',' read -ra REPO_ARRAY <<< "$REPOS"
for repo in "${REPO_ARRAY[@]}"; do
    echo "📊 Analyzing $repo..."
    python3 "$(dirname "$0")/scripts/product-owner-ai.py" "$repo"
    echo ""
done

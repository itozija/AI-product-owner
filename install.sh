#!/bin/bash
# Product Owner AI - OpenClaw Skill Installer

echo "🤖 Installing Product Owner AI - Strategic Guidance for Solo Founders..."

# Create skill directory in OpenClaw
mkdir -p ~/.openclaw/skills/product-owner-ai/

# Copy skill files
cp -r . ~/.openclaw/skills/product-owner-ai/

# Make scripts executable
chmod +x ~/.openclaw/skills/product-owner-ai/scripts/*.py
chmod +x ~/.openclaw/skills/product-owner-ai/*.py

# Create config directory
mkdir -p ~/.openclaw/product-owner/

echo "✅ Product Owner AI installed successfully!"
echo ""
echo "🚀 Quick Start:"
echo "1. openclaw message 'Configure Product Owner monitoring'"
echo "2. openclaw message 'Monitor these repositories: username/repo1,username/repo2'"
echo "3. openclaw message 'Start monitoring my repos'"
echo ""
echo "Your autonomous strategic co-founder is ready! 🦞"

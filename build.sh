#!/bin/bash
# Build script for Railway deployment

set -e

echo "🔨 Building frontend..."
cd frontend
npm ci
npm run build
cd ..

echo "✅ Frontend built successfully to src/static"
echo ""
echo "📦 Ready for deployment!"
echo "Frontend output: src/static/"
echo ""
echo "To deploy:"
echo "  1. Commit changes: git add . && git commit -m 'Build for Railway'"
echo "  2. Push to GitHub: git push origin main"
echo "  3. Railway will auto-deploy"

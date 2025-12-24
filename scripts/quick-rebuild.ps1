# Quick Rebuild Script
# This script demonstrates the optimization benefits after the initial build

Write-Host "🚀 Multi-Agent SaaS Quick Rebuild Script" -ForegroundColor Cyan
Write-Host ""

$projectDir = "c:\Langchain project\multi-agent-saas"
Set-Location $projectDir

Write-Host "ℹ️  Benefits of the optimized Dockerfile:" -ForegroundColor Yellow
Write-Host "   • Multi-stage build separates dependencies from code"
Write-Host "   • Docker caches the pip install layer"
Write-Host "   • Code changes only rebuild the final stage (seconds, not hours)"
Write-Host "   • First build: ~70 minutes"
Write-Host "   • Subsequent code-only changes: ~30 seconds"
Write-Host ""

# Check if this is first build
$imageExists = docker images -q multi-agent-saas-backend:latest

if ($imageExists) {
    Write-Host "✅ Base image exists - rebuild will be fast!" -ForegroundColor Green
    Write-Host "   Rebuilding only changed layers..." -ForegroundColor Green
    docker-compose -f docker-compose.dev.yml build backend
} else {
    Write-Host "⚠️  First build detected - this will take ~70 minutes" -ForegroundColor Yellow
    Write-Host "   Installing all Python packages (PyTorch, CUDA, etc.)" -ForegroundColor Yellow
    Write-Host "   Future rebuilds will be much faster! ⚡" -ForegroundColor Yellow
    docker-compose -f docker-compose.dev.yml build backend
}

Write-Host ""
Write-Host "🏁 Build complete! Starting services..." -ForegroundColor Green
docker-compose -f docker-compose.dev.yml up -d

Write-Host ""
Write-Host "📊 Service Status:" -ForegroundColor Cyan
docker-compose -f docker-compose.dev.yml ps

Write-Host ""
Write-Host "🌐 Access URLs:" -ForegroundColor Cyan
Write-Host "   Frontend: http://localhost:3000" -ForegroundColor White
Write-Host "   Backend API: http://localhost:8000" -ForegroundColor White
Write-Host "   API Docs: http://localhost:8000/docs" -ForegroundColor White

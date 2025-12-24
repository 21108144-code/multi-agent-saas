# Docker Build Optimization Guide

## Overview
This project uses an optimized multi-stage Dockerfile to minimize rebuild times.

## Key Optimizations

### 1. Multi-Stage Build
```dockerfile
# Build stage - installs all dependencies
FROM python:3.11-slim as builder
...

# Runtime stage - copies only what's needed
FROM python:3.11-slim
COPY --from=builder /opt/venv /opt/venv
```

**Benefits:**
- Separates dependency installation from application code
- Smaller final image size
- Better layer caching

### 2. Layer Caching Strategy

**Layer Order (most stable → most volatile):**
1. Base image (`python:3.11-slim`)
2. System packages (`apt-get install`)
3. Requirements file (`requirements.txt`)
4. Python packages (`pip install`)
5. Application code (`.`)

**Why this matters:**
- Docker caches each layer
- Changes only rebuild subsequent layers
- Most changes are to code (layer 5), not dependencies (layers 3-4)

### 3. Build Time Comparison

#### First Build (No Cache)
- System packages: ~5 minutes
- Python packages: ~65-70 minutes (PyTorch, CUDA, etc.)
- **Total: ~70-75 minutes**

#### Subsequent Build (Code Changes Only)
- Layers 1-4: **CACHED** ✅
- Layer 5 (code): ~10-30 seconds
- **Total: ~30 seconds** ⚡

#### Rebuild After Adding New Package
- Layers 1-3: **CACHED** ✅
- Layer 4 (pip install): ~2-5 minutes (only new package)
- Layer 5 (code): ~10 seconds
- **Total: ~2-5 minutes**

## Usage

### Standard Rebuild (Uses Cache)
```powershell
docker-compose -f docker-compose.dev.yml build backend
```

### Force Complete Rebuild (No Cache)
```powershell
docker-compose -f docker-compose.dev.yml build --no-cache backend
```

### Quick Rebuild Script
```powershell
.\scripts\quick-rebuild.ps1
```

## Tips for Faster Development

### 1. Use Hot Reload
The `docker-compose.dev.yml` mounts your code as a volume:
```yaml
volumes:
  - ./backend:/app
```
- Code changes are reflected immediately
- No rebuild needed for most changes
- Uvicorn auto-reloads on file changes

### 2. When to Rebuild
**Rebuild REQUIRED:**
- Changed `requirements.txt`
- Changed `Dockerfile`
- Changed environment variables in `docker-compose.dev.yml`

**Rebuild NOT NEEDED:**
- Changed `.py` files (hot reload handles this)
- Changed `.env` file (restart container only)

### 3. Restart vs Rebuild

**Restart Container (Fast - Seconds):**
```powershell
docker-compose -f docker-compose.dev.yml restart backend
```

**Rebuild Image (Slow - Minutes/Hours):**
```powershell
docker-compose -f docker-compose.dev.yml build backend
```

## Large Dependencies

### Current Large Packages
- **PyTorch**: 899.8 MB (CPU version)
- **NVIDIA CUDA libraries**: 594.3 MB
- **Sentence Transformers**: 250+ MB

### Why So Large?
- Machine learning models require numerical computation libraries
- CUDA libraries provide GPU acceleration support
- These are standard sizes for ML/AI projects

### Optimization Already Applied
✅ CPU-only PyTorch (not full GPU version)
✅ Multi-stage build (reduced final image size)
✅ `--no-cache-dir` for pip (no local cache stored)
✅ Cleanup of apt lists

## Monitoring Build Progress

### Check Build Status
```powershell
# View build logs
docker-compose -f docker-compose.dev.yml build backend

# View with progress
docker-compose -f docker-compose.dev.yml build --progress=plain backend
```

### Check Image Size
```powershell
docker images multi-agent-saas-backend:latest
```

### Check Layer Cache
```powershell
docker history multi-agent-saas-backend:latest
```

## Troubleshooting

### Build Fails After Requirements Change
1. Ensure `requirements.txt` is valid (no syntax errors)
2. Check for version conflicts
3. Try building with `--no-cache` if cache is corrupted

### Build is Slow Every Time
1. Verify Docker has sufficient disk space
2. Check if cache is being used: look for "CACHED" in build output
3. Ensure `requirements.txt` isn't changing unnecessarily

### Container Won't Start
1. Check logs: `docker-compose -f docker-compose.dev.yml logs backend`
2. Verify all dependencies installed: `docker-compose -f docker-compose.dev.yml exec backend pip list`
3. Test Python syntax: `docker-compose -f docker-compose.dev.yml exec backend python -m py_compile main.py`

## Future Optimizations

### Potential Improvements
- [ ] Use BuildKit cache mounts for pip cache
- [ ] Create pre-built base image with common ML dependencies
- [ ] Implement Docker layer caching in CI/CD
- [ ] Use multi-arch builds for ARM support

### BuildKit Cache Mount Example
```dockerfile
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements.txt
```
This would cache pip downloads between builds.

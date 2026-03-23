# 🚀 Reranker Quick Start Guide

## 📋 Tổng quan

Hệ thống hỗ trợ 3 reranker models cho Stage 5 của RAG pipeline:

1. **MS MARCO MiniLM** - Default, lightweight, general-purpose
2. **ViRanker** - Vietnamese-specialized (RECOMMENDED)
3. **Qwen3-Reranker-0.6B** - SOTA 2026, multilingual

## ⚡ Quick Start (3 bước)

### 1. Chọn Model

Edit `backend/.env`:

```bash
# Option 1: ViRanker (RECOMMENDED for Vietnamese)
RERANKER_TYPE=viranker

# Option 2: Qwen3 (SOTA 2026, multilingual)
RERANKER_TYPE=qwen3-0.6b

# Option 3: MS MARCO (default, lightweight)
RERANKER_TYPE=ms-marco
```

### 2. Restart Backend

```bash
cd backend
python main.py
```

### 3. Verify

Check logs for:
```
⚙️  CONFIG — 🖥️  LOCAL (Ollama)
  Reranker       : ViRanker (Vietnamese-specialized)
```

## 🧪 Test Performance

Run comparison test:

```bash
cd backend
python test_reranker_comparison.py
```

Output:
```
📊 FINAL COMPARISON
Model           Init (s)   Retrieval    Rerank     Total     
──────────────────────────────────────────────────────────────
ms-marco        2.5        150          50         200       
viranker        8.0        150          120        270       
qwen3-0.6b      5.0        150          80         230       
```

## 🎯 Which Model to Choose?

### Production Vietnamese RAG → ViRanker
```bash
RERANKER_TYPE=viranker
```
- ✅ Best accuracy for Vietnamese
- ✅ Understands legal terminology
- ⚠️ Larger model (~2GB)
- ⚠️ Slower init (8-10s)

### Development/Testing → MS MARCO
```bash
RERANKER_TYPE=ms-marco
```
- ✅ Fast init (2-3s)
- ✅ Lightweight (120MB)
- ⚠️ Not optimized for Vietnamese

### Multilingual Systems → Qwen3
```bash
RERANKER_TYPE=qwen3-0.6b
```
- ✅ SOTA 2026 technology
- ✅ 100+ languages
- ✅ Good balance

## 📊 Performance Comparison

| Metric | MS MARCO | ViRanker | Qwen3-0.6B |
|--------|----------|----------|------------|
| Model Size | 120MB | ~2GB | 600MB |
| Init Time | 2-3s | 8-10s | 5-6s |
| Rerank Speed | 50ms | 120ms | 80ms |
| Vietnamese Accuracy | Good | Excellent | Very Good |
| Multilingual | Limited | No | Yes (100+) |

## 🔧 Advanced Configuration

### Tune Rerank Parameters

Edit `backend/ai_service_v2.py`:

```python
class Config:
    # Number of documents to rerank
    RERANK_TOP_K = 5  # Default: 5
    
    # Minimum rerank score threshold
    RERANK_THRESHOLD = 0.05  # Default: 0.05
    
    # Max context chunks for LLM
    CONTEXT_MAX_CHUNKS = 3  # Default: 3
```

### Custom Model

Add to `_RERANKER_MODELS` dict:

```python
_RERANKER_MODELS = {
    "viranker": "bkai-foundation-models/ViRanker",
    "qwen3-0.6b": "Qwen/Qwen3-Reranker-0.6B",
    "ms-marco": "cross-encoder/ms-marco-MiniLM-L-12-v2",
    "custom": "your-org/your-model",  # Add custom model
}
```

Then use:
```bash
RERANKER_TYPE=custom
```

## 🐛 Troubleshooting

### Model fails to load

**Symptom**: 
```
[Stage 5] ⚠️ Reranker load failed: ...
[Stage 5] Falling back to no reranking (will use RRF scores)
```

**Solution**:
1. Check internet connection (models download from Hugging Face)
2. Check disk space (models need 120MB - 2GB)
3. Try different model:
   ```bash
   RERANKER_TYPE=ms-marco  # Smallest model
   ```

### Slow reranking

**Symptom**: Rerank takes >200ms per clause

**Solution**:
1. Use lighter model:
   ```bash
   RERANKER_TYPE=ms-marco  # Fastest
   ```
2. Reduce candidates:
   ```python
   RERANK_TOP_K = 3  # Default: 5
   ```

### Out of memory

**Symptom**: 
```
RuntimeError: CUDA out of memory
```

**Solution**:
1. Models run on CPU by default (no GPU needed)
2. If still OOM, use lighter model:
   ```bash
   RERANKER_TYPE=ms-marco  # Only 120MB
   ```

## 📚 References

### ViRanker
- Paper: https://arxiv.org/abs/2509.09131
- Model: https://huggingface.co/bkai-foundation-models/ViRanker
- Benchmark: MMARCO-VI

### Qwen3-Reranker
- Model: https://huggingface.co/Qwen/Qwen3-Reranker-0.6B
- Developer: Qwen Team (Alibaba Cloud)
- Features: Multilingual, long-context (32k)

### MS MARCO MiniLM
- Model: https://huggingface.co/cross-encoder/ms-marco-MiniLM-L-12-v2
- Dataset: MS MARCO
- Use case: General-purpose

## 💡 Tips

1. **First time setup**: Start with `ms-marco` to test quickly
2. **Production**: Switch to `viranker` for best Vietnamese accuracy
3. **Multilingual**: Use `qwen3-0.6b` if you need multiple languages
4. **Testing**: Run comparison test to see actual performance on your hardware

## ✅ Checklist

- [ ] Choose reranker model based on use case
- [ ] Update `.env` file with `RERANKER_TYPE`
- [ ] Restart backend
- [ ] Verify in logs
- [ ] Run comparison test (optional)
- [ ] Test with real contract upload
- [ ] Monitor performance and accuracy

## 🎉 Done!

Your reranker is now configured. The system will automatically:
- Load the chosen model on first use
- Cache it for subsequent requests
- Fall back to RRF scores if model fails
- Log all operations for debugging

For more details, see `RERANKER_UPGRADE_COMPLETE.md`.

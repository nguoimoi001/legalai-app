#!/usr/bin/env python3
"""
Build VectorStore cho LegalAI 8-Stage RAG Pipeline.

Tạo:
  - FAISS index (semantic search via BKAI Vietnamese Bi-Encoder)
  - BM25 index (keyword search via rank_bm25)
  - Metadata JSON

Usage:
    cd backend
    python create_vectorstore.py
"""

import os
import sys
import json
import re
import pickle
import time
from pathlib import Path
from typing import List, Dict, Tuple

# ==================== CONFIGURATION ====================

LEGAL_DOCS_PATH = Path("../Data/legal_docs_txt/luat_phap_ly_2026")
VECTORSTORE_PATH = Path("../Data/luat_vectorstore")
EMBEDDING_MODEL = "intfloat/multilingual-e5-small"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100

# Vietnamese stopwords (dùng chung cho BM25 tokenizer)
VN_STOPWORDS = {
    "của", "và", "các", "có", "được", "trong", "là", "cho", "với", "theo",
    "này", "đó", "từ", "một", "những", "không", "về", "như", "đã", "hoặc",
    "tại", "khi", "đến", "bởi", "sẽ", "do", "nếu", "thì", "mà", "cũng",
    "để", "bị", "đều", "còn", "vào", "ra", "lên", "xuống", "hay", "nhưng",
    "vì", "nên", "sau", "trước", "trên", "dưới", "giữa", "qua", "lại",
    "rất", "đây", "đấy", "đang", "rồi", "lắm", "ở", "chỉ", "phải",
    "thế", "ai", "gì", "đâu", "nào", "bao", "nhiêu", "cùng", "bằng",
    "mỗi", "tất", "cả", "riêng", "chung", "nữa", "khác", "thì",
}


# ==================== ENCODING DETECTION ====================

def check_encoding_quality(text: str) -> Tuple[bool, float]:
    """
    Check if text has proper Vietnamese UTF-8 encoding.
    Returns (is_good, quality_score).
    Garbled files (mojibake) have high '?' and '�' ratios with low Vietnamese diacritics.
    """
    if not text or len(text) < 50:
        return False, 0.0

    vn_diacritics = set(
        "àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡ"
        "ùúụủũưừứựửữỳýỵỷỹđÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨ"
        "ÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ"
    )

    sample = text[:3000]
    total_alpha = sum(1 for c in sample if c.isalpha())
    vn_count = sum(1 for c in sample if c in vn_diacritics)
    replacement_count = sample.count('?') + sample.count('�')

    if total_alpha == 0:
        return False, 0.0

    vn_ratio = vn_count / total_alpha
    replacement_ratio = replacement_count / len(sample)

    # Good Vietnamese text: >5% diacritics, <2% replacement chars
    is_good = vn_ratio > 0.04 and replacement_ratio < 0.02
    quality = round(vn_ratio - replacement_ratio, 4)

    return is_good, quality


# ==================== TEXT PROCESSING ====================

def clean_text(text: str) -> str:
    """Clean and normalize legal text."""
    text = text.replace('\ufeff', '').replace('\r\n', '\n').replace('\r', '\n')
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def smart_chunk_legal_doc(text: str, source: str,
                          chunk_size: int = CHUNK_SIZE,
                          overlap: int = CHUNK_OVERLAP) -> List[Dict]:
    """
    Smart chunking for Vietnamese legal documents.
    Splits at "Điều X" boundaries first, then sub-chunks long sections.
    """
    text = clean_text(text)
    chunks = []

    # Split by "Điều X." pattern (lookahead to keep delimiter)
    dieu_sections = re.split(r'(?=Điều\s+\d+[\.\:])', text)

    for section in dieu_sections:
        section = section.strip()
        if not section or len(section) < 20:
            continue

        dieu_match = re.match(r'Điều\s+(\d+)', section)
        dieu_num = dieu_match.group(1) if dieu_match else None

        if len(section) <= chunk_size:
            chunks.append({
                "content": section,
                "metadata": {
                    "source": source,
                    "dieu": dieu_num,
                    "chunk_type": "dieu_full" if dieu_num else "paragraph"
                }
            })
        else:
            # Sub-chunk long Điều by sentence boundaries
            sentences = re.split(r'(?<=[.;\n])\s+', section)
            current = ""
            part_idx = 0

            for sent in sentences:
                if len(current) + len(sent) + 1 <= chunk_size:
                    current = f"{current} {sent}".strip() if current else sent
                else:
                    if current and len(current) > 30:
                        chunks.append({
                            "content": current,
                            "metadata": {
                                "source": source,
                                "dieu": dieu_num,
                                "chunk_type": f"dieu_part_{part_idx}"
                            }
                        })
                        part_idx += 1

                    # Overlap: keep tail of previous chunk
                    if overlap > 0 and len(current) > overlap:
                        tail = current[-overlap:]
                        space_pos = tail.find(' ')
                        if space_pos > 0:
                            tail = tail[space_pos:].strip()
                        current = f"{tail} {sent}"
                    else:
                        current = sent

            if current and len(current) > 30:
                chunks.append({
                    "content": current.strip(),
                    "metadata": {
                        "source": source,
                        "dieu": dieu_num,
                        "chunk_type": f"dieu_part_{part_idx}"
                    }
                })

    # Fallback: paragraph splitting if no Điều patterns found
    if not chunks:
        paragraphs = [p.strip() for p in text.split('\n\n') if len(p.strip()) > 30]
        for i, para in enumerate(paragraphs):
            if len(para) <= chunk_size:
                chunks.append({
                    "content": para,
                    "metadata": {"source": source, "dieu": None, "chunk_type": "paragraph"}
                })
            else:
                for j in range(0, len(para), chunk_size - overlap):
                    sub = para[j:j + chunk_size]
                    if len(sub) > 30:
                        chunks.append({
                            "content": sub,
                            "metadata": {"source": source, "dieu": None, "chunk_type": f"para_part"}
                        })

    return chunks


# ==================== BM25 TOKENIZER ====================

def tokenize_vietnamese(text: str) -> List[str]:
    """Simple Vietnamese tokenizer for BM25. Lowercase + remove punctuation + stopwords."""
    text = text.lower()
    text = re.sub(
        r'[^\w\sàáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗ'
        r'ơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]',
        ' ', text
    )
    tokens = text.split()
    tokens = [t for t in tokens if t not in VN_STOPWORDS and len(t) > 1]
    return tokens


# ==================== MAIN BUILD ====================

def main():
    print("\n" + "=" * 60)
    print("🔨 BUILDING VECTORSTORE FOR LEGALAI 8-STAGE RAG PIPELINE")
    print("=" * 60)

    if not LEGAL_DOCS_PATH.exists():
        print(f"❌ Legal docs path not found: {LEGAL_DOCS_PATH.resolve()}")
        sys.exit(1)

    # ===== Step 1: Load, validate encoding, chunk =====
    print(f"\n📂 Scanning: {LEGAL_DOCS_PATH.resolve()}")

    all_chunks: List[Dict] = []
    sources_info = []
    skipped = []

    for filepath in sorted(LEGAL_DOCS_PATH.glob("*.txt")):
        # Try reading with UTF-8
        try:
            text = filepath.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            try:
                text = filepath.read_text(encoding="latin-1")
            except Exception:
                print(f"  ❌ {filepath.name}: Cannot read file")
                skipped.append(filepath.name)
                continue

        is_good, quality = check_encoding_quality(text)

        if not is_good:
            print(f"  ⚠️  {filepath.name}: BAD ENCODING (quality={quality:.4f}) → SKIPPED")
            skipped.append(filepath.name)
            continue

        chunks = smart_chunk_legal_doc(text, filepath.name)
        all_chunks.extend(chunks)

        info = {
            "file": filepath.name,
            "lines": text.count('\n') + 1,
            "chars": len(text),
            "chunks": len(chunks),
            "quality": quality,
        }
        sources_info.append(info)
        print(f"  ✅ {filepath.name}: {info['lines']} lines → {len(chunks)} chunks (quality={quality:.4f})")

    if skipped:
        print(f"\n  ⚠️  Skipped {len(skipped)} files with encoding issues:")
        for f in skipped:
            print(f"     - {f}")

    if not all_chunks:
        print("\n❌ No valid chunks found! Check file encodings.")
        sys.exit(1)

    print(f"\n📊 Total: {len(all_chunks)} chunks from {len(sources_info)} documents")

    # ===== Step 2: Build FAISS index =====
    print(f"\n🧠 Building FAISS index...")
    print(f"   Embedding model: {EMBEDDING_MODEL}")
    print(f"   (First run downloads ~400MB model - please wait)")

    t0 = time.time()

    from langchain_community.vectorstores import FAISS
    from langchain_community.embeddings import HuggingFaceEmbeddings
    from langchain_core.documents import Document

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )

    # E5 models require "passage: " prefix for document embeddings
    is_e5 = "e5" in EMBEDDING_MODEL.lower()
    docs = [
        Document(
            page_content=f"passage: {c['content']}" if is_e5 else c["content"],
            metadata=c["metadata"],
        )
        for c in all_chunks
    ]
    print(f"   {'📌 E5 model detected — adding passage: prefix' if is_e5 else '📌 Standard embedding'}")

    vectorstore = FAISS.from_documents(docs, embeddings)

    VECTORSTORE_PATH.mkdir(parents=True, exist_ok=True)
    vectorstore.save_local(str(VECTORSTORE_PATH))

    faiss_time = time.time() - t0
    print(f"   ✅ FAISS index saved → {VECTORSTORE_PATH.resolve()} ({faiss_time:.1f}s)")

    # ===== Step 3: Build BM25 index =====
    print(f"\n📝 Building BM25 index...")

    t0 = time.time()

    from rank_bm25 import BM25Okapi

    corpus_tokens = [tokenize_vietnamese(c["content"]) for c in all_chunks]
    bm25 = BM25Okapi(corpus_tokens)

    bm25_data = {
        "bm25": bm25,
        "corpus_tokens": corpus_tokens,
        "chunks": all_chunks,
    }

    bm25_path = VECTORSTORE_PATH / "bm25_data.pkl"
    with open(bm25_path, "wb") as f:
        pickle.dump(bm25_data, f)

    bm25_time = time.time() - t0
    print(f"   ✅ BM25 index saved → {bm25_path} ({bm25_time:.1f}s)")

    # ===== Step 4: Save metadata =====
    metadata = {
        "total_chunks": len(all_chunks),
        "sources": sources_info,
        "skipped_files": skipped,
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "config": {
            "embedding_model": EMBEDDING_MODEL,
            "chunk_size": CHUNK_SIZE,
            "chunk_overlap": CHUNK_OVERLAP,
        },
        "indexes": {"faiss": True, "bm25": True},
    }

    meta_path = VECTORSTORE_PATH / "metadata.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

    # ===== Summary =====
    total_time = faiss_time + bm25_time
    print("\n" + "=" * 60)
    print("✅ VECTORSTORE BUILD COMPLETE")
    print("=" * 60)
    print(f"   📁 Output: {VECTORSTORE_PATH.resolve()}")
    print(f"   📊 Chunks: {len(all_chunks)}")
    print(f"   📄 Sources ({len(sources_info)}):")
    for src in sources_info:
        dieu_count = sum(1 for c in all_chunks
                         if c["metadata"]["source"] == src["file"]
                         and c["metadata"].get("dieu"))
        print(f"      • {src['file']}: {src['chunks']} chunks, ~{dieu_count} Điều")
    print(f"   🧠 FAISS: ✅ ({faiss_time:.1f}s)")
    print(f"   📝 BM25:  ✅ ({bm25_time:.1f}s)")
    print(f"   ⏱️  Total: {total_time:.1f}s")
    if skipped:
        print(f"   ⚠️  Skipped: {', '.join(skipped)}")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()

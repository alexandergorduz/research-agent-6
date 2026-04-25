# RAG Approaches: Naive vs Sentence-Window vs Parent-Child

## Goal
Compare three RAG retrieval patterns—**naive chunk retrieval**, **sentence-window retrieval**, and **parent-child retrieval**—with emphasis on how they work, their tradeoffs, and when each is a good fit.

---

## Key findings

### 1) Naive chunk retrieval is the simplest baseline
**How it works**
- Split documents into chunks.
- Embed each chunk.
- Retrieve top-k chunks directly.
- Pass those chunks to the LLM.

**Typical pattern**
- **Indexing unit:** chunk
- **Retrieval unit:** chunk
- **Context returned:** same chunk

**Strengths**
- Easiest to implement
- Lowest ingestion complexity
- Works well for MVPs and smaller corpora

**Weaknesses**
- One chunk size must serve both retrieval and generation
- Small chunks improve matching but can lose surrounding meaning
- Large chunks preserve context but often reduce precision and add noise

**Evidence**
- A 2025 long-document retrieval study found chunk size materially changes performance:
  - smaller chunks worked better for concise fact retrieval
  - larger chunks worked better for broader contextual tasks  
  Source: **“Rethinking Chunk Size for Long-Document Retrieval: A Multi-Dataset Analysis” (2025)**

---

### 2) Sentence-window retrieval improves local relevance
**How it works**
- Index very small units, often individual sentences.
- Retrieve the most relevant sentence(s).
- Expand each hit with nearby sentences before sending to the LLM.

**Typical pattern**
- **Indexing unit:** sentence / micro-chunk
- **Retrieval unit:** sentence / micro-chunk
- **Context returned:** local window around the hit

**Strengths**
- Better fine-grained matching than coarse chunk retrieval
- Preserves local qualifiers and nearby explanation
- Useful when answers are usually in a narrow span

**Weaknesses**
- Only restores **local** context, not broader section context
- Window size is sensitive: too small misses context, too large adds noise
- Depends on good sentence segmentation

**Framework evidence**
- **LlamaIndex** documents a sentence-window pattern:
  - SentenceWindowNodeParser splits into sentences
  - MetadataReplacementNodePostProcessor replaces retrieved sentence nodes with surrounding context  
- **Haystack** also documents sentence-window retrieval behavior

**Evidence strength**
- Strong for **capability/implementation**
- Weak-to-moderate for universal performance claims, since neutral head-to-head benchmarks are sparse

---

### 3) Parent-child retrieval best balances precision and broader context
**How it works**
- Split documents into **small child chunks** and **larger parent chunks**.
- Retrieve using the small child chunks.
- Return the parent chunk or merged parent context for generation.

**Typical pattern**
- **Indexing unit:** child chunk
- **Retrieval unit:** child chunk
- **Context returned:** parent chunk / merged parent context

**Strengths**
- Good retrieval specificity from small chunks
- Better coherence than returning isolated small chunks
- Well suited to long structured documents

**Weaknesses**
- More ingestion complexity
- Requires parent-child metadata and hierarchy management
- Parent chunks can still become too broad if poorly sized

**Framework evidence**
- **LangChain ParentDocumentRetriever**: retrieve small chunks, return parent documents
- **LlamaIndex HierarchicalNodeParser + AutoMergingRetriever**: replace matched children with parents when enough siblings hit
- **Haystack AutoMergingRetriever + HierarchicalDocumentSplitter**: merge leaf hits into parent context

**Evidence strength**
- Strong for **capability/implementation**
- Moderate for the inference that this often gives better section-level coherence
- Still limited for broad neutral benchmark proof against all alternatives

---

## Comparison table

| Approach | Retrieval unit | Context returned | Main strengths | Main weaknesses | Latency/cost | Best use cases |
|---|---|---|---|---|---|---|
| **Naive** | Chunk | Same chunk | Simple, cheap, fast to build | Chunk-size tradeoff; can lose context or add noise | Lowest complexity | MVPs, small corpora, basic Q&A |
| **Sentence-window** | Sentence / micro-chunk | Neighboring sentence window | High local precision, preserves nearby context | Limited broader coherence, sensitive window size | Moderate | Fact lookup in long docs, local evidence |
| **Parent-child** | Child chunk | Parent / merged parent | Good precision plus stronger coherence | Highest ingestion complexity | Moderate query cost, higher setup cost | Manuals, policies, technical docs, enterprise knowledge bases |

---

## Evidence / sources

### Official framework documentation

**LangChain**
- ParentDocumentRetriever docs  
  https://python.langchain.com/
- MultiQueryRetriever reference  
  https://reference.langchain.com/python/langchain-classic/retrievers/multi_query/MultiQueryRetriever

**LlamaIndex**
- Query fusion retriever source  
  https://github.com/run-llama/llama_index/blob/main/llama-index-core/llama_index/core/retrievers/fusion_retriever.py
- LlamaIndex framework docs  
  https://docs.llamaindex.ai/

**Haystack**
- QueryExpander docs  
  https://docs.haystack.deepset.ai/docs/queryexpander
- HyDE docs  
  https://docs.haystack.deepset.ai/docs/hypothetical-document-embeddings-hyde
- Haystack docs home  
  https://docs.haystack.deepset.ai/

**Cohere**
- Rerank docs  
  https://docs.cohere.com/docs/rerank
- Rerank API reference  
  https://docs.cohere.com/reference/rerank

### Empirical / study evidence

**Chunk size tradeoffs**
- *Rethinking Chunk Size for Long-Document Retrieval: A Multi-Dataset Analysis* (2025)

**Related retrieval-fusion evidence**
- *RAG-Fusion*  
  https://arxiv.org/html/2402.03367v2

### Evidence-quality note
- Framework docs are strong evidence for **what exists** and **how it is implemented**
- They are not strong evidence for **which approach always performs best**
- Head-to-head neutral benchmarks comparing **sentence-window vs parent-child vs naive** across many datasets remain limited

---

## Limitations

1. **Benchmark coverage is limited**
   - There is not enough strong neutral evidence to claim one approach universally outperforms the others.

2. **Task dependence is high**
   - Results vary by corpus structure, query style, chunk size, window size, embedding model, reranking, and prompt design.

3. **Retrieval quality and answer quality are not the same**
   - Better retrieval does not automatically mean better final answers.
   - LLM synthesis quality and context-window constraints matter.

4. **Framework behavior differs**
   - “Parent-child” and “sentence-window” are broad patterns; exact implementations vary by tool.

---

## Recommendation

### Use **naive chunk retrieval** when
- You need the fastest path to production
- Corpus is small or simple
- Questions are straightforward
- Engineering simplicity matters most

### Use **sentence-window retrieval** when
- Answers are usually found in one sentence or a tight local span
- Coarse chunks bury key facts
- You want better local grounding without full hierarchy complexity

### Use **parent-child retrieval** when
- Documents are long and structured
- Answers depend on paragraph/section context
- You want small-unit retrieval precision plus coherent returned context
- You can afford more ingestion complexity

### Practical default
If your documents are **long, structured, and high-value**, **parent-child retrieval is often the safest advanced choice**.  
If your use case is **fact lookup with narrow evidence spans**, **sentence-window retrieval is often more efficient**.  
If you are still validating product fit, start with **naive chunk retrieval** and benchmark from there.

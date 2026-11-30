# StyleJenich Retrieval Evaluation — Baseline

## Experiment Configuration

- Embedding model: all-MiniLM-L6-v2
- Embedding dimensions: 384
- Vector database: ChromaDB
- Distance metric: Cosine
- Chunk size: 180 words
- Chunk overlap: 30 words
- Top-K retrieval: 3
- Evaluation questions: 10

## Results

| Metric | Result |
|---|---:|
| Top-1 accuracy | 80% |
| Hit@3 | 100% |
| Average successful rank | 1.3 |
| Expected documents retrieved | 10/10 |

## Observations

- All ten expected documents appeared in the top three results.
- Eight questions retrieved the expected document first.
- Two questions ranked the expected document second and third.
- Some questions returned multiple chunks from the same document.
- Retrieval quality should be investigated further using different
  chunking strategies and embedding models.

## Conclusion

The initial retrieval system successfully retrieves relevant
StyleJenich business information.

The baseline provides a reference point for future experiments.
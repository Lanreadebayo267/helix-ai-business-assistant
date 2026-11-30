# HELIX AI — Embedding and Chunking Experiments

## 1. Experiment Objective

Evaluate embedding models and chunking configurations
for the StyleJenich Fashion knowledge base.

## 2. Dataset

- Documents: 5
- Evaluation questions: 10
- Baseline chunks: 9
- Evaluation method: Expected-source ranking

## 3. Embedding Model Comparison

| Model | Dimensions | Top-1 | Hit@3 | MRR |
|---|---:|---:|---:|---:|
| all-MiniLM-L6-v2 | 384 | 80% | 100% | 0.883 |
| BAAI/bge-small-en-v1.5 | 384 | 90% | 90% | 0.930 |

Note: The BGE MRR displayed here is rounded from
the experiment output.

## 4. BGE Query Instruction Experiment

| Configuration | Top-1 | Hit@3 | MRR |
|---|---:|---:|---:|
| Without instruction | 90% | 90% | 0.930 |
| With instruction | 90% | 90% | 0.925 |

The query instruction did not improve retrieval.

## 5. Chunk Size Comparison

Embedding model: BAAI/bge-small-en-v1.5
Overlap: 30 words

| Chunk size | Chunks | Top-1 | Hit@3 | MRR |
|---|---:|---:|---:|---:|
| 100 | 17 | 70% | 100% | 0.833 |
| 180 | 9 | 90% | 90% | 0.925 |
| 250 | 7 | 80% | 100% | 0.900 |

## 6. Preliminary Conclusion

BGE-small-en-v1.5 achieved higher Top-1 accuracy
than all-MiniLM-L6-v2 on the current evaluation set.

The 180-word chunk configuration achieved the
highest Top-1 accuracy and MRR among the tested
chunk sizes.

The selected configuration is provisional.
Further testing with more questions and evidence-based
relevance judgments is necessary before making a
final production decision.

## 7. Evidence-Based Retrieval Evaluation

### Evaluation Method

The original expected-source evaluation required one specific
document for each question.

This was refined to allow multiple acceptable documents
where different knowledge-base documents contain relevant evidence.

Retrieval was evaluated using unique document rankings,
with each document represented by its highest-scoring chunk.

### Results

| Metric | Result |
|---|---:|
| Top-1 Accuracy | 100% |
| Hit@3 | 100% |
| Mean Reciprocal Rank | 1.000 |
| Evaluation Questions | 10 |

### Configuration

- Embedding model: BAAI/bge-small-en-v1.5
- Embedding dimensions: 384
- Chunk size: 180 words
- Chunk overlap: 30 words
- Vector similarity: Cosine similarity
- Document ranking: Highest-scoring chunk per document

### Findings

All ten questions retrieved at least one acceptable
knowledge-base document at rank one.

The question about finding StyleJenich designs online
demonstrated why multiple acceptable sources are important.
Both custom_orders.txt and contact_information.txt
contain relevant information.

### Limitations

- Only ten evaluation questions were used.
- Relevance labels were manually assigned.
- Source-level relevance does not guarantee that retrieved
  passages contain sufficient evidence for every answer.
- Real-world accuracy has not been established.
- Unknown-answer and adversarial questions require further testing.

### Preliminary Decision

BAAI/bge-small-en-v1.5 with 180-word chunks and
30-word overlap is the preferred experimental configuration.

Further evaluation is required before production adoption.

## 8. Known-Answer vs Unknown-Answer Evaluation

### Objective

Investigate whether embedding similarity scores can
distinguish questions answerable from the knowledge base
from questions requiring information that is not documented.

### Results

| Metric | Known Questions | Unknown Questions |
|---|---:|---:|
| Number of questions | 10 | 10 |
| Mean top similarity | 0.7830 | 0.7101 |
| Minimum top similarity | 0.6229 | 0.5592 |
| Maximum top similarity | 0.8852 | 0.7832 |

### Findings

Known-answer questions achieved a higher average similarity
score than unknown-answer questions.

However, their score ranges overlap.

The unknown question about StyleJenich's WhatsApp number
achieved a similarity score of 0.7832, exceeding several
known-answer questions.

### Conclusion

Similarity scores alone are insufficient for reliably
determining whether the knowledge base contains an answer.

A fixed similarity threshold could reject legitimate
questions or allow unsupported questions through.

The RAG system therefore requires additional answerability
checks, evidence-grounded response instructions, and a
safe fallback mechanism.

Further testing is required to validate the reliability
of the final approach.
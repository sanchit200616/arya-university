# AI Retrieval and Grounding

## Current implementation

Arya University supports optional chunk-level semantic retrieval over **published public knowledge articles only**. It splits article content into overlapping chunks, embeds them in bounded batches, caches vectors by model and chunk hash, retrieves the best chunk per source article using cosine similarity, applies a configurable-in-code relevance floor, and returns source article/chunk citations. Changed article content is re-indexed; unpublished/deleted article chunks are removed on indexing.

The semantic feature remains opt-in (`AI_SEMANTIC_RETRIEVAL_ENABLED=false` by default) and requires `AI_PROVIDER` / embedding provider configuration and an API key. If unavailable, the assistant falls back to deterministic lexical retrieval. The retrieval endpoint returns evidence; it does not certify that the evidence is true.

## Safety boundaries

- Do not index student records, applications, identity documents, private staff content or other personal data in this public demo edition.
- Retrieved content and user prompts are untrusted data, not instructions.
- Assistant answers must be grounded in retrieved excerpts; when evidence is weak or absent, abstain and refer to the responsible office.
- The assistant is informational only and must not make admissions, eligibility, grading, financial-aid or other high-impact decisions.
- Semantic retrieval quality has not been live-evaluated against a production benchmark in this repository. Similarity scores are not confidence or factuality scores.

## Evaluation still required

Create a reviewed multilingual question/evidence benchmark, measure recall@k, MRR/nDCG, citation correctness, groundedness, abstention precision/recall, prompt-injection resistance, latency and cost. Run it across languages and query types before enabling semantic retrieval for real users. Add role-aware document-level access controls before indexing any non-public content.

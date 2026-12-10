# Expanded Python Knowledge Base for RAG

This archive contains 20 expanded Markdown topic files and a question set with suggested answers.

## Contents
- `docs/`: 20 topic files, each containing at least 20 substantive content lines.
- `questions_and_suggested_answers.md`: readable evaluation questions, answers, and source-file references.
- `questions_and_suggested_answers.jsonl`: machine-readable records for evaluation pipelines.

## Suggested use
1. Ingest only the Markdown files under `docs/` as the knowledge base.
2. Keep the question files separate as an evaluation dataset; do not index them with the knowledge base during normal testing, or answers may be retrieved directly from the answer key.
3. Test answerable, multi-document, follow-up, ambiguous, and unanswerable question types separately.
4. For unanswerable questions, the expected behavior is to abstain or ask for an appropriate source rather than guess.

All material expands the supplied Python topic summaries into general-purpose reference notes. Confirm behavior against the Python version and libraries used in your actual deployment.

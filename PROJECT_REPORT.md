# Solo Agentic RAG System

## A classmate-friendly explanation of the project

## 1. Project overview

This project is a Retrieval-Augmented Generation system, or RAG system, controlled by a group of nine specialized AI agents.

The goal is to answer questions using a local collection of programming documents while showing:

- which documents were used;
- which text chunks supported the answer;
- which agents ran and in what order;
- whether the evidence was sufficient;
- whether the final answer passed verification.

The application has a Python backend and a Streamlit web interface. Groq is used for language-model generation, while a local Sentence Transformers model creates document and query embeddings.

The important design decision is that the system does not send the entire document collection to the language model. It first finds the most relevant pieces of evidence, then gives only those pieces to the generator agent.

## 2. Why RAG is needed

A language model knows general information from its training, but it does not automatically know the private documents uploaded to this application. It can also produce an answer that sounds confident but is not supported by the project documents.

RAG solves this problem by separating the work into two parts:

1. **Retrieval:** find relevant evidence in the local knowledge base.
2. **Generation:** ask the language model to answer using that evidence.

The answer can then include citations such as:

```text
[01_python_functions.md | abc123-c1 | page n/a]
```

This makes the answer easier to inspect and reduces unsupported claims.

## 3. Overall architecture

```text
                   ┌──────────────────────┐
                   │   Streamlit GUI      │
                   │ Chat / Sources /     │
                   │ Activity / Settings  │
                   └──────────┬───────────┘
                              │ question
                              ▼
                   ┌──────────────────────┐
                   │ Shared conversation  │
                   │ state                 │
                   └──────────┬───────────┘
                              ▼
                   ┌──────────────────────┐
                   │ Supervisor Agent     │
                   │ chooses the workflow │
                   └──────────┬───────────┘
                              │
          ┌───────────────────┼───────────────────┐
          ▼                   ▼                   ▼
   General question    Knowledge question   Clarification
   Generator           Planner               Ask user
   Verifier            Rewriter              and stop
                       Retriever
                       Reranker
                       Grader
                       Generator
                       Verifier

      Documents → parse → chunks → embeddings → local index
```

The implementation is intentionally built without LangChain, LangGraph, CrewAI, AutoGen, or LlamaIndex. The orchestration logic and retrieval logic are implemented directly in Python.

## 4. How the knowledge base is built

### 4.1 Document ingestion

The application accepts PDF, TXT, and Markdown files. PDF pages are extracted separately so page numbers can be preserved. Text files and Markdown files are treated as one logical page.

Whitespace is normalized before indexing. Empty files produce no chunks and unsupported files are ignored by the index builder.

The main ingestion code is in `src/ingestion.py`.

### 4.2 Chunking

Long documents are split into overlapping chunks. The default configuration is:

- chunk size: 800 characters;
- overlap: 120 characters.

Overlap prevents an important sentence from being lost when it crosses a chunk boundary.

Every chunk keeps this metadata:

```text
document_id
document name
chunk_id
text
page number, when available
```

### 4.3 Embeddings

Each chunk is converted into a numerical vector using:

```text
sentence-transformers/all-MiniLM-L6-v2
```

An embedding is a list of numbers that represents the meaning of the text. Similar pieces of text should have vectors that point in similar directions.

For example, the question:

```text
How can I handle an invalid value in Python?
```

may be close to a chunk containing:

```text
Raise ValueError for an invalid value.
```

### 4.4 Local storage

This prototype does not use an external database. It uses two local files:

```text
data/index/vectors.npy
data/index/metadata.json
```

`vectors.npy` stores the numerical embedding matrix. `metadata.json` stores the document list, chunks, text, page numbers, and identifiers.

The current implementation is file-based because it is simple, transparent, and easy to demonstrate in a class project. A production system could replace it with FAISS, Chroma, Qdrant, Weaviate, or another vector database.

## 5. How retrieval works

The retriever supports three modes.

### 5.1 Semantic search

The question is embedded using the same embedding model. The system calculates cosine similarity between the question vector and every chunk vector.

Cosine similarity is:

```text
similarity(A, B) = (A · B) / (||A|| × ||B||)
```

The higher the value, the more semantically similar the texts are.

### 5.2 Keyword search

The system also performs a manual BM25-style keyword search. It rewards chunks that contain important query terms while considering how common each term is across the collection.

This is useful when exact words matter, such as:

- function names;
- API names;
- error names;
- configuration keys.

### 5.3 Hybrid search

Hybrid search combines both scores:

```text
hybrid_score = alpha × semantic_score
             + (1 - alpha) × keyword_score
```

The default semantic weight is `0.65`. The top-K chunks are then returned to the agents.

The index implementation is in `src/indexer.py`.

## 6. How the AI agents are designed

All agents inherit from `BaseAgent`. The common interface is:

```python
result = agent.run(shared_state)
```

Each agent receives the same shared state and returns a structured result. The state contains the question, conversation history, route, queries, retrieved chunks, accepted evidence, answer, citations, retries, and execution events.

The base class also records:

- agent name;
- success or error status;
- short decision summary;
- execution duration;
- retrieval count.

This is what allows the GUI to show the real agent activity without exposing private chain-of-thought.

### 6.1 Supervisor Agent

The Supervisor is the workflow controller. It does not simply run every agent in the same order for every question.

It decides whether the request is:

- a general question;
- a knowledge-base question;
- a clarification request.

It also enforces limits:

- maximum three retrieval rounds;
- maximum one final generation revision after verification failure.

### 6.2 Router Agent

The Router classifies the question and returns a route plus a short explanation.

Example:

```json
{
  "route": "knowledge",
  "summary": "The question asks about indexed Python documentation.",
  "clarification": ""
}
```

### 6.3 Planner Agent

The Planner checks whether a question is complex. If it contains multiple tasks, it creates subquestions.

Example:

```text
Question: How do I handle errors and log them safely?

Subquestions:
1. How are Python exceptions handled?
2. How should Python applications use logging?
```

### 6.4 Query Rewriter Agent

The Query Rewriter creates a clearer search query when the first retrieval attempt is weak or incomplete. It avoids repeating the same query.

This is useful for vague questions or questions that use conversational language instead of the terminology used in the documents.

### 6.5 Retriever Agent

The Retriever executes semantic, keyword, or hybrid search. When the Planner generated several subquestions, it searches for all query variants and merges duplicate chunks.

It returns ranked chunks with scores and source metadata.

### 6.6 Reranker Agent

The Reranker makes a second relevance pass. It combines the retrieval score with token overlap between the original question and each candidate chunk.

This is a lightweight reranker implemented locally, so it does not require another model call.

### 6.7 Grader Agent

The Grader checks whether the retrieved evidence is sufficient to answer the question. It returns:

- a sufficient/insufficient decision;
- accepted chunk IDs;
- a short description of missing information.

Only accepted chunks are passed to the Generator.

### 6.8 Generator Agent

The Generator creates the final response. For a knowledge question, it receives the accepted evidence and is instructed to cite only real chunk IDs.

For a general question, it is explicitly told not to invent document citations.

### 6.9 Verifier Agent

The Verifier checks the generated answer. It verifies that:

- required evidence exists;
- cited chunk IDs are valid;
- the answer is supported by the accepted chunks;
- the answer should pass, be revised, or trigger another retrieval attempt.

If verification fails, the Supervisor allows one bounded revision.

## 7. Agent workflow examples

### 7.1 General question

```text
User question
    ↓
Supervisor → Router: general
    ↓
Generator
    ↓
Verifier
    ↓
Answer without document citations
```

### 7.2 Normal knowledge question

```text
User question
    ↓
Supervisor → Router: knowledge
    ↓
Planner
    ↓
Retriever
    ↓
Reranker
    ↓
Grader
    ↓
Generator
    ↓
Verifier
    ↓
Cited answer
```

### 7.3 Insufficient evidence

```text
Retriever → Reranker → Grader
                         ↓ insufficient
                  Query Rewriter
                         ↓
                    Retriever again
```

The system never retries forever. After three retrieval rounds, it returns an explicit insufficient-evidence message.

## 8. Structured communication between agents

The language model is not allowed to return arbitrary text for every decision. For routing, planning, grading, and verification, the Groq client requests JSON that follows a schema.

For example, the Router schema requires:

```json
{
  "route": "general | knowledge | clarification",
  "summary": "string",
  "clarification": "string"
}
```

The client validates and parses the response. Failed structured calls are retried up to two times after the initial attempt.

This is important because the Supervisor needs predictable fields to make programmatic decisions. The agents are not just prompts placed one after another; they are Python modules connected through typed shared state.

## 9. Chat interface and animation

The Streamlit application has six views:

1. **Knowledge Base:** upload files, build the index, view documents and chunks, and remove documents.
2. **Chat:** ask questions and continue conversations.
3. **Sources:** inspect cited document names, pages, chunk IDs, and excerpts.
4. **Agent Activity:** inspect execution events, statuses, durations, and errors.
5. **Retrieval Settings:** change Top-K, retrieval mode, hybrid weight, chunk size, and overlap.
6. **Evaluation:** run the three comparison modes and inspect failed cases.

The Chat page includes a live animated timeline. Each agent reports a start and completion event through a callback. The UI shows:

- queued agents;
- the currently running agent with a pulse animation;
- completed agents with a checkmark;
- failed agents with an error indicator;
- final route and verification status.

This animation reflects actual execution events rather than pretending that all agents ran.

## 10. Evaluation design

The evaluation dataset contains at least 20 questions covering:

- answerable questions;
- questions requiring multiple documents;
- follow-up questions;
- ambiguous questions;
- questions that cannot be answered from the knowledge base.

Each question is run through three modes:

### Direct LLM

The language model receives only the question. This measures what the model can answer without retrieval.

### Traditional RAG

The system retrieves chunks once and sends them directly to the language model. No multi-agent planning or verification is used.

### Agentic RAG

The full Supervisor-controlled workflow runs with routing, planning, retrieval, grading, generation, and verification.

The evaluation records:

- answer correctness based on expected terms;
- citation validity;
- response latency;
- number of agent calls;
- retrieval rounds;
- token usage when available.

The evaluation code is in `src/evaluation.py`.

## 11. Project structure

```text
app.py                         Streamlit interface
requirements.txt               Python dependencies
.env.example                   Groq and model configuration template

src/models.py                  Shared dataclasses and state
src/ingestion.py               PDF/TXT/Markdown parsing and chunking
src/indexer.py                 Embeddings, vectors, BM25, hybrid search
src/llm.py                     Groq text and structured JSON client
src/orchestrator.py            Query entry point and follow-up resolution
src/evaluation.py              Three-mode evaluation

src/agents/base.py             Common agent interface and event logging
src/agents/supervisor.py       Workflow controller
src/agents/router.py           Request classification
src/agents/planner.py          Subquestion planning
src/agents/rewriter.py         Query rewriting
src/agents/retriever.py        Candidate retrieval
src/agents/reranker.py         Local relevance reranking
src/agents/grader.py           Evidence sufficiency grading
src/agents/generator.py        Answer generation
src/agents/verifier.py         Citation and answer verification

data/docs/                     Seed programming documents
data/uploads/                  Uploaded files
data/index/                    vectors.npy and metadata.json
data/eval_questions.json       Evaluation dataset
tests/                         Automated tests
```

## 12. How to run the project

```powershell
cd D:\KB
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Put the Groq API key in `.env`:

```text
GROQ_API_KEY=your_key_here
GROQ_MODEL=openai/gpt-oss-20b
```

Start the interface:

```powershell
streamlit run app.py
```

Then:

1. Open the Knowledge Base tab.
2. Upload PDF, TXT, or Markdown documents.
3. The application automatically builds the local index for new uploads.
4. Open Chat and ask a question.
5. Inspect the Sources and Agent Activity tabs.
6. Run the evaluation from the Evaluation tab.

The automated tests can be run with:

```powershell
pytest -q
```

## 13. Current limitations

This is a class-project prototype, not a production platform. Important limitations are:

- the index is file-based rather than a scalable vector database;
- embeddings are generated locally and require the model to be installed or cached;
- the answer correctness metric uses expected-term matching rather than a complete human evaluation;
- the system has no authentication or multi-user access control;
- the model still depends on the Groq API for generation;
- the reranker is a lightweight local algorithm rather than a trained cross-encoder.

These tradeoffs make the project easier to understand, run, test, and present within a short deadline.

## 14. Short presentation explanation

The simplest way to explain the project to classmates is:

> We built a RAG system that first converts uploaded documents into searchable chunks and vectors. When a user asks a question, a Supervisor Agent selects a workflow. Specialized agents then plan the search, retrieve and rerank evidence, grade whether the evidence is sufficient, generate a cited answer, and verify that the citations are valid. The Streamlit interface shows the sources and the real execution path, so the answer is both useful and inspectable.

The key difference from a normal chatbot is that the answer is grounded in retrieved project documents. The key difference from a simple RAG pipeline is that the agents make conditional decisions and can retry, rewrite a query, ask for clarification, or abstain when the evidence is insufficient.

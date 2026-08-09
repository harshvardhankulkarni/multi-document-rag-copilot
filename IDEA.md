# IDEA.md: Multi-Document RAG Copilot (P2)

Profile: forge (project development co-pilot). Build order: 2nd.

## The idea in one line

A chat copilot that reads a whole document set and answers your questions with citations: the answer, the source, and the page.

## Why this project exists

People drown in documents: books, reports, manuals, PDFs. Searching them is slow, and reading them all is impossible. A RAG system finds the exact pieces that answer your question, hands them to an LLM, and forces the LLM to answer only from those pieces, with citations you verify.

RAG is the most asked GenAI interview topic. This project makes Harsh talk about it from real experience, not from a tutorial.

## Who it serves

- An analyst with 16 books and no way to search them together.
- A knowledge worker who wants one question box for a whole library.
- Any employer who runs internal document portals.

## What problem it solves

- LLMs alone answer from memory. They guess. They hallucinate.
- Keyword search alone finds pages, not answers.
- People cannot read everything.
  RAG solves the triangle: retrieval finds what matters, grounding stops the guessing, citations let you check.

## How it works (plain version)

1. Documents are split into chunks of about 800 characters.
2. Each chunk becomes a vector (a list of numbers that captures meaning).
3. A vector store holds all chunks. This is the memory.
4. You ask a question. The system finds the closest chunks by meaning.
5. BM25 keyword search runs in parallel and the two result sets merge (hybrid retrieval).
6. An optional reranker orders the final chunks by fit.
7. The LLM writes an answer from those chunks only, with source and page citations.
8. An evaluation suite scores the answers: faithfulness, relevancy, retrieval precision.

## Why this one matters for interviews

- RAG is on every GenAI job description. You build one, end to end.
- You learn the failure points: chunk size, retrieval gaps, hallucination.
- You learn evaluation, the thing most juniors skip: knowing an answer is correct, not hoping it is.
- The demo is obvious and impressive: ask, get cited answer, check the source.

## Success looks like

- Upload 16 books, ask a niche question, get a cited answer.
- The citation leads to the exact page that supports the claim.
- An evaluation report shows the score for each answer.
- You explain hybrid retrieval in one opening interview, fielding the question fully.

## Honest scope

- Demo scope. Public domain corpus only.
- RAGAS metrics are demo level: they show the pattern to production pipelines.
- No production file permissions, no auth, no cloud deployment.
- The real metric: a job interview where you explain chunks, embeddings, retrieval, and evaluation from your own build. Clarify.

---

Profile: forge. Built by Harsh Kulkarni, beginning-to-expert learner, with the teaching co-pilot.

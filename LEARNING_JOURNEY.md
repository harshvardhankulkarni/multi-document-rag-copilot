# LEARNING_JOURNEY.md

> Read `Learning-Journey-Overview.md` at the AI Projects root first. It shows
> the full ladder across all 5 projects, how to prove each skill, and how each
> project lands you a job.

Learning path for the Multi-Document RAG Copilot. Harsh is a beginner. This document explains each concept in plain words and tracks progress milestone by milestone.

## 1. How to Use This Document

Work top to bottom with the milestones in `Plan_Multi-Document-RAG-Copilot.md`. Each milestone lists what you learn, the questions to ask the AI co-pilot, and what counts as done. Keep the progress log at the end updated after every session.

## 2. Beginner Glossary

RAG (Retrieval-Augmented Generation). A system that first finds relevant document pieces and then asks a language model to answer using those pieces. The answer is grounded in the document instead of guessed.

Chunking. The step that splits a long document into small pieces. Small pieces let the system match a question to just the right part of a file. Size and overlap matter.

Embedding. The step that turns a piece of text into a list of numbers, a vector, that captures its meaning. Similar meanings get similar vectors.

Vector store. A database that holds vectors and searches by similarity of meaning. ChromaDB is the vector store here.

Vector store search. A retrieval method that finds text similar in meaning to the question, even when the wording differs.

BM25. A keyword scoring method that ranks text on exact word matches. It finds documents that share the same terms.

Hybrid retrieval. A retrieval approach that runs keyword search and meaning search together and merges the results. It finds more of the right chunks than either method alone.

Reranking. A second pass that reorders the retrieved chunks so the most likely useful ones rank first. Cohere Rerank does this here, optionally.

Grounding. The property of an answer that stays anchored to the source text. A grounded answer does not stray beyond what the documents say.

Hallucination. The failure where a model invents facts that are not in the retrieved documents. Grounding and faithfulness checks reduce this.

Evaluation. The step of measuring how good the answers are with numbers instead of opinion. RAGAS handles evaluation here.

RAGAS. A library for RAG quality metrics. It scores faithfulness, answer relevancy, and retrieval precision.

Faithfulness. A metric that checks whether every claim in the answer is supported by the retrieved chunks. High faith means low hallucination.

Relevancy. A metric that checks whether the answer matches the question. An off-topic answer scores low.

Context precision. A metric that checks whether the retrieved chunks are the relevant ones needed to answer the question.

## 3. M1 Learning Goals

- Set up a Python virtual environment.
- Read files with pypdf and unstructured.
- Explain what chunking is and why overlap matters.
- Explain what an embedding is and how an embedding model works.
- Store vectors in ChromaDB.

Questions for the AI co-pilot at M1:

- What does each line of `ingest.py` do?
- Why do we split text at all instead of storing the whole PDF?
- What does the overlap of 100 characters do on a sentence split?
- How does text-embedding-3-small turn text into numbers?

Done when a PDF ingests and `retrieve` finds its chunks.

## 4. M2 Learning Goals

- Explain hybrid retrieval: BM25 plus vector, then fused.
- Explain why hybrid beats vector-only search.
- Write a search test.

Questions for the AI co-pilot at M2:

- What does RAG Fusion do to the two result lists?
- When does BM25 find a chunk that vector search misses?
- When does vector search find a chunk that BM25 misses?
- Why is hybrid retrieval a strong interview answer?

Done when a sample query returns the relevant chunks.

## 5. M3 Learning Goals

- Build a generation prompt that uses retrieved context.
- Explain grounding and how it reduces hallucination.
- Explain citation format for source and page.

Questions for the co-pilot at M3:

- Why must the prompt tell the model to answer only from the chunks?
- What do we do when no chunk has the answer?
- How does the citation metadata survive the trip from chunk to answer?

Done when a sample question returns an answer with citations.

## 6. M4 Learning Goals

- Structure the Streamlit app for upload and chat.
- Route File upload to the ingestor.
- Render answers with citations in Streamlit.

Questions for the co-pilot at M4:

- How do I know when the upload finished before the user asks?
- How do I keep chat history in the session?

Done when the upload + chat + citations flow works in a browser.

## 7. M5 Learning Goals

- Explain faithfulness, answer relevancy, and retrieval precision.
- Run a RAGAS evaluation over your questions.
- Read and report a score table.

Questions for the co-pilot at M5:

- Why is faithfulness the most important metric to a recruiter?
- How many questions are enough for a meaningful eval?
- Where do I log results and how do I report them?

## 8. M6 Learning Goals

- Write the 6 GSD docs.
- Push with git and open a Pages site.
- Frame the demo in an interview.

Questions for the co-pilot at M6:

- What belongs in each of the 6 GSD docs?
- How do I present the eval table in the interview?
- What are the top three questions about this project?

## 9. Progress Log

| Date | Milestone | What I learned | Blockers | Next step |
|---|---|---|---|---|
|  | M1 |  |  |  |
|  | M2 |  |  |  |
|  | M3 |  |  |  |
|  | M4 |  |  |  |
|  | M5 |  |  |  |
|  | M6 |  |  |  |

## 10. Interviews: How to Present This Project

Lead with the quality angle. Says: "I built a RAG system and I measure its answer quality." Walk the flow: ingest, hybrid retrieval, generation with citations, then the eval table. Explain hybrid retrieval as keyword plus meaning search. Point to faithfulness as proof the answers do not hallucinate. Keep the framing honest: demo-scope RAG on a sample corpus.
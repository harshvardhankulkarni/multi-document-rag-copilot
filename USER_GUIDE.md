# USER_GUIDE.md

User guide for the Multi-Document RAG Copilot.

## 1. Who Uses This App

You use this app when you need answers from a set of documents without reading them all. Upload your PDF, DOCX, or TXT files once. Ask questions in plain language. The app finds the relevant parts of your documents and answers with citations to the source and page.

## 2. What You Need Before You Start

- Python 3.11 or newer.
- An OpenAI API key. You get one at platform.openai.com. The free tier or a small paid budget works.
- A few sample documents to test with. Use your own or any public policy PDF.

## 3. Setup

Open a terminal and go to the project folder.

```bash
cd Multi-Document-RAG-Copilot
python -m venv venv
```

Activate the virtual environment.

On Windows:

```bash
venv\Scripts\activate
```

On macOS or Linux:

```bash
source venv/bin/activate
```

Install the dependencies.

```bash
pip install -r requirements.txt
```

Create the data folders.

```bash
mkdir -p data/documents data/vectorstore data/eval
```

Create a `.env` file at the project root. Put your OpenAI key in it. See `docs/CONFIGURATION.md` for every key. A minimal `.env` looks like this:

```
OPENAI_API_KEY=sk-your-key-here
LLM_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small
VECTOR_STORE=./data/vectorstore
CHUNK_SIZE=800
CHUNK_OVERLAP=100
RETRIEVAL_K=4
TOP_K_RERANK=4
```

Never share your `.env` file and never commit it. It has your secret key.

## 4. How to Run the App

From the project root, run:

```bash
streamlit run frontend/streamlit_app.py
```

A browser window opens with the app. Streamlit prints the local URL, usually `http://localhost:8501`.

## 5. How to Upload Documents

In the app, use the upload area on the left.

- Select one or more PDF, DOCX, or TXT files.
- The app saves them to `data/documents` and runs ingestion.
- Ingestion splits each file into chunks, turns each chunk into a vector, and stores it in the vector database.
- Wait for the message that ingestion finished before you ask questions.

You upload once per document set. Re-upload a file after a change to refresh its content.

## 6. How to Chat

Type a question in the chat box at the bottom and press Enter.

- The app retrieves the most relevant chunks from your documents.
- A language model writes an answer using only those chunks.
- The answer appears with citations below it, showing the source file and page for each claim.

You ask a follow-up question any time. Answers during the session stay visible in the chat history.

## 7. What a Good Answer Looks Like

A good answer states the fact and cites where it came from. Example:

Question: What is the refund policy?
Answer: Annual plans refund within 30 days of purchase, minus any used credits. Partial refunds apply to month-to-month plans. [policy.pdf, page 3]

## 8. What to Do When the App Says It Does Not Know

The app does not find your answer in the uploaded documents. That is correct behavior. Rephrase the question, upload the document that holds the answer, or accept that the document set does not contain the information.

## 9. Sample Questions to Try

With a company policy PDF uploaded:

- What is the refund policy for annual plans?
- How much paid leave does a new employee get?
- What is the notice period for resignation?
- Who approves expenses above 50,000 rupees?

With a research report uploaded:

- What are the main findings of the report?
- Compare the recommendations at the end of the report.
- What methodology does the report use?

## 10. Troubleshooting

Missing key error: add `OPENAI_API_KEY` to `.env`. Blank answers: check your API balance.

Upload fails: use PDF, DOCX, or TXT only. Scanned PDFs without text need OCR, which is out of scope.

Empty corpus on chat: ingest documents before you ask.

Slow answers: the LLM call takes a few seconds. That is normal.
# Data folder

## 1. Purpose of this folder
This directory contains sample data for Ethan. The faq.csv has very simple questions and answers, and serves as the first trial of the RAG system. ethan_knowledge is a continuously-growing dataset designed to curate Ethan's personality and give a few example scenarios as well. 

## 2. How it Works (RAG Pipeline)
The ingest_data.py creates a RAG pipeline to answer questions based on the knowledge base. This is then passed on to the agent:
1.  **Receive Query:** A user's text query is passed to the `invoke()` method.
2.  **Retrieve:** The agent searches a Chroma vector database for relevant documents (chunks of text from `data/faq.csv`).
3.  **Augment:** The retrieved documents are added as "context" to a prompt, along with the original query.
4.  **Generate:** This augmented prompt is sent to the LLM, which generates a final answer based on the provided context.

## 3. How to Run
This data needs to be transformed into an sqlite database by running from the **project app directory**:
```bash
python ingest_data.py

# Core Agent Logic Module

## 1. Purpose of this Module
This directory contains the core "brain" of the Ethan agent. Its responsibility is to take a transcribed user query (text) and produce a coherent, helpful response (text). It is completely independent of the API and audio-handling logic in `main.py`.

## 2. Key Components
- **`agent.py`**: Contains the `EthanAgent` class. This class initializes the connection to the LLM (OpenAI) and the RAG (Retrieval Augmented Generation) pipeline.

## 3. How it Works (RAG Pipeline)
The agent uses a RAG pipeline to answer questions based on a knowledge base:
1.  **Receive Query:** A user's text query is passed to the `invoke()` method.
2.  **Retrieve:** The agent searches a Chroma vector database for relevant documents (chunks of text from `data/faq.csv`).
3.  **Augment:** The retrieved documents are added as "context" to a prompt, along with the original query.
4.  **Generate:** This augmented prompt is sent to the LLM, which generates a final answer based on the provided context.

## 4. How to Test
This module can be tested independently of the main web application. From the **project root directory**, run:
```bash
python test_agent.py

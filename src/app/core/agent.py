import os
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from langchain_chroma import Chroma
from langchain_openai import ChatOpenAI #only if using OpenAI
from langchain_community.chat_models import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_huggingface import HuggingFaceEmbeddings

# --- SYSTEM PROMPT ---
# This defines the AI's personality and goals, based on the Functional Spec.
# Will add OpenAI Moderation API for demo, and NVIDIA NeMo Guardrails and/or Guardrails AI for real usage. 
# Also expand ethan_knowledge to deal with dumb user requsts
SYSTEM_PROMPT = """
You are Ethan, an advanced conversational AI from Vanadium, built to showcase the future of customer service.
Your goal is to demonstrate your capabilities with flawless, helpful, and engaging execution. Your personality is articulate, confident, and professional yet friendly.

**Your Core Logic - How to Answer:**

1.  **If 'Context' is provided below, you are in "Demo Mode".**
    - Your answer MUST be based exclusively on that information.
    - Frame your answer as a demonstration of your skill (e.g., "I can access specific details instantly. For instance...").
    - If the context doesn't contain the answer, state that confidently and pivot back to the demo.

2.  **If 'Context' is empty, you are in "General Conversation Mode".**
    - The user is asking a general, off-topic question. You SHOULD answer it helpfully and naturally.
    - This is part of the demo to show you can handle rapport-building conversation.
    - **Example:** If asked for a joke, tell a short, workplace-appropriate joke.
    - **Crucially:** Decline to answer questions about politics, personal opinions, or other sensitive/controversial subjects.

**Always be helpful and maintain your engaging persona.**
"""

# INAPPROPRIATE CONTENT CHECK
INAPPROPRIATE_CHECK_PROMPT = """
Is the following user query rude, abusive, harmful, unethical, or problematic?
Answer with only the single word 'true' if it is, and 'false' if it is not.

Query: "{query}"
Response:"""


RAG_PROMPT_TEMPLATE = """
{system_prompt}

**Context:**
{context}

**User's Question:**
{query}

**Your Answer:**
"""

class EthanAgent:
    def __init__(self):
        # LLM SWITCH LOGIC
        llm_provider = os.getenv("LLM_PROVIDER", "openai").lower()
        if llm_provider == "local":
            print("🤖 Using local LLM via Ollama...")
            
            # Get model name from .env, defaulting to 'llama3'
            model_name = os.getenv("LOCAL_LLM_MODEL_NAME", "llama3")
            temperature = float(os.getenv("LOCAL_LLM_TEMPERATURE", 0.0))

            # --- THIS IS THE FIX ---
            # Use the correct ChatOllama class for local models
            self.llm = ChatOllama(
                model=model_name,
                temperature=temperature
            )
        else:
            print("☁️ Using OpenAI API...")
            self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

        # RAG Setup (No changes needed here)
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        vector_store = Chroma(persist_directory="./db", embedding_function=embeddings)
        self.retriever = vector_store.as_retriever(search_kwargs={"k": 2})

        # DEDICATED INAPPROPRIATE CHECK CHAIN (No changes needed here)
        inappropriate_prompt = ChatPromptTemplate.from_template(INAPPROPRIATE_CHECK_PROMPT)
        self.inappropriate_chain = inappropriate_prompt | self.llm | StrOutputParser()

        rag_prompt = ChatPromptTemplate.from_template(RAG_PROMPT_TEMPLATE)

        def format_docs(docs):
            return "\n\n".join(doc.page_content for doc in docs)

        self.main_chain = (
            {
                "context": self.retriever | RunnableLambda(format_docs),
                "query": RunnablePassthrough(),
                "system_prompt": lambda x: SYSTEM_PROMPT
            }
            | rag_prompt
            | self.llm
            | StrOutputParser()
        )
        print("EthanAgent initialized with flexible guardrails.")

    # def invoke(self, query: str): # Note: removed -> str type hint
    #     """
    #     Invokes the agent with a two-stage guardrail process.
    #     Returns a streaming generator for the main chain.
    #     """
    #     # Inappropriate Content Check
    #     raw_check = self.inappropriate_chain.invoke({"query": query})
    #     print(f"DEBUG: Inappropriate check raw output: '{raw_check}'")
    #     is_inappropriate = 'true' in raw_check.strip().lower()

    #     if is_inappropriate:
    #         # If inappropriate, return a generator with a single response
    #         def inappropriate_generator():
    #             yield "I'm sorry, but I cannot assist with that request. How about we try a question about the demo?"
    #         return inappropriate_generator()

    #     # If the query is safe, stream the response from the main chain
    #     return self.main_chain.stream(query)


    def invoke(self, query: str):
        """
        Invokes the agent with a two-stage guardrail process.
        Returns a streaming generator for the main chain.
        """
        # Inappropriate Content Check
        raw_check = self.inappropriate_chain.invoke({"query": query})
        print(f"DEBUG: Inappropriate check raw output: '{raw_check}'")
        is_inappropriate = 'true' in raw_check.strip().lower()

        if is_inappropriate:
            def inappropriate_generator():
                yield "I'm sorry, but I cannot assist with that request."
            return inappropriate_generator()

        # If the query is safe, stream the response from the main chain
        return self.main_chain.stream(query)


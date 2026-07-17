from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import AIMessage,HumanMessage
from langchain_groq import ChatGroq
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_classic.retrievers import ContextualCompressionRetriever
from langchain_classic.retrievers.document_compressors import CrossEncoderReranker
from langchain_community.cross_encoders import HuggingFaceCrossEncoder
from langchain_classic.chains import create_history_aware_retriever, create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_huggingface import HuggingFaceEmbeddings

import os
from dotenv import load_dotenv
load_dotenv()


llm = ChatGroq(model="llama-3.1-8b-instant")
embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-large-en-v1.5"
)
vectorstore = FAISS.load_local(
    "LPG_vectorstore", embeddings, allow_dangerous_deserialization=True
)
base_retriever = vectorstore.as_retriever(
    search_type="mmr",
    search_kwargs={"k": 6, "fetch_k": 20, "lambda_mult": 0.5}
)
reranker_model = HuggingFaceCrossEncoder(
    model_name="cross-encoder/ms-marco-MiniLM-L-6-v2"
)
from langchain_classic.retrievers.document_compressors import CrossEncoderReranker
compressor = CrossEncoderReranker(model=reranker_model, top_n=3)

retriever = ContextualCompressionRetriever(
    base_compressor=compressor,
    base_retriever=base_retriever
)

rewrite_prompt = ChatPromptTemplate.from_messages([
    MessagesPlaceholder("chat_history"),
    ("human", "{input}"),
    ("human","Given the above conversation, rewrite the latest question "
              "as a standalone question. Do NOT answer it, just rewrite it.")

])

history_aware_retriever= create_history_aware_retriever(llm,retriever,rewrite_prompt)

answer_prompt= ChatPromptTemplate.from_messages([
    ("system","""You are a helpful PDF assistant. 
Answer the question using ONLY the context below.
If the answer is not in the context, say "I could not find this in the document." and nothing else.

Context:
{context}"""),
    MessagesPlaceholder("chat_history"),
    ("human", "{input}"),
])

answer_chain = create_stuff_documents_chain(llm,answer_prompt)

rag_chain = create_retrieval_chain(history_aware_retriever, answer_chain)

chat_history = []

while True:
    question = input(" You: ")
    if question.lower() == "quit":
        break

    result = rag_chain.invoke({
        "input": question,
        "chat_history": chat_history
    })

    answer = result["answer"]
    print(f"Bot {answer}\n")

    chat_history.append(HumanMessage(content=question))
    chat_history.append(AIMessage(content=answer))



# prompt = ChatPromptTemplate.from_messages([
#     ("system", """You are a helpful study assistant. 
# Answer the question using ONLY the context provided below.
# If the answer is not in the context, say 'I could not find this in the document.'

# Context:
# {context}"""),
#     ("human", "{question}"),
# ])

# def format_docs(docs):
#     return "\n\n".join([doc.page_content for doc in docs])

# rag_chain = ({
#     "context" : retriever | format_docs,
#     "question" : RunnablePassthrough()
# }
# | prompt | llm | StrOutputParser()
# )

# print("PDF Chatbot ready! Ask anything about your document. Type 'quit' to exit.\n")

# while True:
#     question = input("You: ")
#     if question.lower() == "quit":
#         break
#     print("Thinking :)")
#     answer = rag_chain.invoke(question)
#     print(f"Bot: {answer}\n")
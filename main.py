import os
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_chroma import Chroma
from prompts.personal_assistant import prompt
from operator import itemgetter

load_dotenv()

embeddings = OllamaEmbeddings(
    model=os.getenv("OLLAMA_EMBEDDING_MODEL", "bge-m3"),
    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
)

llm = ChatOllama(
    temperature=0,
    model=os.getenv("OLLAMA_LLM_RETRIEVE_MODEL", "qwen3:4b"),
)

vector_store = Chroma(
    collection_name="myndvault_documents",
    persist_directory="./chroma_db",
    embedding_function=embeddings,
)

retriever = vector_store.as_retriever(search_kwargs={"k": 6})

prompt_template = ChatPromptTemplate.from_template(prompt)

def format_docs(docs):
    """Format retrieved documents into a single string."""
    return "\n\n".join(doc.page_content for doc in docs)


def create_rag_chain():
    chain = (
        RunnablePassthrough.assign(
            context=itemgetter("question") | retriever | format_docs
        )
        | prompt_template
        | llm
        | StrOutputParser()
    )

    return chain


if __name__ == "__main__":
    print("Retrieving...")
    query = "Eu ja trabalhei pra fora do pais ?"
    print('getting answer...')
    chain = create_rag_chain()
    result = chain.invoke({"question": query})
    print("Answer:")
    print(result)

    # query = "Qual é o meu nome?"

    # print("\n--- RETRIEVER DEBUG ---")

    # docs = retriever.invoke(query)

    # for i, doc in enumerate(docs):
    #     print(f"\nDocument {i + 1}:")
    #     print(doc.page_content)

    # print("\n--- RAG RESPONSE ---")

    # chain = create_rag_chain()

    # result = chain.invoke({
    #     "question": query
    # })

    # print(result)

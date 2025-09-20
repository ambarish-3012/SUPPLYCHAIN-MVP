import os, glob
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from dotenv import load_dotenv
load_dotenv()

DATA_DIR = "data/docs"
PERSIST_DIR = "chroma_db"

def load():
    files = glob.glob(os.path.join(DATA_DIR, "*.txt"))
    texts = []
    for fp in files:
        with open(fp, "r", encoding="utf-8") as f:
            texts.append(f.read())

    splitter = RecursiveCharacterTextSplitter(chunk_size=700, chunk_overlap=100)
    docs = splitter.create_documents(texts)
    embeddings = OpenAIEmbeddings()
    vectordb = Chroma.from_documents(documents=docs, embedding=embeddings, persist_directory=PERSIST_DIR)
    print(f"✅ Vector DB built at ./{PERSIST_DIR} with {len(docs)} chunks")

if __name__ == "__main__":
    load()

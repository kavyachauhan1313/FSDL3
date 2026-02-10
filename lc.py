from langchain.document_loaders import TextLoader
from langchain.document_loaders import UnstructuredURLLoader
import streamlit as st
#loader = UnstructuredURLLoader(urls=["https://docs.nvidia.com/deeplearning/riva/user-guide/docs/tutorials-asr-contents.html"])
#data = loader.load()
#print(data)
st.title("RockyBot: News Research Tool ")
st.sidebar.title("News Article URLs")
urls = []
for i in range(3):
    url = st.sidebar.text_input(f"URL {i+1}")
    urls.append(url)

process_url_clicked = st.sidebar.button("Process URLs")
main_placeholder = st.empty()

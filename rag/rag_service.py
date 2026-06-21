"""
总结服务类：用户提问，搜索参考资料，将提问和参考资料提交给模型，返回模型回答
"""
from rag.vector_store import VectorStoreService
from utils.prompt_loader import load_rag_prompts
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
from model.factory import chat_model, embed_model
from langchain_core.output_parsers import StrOutputParser
from langchain_core.documents import Document

def print_prompt(prompt: str):
    print("--"*20)
    print(prompt.to_string())
    print("--"*20)
    return prompt



class RAGSummarizeService(object):
    def __init__(self):
        # 向量数据库服务
        self.vector_store = VectorStoreService()
        # 检索器
        self.retriever = self.vector_store.get_retriever()
        # 提示词文本
        self.prompt_text = load_rag_prompts()
        # 提示词模板
        self.prompt_template = ChatPromptTemplate.from_template(self.prompt_text)
        # 模型
        self.chat_model = chat_model
        # 嵌入模型
        self.embed_model = embed_model
        # 链
        self.chain = self._init_chain()

    def _init_chain(self):
        chain = self.prompt_template | print_prompt | self.chat_model | StrOutputParser()
        return chain
    
    def retrieve_docs(self, query: str) -> list[Document]:
        return self.retriever.invoke(query)

    def rag_summarize(self, query: str) -> str:
        """
        检索参考资料，将提问和参考资料提交给模型，返回模型回答
        """
        # 检索参考资料
        context_docs = self.retrieve_docs(query)

        context = ""
        counter = 0
        for doc in context_docs:
            counter += 1
            context += f"[参考资料{counter}]:参考资料：{doc.page_content} | 来源：{doc.metadata['source']} \n"

        return self.chain.invoke({
            "query": query, 
            "docs": context
            })
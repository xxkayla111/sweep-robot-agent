"""
向量数据库
"""
from langchain_chroma import Chroma
from langchain_core.documents import Document
from utils.config_handler import rag_conf, chroma_conf
from model.factory import embed_model
from langchain_text_splitters import RecursiveCharacterTextSplitter
from utils.path_tool import get_abs_path
from utils.file_handler import pdf_loader, txt_loader,get_file_md5_hex,listdir_with_allowed_type
from utils.logger_handler import logger
import os

class VectorStoreService:
    def __init__(self):
        self.vector_store = Chroma(
            collection_name=chroma_conf["collection_name"],
            embedding_function=embed_model,
            persist_directory=chroma_conf["persist_directory"],
        )

        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chroma_conf["chunk_size"],
            chunk_overlap=chroma_conf["chunk_overlap"],
            separators=chroma_conf["separator"],
            length_function=len,
        )

    def get_retriever(self):
        return self.vector_store.as_retriever(search_kwargs={"k": chroma_conf["k"]})
    
    def load_document(self):
        """
        从数据文件内读取数据文件，转为向量存入向量数据库
        要计算文件的md5值，作为文件的唯一标识，去重
        :return: None
        """

        def check_md5_hex(md5_for_check: str) -> bool:
            """纯查询函数：检查 MD5 是否已存在，不做任何写入操作"""
            md5_file = get_abs_path(chroma_conf["md5_hex_store"])
            if not os.path.exists(md5_file):
                return False
            with open(md5_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip() == md5_for_check:
                        return True
            return False
            

        def save_md5_hex(md5_for_save: str):
            """仅在文档成功入库后写入 MD5"""
            with open(get_abs_path(chroma_conf["md5_hex_store"]), "a", encoding="utf-8") as f:
                f.write(md5_for_save + "\n")


        def get_file_documents(read_path: str):
            # 加载txt文件
            if read_path.endswith(".txt"):
                return txt_loader(read_path)
            # 加载pdf文件
            if read_path.endswith(".pdf"):
                return pdf_loader(read_path)
            # 其他文件类型，返回空列表
            return []
        
        allowed_files_path: list[str] = listdir_with_allowed_type(
            chroma_conf["data_path"],
            chroma_conf["allow_knowledge_file_type"],
            )
        for file_path in allowed_files_path:
            # 获取文件的md5值
            md5_hex = get_file_md5_hex(file_path)
            if check_md5_hex(md5_hex):
                logger.info(f"[load_document]文件已存在: {file_path}")
                continue
            # 检查md5值是否已存在
            
            try:
                documents: list[Document] = get_file_documents(file_path)

                if not documents:
                    logger.warning(f"[load_document]文件加载失败: {file_path}内无有效文档")
                    continue

                # 分割文档
                split_documents: list[Document] = self.splitter.split_documents(documents)
                if not split_documents:
                    logger.warning(f"[load_document]文件加载失败: {file_path}内无有效文档")
                    continue

                # 存储向量
                self.vector_store.add_documents(split_documents)
                # 保存md5值
                save_md5_hex(md5_hex)
                # 打印日志
                logger.info(f"[load_document]文件加载成功: {file_path}，文档数量: {len(split_documents)}")
            except Exception as e:
                # exc_info=True  为true时，会打印异常的详细信息
                logger.error(f"[load_document]文件加载失败: {file_path}，错误信息: {e}", exc_info=True)
                continue


if __name__ == "__main__":
    vector_store_service = VectorStoreService()
    vector_store_service.load_document()
   
    retriever = vector_store_service.get_retriever()
    results = retriever.invoke("你好")
    for result in results:
        print(result.page_content)
        print(result.metadata)
        print("="*50)

"""
    文件处理工具
    读取文件、写入文件、创建目录等
"""
import os
import hashlib
from utils.logger_handler import logger
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader, WebBaseLoader, DirectoryLoader


# 获取文件的md5值
def get_file_md5_hex(file_path:str): 
    # 检查文件是否存在
    if not os.path.exists(file_path):  # 文件不存在
        logger.error(f"[md5计算]文件不存在: {file_path}")
        return 
    if not os.path.isfile(file_path):  # 路径不是文件
        logger.error(f"[md5计算]路径不是文件: {file_path}")
        return 
    # 计算md5值
    md5_obj = hashlib.md5()
    chunk_size = 65536  # 64KB
    # 读取文件内容
    try:
        with open(file_path,"rb") as f:
            while chunk := f.read(chunk_size):
                md5_obj.update(chunk)
            md5_hex = md5_obj.hexdigest()
        return md5_hex
    # 处理异常
    except Exception as e:
        logger.error(f"[md5计算]读取文件失败: {file_path}，错误信息: {e}")
        return None

# 返回目录下的所有文件，只包含指定类型的文件
def listdir_with_allowed_type(dir_path:str,allowed_types:list[str]):
    files = []
    if not os.path.isabs(dir_path):
        logger.error(f"[listdir_with_allowed_type]目录路径不是绝对路径: {dir_path}")
        return []
    
    for f in os.listdir(dir_path):
        if f.endswith(tuple(allowed_types)):
            files.append(os.path.join(dir_path, f))
    # 返回元组
    return tuple(files)

        
# 加载pdf文件
def pdf_loader(file_path:str, password:str = None)->list[Document]:
    loader = PyPDFLoader(file_path, password=password)
    return loader.load()

# 加载txt文件
def txt_loader(file_path:str)->list[Document]:
    loader = TextLoader(file_path)
    return loader.load()

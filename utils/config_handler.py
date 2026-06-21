"""
配置文件处理类
读取yaml文件
k:v
"""
import yaml
from utils.path_tool import get_abs_path

def load_rag_config(config_path:str = get_abs_path("config/rag.yml"),encoding:str = "utf-8"):
    """
    读取rag配置文件
    :param config_path: 配置文件路径
    :param encoding: 编码方式
    :return: 配置字典
    """
    with open(config_path,"r",encoding=encoding) as f:
        config = yaml.safe_load(f)
    return config

def load_chroma_config(config_path:str = get_abs_path("config/chroma_config.yml"),encoding:str = "utf-8"):
    """
    读取chroma配置文件
    :param config_path: 配置文件路径
    :param encoding: 编码方式
    :return: 配置字典
    """
    with open(config_path,"r",encoding=encoding) as f:
        config = yaml.safe_load(f)
    return config


def load_prompts_config(config_path:str = get_abs_path("config/prompts.yml"),encoding:str = "utf-8"):
    """
    读取prompts配置文件
    :param config_path: 配置文件路径
    :param encoding: 编码方式
    :return: 配置字典
    """
    with open(config_path,"r",encoding=encoding) as f:
        config = yaml.safe_load(f)
    return config



def load_agent_config(config_path:str = get_abs_path("config/agent.yml"),encoding:str = "utf-8"):
    """
    读取agent配置文件
    :param config_path: 配置文件路径
    :param encoding: 编码方式
    :return: 配置字典
    """
    with open(config_path,"r",encoding=encoding) as f:
        config = yaml.safe_load(f)
    return config


# 快捷获取配置文件
rag_conf = load_rag_config()
chroma_conf = load_chroma_config()
prompts_conf = load_prompts_config()
agent_conf = load_agent_config()


"""
    提示词加载器
    从文件中加载提示词
"""


from utils.config_handler import prompts_conf as prompt_conf
from utils.path_tool import get_abs_path
from utils.logger_handler import logger



def load_system_prompts()->str:
    """
        加载系统提示词
    """
    try:
        system_prompt_path = get_abs_path(prompt_conf["main_prompt_path"])
    except KeyError as e:
        logger.error(f"[load_system_prompts]在yaml配置项中没有找到main_prompt_path配置项")
        raise e
        
    try:
        return open(system_prompt_path, "r", encoding="utf-8").read()
    except Exception as e:
        logger.error(f"[load_system_prompts]读取系统提示词文件失败，{str(e)}")
        raise e
    
def load_rag_prompts()->str:
    """
        加载RAG提示词
    """
    try:
        rag_prompt_path = get_abs_path(prompt_conf["rag_summarize_prompt_path"])
    except KeyError as e:
        logger.error(f"[load_rag_prompts]在yaml配置项中没有找到rag_summarize_prompt_path配置项")
        raise e
        
    try:
        return open(rag_prompt_path, "r", encoding="utf-8").read()
    except Exception as e:
        logger.error(f"[load_rag_prompts]读取RAG提示词文件失败，{str(e)}")
        raise e
    
def load_report_prompts()->str:
    """
        加载报告提示词
    """
    try:
        report_prompt_path = get_abs_path(prompt_conf["report_prompt_path"])
    except KeyError as e:
        logger.error(f"[load_report_prompts]在yaml配置项中没有找到report_prompt_path配置项")
        raise e
        
    try:
        return open(report_prompt_path, "r", encoding="utf-8").read()
    except Exception as e:
        logger.error(f"[load_report_prompts]读取报告提示词文件失败，{str(e)}")  
        raise e

if __name__ == "__main__":
    print(load_report_prompts())
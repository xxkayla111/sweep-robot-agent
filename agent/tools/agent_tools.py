from langchain_core.tools import tool
from rag.rag_service import RAGSummarizeService
import random
from utils.config_handler import agent_conf
from utils.path_tool import get_abs_path
from utils.logger_handler import logger
import os

rag = RAGSummarizeService()

external_data = {}


# 向量的检索工具
@tool(description="从向量存储中检索参考资料 ,返回模型回答")
def rag_summarize(query: str) -> str:
    # 检索参考资料
    return rag.rag_summarize(query)


# 天气的检索工具
@tool(description="从天气服务中检索天气 ,返回天气回答")
def get_weather(city: str) -> str:
    # 检索天气
    return f"城市{city}天气为晴朗，温度为25摄氏度，湿度为80%。"


# 用户位置的检索工具
@tool(description="从用户位置服务中检索用户位置 ,返回用户位置")
def get_user_location() -> str:
    # 检索用户位置
    return f"用户位置为{random.choice(['三亚', '贵阳', '武汉', '北京'])}"


# 用户ID的检索工具
@tool(description="从用户ID服务中检索用户ID ,返回用户ID")
def get_user_id() -> str:
    # 检索用户ID
    return f"用户ID为{random.randint(1, 1000000)}"


# 当前月份的检索工具
@tool(description="从当前月份服务中检索当前月份 ,返回当前月份")
def get_current_month() -> str:
    # 检索当前月份
    return f"当前月份为{random.randint(1, 12)}月"

 
def generate_external_data(user_id: str, month: str) -> str:
    """
    生成指定用户在指定月份的外部数据{
        "user_id":{
            "month": "{"特征":"xxx"}"
            "month": "{"特征":"xxx"}"
            "month": "{"特征":"xxx"}"
        }
    }
    """
    if not external_data:
        external_data_path = get_abs_path(agent_conf["external_data_path"])
        
        if not os.path.exists(external_data_path):
            raise FileNotFoundError(f"外部数据文件不存在：{external_data_path}")

        with open(external_data_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
            for line in lines:
                arr: list[str] = line.strip().split(",")
                user_id : str = arr[0].replace('"', "")
                feature : str = arr[1].replace('"', "")
                efficiency : str = arr[2].replace('"', "")
                consumables : str = arr[3].replace('"', "")
                comparison : str = arr[4].replace('"', "")
                time : str = arr[5].replace('"', "")

                if user_id not in external_data:
                    external_data[user_id] = {}

                external_data[user_id][time] = {
                    "特征": feature,
                    "效率": efficiency,
                    "消耗品": consumables,
                    "对比": comparison,
                }
                  


# 外部数据的检索工具
@tool(description="从外部数据服务中检索指定用户在指定月份的外部数据 ,返回外部数据")
def fetch_external_data(user_id: str, month: str) -> str:
    # 生成外部数据
    generate_external_data(user_id, month)

    try:
        return external_data[user_id][month]
    except KeyError:
        logger.warning(f"[fetch_external_data]未能找到用户{user_id}在{month}月的外部数据")
        return ""
    

@tool(description="无入参，无返回值，调用后触发中间件自动为报告生成的场景动态注入上下文信息 ,为后续提示词切换提供上下文")
def fill_context_for_report():
    return "fill_context_for_report已调用"
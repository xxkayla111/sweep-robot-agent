from langchain.agents import create_agent
from model.factory import chat_model
from utils.prompt_loader import load_system_prompts
from agent.tools.agent_tools import *

from agent.tools.middleware import report_prompt_switch,log_before_model,monitor_tool

class ReactAgent(object):  # 反应智能体
    """
    反应智能体，根据用户输入，调用工具，生成响应。
    支持动态提示词切换，记录模型调用日志，监控工具执行。
    可以生成报告，也可以生成普通响应。
    """
    def __init__(self):
        self.agent = create_agent(
            model=chat_model,
            system_prompt=load_system_prompts(),
            tools=[rag_summarize,get_weather,get_user_location,get_user_id
                   ,get_current_month,fetch_external_data,fill_context_for_report],
            middleware=[report_prompt_switch,log_before_model,monitor_tool],
            
        )

    def execute_stream(self,query: str):
        input_dict = {
            "messages": [
                {"role": "user", "content": query},
            ]
        }
        # 第三个参数就是上下文runtime的信息，就是我们做提示词切换的标记
        for chunk in self.agent.stream(input_dict, stream_mode="values",context={"report":False}):
            last_message = chunk["messages"][-1]
            if last_message.content:
                yield last_message.content.strip()+"\n"


if __name__ == "__main__":
    react_agent = ReactAgent()
    for chunk in react_agent.execute_stream("扫地机器人在我所在的地区的气温下如何保养"):
        print(chunk, end="")
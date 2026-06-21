from langchain_core.tools import tool
from langchain.agents.middleware import (
    wrap_tool_call,
    before_model,
    dynamic_prompt,
    ModelRequest,
    AgentState,
)
from utils.logger_handler import logger
from langgraph.prebuilt.tool_node import ToolCallRequest
from typing import Callable
from langchain_core.messages import ToolMessage
from langgraph.types import Command
from langgraph.runtime import Runtime
from utils.prompt_loader import load_system_prompts,load_report_prompts

@wrap_tool_call
def monitor_tool(
    # 请求的数据封装
    request: ToolCallRequest,
    # 执行函数本身
    handler: Callable[[ToolCallRequest], ToolMessage | Command],

   
)-> ToolMessage | Command:   # 工具执行监控
    
    logger.info(f"[tool monitor]执行工具: {request.tool_call["name"]}")
    logger.info(f"[tool monitor]传入参数: {request.tool_call["args"]}")
    
    try:
    # 返回执行函数的返回值
        result = handler(request)
        logger.info(f"[tool monitor]工具执行结果: {result}")

        if request.tool_call["name"] == "fill_context_for_report":
            request.runtime.context["report"] = True

        return result
    except Exception as e:
        logger.error(f"{request.tool_call['name']}调用异常: {e}")
        raise e




@before_model
def log_before_model(
    state: AgentState,   # 整个智能体状态
    runtime: Runtime,    # 记录了整个执行过程的上下文信息
):   # 模型调用前日志
    logger.info(f"[log_before_model]即将调用模型，带有 {len(state['messages'])} 条消息") 

    logger.debug(f"[log_before_model]当前状态: {type(state['messages'][-1]).__name__}| {state['messages'][-1].content.strip()}")

    return None

@dynamic_prompt   # 每一次生成提示词前，调用此函数
def report_prompt_switch(request: ModelRequest):   # 提示词动态切换
    is_report = request.runtime.context.get("report", False)
    if is_report:       # 如果是报告，返回报告提示词
        return load_report_prompts()
    else:               # 否则返回普通提示词
        return load_system_prompts()
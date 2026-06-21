from dotenv import load_dotenv
load_dotenv()

import streamlit as st
from agent.react_agent import ReactAgent


# 标题
st.title("智扫通机器人智能客服")
st.divider()

# 初始化智能体
if "agent" not in st.session_state:
    st.session_state["agent"] = ReactAgent()

if "messages" not in st.session_state:
    st.session_state["messages"] = []

for message in st.session_state["messages"]:
    st.chat_message(message["role"]).write(message["content"])

# 用户输入提示词
prompt = st.chat_input("请输入您的问题：")

if prompt:
    st.chat_message("user").write(prompt)
    st.session_state["messages"].append({"role": "user", "content": prompt})


    response_messages = []
    with st.spinner("思考中..."):
        res_stream = st.session_state["agent"].execute_stream(prompt)
        
        def capture(generator, cache_list):

            for chunk in generator:
                cache_list.append(chunk)
                # 每个字符都 yield 一次，实现流式输出
                for char in chunk:
                    yield char

        st.chat_message("assistant").write(capture(res_stream, response_messages))
        st.session_state["messages"].append({"role": "assistant", "content": "\n".join(response_messages)})
        # 刷新页面，显示最新消息
        st.rerun()
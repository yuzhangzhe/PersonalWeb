# 课堂实践① LangChain：给模型装上工具
# 运行前：同目录放《报销制度说明.txt》和 .env（DEEPSEEK_API_KEY=sk-你的Key，Key 只放本地）
from dotenv import load_dotenv
load_dotenv()  # 读同目录 .env 里的 DEEPSEEK_API_KEY，漏了这行 Key 读不到、必然报错

from langchain.tools import tool
from langchain.agents import create_agent
from langchain_deepseek import ChatDeepSeek


@tool
def search_policy(keyword: str) -> str:
    """在报销制度说明中按关键词查找原文，如：住宿、审批、发票。"""
    text = open("报销制度说明.txt", encoding="utf-8").read()
    hits = [ln for ln in text.splitlines() if keyword in ln]
    return "\n".join(hits) if hits else "文档未提及"


agent = create_agent(
    model=ChatDeepSeek(model="deepseek-chat"),
    # 【对照实验】正常运行时为 tools=[search_policy]；
    # 第二遍删掉工具改成 tools=[]，模型无制度可查只能凭记忆答，用来对比是否开始编造。
    # 跑完已恢复为 tools=[search_policy]，提交的是恢复后的可正常版本。
    tools=[search_policy],
    system_prompt="只能依据工具查到的制度原文回答，查不到就说文档未提及。",
)

if __name__ == "__main__":
    for q in ["出差住宿标准是多少？", "3000 元的报销谁审批？", "给客户买的礼品能报销吗？"]:
        res = agent.invoke({"messages": [{"role": "user", "content": q}]})
        print("问：", q)
        print("答：", res["messages"][-1].content)
        print("-" * 40)
    # 预期输出：前两问答出制度原文里的标准与审批人；第三问必须回答“文档未提及”——
    # 礼品在制度里根本没写，它要是编出一个礼品报销标准，就是失败。

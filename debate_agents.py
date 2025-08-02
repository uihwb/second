import os
from dotenv import load_dotenv
from openai import OpenAI
import time

# 加载环境变量
load_dotenv(dotenv_path="/home/caicu/chenwenli/.env")  # 使用您的.env文件路径

# 初始化客户端
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def get_user_argument():
    """获取用户输入的论点"""
    print("请输入您要辩论的论点：")
    argument = input("> ")
    print("\n请稍等，正在准备辩论...")
    return argument

def initialize_agents(argument):
    """创建辩论双方智能体"""
    return {
        "pro": {
            "name": "论点支持者",
            "instruction": f"你强烈支持以下观点，擅长用数据论证其优势：{argument}",
            "memory": []
        },
        "con": {
            "name": "论点质疑者",
            "instruction": f"你质疑以下结论，关注其数据缺陷和潜在风险：{argument}",
            "memory": []
        }
    }

def generate_prompt(agent, opponent_last, history, argument):
    """生成带历史记忆的辩论提示"""
    last_3_rounds = "\n".join(
        f"[回合{round}] {speaker}: {text[:200]}..."
        for round, speaker, text in history[-3:]  # 记忆最近3轮
    ) if history else "（首轮辩论）"
    
    return f"""
    【角色】{agent['name']}
    【立场】{agent['instruction']}
    
    【核心论点】
    {argument[:1000]}...
    
    【最近3轮辩论】
    {last_3_rounds}
    
    【对方上一轮观点】
    {opponent_last[:500] if opponent_last else "无"}
    
    请进行专业辩论：
    1. 直接回应对方观点
    2. 引用数据支持自己
    3. 灵活使用辩论方法
    4. 发言限制在500字内
    
    你的发言：
    """

def run_debate():
    """执行辩论流程"""
    argument = get_user_argument()
    agents = initialize_agents(argument)
    history = []
    
    print("\n=== AI学术辩论开始 ===")
    print(f"辩论主题：{argument[:200]}...\n")
    
    for round in range(1, 6):  # 5轮辩论
        print(f"\n\033[1;34m=== 第{round}回合 ===\033[0m")
        
        # 正方发言
        pro_response = client.chat.completions.create(
            model="gpt-4-0125-preview",
            messages=[{
                "role": "user",
                "content": generate_prompt(
                    agents["pro"],
                    history[-1][2] if history else None,
                    history,
                    argument
                )
            }],
            temperature=0.7,
            max_tokens=300
        ).choices[0].message.content
        history.append((round, agents["pro"]["name"], pro_response))
        
        # 反方发言
        con_response = client.chat.completions.create(
            model="gpt-4-0125-preview",
            messages=[{
                "role": "user",
                "content": generate_prompt(
                    agents["con"],
                    pro_response,
                    history,
                    argument
                )
            }],
            temperature=0.7,
            max_tokens=300
        ).choices[0].message.content
        history.append((round, agents["con"]["name"], con_response))
        
        # 打印本回合
        print(f"\n\033[1;32m[正方]\033[0m {pro_response[:300]}...")
        print(f"\n\033[1;31m[反方]\033[0m {con_response[:300]}...")
        
        time.sleep(1)  # 防止API限速
    
    # 生成文件名
    filename = f"基于{argument[:50]}的辩论结果.txt"
    # 去除文件名中的非法字符
    filename = "".join(c for c in filename if c.isalnum() or c in (' ', '.', '_')).strip()
    
    # 保存记录
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"=== 辩论主题 ===\n{argument}\n\n")
        for round, speaker, text in history:
            f.write(f"\n=== 回合{round} {speaker} ===\n{text}\n")
    
    print("\n\033[1;36m=== 辩论结束 ===\033[0m")
    print(f"完整记录已保存到 {filename}")

if __name__ == "__main__":
    run_debate()
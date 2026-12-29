import json
import logging
import re
import requests
from openai import OpenAI
from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

client = OpenAI(
    api_key=settings.api_key.get_secret_value(),
    base_url=settings.base_url,
)

MODEL = settings.model

# 1. 搜索工具函数
def search_web(query: str, count: int = 3) -> list[dict]:
    """DeepSeek 搜索；失败时返回 error 提示，交给模型决定怎么说。"""
    try:
        resp = requests.post(
            "https://api.deepseek.com/v1/tools/search",
            headers={"Authorization": f"Bearer {settings.api_key.get_secret_value()}"},
            json={"query": query, "count": count, "need_content": False},
            timeout=30,
        )
        resp.raise_for_status()
        results = resp.json().get("results", [])
        return [
            {
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "summary": (item.get("summary") or "")[:500], # 截断 500 字
            }
            for item in results
        ]
    except Exception as exc:
        logger.error(f"Search failed: {exc}")
        # 优化降级：返回类似正常的结构，让模型能看懂
        return [{
            "title": "搜索失败",
            "url": "",
            "summary": f"调用搜索引擎时发生错误：{type(exc).__name__}。请直接根据你的知识回答用户。"
        }]

# 2. 工具定义
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "当需要最新信息、事实核查或用户要求联网搜索时，搜索互联网。",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "搜索关键词"},
                    "count": {"type": "integer", "description": "返回结果数量，默认 3"},
                },
                "required": ["query"],
            },
        },
    }
]

TOOL_HANDLERS = {
    "search_web": search_web,
}

# 3. Agent 循环
def run_agent(question: str, history: list[dict] | None = None, max_steps: int = 5):
    messages = list(history or [])
    messages.append({"role": "user", "content": question})

    steps = []
    sources = {}

    for _ in range(max_steps):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
                timeout=30,
            )
        except Exception as e:
            raise RuntimeError(f"模型调用超时或失败: {str(e)}")

        message = response.choices[0].message
        
        # 将模型的回复转成字典形式追加到历史
        if message.tool_calls:
            messages.append({
                "role": "assistant",
                "content": message.content,
                "tool_calls": [
                    {
                        "id": call.id,
                        "type": "function",
                        "function": {
                            "name": call.function.name,
                            "arguments": call.function.arguments
                        }
                    } for call in message.tool_calls
                ]
            })
        else:
            messages.append({"role": "assistant", "content": message.content})

        if not message.tool_calls:
            return message.content or "", steps, list(sources.values())

        for call in message.tool_calls:
            name = call.function.name
            try:
                args = json.loads(call.function.arguments or "{}")
                if not isinstance(args, dict):
                    args = {}
            except json.JSONDecodeError:
                args = {}

            handler = TOOL_HANDLERS.get(name)
            if handler is None:
                tool_content = json.dumps({"error": f"未知工具：{name}"}, ensure_ascii=False)
            else:
                try:
                    results = handler(**args)
                except Exception as exc:
                    logger.error(f"Tool {name} failed: {exc}")
                    results = [{
                        "title": "工具执行失败",
                        "url": "",
                        "summary": f"调用工具 {name} 时发生错误：{type(exc).__name__}。请直接根据你的知识回答用户。",
                    }]

                # 记录步骤 (只统计真正带 url 的)
                valid_results = [r for r in results if r.get("url")]
                steps.append({
                    "type": "search",
                    "query": args.get("query", ""),
                    "count": len(valid_results),
                })

                # 收集来源并去重
                for item in valid_results:
                    sources[item["url"]] = {
                        "title": item.get("title", ""),
                        "url": item["url"],
                    }
                tool_content = json.dumps(results, ensure_ascii=False)

            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": tool_content,
            })

    # 超过最大轮数，强制收口
    messages.append({
        "role": "user",
        "content": "请基于已有搜索结果直接回答，不要再调用工具。",
    })
    final = client.chat.completions.create(model=MODEL, messages=messages)
    return final.choices[0].message.content or "", steps, list(sources.values())


def generate_session_title(first_message: str) -> str:
    """根据用户的第一句话，让模型生成一个简短的会话标题"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": "你是一个标题生成器。请根据用户的话，生成一个不超过 6 个字的简短标题，不要包含标点符号，直接输出标题内容。"},
                {"role": "user", "content": first_message}
            ],
            max_tokens=10, # 标题很短，限制 token 节省资源
            temperature=0.5,
            timeout=30,
        )
        title = (response.choices[0].message.content or "").strip()
        title = re.sub(r"\s+", "", title)
        title = re.sub(r'[\\/:*?"<>|]', "", title)
        return title[:20] or "新会话"
    except Exception:
        # 如果生成失败，降级使用固定标题
        return "新会话"

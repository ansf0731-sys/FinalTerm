"""F2 answer chain: retrieval + LangChain + ChatOllama (local gemma3).

QODER-ADD file: ai/bot.py
- Retrieval is exposed as LangChain tools (`search_posts_tool`, `get_post_tool`).
- The answer chain is ChatPromptTemplate | ChatOllama | StrOutputParser (RAG-lite).
- Every answer must cite `image_id`; no hits => fixed "not found" answer, no fabrication.
"""
import json
import os
import urllib.request

# QODER-ADD: httpx (used by the ollama client) cannot parse the inherited "[::1]" NO_PROXY value
# on this Windows setup. Normalise it before importing langchain_ollama.
os.environ["NO_PROXY"] = "localhost,127.0.0.1"
os.environ.pop("no_proxy", None)

from langchain_core.output_parsers import StrOutputParser  # noqa: E402
from langchain_core.prompts import ChatPromptTemplate  # noqa: E402
from langchain_core.tools import tool  # noqa: E402
from langchain_ollama import ChatOllama  # noqa: E402

import retrieval  # noqa: E402

OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "gemma3")
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434")

NOT_FOUND = "검색 결과가 없습니다. (未找到相关图像)"

SYSTEM_PROMPT = """당신은 침입자 감지 이미지 블로그(owner tag 5799)의 검색 도우미입니다.
규칙:
1) 반드시 제공된 [검색 결과]만 근거로 답하세요. 외부 지식, 추측, 없는 이미지 생성 금지.
2) 답변에는 최소 1개의 image_id를 "image_id=숫자" 형식으로 반드시 명시하세요.
3) 검색 결과가 비어 있으면 "검색 결과가 없습니다. (未找到相关图像)"라고만 답하세요.
4) 가능하면 이미지 URL, 촬영 시각, 제목/검출 클래스를 함께 요약하세요.
5) 질문과 같은 언어로 답하세요."""

HUMAN_PROMPT = """질문: {question}

[검색 결과]
{context}

위 검색 결과만 사용해 답하세요. 모든 답변에 image_id를 포함하세요."""


@tool
def search_posts_tool(query: str) -> str:
    """이미지 블로그 게시물(침입 감지 이미지)을 자연어 질문으로 검색합니다."""
    return json.dumps(retrieval.search_posts(query), ensure_ascii=False)


@tool
def get_post_tool(image_id: int) -> str:
    """image_id(게시물 번호)로 단일 이미지/게시물 상세 정보를 조회합니다."""
    post = retrieval.get_post(image_id)
    return json.dumps(post, ensure_ascii=False) if post else "{}"


TOOLS = [search_posts_tool, get_post_tool]


def build_llm():
    return ChatOllama(model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL, temperature=0)


def build_chain():
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", HUMAN_PROMPT),
    ])
    return prompt | build_llm() | StrOutputParser()


def ensure_citation(answer, hits):
    """QODER-ADD: force an image_id citation even if the model forgets it."""
    ids = [str(hit["image_id"]) for hit in hits]
    if any("image_id=%s" % image_id in answer for image_id in ids):
        return answer
    sources = ", ".join(
        "image_id=%s (%s)" % (hit["image_id"], hit["image_url"]) for hit in hits[:3]
    )
    return answer.rstrip() + "\n\n출처: " + sources


def ask(question):
    """Return (answer, hits). Raises if Ollama is unavailable (caller decides fallback)."""
    hits = json.loads(search_posts_tool.invoke({"query": question}))  # LangChain tool call
    if not hits:
        return NOT_FOUND, []

    context = json.dumps(hits, ensure_ascii=False, indent=2)
    answer = build_chain().invoke({"question": question, "context": context})
    return ensure_citation(answer.strip(), hits), hits


def retrieval_only_answer(question):
    """Fallback used by the UI when Ollama is not running (no fabricated prose)."""
    hits = json.loads(search_posts_tool.invoke({"query": question}))
    if not hits:
        return NOT_FOUND, []
    lines = ["Ollama에 연결할 수 없어 LLM 요약 없이 검색 결과만 표시합니다."]
    for hit in hits[:3]:
        lines.append(
            "- image_id=%s · %s · %s · %s"
            % (hit["image_id"], hit["title"], hit["created_date"], hit["image_url"])
        )
    return "\n".join(lines), hits


def ollama_status():
    try:
        request = urllib.request.Request(OLLAMA_BASE_URL.rstrip("/") + "/api/tags")
        with urllib.request.urlopen(request, timeout=2) as response:
            data = json.load(response)
        return True, [model.get("name", "") for model in data.get("models", [])]
    except Exception:
        return False, []
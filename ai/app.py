"""F2 Streamlit chat UI for the Intruder Detection image blog.

QODER-ADD file: ai/app.py
Run (from ai/, Python 3.12 venv):
    .venv\\Scripts\\streamlit run app.py
"""
import json

import streamlit as st

import bot
import retrieval

st.set_page_config(page_title="침입자 감지 AI 이미지 검색 · 5799", layout="wide")

st.title("침입자 감지 이미지 블로그 AI 검색")
st.caption(
    "owner tag 5799 · LangChain + ChatOllama(%s) · DB %s"
    % (bot.OLLAMA_MODEL, retrieval.DB_PATH)
)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "last_question" not in st.session_state:
    st.session_state.last_question = ""

SAMPLE_QUESTIONS = [
    "昨天傍晚 5799 入侵照片",
    "오늘 저녁 5799 person 사진",
    "어제 버스 5799",
    "2020년 1월 1일 5799",
]

with st.sidebar:
    st.header("상태 / 상태 진단")
    connected, models = bot.ollama_status()
    if connected:
        st.success("Ollama 연결됨: %s" % (", ".join(models) if models else "모델 없음"))
    else:
        st.error("Ollama 미연결 — 설치 후 `ollama serve` / `ollama pull %s` 필요" % bot.OLLAMA_MODEL)
    st.write("모델: `%s`" % bot.OLLAMA_MODEL)
    st.write("DB 행 수: %s" % retrieval.count_posts())

    st.divider()
    st.subheader("샘플 질문")
    for sample in SAMPLE_QUESTIONS:
        if st.button(sample, use_container_width=True):
            st.session_state.pending_question = sample

    st.divider()
    st.subheader("검색 필터 진단")
    if st.session_state.last_question:
        st.code(
            json.dumps(
                retrieval.parse_question(st.session_state.last_question),
                ensure_ascii=False,
                indent=2,
                default=str,
            ),
            language="json",
        )
    else:
        st.caption("질문을 입력하면 날짜/시간/키워드 파싱 결과가 표시됩니다.")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        hits = message.get("hits") or []
        if hits:
            columns = st.columns(min(3, len(hits)))
            for column, hit in zip(columns, hits):
                with column:
                    if hit.get("image_url"):
                        st.image(
                            hit["image_url"],
                            caption="image_id=%s · %s" % (hit["image_id"], hit["title"]),
                            width=320,
                        )
                        # QODER-ADD: clickable back-link to the original image
                        st.markdown("[원본 이미지 열기](%s)" % hit["image_url"])
                    st.caption("촬영: %s" % hit.get("created_date", "-"))
        if message.get("error"):
            st.warning(message["error"])


def answer_question(question):
    try:
        answer, hits = bot.ask(question)
        return answer, hits, None
    except Exception as exc:  # Ollama down / model missing -> retrieval-only, no fabrication
        answer, hits = bot.retrieval_only_answer(question)
        return answer, hits, "LLM 호출 실패: %s" % exc


prompt = st.chat_input("질문을 입력하세요 (예: 어제 저녁 5799 사람 사진)")
pending = st.session_state.pop("pending_question", None)
if pending:
    prompt = pending

if prompt:
    st.session_state.last_question = prompt
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("DB 검색 및 답변 생성 중..."):
            answer, hits, error = answer_question(prompt)
        st.markdown(answer)
        if hits:
            columns = st.columns(min(3, len(hits)))
            for column, hit in zip(columns, hits):
                with column:
                    if hit.get("image_url"):
                        st.image(
                            hit["image_url"],
                            caption="image_id=%s · %s" % (hit["image_id"], hit["title"]),
                            width=320,
                        )
                        # QODER-ADD: clickable back-link to the original image
                        st.markdown("[원본 이미지 열기](%s)" % hit["image_url"])
                    st.caption("촬영: %s" % hit.get("created_date", "-"))
        if error:
            st.warning(error)

    st.session_state.messages.append(
        {"role": "assistant", "content": answer, "hits": hits, "error": error}
    )
    st.rerun()
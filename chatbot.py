import sqlite3

import streamlit as st
from openai import OpenAI

MODEL = "gemini-3.8-flash"
KEEP = 6  # recent messages sent word for word

st.title("Memory Study Planner")
key = st.sidebar.text_input("Gemini API key", type="password").strip()
user = st.sidebar.text_input("User ID", "student1")

db = sqlite3.connect("simple_memory.db")
db.execute("CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY, user TEXT, role TEXT, content TEXT)")
db.execute("CREATE TABLE IF NOT EXISTS memory(user TEXT PRIMARY KEY, facts TEXT, summary TEXT, upto INTEGER)")
db.execute("CREATE TABLE IF NOT EXISTS usage(id INTEGER PRIMARY KEY, user TEXT, full INTEGER, sent INTEGER)")

if st.sidebar.button("Forget me"):
    for table in ("messages", "memory", "usage"):
        db.execute(f"DELETE FROM {table} WHERE user=?", (user,))
    db.commit()

facts, summary, upto = db.execute(
    "SELECT facts, summary, upto FROM memory WHERE user=?", (user,)).fetchone() or ("", "", 0)
rows = db.execute("SELECT id, role, content FROM messages WHERE user=? ORDER BY id", (user,)).fetchall()

for _, role, content in rows:
    st.chat_message(role).write(content)


def size(messages):  # rough estimate: 4 bytes = 1 token
    return sum(len(m["content"].encode()) // 4 + 1 for m in messages)


def ask(client, prompt):
    r = client.chat.completions.create(model=MODEL, messages=[{"role": "user", "content": prompt}])
    return (r.choices[0].message.content or "").strip(), size([{"content": prompt}])


question = st.chat_input("Ask something")
if question and not key:
    st.warning("gemini api key.")
elif question:
    st.chat_message("user").write(question)
    client = OpenAI(api_key=key, timeout=60, max_retries=1,
                    base_url="https://generativelanguage.googleapis.com/v1beta/openai/")
    system = (f"You are a helpful study planner.\nFacts about the student:\n{facts}\n"
              f"Summary of older chat:\n{summary}")
    new = {"role": "user", "content": question}
    recent = [{"role": r, "content": c} for i, r, c in rows if i > upto]
    context = [{"role": "system", "content": system}] + recent + [new]
    full = [{"role": r, "content": c} for _, r, c in rows] + [new]
    try:
        stream = client.chat.completions.create(model=MODEL, messages=context, stream=True)
        answer = st.chat_message("assistant").write_stream(
            c.choices[0].delta.content or "" for c in stream if c.choices)
    except Exception as e:
        st.error(f"{type(e).__name__}: {e}")
        st.stop()
    db.executemany("INSERT INTO messages(user,role,content) VALUES(?,?,?)",
                   [(user, "user", question), (user, "assistant", answer)])
    db.commit()

    sent = size(context)
    try:  # long-term memory
        facts, cost = ask(client, "Update this list of lasting facts about the student (name, goal, "
                          "exam date, weak topics). Under 100 words. Never include passwords or ID "
                          f"numbers. Return only the list.\nOld list:\n{facts}\nNew message:\n{question}")
        sent += cost
        pending = db.execute("SELECT id, role, content FROM messages WHERE user=? AND id>? ORDER BY id",
                             (user, upto)).fetchall()
        if len(pending) > KEEP * 2:  # summarise older turns
            old = pending[:-KEEP]
            text = "\n".join(f"{r}: {c}" for _, r, c in old)
            summary, cost = ask(client, f"Summarise in under 150 words.\nOld summary: {summary}\n{text}")
            upto = old[-1][0]
            sent += cost
        db.execute("INSERT OR REPLACE INTO memory VALUES(?,?,?,?)", (user, facts, summary, upto))
    except Exception as e:
        st.warning(f"Reply saved, but memory update failed: {e}")
    db.execute("INSERT INTO usage(user,full,sent) VALUES(?,?,?)", (user, size(full), sent))
    db.commit()

st.sidebar.subheader("What I remember")
st.sidebar.text(facts or "Nothing yet")
usage = db.execute("SELECT full, sent FROM usage WHERE user=? ORDER BY id", (user,)).fetchall()
if usage:
    st.sidebar.subheader("Input tokens (estimate)")
    st.sidebar.line_chart({"Full history": [u[0] for u in usage],
                           "With memory": [u[1] for u in usage]})
db.close()

import streamlit as st
from simplecoder.agent import Agent

st.set_page_config(page_title="SimpleCoder Web", page_icon="🤖")
st.title("🤖 SimpleCoder AI")

with st.sidebar:
    st.header("Settings")
    model = st.selectbox("Model", ["gemini/gemini-2.5-flash", "gemini/gemini-3.0-flash"], index=0)
    max_iters = st.slider("Max Iterations", 1, 20, 10)

    st.divider()
    use_planning = st.checkbox("Enable Planning", value=True)
    use_rag = st.checkbox("Enable RAG (Codebase Search)", value=False)

    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.session_state.agent = None
        st.rerun()

# Initialize Agent in Session State
if "agent" not in st.session_state or st.session_state.agent is None:
    st.session_state.agent = Agent(
        model=model,
        max_iterations=max_iters,
        verbose=True,
        use_planning=use_planning,
        use_rag=use_rag
    )

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat Input
if prompt := st.chat_input("What would you like to build today?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Agent Processing
    with st.chat_message("assistant"):
        with st.status("Agent thinking and executing tools...", expanded=True) as status:
            response = st.session_state.agent.run(prompt)
            status.update(label="Task Complete!",
                          state="complete", expanded=False)

        st.markdown(response)
        st.session_state.messages.append(
            {"role": "assistant", "content": response})

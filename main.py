from Agentic_Workflow import workflow
from langgraph.types import Command
import streamlit as st
import time

# PAGE CONFIG

st.set_page_config(
    page_title="Gmail Agent",
    page_icon="📧",
    layout="wide"
)

st.title("📧 Gmail Agent")

# THREAD CONFIG

CONFIG = {
    "configurable": {
        "thread_id": "chat_1"
    }
}

# SESSION MEMORY

session_memory = {}

# SESSION STATE

DEFAULT_STATE = {

    "messages": [],

    "progress": [],

    "pending_draft": None,

    "waiting": False,

    "edited_body": "",

    "final_response": ""

}

for key, value in DEFAULT_STATE.items():

    if key not in st.session_state:

        st.session_state[key] = value

# HELPER

def add_assistant_message():

    if not st.session_state.progress:

        return

    content = (

        "\n\n".join(
            st.session_state.progress
        )

    )

    if st.session_state.final_response:

        content += (

            "\n\n---\n\n"

            + st.session_state.final_response

        )

    st.session_state.messages.append(

        {

            "role": "assistant",

            "content": content

        }

    )

# RENDER CHAT HISTORY

def render_chat_history():

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])
            
            
   
# RUN LANGGRAPH WORKFLOW

def run_workflow(query):

    # Reset current execution
    st.session_state.progress = []
    st.session_state.final_response = ""

    interrupted = False

    with st.chat_message("assistant"):

        placeholder = st.empty()

        for mode, chunk in workflow.stream(

            {
                "query": query,
                "memory": session_memory
            },

            config=CONFIG,

            stream_mode=["custom", "updates"]

        ):

            # DEBUG

            print("=" * 80)
            print(mode)
            print(chunk)
            print("=" * 80)

            # INTERRUPT

            if isinstance(chunk, dict) and "__interrupt__" in chunk:

                interrupt = chunk["__interrupt__"][0]

                st.session_state.pending_draft = interrupt.value

                st.session_state.waiting = True

                interrupted = True

                st.session_state.progress.append(
                    "⏸ Waiting For Human Approval..."
                )

                placeholder.markdown(

                    "\n\n".join(
                        st.session_state.progress
                    )

                )

                break

            # CUSTOM STREAM

            elif mode == "custom":

                st.session_state.progress.append(chunk)

                placeholder.markdown(

                    "\n\n".join(
                        st.session_state.progress
                    )

                )

                time.sleep(0.25)

            # NODE OUTPUT

            elif mode == "updates":

                node = list(chunk.keys())[0]

                state = chunk[node]

                if "answer" in state:

                    st.session_state.final_response = state["answer"]

        # FINISHED

        if not interrupted:

            final_text = (

                "\n\n".join(
                    st.session_state.progress
                )

                +

                "\n\n---\n\n"

                +

                st.session_state.final_response

            )

            placeholder.markdown(final_text)

            add_assistant_message()  
            
            
       
            
# RESUME GRAPH

def resume_graph(action):

    with st.chat_message("assistant"):

        placeholder = st.empty()

    final_response = st.session_state.final_response

    for mode, chunk in workflow.stream(

        Command(resume=action),

        config=CONFIG,

        stream_mode=["custom", "updates"]

    ):

        print("=" * 80)
        print(mode)
        print(chunk)
        print("=" * 80)

        # Continue Streaming

        if mode == "custom":

            st.session_state.progress.append(chunk)

            placeholder.markdown(

                "\n\n".join(
                    st.session_state.progress
                )

            )

            time.sleep(0.25)

        # Updates

        elif mode == "updates":

            node = list(chunk.keys())[0]

            state = chunk[node]

            if "answer" in state:

                final_response = state["answer"]

    st.session_state.final_response = final_response

    assistant_message = (

        "\n\n".join(
            st.session_state.progress
        )

        +

        "\n\n---\n\n"

        +

        st.session_state.final_response

    )

    placeholder.markdown(assistant_message)

    add_assistant_message()

    st.session_state.progress = []

    st.session_state.pending_draft = None

    st.session_state.waiting = False

    st.session_state.edited_body = ""

    st.rerun()


# DRAFT UI

def show_draft():

    draft = st.session_state.pending_draft

    with st.chat_message("assistant"):

        st.markdown(

            "\n\n".join(
                st.session_state.progress
            )

        )

    st.divider()

    st.subheader("📧 Email Draft")

    st.write(f"**To :** {draft['recipient']}")

    st.write(f"**Subject :** {draft['subject']}")

    body = st.text_area(

        "Body",

        value=draft["body"],

        key="draft_body",

        height=250

    )

    st.session_state.edited_body = body

    col1, col2, col3 = st.columns(3)

    # APPROVE

    with col1:

        if st.button(

            "✅ Approve",

            use_container_width=True

        ):

            resume_graph("send_email")

    # EDIT

    with col2:

        if st.button(
            "✏️ Edit",
            use_container_width=True
        ):

            draft = st.session_state.pending_draft

            draft["body"] = st.session_state.edited_body

            st.session_state.pending_draft = draft

            st.info(
                "Draft updated successfully.\n\nClick Approve when you're ready."
            )

    # CANCEL

    with col3:

        if st.button(
            "❌ Cancel",
            use_container_width=True
        ):

            resume_graph("cancel")

            st.session_state.messages.append(

                {

                    "role":"assistant",

                    "content":

                    "\n\n".join(
                        st.session_state.progress
                    )

                    +

                    "\n\n---\n\n"

                    +

                    "❌ Email Cancelled."

                }

            )

            st.session_state.progress.clear()

            st.session_state.pending_draft=None

            st.session_state.waiting=False

            st.session_state.final_response=""

            st.session_state.edited_body=""

            st.rerun()

# MAIN UI

render_chat_history()

query = st.chat_input("Ask Something...")

if query and not st.session_state.waiting:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": query
        }
    )

    with st.chat_message("user"):
        st.markdown(query)

    run_workflow(query)


# Show Draft


if st.session_state.waiting:

    show_draft()
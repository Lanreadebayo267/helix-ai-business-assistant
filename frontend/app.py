import os
from urllib.parse import quote

import httpx
import streamlit as st


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

API_BASE_URL = os.getenv(
    "HELIX_API_BASE_URL",
    "http://127.0.0.1:8000",
).rstrip("/")

REQUEST_TIMEOUT = 60

st.set_page_config(
    page_title="HELIX AI | StyleJenich Fashion",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# API HELPERS
# --------------------------------------------------

def api_request(method, endpoint, **kwargs):
    """Send a request to the HELIX FastAPI backend."""

    url = f"{API_BASE_URL}{endpoint}"

    try:
        with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
            response = client.request(
                method,
                url,
                **kwargs,
            )

        return response

    except httpx.RequestError:
        st.error(
            "Cannot connect to the HELIX backend. "
            "Make sure the FastAPI server is running."
        )
        return None


def start_new_conversation():
    """Create a new customer conversation."""

    response = api_request(
        "POST",
        "/api/v1/conversations",
    )

    if response is None:
        return False

    if response.status_code != 201:
        st.error("Could not start a new conversation.")
        return False

    data = response.json()

    st.session_state.conversation_id = data["conversation_id"]
    st.session_state.messages = []

    return True


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = None

if "messages" not in st.session_state:
    st.session_state.messages = []

if "admin_token" not in st.session_state:
    st.session_state.admin_token = ""


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:
    st.title("✦ HELIX AI")

    st.caption("Business Assistant")
    st.divider()

    selected_page = st.radio(
        "Navigation",
        ["Customer Chat", "Admin Dashboard"],
    )

    st.divider()

    st.caption("Powered by AI and StyleJenich Fashion.")

    st.caption(
        "Answers are generated using the "
        "business knowledge base."
    )


# --------------------------------------------------
# CUSTOMER CHAT
# --------------------------------------------------

if selected_page == "Customer Chat":

    st.title("StyleJenich Fashion")
    st.subheader("Your AI Business Assistant")

    st.write(
        "Hello! I'm HELIX. Ask me about custom outfits, "
        "ordering, measurements, or StyleJenich services."
    )

    if st.session_state.conversation_id is None:
        start_new_conversation()

    if st.button("Start New Conversation"):
        if start_new_conversation():
            st.rerun()

    st.divider()

    # Display existing messages.

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if message["role"] == "assistant":

                sources = message.get("sources", [])

                if sources:
                    with st.expander("View information sources"):
                        for source in sources:
                            st.write(f"📄 {source}")

                evidence = message.get("evidence", [])

                if evidence:
                    with st.expander("View supporting evidence"):
                        for item in evidence:
                            st.markdown(
                                f"**{item['source']}**"
                            )
                            st.write(f"> {item['quote']}")

    # Customer input.

    user_prompt = st.chat_input(
        "Ask HELIX a question..."
    )

    if user_prompt:

        if st.session_state.conversation_id is None:
            st.error(
                "A conversation could not be started. "
                "Please refresh the application."
            )
            st.stop()

        st.session_state.messages.append(
            {
                "role": "user",
                "content": user_prompt,
            }
        )

        with st.chat_message("user"):
            st.markdown(user_prompt)

        with st.chat_message("assistant"):

            with st.spinner("HELIX is thinking..."):

                response = api_request(
                    "POST",
                    "/api/v1/chat",
                    json={
                        "conversation_id": (
                            st.session_state.conversation_id
                        ),
                        "message": user_prompt,
                    },
                )

            if response is not None and response.status_code == 200:

                data = response.json()

                answer = data["answer"]

                st.markdown(answer)

                if data["sources"]:
                    with st.expander("View information sources"):
                        for source in data["sources"]:
                            st.write(f"📄 {source}")

                if data["evidence"]:
                    with st.expander("View supporting evidence"):
                        for item in data["evidence"]:
                            st.markdown(
                                f"**{item['source']}**"
                            )
                            st.write(f"> {item['quote']}")

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer,
                        "sources": data["sources"],
                        "evidence": data["evidence"],
                    }
                )

            elif response is not None:
                st.error(
                    f"The request failed "
                    f"(HTTP {response.status_code}). "
                    "Please try again."
                )

                st.session_state.messages.pop()

    st.divider()

    st.caption(
        "HELIX uses verified StyleJenich information. "
        "For information not available in its knowledge base, "
        "please contact StyleJenich directly."
    )


# --------------------------------------------------
# ADMIN DASHBOARD
# --------------------------------------------------

elif selected_page == "Admin Dashboard":

    st.title("Admin Dashboard")

    st.write(
        "Manage the documents HELIX uses to answer "
        "customer questions."
    )

    st.divider()

    st.subheader("Administrator Authentication")

    admin_token = st.text_input(
        "Admin Token",
        type="password",
        value=st.session_state.admin_token,
        help="Enter the admin token configured in your backend .env file.",
    )

    st.session_state.admin_token = admin_token

    admin_headers = {
        "X-Admin-Token": admin_token,
    }

    authenticated = False

    if st.button("Verify Admin Access"):

        if not admin_token:
            st.warning("Enter your admin token first.")

        else:
            response = api_request(
                "GET",
                "/api/v1/admin/documents",
                headers=admin_headers,
            )

            if response is not None and response.status_code == 200:
                authenticated = True
                st.session_state.admin_authenticated = True
                st.success("Admin authentication successful.")

            elif response is not None:
                st.session_state.admin_authenticated = False
                st.error(
                    "Authentication failed. "
                    "Check your admin token."
                )

    if (
        st.session_state.get("admin_authenticated", False)
        and admin_token
    ):

        st.divider()

        # DOCUMENT UPLOAD

        st.subheader("Upload Knowledge-Base Document")

        uploaded_file = st.file_uploader(
    "Choose a document",
    type=["pdf", "txt", "docx"],
    help="Supported formats: PDF, TXT and DOCX. Maximum size: 10 MB.",
    max_upload_size=10,
)

        if st.button(
            "Upload Document",
            disabled=uploaded_file is None,
        ):

            response = api_request(
                "POST",
                "/api/v1/admin/documents",
                headers=admin_headers,
                files={
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        uploaded_file.type,
                    )
                },
            )

            if response is not None:

                if response.status_code == 200:

                    result = response.json()

                    st.success(
                        f"Successfully uploaded "
                        f"{result['filename']}."
                    )

                    st.write(
                        f"Chunks created: "
                        f"{result['chunks_created']}"
                    )

                    st.write(
                        f"Chunks stored: "
                        f"{result['chunks_stored']}"
                    )

                    st.rerun()

                else:
                    st.error(
                        f"Upload failed: HTTP "
                        f"{response.status_code} — "
                        f"{response.text}"
                    )

        st.divider()

        # DOCUMENT LIST

        st.subheader("Knowledge-Base Documents")

        if st.button("Refresh Documents"):
            st.rerun()

        response = api_request(
            "GET",
            "/api/v1/admin/documents",
            headers=admin_headers,
        )

        if response is not None and response.status_code == 200:

            data = response.json()

            col1, col2 = st.columns(2)

            col1.metric(
                "Total Documents",
                data["total_documents"],
            )

            col2.metric(
                "Total Chunks",
                data["total_chunks"],
            )

            st.divider()

            if not data["documents"]:
                st.info("No documents have been uploaded yet.")

            for document in data["documents"]:

                filename = document["filename"]

                col1, col2 = st.columns(
                    [4, 1],
                    vertical_alignment="center",
                )

                with col1:
                    st.markdown(f"**{filename}**")

                    st.caption(
                        f"Format: {document['file_type'].upper()} "
                        f"| Chunks: {document['chunks']}"
                    )

                with col2:

                    if st.button(
                        "Delete",
                        key=f"delete_{filename}",
                        type="secondary",
                    ):

                        delete_response = api_request(
                            "DELETE",
                            (
                                "/api/v1/admin/documents/"
                                f"{quote(filename, safe='')}"
                            ),
                            headers=admin_headers,
                        )

                        if (
                            delete_response is not None
                            and delete_response.status_code == 200
                        ):

                            st.success(
                                f"{filename} was deleted."
                            )

                            st.rerun()

                        elif delete_response is not None:

                            st.error(
                                "Could not delete the document."
                            )

                st.divider()

        elif response is not None:
            st.error(
                "Could not retrieve the document list. "
                "Please verify your admin access."
            )

    else:
        st.info(
            "Verify your administrator credentials "
            "to access document management."
        )
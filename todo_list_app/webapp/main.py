"""Streamlit web interface for the Todo List API."""

import streamlit as st

import client
import utils

st.set_page_config(page_title="Todo List", page_icon="✅", layout="centered")

st.markdown(
    """
    <style>
    /* Comfortable touch targets on phones/tablets (Apple/Material ~44px minimum) */
    div[data-testid="stButton"] button,
    div[data-testid="stFormSubmitButton"] button,
    div[data-testid="stPopover"] button {
        min-height: 44px;
        min-width: 44px;
        font-size: 1rem;
    }
    /* Never let a narrow viewport force horizontal scrolling */
    html, body {
        overflow-x: hidden;
    }
    /* Breathing room between stacked columns once they wrap on small screens */
    div[data-testid="stHorizontalBlock"] > div[data-testid="column"] {
        padding-bottom: 0.35rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "confirm_delete_id" not in st.session_state:
    st.session_state.confirm_delete_id = None


def load_todos() -> list[dict]:
    try:
        return client.list_todos()
    except client.ApiError as error:
        st.error(
            f"⚠️ {error}\n\n"
            f"Start the API first with:\n\n"
            f"`poetry run uvicorn api_rest.main:app --reload --port 8000`"
        )
        st.stop()


def render_summary(todos: list[dict]) -> None:
    counts = utils.summarize(todos)
    col_total, col_pending, col_done = st.columns(3)
    col_total.metric("Total", counts["total"])
    col_pending.metric("🟡 Pending", counts["pending"])
    col_done.metric("🟢 Done", counts["done"])


def render_add_task_form() -> None:
    with st.popover("➕ Add task", use_container_width=False):
        with st.form("add_task_form", clear_on_submit=True):
            title = st.text_input("Title *")
            description = st.text_area("Description", height=80)
            submitted = st.form_submit_button("Add ✅")
            if submitted:
                if not title.strip():
                    st.warning("Title is required.")
                else:
                    try:
                        client.create_todo(title.strip(), description.strip() or None)
                        st.rerun()
                    except client.ApiError as error:
                        st.error(str(error))


def render_task_row(todo: dict) -> None:
    with st.container(border=True):
        if st.session_state.confirm_delete_id == todo["id"]:
            st.warning(f"⚠️ Delete **{todo['title']}**? This cannot be undone.")
            confirm_col, cancel_col = st.columns(2)
            if confirm_col.button("✔️ Yes, delete", key=f"confirm-{todo['id']}", use_container_width=True):
                try:
                    client.delete_todo(todo["id"])
                except client.ApiError as error:
                    st.error(str(error))
                finally:
                    st.session_state.confirm_delete_id = None
                    st.rerun()
            if cancel_col.button("✖️ Cancel", key=f"cancel-{todo['id']}", use_container_width=True):
                st.session_state.confirm_delete_id = None
                st.rerun()
            return

        badge_col, text_col, done_col, delete_col = st.columns([1.2, 5, 0.6, 0.6])

        badge_col.markdown(utils.status_badge(todo["status"]))

        text_col.markdown(f"**{todo['title']}**")
        if todo["description"]:
            text_col.caption(todo["description"])

        if todo["status"] == "pending":
            if done_col.button("✅", key=f"done-{todo['id']}", help="Mark as done"):
                try:
                    client.update_todo(todo["id"], status="done")
                    st.rerun()
                except client.ApiError as error:
                    st.error(str(error))
        else:
            done_col.write("")

        if delete_col.button("🗑️", key=f"delete-{todo['id']}", help="Delete task"):
            st.session_state.confirm_delete_id = todo["id"]
            st.rerun()


def main() -> None:
    st.title("✅ Todo List")

    todos = load_todos()

    render_summary(todos)
    render_add_task_form()

    st.divider()

    if not todos:
        st.info("No tasks yet — add your first one above.")
        return

    for todo in todos:
        render_task_row(todo)


if __name__ == "__main__":
    main()

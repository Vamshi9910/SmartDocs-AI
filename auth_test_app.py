
import streamlit as st

from auth.auth_ui import authentication_page

st.set_page_config(
    page_title="SmartDocs AI Login",
    page_icon="🔐"
)

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "user" not in st.session_state:
    st.session_state.user = None


if st.session_state.authenticated:

    st.title("Welcome to SmartDocs AI")

    st.write(
        f"Hello, {st.session_state.user['username']}!"
    )

    if st.button("Logout"):

        st.session_state.authenticated = False
        st.session_state.user = None

        st.rerun()

else:

    authentication_page()

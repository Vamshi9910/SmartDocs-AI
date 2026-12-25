
import streamlit as st

from auth.authentication import register_user, login_user


def authentication_page():

    st.title("SmartDocs AI")
    st.subheader("Welcome!")

    option = st.radio(
        "Select an option",
        ["Login", "Register"],
        horizontal=True
    )

    if option == "Register":

        st.subheader("Create Account")

        username = st.text_input("Username")
        email = st.text_input("Email")
        password = st.text_input(
            "Password",
            type="password"
        )

        if st.button("Register"):

            success, message = register_user(
                username,
                email,
                password
            )

            if success:
                st.success(message)
            else:
                st.error(message)

    else:

        st.subheader("Login")

        email = st.text_input("Email")
        password = st.text_input(
            "Password",
            type="password"
        )

        if st.button("Login"):

            success, user = login_user(
                email,
                password
            )

            if success:

                st.session_state.authenticated = True
                st.session_state.user = user

                st.success("Login successful!")

                st.rerun()

            else:
                st.error("Invalid email or password.")

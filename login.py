"""
login.py - only someone with the password (CR or teacher) can change classes.
The password is in .streamlit/secrets.toml, which must NEVER go to GitHub.
"""
import hmac

import streamlit as st


def can_edit():
    return st.session_state.get("can_edit", False)


def box():
    try:
        password = str(st.secrets["EDIT_PASSWORD"])
    except (KeyError, FileNotFoundError):
        password = ""
    with st.expander("🔐 CR / Teacher login"):
        if not password:
            st.info("No password is set, so nobody can change classes.")
        elif can_edit():
            st.success("You are logged in.")
            st.button("Log out", on_click=lambda: st.session_state.update(can_edit=False))
        else:
            with st.form("login", clear_on_submit=True):
                typed = st.text_input("Enter your password", type="password", placeholder="Enter your password")
                if st.form_submit_button("Log in"):
                    if hmac.compare_digest(typed.encode(), password.encode()):
                        st.session_state["can_edit"] = True
                        st.rerun()
                    st.error("Wrong password.")

import streamlit as st
import pyrebase

def init_firebase_client():
    config = dict(st.secrets["firebase_client"])
    firebase = pyrebase.initialize_app(config)
    return firebase.auth()

def login_user(auth, email, password):
    try:
        return auth.sign_in_with_email_and_password(email, password)
    except Exception:
        return None

def signup_user(auth, email, password):
    try:
        return auth.create_user_with_email_and_password(email, password)
    except Exception:
        return None

import streamlit as st
import firebase_admin
from firebase_admin import credentials, firestore

def init_firebase_admin():
    if not firebase_admin._apps:
        cred = credentials.Certificate(dict(st.secrets["firebase_admin"]))
        firebase_admin.initialize_app(cred)
    return firestore.client()

import streamlit as st
import firebase_admin
from firebase_admin import credentials, firestore
import json

# 🔹 Parse chuỗi trong secrets.toml thành dict JSON thật
firebase_admin_config = dict(st.secrets["firebase_admin"])

# 🔹 Nếu app Firebase chưa khởi tạo, hãy initialize
if not firebase_admin._apps:
    cred = credentials.Certificate(firebase_admin_config)
    firebase_admin.initialize_app(cred)

# 🔹 Kết nối Firestore
db = firestore.client()

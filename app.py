import streamlit as st
import pyrebase
import firebase_admin
from firebase_admin import credentials, firestore
from datetime import datetime


# --- Cấu hình Firebase ---
firebase_config = st.secrets["firebase_client"]
firebase = pyrebase.initialize_app(firebase_config)
auth = firebase.auth()

if not firebase_admin._apps:
    cred = credentials.Certificate(dict(st.secrets["firebase_admin"]))
    firebase_admin.initialize_app(cred)
db = firestore.client()

# --- Cấu hình trang ---
st.set_page_config(page_title="Travel Planner", page_icon="✈️")

# --- Nếu chưa đăng nhập ---
if "user" not in st.session_state:
    st.title("🌍 Mini Travel App")
    st.subheader("Đăng nhập hoặc tạo tài khoản để bắt đầu hành trình của bạn ✨")

    tab1, tab2 = st.tabs(["🔑 Đăng nhập", "📝 Đăng ký"])

    # --- Tab Đăng nhập ---
    with tab1:
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Mật khẩu", type="password", key="login_password")

        if st.button("Đăng nhập"):
            try:
                user = auth.sign_in_with_email_and_password(email, password)
                st.session_state.user = email
                st.success("✅ Đăng nhập thành công!")
                st.rerun()
            except Exception as e:
                st.error("❌ Sai email hoặc mật khẩu, vui lòng thử lại.")

    # --- Tab Đăng ký ---
    with tab2:
        new_email = st.text_input("Email", key="signup_email")
        new_password = st.text_input("Mật khẩu", type="password", key="signup_password")
        confirm_password = st.text_input("Nhập lại mật khẩu", type="password", key="signup_confirm")

        if st.button("Tạo tài khoản"):
            if new_password != confirm_password:
                st.error("⚠️ Mật khẩu nhập lại không khớp.")
            elif len(new_password) < 6:
                st.error("⚠️ Mật khẩu phải có ít nhất 6 ký tự.")
            else:
                try:
                    user = auth.create_user_with_email_and_password(new_email, new_password)
                    st.success("🎉 Tạo tài khoản thành công! Hãy đăng nhập để tiếp tục.")
                except Exception as e:
                    st.error("❌ Không thể tạo tài khoản. Email có thể đã được đăng ký.")

# --- Nếu đã đăng nhập ---
else:
    # Giao diện Sidebar
    with st.sidebar:
         st.markdown("""
        <style>
        /* Toàn bộ sidebar */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #e0f2fe 0%, #ffffff 100%);
            padding: 25px 15px;
            border-right: 1px solid #dbeafe;
        }

        /* Hộp chào user */
        .user-card {
            background-color: #f0f9ff;
            padding: 18px;
            border-radius: 16px;
            box-shadow: 0 1px 4px rgba(0,0,0,0.08);
            text-align: center;
            transition: 0.3s;
        }
        .user-card:hover {
            background-color: #e0f2fe;
        }

        /* Avatar */
        .avatar {
            border-radius: 50%;
            width: 80px;
            height: 80px;
            object-fit: cover;
            margin-bottom: 10px;
            border: 2px solid #93c5fd;
        }

        /* Email */
        .user-email {
            color: #1e40af;
            font-weight: 600;
            font-size: 16px;
            margin-bottom: 0;
        }

        /* Menu link */
        .stLinkButton {
            font-size: 16px !important;
            font-weight: 500;
            color: #1e3a8a !important;
            padding: 10px 12px !important;
            border-radius: 10px !important;
            transition: 0.3s;
        }
        .stLinkButton:hover {
            background-color: #dbeafe !important;
            color: #1d4ed8 !important;
        }

        /* Nút đăng xuất */
        .logout-btn button {
            width: 100%;
            background-color: #fef2f2;
            color: #b91c1c;
            border-radius: 10px;
            font-weight: 600;
            padding: 10px;
            margin-top: 10px;
            transition: 0.2s;
        }
        .logout-btn button:hover {
            background-color: #fee2e2;
        }

        /* Divider */
        .divider {
            margin: 20px 0;
            border-top: 1px solid #dbeafe;
        }
        </style>
    """, unsafe_allow_html=True)

    # Avatar sinh ngẫu nhiên theo email
    import hashlib
    email_hash = hashlib.md5(st.session_state.user.encode()).hexdigest()
    avatar_url = f"https://api.dicebear.com/9.x/adventurer/svg?seed={email_hash}"

    # Thẻ chào user
    st.markdown(f"""
        <div class="user-card">
            <img src="{avatar_url}" class="avatar" alt="User Avatar">
            <p class="user-email">{st.session_state.user}</p>
            <p>👋 Xin chào, chúc bạn có chuyến đi vui vẻ!</p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # Menu
    st.page_link("pages/Create_a_travel_itinerary.py", label="✈️ Tạo lịch trình")
    st.page_link("pages/History.py", label="🕒 Lịch sử lịch trình")

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # Đăng xuất
    with st.container():
        st.markdown('<div class="logout-btn">', unsafe_allow_html=True)
        if st.button("🚪 Đăng xuất"):
            del st.session_state["user"]
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

import streamlit as st
from firebase_config import db

st.title("🕒 Lịch sử lịch trình của tôi")

if "user" not in st.session_state:
    st.warning("Vui lòng đăng nhập để xem lịch sử.")
    st.stop()

# Lấy danh sách lịch trình của người dùng hiện tại
user_value = (
    st.session_state.user.get("email")
    if isinstance(st.session_state.user, dict)
    else st.session_state.user
)
itineraries_ref = db.collection("itineraries").where("user", "==", user_value)
docs = itineraries_ref.stream()

found = False
for doc in docs:
    data = doc.to_dict()
    found = True
    st.subheader(f"📍 {data.get('origin', 'Không rõ')} → {data.get('destination', 'Không rõ')}")
    st.write("**Ngày bắt đầu:**", data.get("start_date", "Không có"))
    st.write("**Ngày kết thúc:**", data.get("end_date", "Không có"))
    st.write("**Sở thích:**", data.get("interests", "Không có"))
    st.write("**Tốc độ:**", data.get("pace", "Không có"))
    st.write("**Ngày tạo:**", data.get("created_at", "Không có thông tin"))
    st.write("### 📅 Kế hoạch chi tiết:")
    plan = data.get("plan", {})

    # Trường hợp plan là dict (kiểu mới)
    if isinstance(plan, dict):
        for day, details in plan.items():
            st.write(f"**{day}**:")
            for time, activity in details.items():
                st.write(f"- {time.capitalize()}: {activity}")

    # Trường hợp plan là list (kiểu cũ)
    elif isinstance(plan, list):
        for i, day_plan in enumerate(plan, start=1):
            st.write(f"**Ngày {i}:**")
            if isinstance(day_plan, dict):
                for time, activity in day_plan.items():
                    st.write(f"- {time.capitalize()}: {activity}")
            else:
                st.write(f"- {day_plan}")


if not found:
    st.info("Bạn chưa có lịch trình nào được lưu.")

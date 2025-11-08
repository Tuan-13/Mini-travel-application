import streamlit as st
from datetime import datetime, timedelta
from firebase_config import db
import requests
import json
import time

st.title("✈️ Tạo lịch trình du lịch (AI)")

if "user" not in st.session_state or st.session_state.user is None:
    st.warning("Vui lòng đăng nhập trước khi tạo lịch trình.")
    st.stop()

# --- Form nhập thông tin chuyến đi ---
with st.form("trip_form"):
    origin_city = st.text_input("Thành phố khởi hành", value="")
    destination_city = st.text_input("Thành phố đến", value="")
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Ngày bắt đầu", datetime.today())
    with col2:
        end_date = st.date_input("Ngày kết thúc", datetime.today() + timedelta(days=3))
    interests = st.multiselect("Sở thích", ["food", "museums", "nature", "nightlife"], default=["food"])
    pace = st.selectbox("Nhịp độ chuyến đi", ["relaxed", "normal", "tight"], index=1)

    submitted = st.form_submit_button("🗓️ Tạo lịch trình bằng AI")

# Helper: build prompt requesting JSON output
def build_prompt(origin, dest, start_date, end_date, interests, pace):
    days = (end_date - start_date).days
    s_start = start_date.isoformat()
    s_end = end_date.isoformat()
    interests_str = ", ".join(interests) if interests else "general"

    prompt = f"""
    
    Bạn là một chuyên gia lập kế hoạch du lịch thông minh (AI Travel Planner) nói tiếng Việt.

    Hãy tạo **lịch trình du lịch chi tiết trong {days} ngày** cho chuyến đi **từ {origin} đến {dest}**, diễn ra từ **{start_date}** đến **{end_date}**.

    Thông tin người đi:
    - Sở thích: {interests_str}.
    - Nhịp độ chuyến đi: {pace} 
    (relaxed = nhẹ nhàng, normal = cân bằng, tight = lịch trình dày đặc).

    ---

    ### 🎯 Yêu cầu đầu ra:
    1. **Trả về duy nhất một mảng JSON hợp lệ**, không thêm giải thích, không có markdown.
    2. Mỗi phần tử trong mảng là một **ngày du lịch**, gồm các trường:
    - "date": chuỗi ngày theo định dạng "YYYY-MM-DD"
    - "title": tiêu đề ngắn gọn cho ngày đó
    - "morning": mô tả chi tiết hoạt động buổi sáng
    - "afternoon": mô tả chi tiết hoạt động buổi chiều (phải bao gồm ít nhất **một gợi ý món ăn hoặc quán ăn địa phương**)
    - "evening": mô tả chi tiết hoạt động buổi tối (giải trí, tham quan đêm hoặc nghỉ ngơi)

    ---

    ### 🧩 Ví dụ chuẩn JSON
    [
    {{
        "date": "2025-11-08",
        "title": "Khởi hành và khám phá ẩm thực đầu tiên",
        "morning": "Khởi hành từ {origin} đến {dest}, nhận phòng khách sạn và nghỉ ngơi ngắn.",
        "afternoon": "Ăn trưa tại quán hải sản nổi tiếng ở trung tâm, sau đó đi dạo khu chợ Bến Thành và thưởng thức món bánh tráng trộn.",
        "evening": "Tham quan phố đi bộ Nguyễn Huệ, ngắm cảnh và uống cà phê ngắm đêm Sài Gòn."
    }},
    {{
        "date": "2025-11-09",
        "title": "Khám phá văn hóa và ẩm thực địa phương",
        "morning": "Tham quan Bảo tàng Thành phố Hồ Chí Minh và chụp ảnh ở Nhà thờ Đức Bà.",
        "afternoon": "Ăn trưa với món cơm tấm hoặc phở đặc sản, sau đó ghé Nhà hát Lớn hoặc trung tâm thương mại.",
        "evening": "Thưởng thức bữa tối tại quán ăn ven sông Sài Gòn, sau đó đi dạo hoặc xem biểu diễn nhạc sống."
    }}
    ]

    ---

    Hãy tạo lịch trình đầy đủ {days} ngày, sử dụng **ngôn ngữ tiếng Việt tự nhiên**, hấp dẫn, và đúng định dạng JSON trên.
    Không được thêm lời giải thích, tiêu đề, markdown hoặc ký hiệu lạ ngoài JSON.
    """

    return prompt.strip()

# Function to call Ollama /api/generate
def call_ollama(prompt_text, model="mistral", timeout=60):
    ollama_url = st.secrets.get("OLLAMA_URL")
    if not ollama_url:
        raise ValueError("OLLAMA_URL not found in st.secrets. Add it to .streamlit/secrets.toml")
    endpoint = ollama_url.rstrip("/") + "/api/generate"

    payload = {
        "model": model,
        "prompt": prompt_text,
        "stream": False,
    }

    headers = {"Content-Type": "application/json"}
    resp = requests.post(endpoint, json=payload, headers=headers, timeout=timeout)
    resp.raise_for_status()
    return resp.json()

# When user submitted form, generate itinerary via Ollama
if submitted:
    if not origin_city or not destination_city:
        st.error("Vui lòng nhập thành phố khởi hành và thành phố đến.")
    elif (end_date - start_date).days < 0:
        st.error("Ngày kết thúc phải sau ngày bắt đầu.")
    else:
        prompt = build_prompt(origin_city, destination_city, start_date, end_date, interests, pace)

        with st.spinner("Đang tạo lịch trình... (gọi model mistral trên Ollama)"):
            try:
                # call Ollama
                result_json = call_ollama(prompt, model="mistral", timeout=120)

                # Ollama response structure may vary.
                # Many Ollama servers return {"id":..., "created":..., "choices":[{"content":{"type":"output_text","text":"..."}}, ...]}
                # Try to extract text output robustly:
                text_output = None
                # case 1: direct field
                if isinstance(result_json, dict):
                    # ✅ Case 1: Ollama default format
                    if "response" in result_json:
                        text_output = result_json["response"]
                    # ✅ Case 2: Ollama streamed or variant output
                    elif "output" in result_json:
                        text_output = result_json["output"]
                    # ✅ Case 3: fallback to OpenAI-like schema (for compatibility)
                    elif "choices" in result_json:
                        texts = []
                        for c in result_json["choices"]:
                            if "message" in c and "content" in c["message"]:
                                texts.append(c["message"]["content"])
                        text_output = "\n".join(texts)

                # fallback if the entire response is already a string
                if text_output is None and isinstance(result_json, str):
                    text_output = result_json

                if not text_output:
                    st.error("Không nhận được nội dung từ Ollama.")
                else:
                    # Try to parse JSON from text_output
                    itinerary_data = None
                    try:
                        # sometimes model returns JSON enclosed in backticks or with explanation lines.
                        # attempt to locate first '[' and last ']'
                        s = text_output.strip()
                        first = s.find("[")
                        last = s.rfind("]")
                        if first != -1 and last != -1:
                            json_text = s[first:last+1]
                        else:
                            json_text = s
                        itinerary_data = json.loads(json_text)
                    except Exception as e_parse:
                        # parsing failed — show raw text and allow user to decide
                        st.warning("Không parse được JSON từ output của model; sẽ hiển thị bản text. (Bạn có thể copy để lưu tay.)")
                        st.code(text_output)
                        itinerary_data = None

                    # If parsed successfully, render it nicely
                    if isinstance(itinerary_data, list):
                        st.success("🎉 Lịch trình đã được tạo bởi AI:")
                        for day_obj in itinerary_data:
                            date_str = day_obj.get("date") or day_obj.get("day") or day_obj.get("day_label","Ngày")
                            with st.expander(f"{day_obj.get('day_label', date_str)} — {date_str}", expanded=False):
                                st.write("🌅 **Morning:**", day_obj.get("morning",""))
                                st.write("☀️ **Afternoon:**", day_obj.get("afternoon",""))
                                st.write("🌙 **Evening:**", day_obj.get("evening",""))
                        # Offer to save
                        if st.button("💾 Lưu lịch trình vào Firestore"):
                            try:
                                doc = {
                                    "user": st.session_state.user,
                                    "origin": origin_city,
                                    "destination": destination_city,
                                    "start_date": start_date.isoformat(),
                                    "end_date": end_date.isoformat(),
                                    "interests": interests,
                                    "pace": pace,
                                    "plan": itinerary_data,
                                    "created_at": datetime.now().isoformat()
                                }
                                db.collection("itineraries").add(doc)
                                st.success("✅ Lưu thành công!")
                            except Exception as e_db:
                                st.error("Lỗi khi lưu vào Firestore: " + str(e_db))
                    else:
                        # no structured data parsed
                        pass

            except requests.exceptions.RequestException as re:
                st.error(f"Lỗi khi gọi Ollama server: {re}")
            except Exception as e:
                st.error(f"Có lỗi xảy ra: {e}")

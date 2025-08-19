import streamlit as st
import google.generativeai as genai
from PIL import Image
import os
import io

# 1. 제미나이 API 키 설정
# Streamlit Secrets를 사용하여 API 키를 안전하게 관리합니다.
# .streamlit/secrets.toml 파일에 gemini_api_key = "YOUR_API_KEY" 형태로 저장하세요.
api_key = st.secrets["gemini_api_key"]
genai.configure(api_key=api_key)

# 2. 모델 초기화
# 이미지와 텍스트를 모두 처리하는 모델을 사용합니다.
# 한 번만 초기화되도록 st.cache_resource를 사용합니다.
@st.cache_resource
def get_model():
    return genai.GenerativeModel('gemini-1.5-flash-latest')

model = get_model()

# 3. Streamlit UI 구성
st.title("🍔 다이어트 피드백 챗봇")
st.caption("📷 음식 사진을 올리면 영양학적 피드백을 해드려요!")

# 4. 채팅 세션 상태 관리
# 세션 상태가 없으면 빈 대화 기록으로 초기화합니다.
if "messages" not in st.session_state:
    st.session_state.messages = []
if "chat" not in st.session_state:
    st.session_state.chat = model.start_chat(history=[])

# 5. 기존 대화 기록 출력
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if "content" in message:
            st.markdown(message["content"])
        if "image" in message:
            st.image(message["image"], caption="업로드된 사진", use_column_width=True)

# 6. 이미지 업로드 위젯
uploaded_file = st.file_uploader("음식 사진을 올려주세요...", type=["jpg", "jpeg", "png"])

if uploaded_file and "image_uploaded" not in st.session_state:
    st.session_state.image_uploaded = True
    # 업로드된 이미지를 PIL Image 객체로 변환
    image = Image.open(uploaded_file)
    
    # 첫 번째 사용자 메시지와 이미지 저장
    st.session_state.messages.append({
        "role": "user", 
        "content": "음식 사진을 올렸습니다.", 
        "image": image
    })
    
    # 이미지에 대한 프롬프트
    prompt_image = "이 음식 사진에 대해 영양학적인 피드백을 해줘. 이 음식이 다이어트에 어떤 영향을 미치는지 자세히 설명해주고, 더 건강하게 먹을 수 있는 방법을 제안해줘."
    
    with st.chat_message("user"):
        st.write("음식 사진을 올렸습니다.")
        st.image(image, caption="업로드된 사진", use_column_width=True)
    
    with st.spinner("피드백을 생성 중..."):
        # 모델에 이미지와 프롬프트 전송
        response = model.generate_content([prompt_image, image])
        
        # 모델의 응답 저장 및 출력
        st.session_state.messages.append({
            "role": "assistant", 
            "content": response.text
        })
        with st.chat_message("assistant"):
            st.markdown(response.text)
            
# 7. 텍스트 입력 처리
if user_input := st.chat_input("추가 질문을 해보세요."):
    # 사용자 질문 저장 및 출력
    st.session_state.messages.append({
        "role": "user", 
        "content": user_input
    })
    with st.chat_message("user"):
        st.markdown(user_input)
    
    with st.spinner("답변을 생성 중..."):
        # 채팅 세션을 통해 질문 전송
        response = st.session_state.chat.send_message(user_input)
        
        # 모델의 답변 저장 및 출력
        st.session_state.messages.append({
            "role": "assistant", 
            "content": response.text
        })
        with st.chat_message("assistant"):
            st.markdown(response.text)
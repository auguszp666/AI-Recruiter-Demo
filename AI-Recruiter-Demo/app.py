import streamlit as st
from src.utils import load_pdf_text, clean_text
from src.database import init_db


def main():
    st.title("AI Recruiter Demo")
    st.write("基于AI的智能招聘演示系统")

    init_db()

    st.header("简历解析")
    uploaded_file = st.file_uploader("上传简历 PDF", type=["pdf"])

    if uploaded_file:
        content = load_pdf_text(uploaded_file)
        content = clean_text(content)
        st.subheader("解析结果")
        st.write(content[:2000])


if __name__ == "__main__":
    main()

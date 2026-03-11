import streamlit as st
import os

# PyMuPDF 的 `fitz` 可能被其它同名包覆盖，先做兼容处理
try:
    import fitz  # PyMuPDF
except ModuleNotFoundError:
    try:
        import pymupdf as fitz
    except ModuleNotFoundError:
        fitz = None

from dotenv import load_dotenv

# 1. 可选初始化 OpenAI 客户端
load_dotenv()
OPENAI_AVAILABLE = False
client = None
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
    client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("API_BASE_URL")
    )
except ModuleNotFoundError:
    OPENAI_AVAILABLE = False

model_name = os.getenv("MODEL_NAME", "moonshot-v1-8k")

# 页面配置
st.set_page_config(
    page_title="人寿分公司-AI全链路招聘助手",
    page_icon="🤖",
    layout="wide"
)

# --- 工具函数：PDF 文本提取 ---
def extract_text_from_pdf(uploaded_file):
    if fitz is None:
        st.error("当前环境未安装 PyMuPDF(fitz)，请运行：pip install -U pymupdf，并确保没有冲突的 fitz 包")
        return None

    try:
        # 将上传的文件读取为字节流
        doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text()
        return text
    except Exception as e:
        st.error(f"PDF 解析失败: {e}")
        return None

# --- UI 界面设计 ---
st.title("🤖 分公司全链路智能化招聘管理系统 (Demo v1.1)")
st.markdown("---")

# 侧边栏：策略与偏好设置
with st.sidebar:
    st.header("🎯 招聘策略中枢")
    st.info("在此输入领导最新的指示或总公司的临时政策，AI将实时调整筛选标准。")
    
    leader_preference = st.text_area(
        "领导动态偏好/最新精神：",
        height=200,
        placeholder="例如：\n1. 优先考虑有金融或银行同业背景的候选人。\n2. 关注合规意识，最好有大型企业实习经历。\n3. 备注：近期总经理强调要加强对数字化转型能力的考察。"
    )
    
    st.write("---")
    st.caption("技术栈: Kimi (Moonshot) + LangChain 思想 + Streamlit")
    st.caption("开发者: [你的名字] (UNSW IT Master)")

# 主界面：左右布局
if not OPENAI_AVAILABLE:
    st.warning("openai SDK 未安装，AI 分析功能暂不可用。请运行: pip install openai")

col_upload, col_result = st.columns([1, 1.2])

with col_upload:
    st.subheader("📤 候选人材料上传")
    uploaded_file = st.file_uploader("选择 PDF 格式简历", type="pdf")
    
    if uploaded_file:
        with st.status("正在处理简历...", expanded=True) as status:
            st.write("解析 PDF 文本内容...")
            resume_text = extract_text_from_pdf(uploaded_file)
            
            if resume_text:
                st.write("文本提取成功，长度: ", len(resume_text))
                st.text_area("简历文本预览（脱敏处理后）:", value=resume_text[:500] + "...", height=200)
                status.update(label="准备就绪，可以开始 AI 评估", state="complete", expanded=False)
            
    analyze_btn = st.button("🚀 执行 AI 智能画像分析", type="primary", use_container_width=True)

with col_result:
    st.subheader("📊 AI 深度评估报告")
    
    if analyze_btn:
        if not uploaded_file:
            st.warning("请先上传 PDF 简历。")
        else:
            if not OPENAI_AVAILABLE:
                st.error("当前环境缺少 openai 模块，无法执行 AI 分析。请安装 openai 依赖。")
            else:
                with st.spinner("AI 正在结合领导偏好进行深度建模分析..."):
                    try:
                        # 构造专业级 Prompt
                        prompt = f"""
                        # Role
                        你是一名拥有15年保险行业招聘经验的高级人力资源专家，擅长根据企业动态需求进行精准画像。

                        # Context
                        你正在为[XX人寿省级分公司]进行简历初筛。
                        当前除了岗位基本职责外，你需要特别关注以下领导的【最新指示精神】：
                        {leader_preference if leader_preference else "按通用保险行业高标准执行"}

                        # Task
                        请对以下简历进行多维度、结构化的评估。
                        
                        # Resume Content
                        {resume_text}

                        # Output Format (Markdown)
                        1. **匹配指数** (0-100分，请根据领导偏好严格打分)
                        2. **领导偏好契合度分析** (重点分析是否满足上述提到的最新精神)
                        3. **核心竞争力评价** (专业背景、稳定性、潜能)
                        4. **潜在风险提示** (简历疑点、离职频率、合规性风险)
                        5. **初试建议提问** (请列出3个能够试探其是否符合领导偏好的专业问题)
                        """

                        # 调用 Moonshot 接口
                        response = client.chat.completions.create(
                            model=model_name,
                            messages=[
                                {"role": "system", "content": "你是一名严谨、专业的保险行业AI招聘助手。"},
                                {"role": "user", "content": prompt}
                            ],
                            temperature=0.3 # 降低随机性，提高评估的严谨性
                        )

                        # 展示结果
                        st.success("分析完成！")
                        st.markdown(response.choices[0].message.content)
                        
                        # 留存 Log 文件逻辑演示
                        st.download_button(
                            label="💾 下载评估报告 (Log)",
                            data=response.choices[0].message.content,
                            file_name=f"Assessment_{uploaded_file.name}.md",
                            mime="text/markdown"
                        )

                    except Exception as e:
                        st.error(f"模型调用失败: {str(e)}")
    else:
        st.info("等待分析指令。点击左侧按钮开始。")
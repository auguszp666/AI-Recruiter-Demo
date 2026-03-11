# AI-Recruiter-Demo

一个简化版AI招聘系统示例，演示简历解析、候选人筛选、面试安排、入职支持流程。

## 目录结构

- `.env`: API 关键字与连接信息
- `.gitignore`: 忽略项
- `requirements.txt`: Python依赖
- `data/`: 存放脱敏简历与政策文档
- `src/`: 核心模块代码
- `app.py`: Streamlit Web 入口

## 快速开始

1. 创建并激活虚拟环境

```bash
python -m venv venv
source venv/bin/activate
```

2. 安装依赖

```bash
pip install -r requirements.txt
```

3. 填写 `.env`

4. 运行

```bash
streamlit run app.py
```

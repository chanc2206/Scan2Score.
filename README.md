<div align="center">

<img src="https://img.shields.io/badge/Scan2Score-AI%20Answer%20Evaluator-7c6aff?style=for-the-badge&logo=target&logoColor=white" alt="Scan2Score" height="40"/>

<br/>
<br/>

**Upload a photo of any answer sheet. Get an instant AI-powered score, grade, expected answer, and detailed feedback — completely free.**

<br/>

[![Streamlit](https://img.shields.io/badge/Built%20with-Streamlit-ff4b4b?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io)
[![Groq](https://img.shields.io/badge/Powered%20by-Groq-f55036?style=flat-square&logo=groq&logoColor=white)](https://groq.com)
[![Llama 4](https://img.shields.io/badge/Model-Llama%204%20Scout%20Vision-0467DF?style=flat-square&logo=meta&logoColor=white)](https://console.groq.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-22c55e?style=flat-square)](LICENSE)
[![Free](https://img.shields.io/badge/Cost-100%25%20Free-6affd4?style=flat-square)](#)

<br/>

```
📸 Upload Answer Image  →  🤖 AI Reads & Evaluates  →  📊 Get Score + Feedback
```

</div>

---

## 🚀 What is Scan2Score?

**Scan2Score** is an AI-powered answer sheet evaluator built with Streamlit and Groq's free API. You provide a question and upload a photo of a handwritten or typed answer — Scan2Score reads the answer using vision AI, compares it against the question, and delivers a full evaluation in seconds.

Perfect for **teachers**, **students**, and **tutors** who want instant, objective feedback without manual grading.

---

## ✨ Features

| Feature | Description |
|---|---|
| 📸 **Vision OCR** | Reads handwritten and typed text directly from images |
| 🤖 **AI Evaluation** | Llama 4 Scout assesses semantic accuracy, not just keywords |
| 📊 **Score & Grade** | Returns marks out of your defined max, with letter grade (A+ → F) |
| 📈 **Accuracy %** | Visual accuracy bar with colour-coded result |
| ✅ **Expected Answer** | Shows what a model answer should contain |
| 🔑 **Concept Tags** | ✓ Present / ✗ Missing key concepts at a glance |
| 💡 **Detailed Feedback** | Strengths, specific improvements, and an overall summary |
| 🎓 **Multi-subject** | Works across Math, Physics, English, History, CS, and more |

---

## 🖥️ Demo

```
Question   : Explain Newton's Second Law of Motion with an example.
Max Marks  : 10
Subject    : Physics
Difficulty : Medium

────────────────────────────────────────────────
Score      : 7 / 10   |   Grade: B+   |   Accuracy: 72%
────────────────────────────────────────────────
✓ F = ma          ✓ Force & acceleration    ✗ Real-world example
✗ Units (Newtons)

Strengths    : Correctly stated the formula and relationship between force and mass.
Improvements : Add a concrete real-world example and mention SI units.
────────────────────────────────────────────────
```

---

## 🛠️ Tech Stack

```
Frontend   →  Streamlit (Python)
AI Model   →  Llama 4 Scout 17B Vision  (via Groq API)
Vision     →  Base64 image → multimodal prompt
HTTP       →  httpx
Images     →  Pillow (PIL)
```

---

## ⚡ Quick Start

### 1. Get a FREE Groq API Key

> No credit card. No billing. Takes 60 seconds.

1. Go to **[console.groq.com/keys](https://console.groq.com/keys)**
2. Sign up with Google or GitHub
3. Click **Create API Key**
4. Copy the key — it starts with `gsk_`

---

### 2. Clone the repo

```bash
git clone https://github.com/your-username/scan2score.git
cd scan2score
```

---

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

> Requires Python 3.10 or newer. Only 3 packages: `streamlit`, `httpx`, `Pillow`.

---

### 4. Run the app

```bash
streamlit run app.py
```

Open **http://localhost:8501** in your browser, paste your Groq API key in the sidebar, and you're ready to go.

---

## ☁️ Deploy to Streamlit Cloud (Free Hosting)

1. Fork this repo on GitHub
2. Go to **[share.streamlit.io](https://share.streamlit.io)** → New App
3. Select your fork, branch `main`, file `app.py`
4. Click **Advanced settings → Secrets** and add:

```toml
GROQ_API_KEY = "gsk_your_key_here"
```

5. Click **Deploy** — you get a public shareable URL instantly ✅

---

## 📁 Project Structure

```
scan2score/
│
├── app.py              ← Main Streamlit application
├── requirements.txt    ← Python dependencies (3 packages)
└── README.md           ← This file
```

---

## 🖼️ Supported Image Formats

| Format | Extension |
|---|---|
| JPEG | `.jpg` `.jpeg` |
| PNG | `.png` |
| WebP | `.webp` |

Works with **phone photos** of handwritten answer sheets, scans, and screenshots of typed answers.

---

## 💡 Tips for Best Results

- 📷 **Good lighting** — avoid shadows over the text
- ✍️ **Clear handwriting** — neater = better OCR accuracy
- 📝 **Specific questions** — more detail leads to better expected answer generation
- 🎯 **Set the right subject & difficulty** — gives the AI the right context for evaluation

---

## 🗺️ Roadmap

- [ ] Batch evaluation (upload multiple answer sheets at once)
- [ ] PDF support for printed answer booklets
- [ ] Export results as PDF report
- [ ] Teacher dashboard with class-wide analytics
- [ ] Rubric-based custom marking schemes
- [ ] Multi-language support

---

## 🤝 Contributing

Contributions are welcome! Feel free to open an issue or submit a pull request.

```bash
# Fork → Clone → Create branch → Make changes → PR
git checkout -b feature/your-feature-name
```

---

## 📄 License

This project is licensed under the **MIT License** — use it freely for personal or commercial projects.

---

<div align="center">

Made with ❤️ using [Streamlit](https://streamlit.io) &nbsp;+&nbsp; [Groq](https://groq.com)

⭐ Star this repo if you found it useful!

</div>

# 🍽 Halal Chef AI

An AI-powered halal recipe assistant built with Streamlit and Hugging Face free Inference API.

---

## 🚀 Setup Guide

### 1. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

- **Windows**: `venv\Scripts\activate`
- **macOS/Linux**: `source venv/bin/activate`

---

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 3. Get a Free Hugging Face Token

1. Visit [https://huggingface.co](https://huggingface.co) and sign up for a free account.
2. Go to **Settings** → **Access Tokens**.
3. Click **New token**, name it, set Role to **Read**, and create it.
4. Copy the generated token (starts with `hf_`).

---

### 4. Get a Free Unsplash API Key

1. Visit [https://unsplash.com/developers](https://unsplash.com/developers)
2. Register as a developer and create a new application
3. Copy your **Access Key** from the application dashboard

---

### 5. Fill in the `.env` File

Open the `.env` file in the project root and replace the placeholders:

```env
HF_TOKEN=hf_your_actual_token_here
UNSPLASH_ACCESS_KEY=your_actual_unsplash_key_here
```

> ⚠️ Never commit your `.env` file — it's already listed in `.gitignore`.

---

### 6. Run the App

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

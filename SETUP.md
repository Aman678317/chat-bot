# 🚀 Setup Guide - AutoStream AI Agent

Complete step-by-step guide to get the AutoStream AI Agent running on your system.

---

## 📋 Prerequisites

- **Python 3.9 or higher** - [Download](https://www.python.org/downloads/)
- **Google API Key** - [Get one free here](https://makersuite.google.com/app/apikey)
- **Terminal/Command Prompt** access
- **Git** (optional, for version control)

---

## 🔑 Step 1: Get Google (Gemini) API Key

1. Go to https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key
4. **Save it somewhere safe** - you'll need it next
5. **No credit card required** - Gemini API has a generous free tier

**Costs**: This project uses `gemini-1.5-flash` which is **completely free** with rate limiting

---

## 📁 Step 2: Set Up Project Folder

### Option A: If you already have the project folder

```bash
# Navigate to the project directory
cd c:\Users\acer\Downloads\chat bot\AutoStream-Agent
```

### Option B: Create a fresh folder (if needed)

```bash
# Create folder
mkdir AutoStream-Agent
cd AutoStream-Agent
```

---

## 🐍 Step 3: Create Virtual Environment (Recommended)

A virtual environment isolates project dependencies from your system Python.

### Windows:
```bash
# Create virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate
```

### macOS/Linux:
```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate
```

**You should see `(venv)` at the start of your terminal line when activated.**

---

## 📦 Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `langchain` - AI agent framework
- `langgraph` - State management
- `langchain-google-genai` - Google Gemini integration
- `python-dotenv` - Environment variables
- `pydantic` - Data validation

**Install time**: 2-3 minutes (first time)

---

## 🔐 Step 5: Configure Environment Variables

### Create .env file:

**Windows (PowerShell or Command Prompt):**
```bash
copy .env.example .env
```

**macOS/Linux:**
```bash
cp .env.example .env
```

### Edit .env file:

Open `.env` in any text editor (VS Code, Notepad, etc.):

```env
GOOGLE_API_KEY=your_actual_key_here
```

Replace `your_actual_key_here` with your actual Google API key from https://makersuite.google.com/app/apikey

**⚠️ IMPORTANT**: 
- Never share your API key
- Don't commit `.env` to GitHub (it's in `.gitignore`)

---

## ✅ Step 6: Verify Setup

Run the setup verification script:

```bash
python test_setup.py
```

You should see:
```
✅ Python version: 3.9.x
✅ langchain installed
✅ langgraph installed
✅ .env file found
✅ GOOGLE_API_KEY configured
✅ data.json is valid
```

If any checks fail, fix them before proceeding.

---

## 🤖 Step 7: Run the Agent

### Start the chat interface:

```bash
python main.py
```

You should see:

```
======================================================================
🤖 AutoStream AI Agent - Initialized
======================================================================
Welcome! I'm the AutoStream AI Agent. I can help you with:
  • Pricing and feature information
  • Product questions and policies
  • Lead capture for ready-to-buy customers

Type 'exit' to quit.

👤 You: 
```

---

## 💬 Step 8: Test the Agent

Try these conversation examples:

### Example 1: Greeting
```
👤 You: Hi there!
🤖 Bot: Hello! Welcome to AutoStream AI Agent. I can help you with...
```

### Example 2: Pricing Inquiry
```
👤 You: What are your pricing plans?
🤖 Bot: We have two plans:
         • Basic: $29/month - 10 videos/month at 720p
         • Pro: $79/month - Unlimited videos at 4K with AI captions
```

### Example 3: High-Intent Lead Capture
```
👤 You: I want to subscribe to the Pro plan for my YouTube channel
🤖 Bot: Great choice! The Pro plan is perfect for content creators...

[Agent asks for your name, email, and platform]

👤 You: John Doe
👤 You: john@example.com
👤 You: YouTube

✅ Lead captured successfully!
   Name: John Doe
   Email: john@example.com
   Platform: YouTube
```

---

## 🎥 Step 9: Record Demo Video (2-3 minutes)

For your internship submission, create a demo video showing:

### What to Record:

1. **Screen Setup** (10 seconds)
   - Show the terminal with agent running
   - Show `main.py` code briefly

2. **Greeting Test** (20 seconds)
   ```
   You: Hello, I'm looking for a video editing tool
   Bot: [Responds with greeting and offer to help]
   ```

3. **Pricing Inquiry** (40 seconds)
   ```
   You: Can you tell me about your pricing?
   Bot: [Retrieves and shows pricing from knowledge base]
   You: What's the difference between plans?
   Bot: [Answers using RAG]
   ```

4. **Lead Capture Flow** (50 seconds)
   ```
   You: I'm a YouTube creator and want to subscribe to Pro
   Bot: Great! Let's get started.
   You: John Doe
   You: john@example.com
   You: YouTube
   Bot: ✅ Lead captured!
   ```

5. **Architecture Explanation** (30 seconds)
   - Show README.md architecture section
   - Explain: "We use LangGraph for state management,
     FAISS for RAG, and intent detection for routing"

### Recording Tools:

**Windows**:
- Built-in: Win + G (Xbox Game Bar)
- OBS Studio (free): https://obsproject.com/

**macOS**:
- Built-in: Cmd + Shift + 5
- OBS Studio: https://obsproject.com/

**Any OS**:
- ScreenFlow
- Loom (free, web-based)
- OBS Studio (free, professional)

### Video Requirements:

- Duration: 2-3 minutes
- Resolution: 1080p (1920x1080) or 720p minimum
- Format: MP4
- Include: Terminal output + agent responses clearly visible

---

## 🐛 Troubleshooting

### Issue: `ModuleNotFoundError: No module named 'langchain'`
**Solution**: Run `pip install -r requirements.txt` again

### Issue: `OPENAI_API_KEY not found`
**Solution**: 
1. Check `.env` file exists in project root
2. Verify the key is formatted correctly
3. Restart the terminal after creating `.env`

### Issue: `FileNotFoundError: data.json`
**Solution**: Ensure `data.json` is in the same folder as `main.py`

### Issue: Slow responses (10+ seconds)
**Solution**: This is normal for first request. Subsequent requests are faster.

### Issue: `API rate limit exceeded`
**Solution**: Wait a minute, then try again. This means your API quota is temporarily exhausted.

---

## 📤 Step 10: Push to GitHub

### Create GitHub repository:

1. Go to https://github.com/new
2. Name: `AutoStream-Agent`
3. Choose Public
4. Click "Create"

### Push code:

```bash
git init
git add .
git commit -m "Initial: AutoStream AI Agent with LangGraph and RAG"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/AutoStream-Agent.git
git push -u origin main
```

### Verify on GitHub:

- Check all files are uploaded
- README.md renders correctly
- No `.env` file visible (security check ✅)

---

## 🎯 What's Next?

After getting the basic version working, consider these upgrades:

### Advanced Features:
- [ ] Multi-language support
- [ ] Persistent database for leads
- [ ] Sentiment analysis
- [ ] Custom intent classification with fine-tuning
- [ ] Web UI (Streamlit/Gradio)
- [ ] WhatsApp integration (see README.md)

### Production Deployment:
- [ ] Docker containerization
- [ ] Cloud deployment (AWS Lambda, Google Cloud Run)
- [ ] Monitoring and logging
- [ ] CI/CD pipeline

---

## 📞 Quick Reference

| Task | Command |
|------|---------|
| Activate environment | `venv\Scripts\activate` (Windows) |
| Install packages | `pip install -r requirements.txt` |
| Run setup test | `python test_setup.py` |
| Start agent | `python main.py` |
| Exit agent | Type `exit` |
| Push to GitHub | `git push -u origin main` |

---

## ✨ Final Checklist

Before submission, verify:

- [ ] Project runs without errors
- [ ] Agent answers pricing questions correctly
- [ ] Lead capture works (collects all 3 fields)
- [ ] README.md includes architecture explanation (200 words)
- [ ] README.md includes WhatsApp integration guide
- [ ] `requirements.txt` lists all dependencies
- [ ] `.env` is in `.gitignore` (not uploaded)
- [ ] GitHub repo is public and accessible
- [ ] Demo video shows all 4 requirements:
  1. Pricing question answered
  2. High-intent detection
  3. Lead detail collection
  4. Successful lead capture

---

## 🚀 You're Ready!

Your AutoStream AI Agent is now set up and ready to impress! 

**Questions?** Check:
1. README.md (architecture details)
2. This SETUP.md (troubleshooting)
3. Code comments in main.py (implementation details)

Good luck with your internship! 🎉

---

*Last updated: April 2026*

# 🚀 Quick Start Guide

All dependencies are installed! Follow these steps to run the app:

## ⚡ 2-Minute Setup

### 1. Add Your API Keys

Edit `backend/.env` and replace the placeholder values:

```bash
cd backend
nano .env  # or use your favorite editor
```

Add your actual API keys:
```
ASSEMBLYAI_API_KEY=your_actual_assemblyai_key
OPENAI_API_KEY=your_actual_openai_key
```

**Get Free API Keys:**
- AssemblyAI: https://www.assemblyai.com (Free: 3 hours/month)
- OpenAI: https://platform.openai.com

### 2. Start the Backend Server

Open Terminal 1:
```bash
cd /home/user/nbaraya/backend
python main.py
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 3. Start the Frontend Server

Open Terminal 2:
```bash
cd /home/user/nbaraya/frontend
npm run dev
```

You should see:
```
VITE ready in XXX ms
Local: http://localhost:5173/
```

### 4. Open the App

Go to: **http://localhost:5173**

---

## ✅ What's Already Done

- ✅ FFmpeg installed (video processing)
- ✅ Python dependencies installed (FastAPI, etc.)
- ✅ Node.js dependencies installed (React, Vite, etc.)
- ✅ `.env` file created (just needs your API keys)
- ✅ All directories created

---

## 🧪 Test It Out

1. Upload a short video (2-3 minutes recommended for first test)
2. Keep all features enabled
3. Click "Start Editing"
4. Wait 3-5 minutes
5. Download your edited video!

---

## 🐛 Troubleshooting

### Backend won't start:
- Check that you added valid API keys to `backend/.env`
- Make sure port 8000 isn't in use: `lsof -ti:8000 | xargs kill -9`

### Frontend won't start:
- Make sure port 5173 isn't in use: `lsof -ti:5173 | xargs kill -9`
- Try: `cd frontend && npm install` again

### Video processing fails:
- Make sure you added valid API keys
- Check that the video file isn't corrupted
- Try a smaller/shorter video first

---

## 💰 Cost Reminder

Per 10-minute video:
- Transcription: $0.06
- AI Hook Analysis: $0.01
- Video Processing: FREE
- **Total: ~$0.07 per video**

Free tier limits:
- AssemblyAI: 3 hours free per month (= 18 videos)
- OpenAI: Generous free trial credits

---

**Ready to save 4-6 hours per video? Let's go! 🎬✨**

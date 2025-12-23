# 🎬 AI Video Editor MVP

**Turn your 10-hour edit into a 10-minute AI edit**

A commercially-ready MVP of an AI video editing tool designed for talking head YouTubers. Automate the tedious parts of video editing and save hours of manual work.

---

## ✨ Features

This MVP focuses on 4 high-value features:

1. **✂️ Auto-remove silences** - Automatically detects and removes awkward pauses (saves 2-3 hours)
2. **🗣️ Remove filler words** - Eliminates "um", "uh", "like", and other verbal fillers (saves 1-2 hours)
3. **📝 Perfect auto-captions** - AI-powered word-level captions burned into video (saves 1 hour)
4. **🎯 AI hook optimizer** - Analyzes your first 15 seconds and provides actionable improvements (unique differentiator)

**Time saved per video: 4-6 hours** ⏰

---

## 💰 Cost Analysis

Per 10-minute video:
- **Transcription (AssemblyAI)**: $0.06
- **Hook Analysis (GPT-4o-mini)**: $0.001
- **Video Processing (FFmpeg)**: $0 (free)
- **Storage**: $0 (local filesystem)

**Total cost: ~$0.06 per video**

Suggested pricing: $5-10/video → 8,000-16,000% markup 🚀

---

## 🏗️ Tech Stack

### Backend
- **FastAPI** - High-performance Python web framework
- **FFmpeg** - Professional video/audio processing (free, open-source)
- **AssemblyAI** - State-of-the-art speech-to-text API
- **OpenAI GPT-4o-mini** - AI-powered hook analysis
- **SQLite** - Lightweight job tracking database

### Frontend
- **React 18** - Modern UI library
- **Vite** - Lightning-fast dev server and build tool
- **Tailwind CSS** - Utility-first styling
- **Axios** - HTTP client for API calls
- **Lucide React** - Beautiful icon set

---

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.10+** - [Download here](https://www.python.org/downloads/)
- **Node.js 18+** - [Download here](https://nodejs.org/)
- **FFmpeg** - Video processing engine
  - Mac: `brew install ffmpeg`
  - Ubuntu/Debian: `apt install ffmpeg`
  - Windows: [Download from ffmpeg.org](https://ffmpeg.org/download.html)

### API Keys Required

You'll need free API keys from:

1. **AssemblyAI** (Free tier: 3 hours/month)
   - Sign up at [https://www.assemblyai.com](https://www.assemblyai.com)
   - Get your API key from the dashboard

2. **OpenAI** (GPT-4o-mini: ~$0.15 per 1M tokens)
   - Sign up at [https://platform.openai.com](https://platform.openai.com)
   - Create an API key in your account settings

---

## 🚀 Installation & Setup

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd nbaraya
```

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create a virtual environment
python -m venv venv

# Activate virtual environment
# On Mac/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file from example
cp .env.example .env

# Edit .env and add your API keys
# ASSEMBLYAI_API_KEY=your_actual_key_here
# OPENAI_API_KEY=your_actual_key_here
```

### 3. Frontend Setup

```bash
# Open a new terminal and navigate to frontend directory
cd frontend

# Install dependencies
npm install
```

---

## 🎯 Running the Application

You'll need **two terminals** - one for backend, one for frontend.

### Terminal 1: Start Backend Server

```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
python main.py
```

The backend API will be running at **http://localhost:8000**

### Terminal 2: Start Frontend Development Server

```bash
cd frontend
npm run dev
```

The frontend will be running at **http://localhost:5173**

---

## 📖 Usage

1. **Open your browser** and navigate to `http://localhost:5173`

2. **Upload a video**
   - Drag and drop your video file, or click to browse
   - Supports MP4, MOV, AVI, and most common video formats

3. **Select features** (all enabled by default)
   - ✅ Auto-remove silences
   - ✅ Remove filler words
   - ✅ Add captions
   - ✅ Optimize hook

4. **Click "Start Editing"**
   - Processing typically takes 3-5 minutes for a 30-minute video
   - Progress updates in real-time

5. **Review results**
   - See detailed statistics (cuts made, time saved, etc.)
   - Get AI-powered hook analysis and recommendations
   - Download your edited video

6. **Download** your perfectly edited video!

---

## 🎬 What Happens Behind the Scenes?

When you upload a video, here's the processing pipeline:

1. **Audio Extraction** - FFmpeg extracts audio from your video
2. **Transcription** - AssemblyAI transcribes with word-level timestamps
3. **Silence Detection** - FFmpeg analyzes audio for silent segments
4. **Filler Word Detection** - AI identifies verbal fillers from transcript
5. **Hook Analysis** - GPT-4o-mini analyzes first 15 seconds for engagement
6. **Video Cutting** - FFmpeg removes silences and filler words
7. **Caption Generation** - Creates ASS subtitle file with precise timing
8. **Caption Burning** - FFmpeg permanently embeds captions into video
9. **Download Ready** - Your edited video is ready!

---

## 📁 Project Structure

```
video-editor-mvp/
├── backend/
│   ├── main.py              # Complete FastAPI application
│   ├── requirements.txt     # Python dependencies
│   ├── .env.example         # Example environment variables
│   ├── uploads/             # Uploaded videos (auto-created)
│   ├── outputs/             # Processed videos (auto-created)
│   ├── temp/                # Temporary processing files (auto-created)
│   └── jobs.db              # SQLite database (auto-created)
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Main React component
│   │   ├── main.jsx         # React entry point
│   │   └── index.css        # Tailwind CSS imports
│   ├── index.html           # HTML template
│   ├── package.json         # Node.js dependencies
│   ├── vite.config.js       # Vite configuration
│   ├── tailwind.config.js   # Tailwind configuration
│   └── postcss.config.js    # PostCSS configuration
│
└── README.md                # This file
```

---

## 🔧 API Endpoints

The backend provides these REST API endpoints:

- `GET /` - Health check
- `POST /upload` - Upload video and start processing
- `GET /job/{job_id}` - Check processing status
- `GET /download/{job_id}` - Download processed video
- `DELETE /job/{job_id}` - Delete job and files

---

## 📊 Success Metrics

**Technical:**
- Processing time: < 5 minutes for 30-minute video
- Success rate: > 95%
- Caption accuracy: > 98%

**Business Value:**
- Time saved per video: 4-6 hours
- Cost per video: $0.06
- Value to customer: $50-100 (their time saved)
- Recommended pricing: $5-10/video or $29/month unlimited

---

## 🐛 Troubleshooting

### FFmpeg not found
**Error:** `ffmpeg: command not found`

**Solution:** Install FFmpeg:
- Mac: `brew install ffmpeg`
- Ubuntu: `sudo apt install ffmpeg`
- Windows: Download from [ffmpeg.org](https://ffmpeg.org/download.html)

### API Key Errors
**Error:** `API key not set` or `401 Unauthorized`

**Solution:**
1. Check that `.env` file exists in `backend/` directory
2. Verify API keys are correct (no extra spaces)
3. Restart the backend server after updating `.env`

### Port Already in Use
**Error:** `Port 8000 already in use`

**Solution:**
- Find and kill the process: `lsof -ti:8000 | xargs kill -9`
- Or change port in `backend/main.py` (line at bottom: `uvicorn.run(app, port=8001)`)

### Upload Fails
**Error:** Upload hangs or fails

**Solution:**
- Check video file isn't corrupted
- Ensure video format is supported (MP4 works best)
- Check disk space for uploads

---

## 🔮 Post-MVP Features (Future Roadmap)

Features NOT included in MVP but planned for later:

- 👤 User authentication & accounts
- 💳 Payment integration (Stripe)
- 📦 Batch processing
- ☁️ Cloud deployment (AWS/GCP)
- 🎥 B-roll insertion
- 🎨 Multiple caption styles
- 🎵 Audio enhancement
- ✂️ Video trimming/splitting
- 🔔 Webhook notifications
- 🔌 API for integrations

---

## 🤝 Contributing

This is an MVP project. Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is provided as-is for educational and commercial use.

---

## 🙋 Support

For issues, questions, or feature requests:
- Open an issue on GitHub
- Email: naman.baraya@gmail.com

---

## 🎯 Built With Focus

This MVP prioritizes:
- ✅ **Simplicity** - Single-file backend, minimal dependencies
- ✅ **Speed** - Fast processing with FFmpeg
- ✅ **Value** - Features that save real time
- ✅ **Cost-efficiency** - $0.06 per video
- ✅ **User experience** - Clean, intuitive interface

**Built to validate the business model first, scale later.**

---

## 🚀 Getting Started Checklist

Before your first video edit:

- [ ] Python 3.10+ installed
- [ ] Node.js 18+ installed
- [ ] FFmpeg installed and in PATH
- [ ] AssemblyAI API key obtained
- [ ] OpenAI API key obtained
- [ ] Backend `.env` file configured
- [ ] Backend dependencies installed
- [ ] Frontend dependencies installed
- [ ] Backend server running on port 8000
- [ ] Frontend server running on port 5173
- [ ] Browser open to http://localhost:5173

---

**Ready to save hours of editing time? Let's go! 🎬✨**

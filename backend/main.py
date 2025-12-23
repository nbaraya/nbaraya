"""
AI Video Editor MVP - Single File Backend
Handles: Upload → Transcribe → Cut → Caption → Download
"""

import os
import uuid
import json
import time
import subprocess
import re
from pathlib import Path
from typing import Optional, Dict, List, Any
from datetime import datetime
import sqlite3
import asyncio

from fastapi import FastAPI, File, UploadFile, BackgroundTasks, HTTPException, Form
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import aiofiles
import requests
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(title="AI Video Editor MVP")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("outputs")
TEMP_DIR = Path("temp")
DB_PATH = "jobs.db"

# Create directories
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)

# API Keys
ASSEMBLYAI_API_KEY = os.getenv("ASSEMBLYAI_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not ASSEMBLYAI_API_KEY or not OPENAI_API_KEY:
    print("⚠️ WARNING: API keys not set. Please configure .env file")

# Initialize OpenAI client
openai_client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

# Database initialization
def init_db():
    """Initialize SQLite database"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            job_id TEXT PRIMARY KEY,
            status TEXT,
            progress INTEGER,
            step TEXT,
            video_url TEXT,
            metadata TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

init_db()

# Database helper functions
def create_job(job_id: str, filename: str) -> None:
    """Create a new job in the database"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    metadata = json.dumps({
        "filename": filename,
        "duration": 0,
        "cuts_made": 0,
        "filler_words_removed": 0,
        "silence_duration_removed": 0,
        "hook_score": 0,
        "hook_recommendations": []
    })
    cursor.execute(
        "INSERT INTO jobs (job_id, status, progress, step, metadata) VALUES (?, ?, ?, ?, ?)",
        (job_id, "queued", 0, "Initializing", metadata)
    )
    conn.commit()
    conn.close()

def update_job(job_id: str, status: str = None, progress: int = None,
               step: str = None, video_url: str = None, metadata: dict = None) -> None:
    """Update job status"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    updates = []
    params = []

    if status is not None:
        updates.append("status = ?")
        params.append(status)
    if progress is not None:
        updates.append("progress = ?")
        params.append(progress)
    if step is not None:
        updates.append("step = ?")
        params.append(step)
    if video_url is not None:
        updates.append("video_url = ?")
        params.append(video_url)
    if metadata is not None:
        updates.append("metadata = ?")
        params.append(json.dumps(metadata))

    params.append(job_id)

    query = f"UPDATE jobs SET {', '.join(updates)} WHERE job_id = ?"
    cursor.execute(query, params)
    conn.commit()
    conn.close()

def get_job(job_id: str) -> Optional[Dict]:
    """Get job details"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM jobs WHERE job_id = ?", (job_id,))
    row = cursor.fetchone()
    conn.close()

    if row:
        return {
            "job_id": row["job_id"],
            "status": row["status"],
            "progress": row["progress"],
            "step": row["step"],
            "video_url": row["video_url"],
            "metadata": json.loads(row["metadata"]) if row["metadata"] else {}
        }
    return None

# Video processing functions
def get_video_duration(video_path: str) -> float:
    """Get video duration using ffprobe"""
    try:
        cmd = [
            "ffprobe", "-v", "error", "-show_entries",
            "format=duration", "-of", "default=noprint_wrappers=1:nokey=1",
            video_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        return float(result.stdout.strip())
    except Exception as e:
        print(f"Error getting video duration: {e}")
        return 0

def extract_audio(video_path: str, output_path: str, job_id: str) -> bool:
    """Extract audio from video using FFmpeg"""
    try:
        update_job(job_id, step="Extracting audio from video", progress=5)
        cmd = [
            "ffmpeg", "-i", video_path,
            "-vn", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1",
            output_path, "-y"
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        return True
    except Exception as e:
        print(f"Error extracting audio: {e}")
        return False

def transcribe_with_assemblyai(audio_path: str, job_id: str) -> Optional[Dict]:
    """Transcribe audio using AssemblyAI"""
    try:
        update_job(job_id, step="Uploading audio for transcription", progress=10)

        # Upload audio file
        headers = {"authorization": ASSEMBLYAI_API_KEY}
        with open(audio_path, "rb") as f:
            response = requests.post(
                "https://api.assemblyai.com/v2/upload",
                headers=headers,
                data=f
            )
        upload_url = response.json()["upload_url"]

        update_job(job_id, step="Transcribing audio (this may take a few minutes)", progress=20)

        # Start transcription
        response = requests.post(
            "https://api.assemblyai.com/v2/transcript",
            headers=headers,
            json={
                "audio_url": upload_url,
                "word_boost": ["um", "uh", "like", "you know", "actually", "basically"],
                "filter_profanity": False
            }
        )
        transcript_id = response.json()["id"]

        # Poll for result
        polling_endpoint = f"https://api.assemblyai.com/v2/transcript/{transcript_id}"

        while True:
            response = requests.get(polling_endpoint, headers=headers)
            result = response.json()

            if result["status"] == "completed":
                update_job(job_id, step="Transcription complete", progress=40)
                return result
            elif result["status"] == "error":
                print(f"Transcription error: {result.get('error')}")
                return None

            time.sleep(5)

    except Exception as e:
        print(f"Error in transcription: {e}")
        return None

def detect_silences(video_path: str) -> List[Dict]:
    """Detect silences in video using FFmpeg"""
    try:
        cmd = [
            "ffmpeg", "-i", video_path,
            "-af", "silencedetect=noise=-40dB:d=0.7",
            "-f", "null", "-"
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, stderr=subprocess.STDOUT)

        silences = []
        lines = result.stdout.split('\n')

        silence_start = None
        for line in lines:
            if "silence_start" in line:
                match = re.search(r'silence_start: ([\d.]+)', line)
                if match:
                    silence_start = float(match.group(1))
            elif "silence_end" in line and silence_start is not None:
                match = re.search(r'silence_end: ([\d.]+)', line)
                if match:
                    silence_end = float(match.group(1))
                    silences.append({
                        "start": silence_start,
                        "end": silence_end,
                        "duration": silence_end - silence_start
                    })
                    silence_start = None

        return silences
    except Exception as e:
        print(f"Error detecting silences: {e}")
        return []

def detect_filler_words(transcript: Dict) -> List[Dict]:
    """Detect filler words from transcript"""
    filler_words = ["um", "uh", "like", "you know", "actually", "basically", "literally", "sort of", "kind of"]
    filler_instances = []

    if "words" in transcript:
        for word_info in transcript["words"]:
            word = word_info["text"].lower().strip(".,!?")
            if word in filler_words:
                filler_instances.append({
                    "word": word,
                    "start": word_info["start"] / 1000.0,  # Convert ms to seconds
                    "end": word_info["end"] / 1000.0,
                    "duration": (word_info["end"] - word_info["start"]) / 1000.0
                })

    return filler_instances

def analyze_hook_with_gpt4(transcript: Dict) -> Dict:
    """Analyze video hook using GPT-4o-mini"""
    try:
        if not openai_client:
            return {"score": 0, "improvements": [], "rewrite": ""}

        # Get first 15 seconds of transcript
        first_15_seconds = []
        if "words" in transcript:
            for word_info in transcript["words"]:
                if word_info["start"] / 1000.0 <= 15:
                    first_15_seconds.append(word_info["text"])
                else:
                    break

        hook_text = " ".join(first_15_seconds)

        if not hook_text:
            return {"score": 0, "improvements": ["No text in first 15 seconds"], "rewrite": ""}

        prompt = f"""Analyze this YouTube video hook (first 15 seconds of transcript):

"{hook_text}"

Rate 1-10 and provide:
1. Engagement score
2. Top 3 specific improvements
3. Rewritten hook that would score 9+

Return JSON: {{"score": 7, "improvements": ["...", "...", "..."], "rewrite": "..."}}"""

        response = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )

        result = json.loads(response.choices[0].message.content)
        return result

    except Exception as e:
        print(f"Error analyzing hook: {e}")
        return {"score": 0, "improvements": ["Error analyzing hook"], "rewrite": ""}

def calculate_keep_segments(cuts: List[Dict], duration: float, padding: float = 0.1) -> List[Dict]:
    """Calculate segments to keep after removing cuts"""
    if not cuts:
        return [{"start": 0, "end": duration}]

    # Sort cuts by start time
    cuts_sorted = sorted(cuts, key=lambda x: x["start"])

    # Merge overlapping cuts
    merged_cuts = []
    for cut in cuts_sorted:
        if not merged_cuts:
            merged_cuts.append(cut)
        else:
            last_cut = merged_cuts[-1]
            if cut["start"] <= last_cut["end"] + padding:
                # Overlapping or very close, merge them
                last_cut["end"] = max(last_cut["end"], cut["end"])
            else:
                merged_cuts.append(cut)

    # Calculate keep segments
    keep_segments = []
    current_time = 0

    for cut in merged_cuts:
        if current_time < cut["start"]:
            keep_segments.append({"start": current_time, "end": cut["start"]})
        current_time = cut["end"]

    # Add final segment
    if current_time < duration:
        keep_segments.append({"start": current_time, "end": duration})

    return keep_segments

def apply_cuts_with_ffmpeg(video_path: str, segments: List[Dict], output_path: str, job_id: str) -> bool:
    """Apply cuts to video using FFmpeg concat"""
    try:
        update_job(job_id, step="Applying cuts to video", progress=60)

        if not segments:
            # No segments to keep, return False
            return False

        # Create concat file
        concat_file = TEMP_DIR / f"{job_id}_concat.txt"

        with open(concat_file, "w") as f:
            for segment in segments:
                f.write(f"file '{video_path}'\n")
                f.write(f"inpoint {segment['start']}\n")
                f.write(f"outpoint {segment['end']}\n")

        # Apply cuts
        cmd = [
            "ffmpeg", "-f", "concat", "-safe", "0",
            "-i", str(concat_file),
            "-c", "copy",
            output_path, "-y"
        ]

        subprocess.run(cmd, check=True, capture_output=True)

        # Clean up concat file
        concat_file.unlink()

        return True

    except Exception as e:
        print(f"Error applying cuts: {e}")
        return False

def create_ass_subtitles(transcript: Dict, output_path: str) -> bool:
    """Create ASS subtitle file from transcript"""
    try:
        # ASS header
        ass_header = """[Script Info]
Title: AI Generated Captions
ScriptType: v4.00+
WrapStyle: 0
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,48,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,2,1,2,10,10,20,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(ass_header)

            if "words" in transcript:
                for word_info in transcript["words"]:
                    start_time = format_ass_time(word_info["start"] / 1000.0)
                    end_time = format_ass_time(word_info["end"] / 1000.0)
                    text = word_info["text"]

                    f.write(f"Dialogue: 0,{start_time},{end_time},Default,,0,0,0,,{text}\n")

        return True

    except Exception as e:
        print(f"Error creating subtitles: {e}")
        return False

def format_ass_time(seconds: float) -> str:
    """Format time for ASS subtitles (H:MM:SS.CC)"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    centisecs = int((seconds % 1) * 100)
    return f"{hours}:{minutes:02d}:{secs:02d}.{centisecs:02d}"

def burn_captions_with_ffmpeg(video_path: str, subtitle_path: str, output_path: str, job_id: str) -> bool:
    """Burn captions into video using FFmpeg"""
    try:
        update_job(job_id, step="Adding captions to video", progress=80)

        # Escape the subtitle path for FFmpeg
        subtitle_path_escaped = str(subtitle_path).replace('\\', '/').replace(':', '\\:')

        cmd = [
            "ffmpeg", "-i", video_path,
            "-vf", f"ass={subtitle_path_escaped}",
            "-c:a", "copy",
            output_path, "-y"
        ]

        subprocess.run(cmd, check=True, capture_output=True)
        return True

    except Exception as e:
        print(f"Error burning captions: {e}")
        return False

# Main processing pipeline
async def process_video(job_id: str, video_path: str, settings: Dict):
    """Main video processing pipeline"""
    try:
        update_job(job_id, status="processing", step="Starting video processing", progress=0)

        # Get video duration
        duration = get_video_duration(video_path)

        # Get current metadata
        job_data = get_job(job_id)
        metadata = job_data["metadata"]
        metadata["duration"] = duration
        update_job(job_id, metadata=metadata)

        # Extract audio
        audio_path = TEMP_DIR / f"{job_id}_audio.wav"
        if not extract_audio(video_path, str(audio_path), job_id):
            raise Exception("Failed to extract audio")

        # Transcribe with AssemblyAI
        transcript = transcribe_with_assemblyai(str(audio_path), job_id)
        if not transcript:
            raise Exception("Failed to transcribe audio")

        update_job(job_id, step="Analyzing video content", progress=45)

        # Detect cuts to make
        cuts = []
        silence_duration_removed = 0
        filler_words_removed = 0

        if settings.get("remove_silences", True):
            update_job(job_id, step="Detecting silences", progress=47)
            silences = detect_silences(video_path)
            cuts.extend(silences)
            silence_duration_removed = sum(s["duration"] for s in silences)
            metadata["silence_duration_removed"] = round(silence_duration_removed, 2)

        if settings.get("remove_filler_words", True):
            update_job(job_id, step="Detecting filler words", progress=50)
            filler_words = detect_filler_words(transcript)
            # Add buffer around filler words (0.1s before and after)
            for fw in filler_words:
                cuts.append({
                    "start": max(0, fw["start"] - 0.1),
                    "end": min(duration, fw["end"] + 0.1),
                    "duration": fw["duration"]
                })
            filler_words_removed = len(filler_words)
            metadata["filler_words_removed"] = filler_words_removed

        # Analyze hook
        hook_analysis = {"score": 0, "improvements": [], "rewrite": ""}
        if settings.get("optimize_hook", True):
            update_job(job_id, step="Analyzing video hook with AI", progress=55)
            hook_analysis = analyze_hook_with_gpt4(transcript)
            metadata["hook_score"] = hook_analysis.get("score", 0)
            metadata["hook_recommendations"] = hook_analysis.get("improvements", [])
            metadata["hook_rewrite"] = hook_analysis.get("rewrite", "")

        # Calculate segments to keep
        keep_segments = calculate_keep_segments(cuts, duration)
        metadata["cuts_made"] = len(cuts)

        # Apply cuts
        cut_video_path = TEMP_DIR / f"{job_id}_cut.mp4"
        if cuts:
            if not apply_cuts_with_ffmpeg(video_path, keep_segments, str(cut_video_path), job_id):
                raise Exception("Failed to apply cuts")
        else:
            # No cuts, just copy the original
            cut_video_path = Path(video_path)

        # Add captions
        final_output_path = OUTPUT_DIR / f"{job_id}_final.mp4"

        if settings.get("add_captions", True):
            update_job(job_id, step="Generating captions", progress=70)
            subtitle_path = TEMP_DIR / f"{job_id}_captions.ass"

            if not create_ass_subtitles(transcript, str(subtitle_path)):
                raise Exception("Failed to create subtitles")

            if not burn_captions_with_ffmpeg(str(cut_video_path), str(subtitle_path), str(final_output_path), job_id):
                raise Exception("Failed to burn captions")

            # Clean up subtitle file
            subtitle_path.unlink()
        else:
            # No captions, just use the cut video
            if cuts:
                cut_video_path.rename(final_output_path)
            else:
                # Copy original to output
                import shutil
                shutil.copy(video_path, final_output_path)

        # Clean up temporary files
        if audio_path.exists():
            audio_path.unlink()
        if cuts and cut_video_path.exists() and cut_video_path != Path(video_path):
            cut_video_path.unlink()

        # Update job as completed
        update_job(
            job_id,
            status="completed",
            progress=100,
            step="Video processing complete!",
            video_url=f"/download/{job_id}",
            metadata=metadata
        )

    except Exception as e:
        print(f"Error processing video: {e}")
        update_job(job_id, status="failed", step=f"Error: {str(e)}")

# API Endpoints
@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "AI Video Editor MVP API",
        "status": "running",
        "version": "1.0.0"
    }

@app.post("/upload")
async def upload_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    settings: str = Form(...)
):
    """Upload video and start processing"""
    try:
        # Parse settings
        settings_dict = json.loads(settings)

        # Generate job ID
        job_id = str(uuid.uuid4())

        # Save uploaded file
        file_path = UPLOAD_DIR / f"{job_id}_{file.filename}"

        async with aiofiles.open(file_path, "wb") as f:
            content = await file.read()
            await f.write(content)

        # Create job in database
        create_job(job_id, file.filename)

        # Start background processing
        background_tasks.add_task(process_video, job_id, str(file_path), settings_dict)

        return {
            "job_id": job_id,
            "message": "Video uploaded successfully. Processing started.",
            "filename": file.filename
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@app.get("/job/{job_id}")
async def get_job_status(job_id: str):
    """Get job status and progress"""
    job = get_job(job_id)

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return job

@app.get("/download/{job_id}")
async def download_video(job_id: str):
    """Download processed video"""
    job = get_job(job_id)

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    if job["status"] != "completed":
        raise HTTPException(status_code=400, detail="Video processing not completed")

    video_path = OUTPUT_DIR / f"{job_id}_final.mp4"

    if not video_path.exists():
        raise HTTPException(status_code=404, detail="Video file not found")

    return FileResponse(
        path=video_path,
        media_type="video/mp4",
        filename=f"{job['metadata'].get('filename', 'video')}_edited.mp4"
    )

@app.delete("/job/{job_id}")
async def delete_job(job_id: str):
    """Delete job and associated files"""
    job = get_job(job_id)

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    # Delete files
    for directory in [UPLOAD_DIR, OUTPUT_DIR, TEMP_DIR]:
        for file in directory.glob(f"{job_id}*"):
            file.unlink()

    # Delete from database
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM jobs WHERE job_id = ?", (job_id,))
    conn.commit()
    conn.close()

    return {"message": "Job deleted successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

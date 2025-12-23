import { useState, useRef, useEffect } from 'react'
import axios from 'axios'
import { Upload, CheckCircle, Clock, Scissors, MessageSquare, FileText, Download, RefreshCw, Sparkles } from 'lucide-react'

const API_URL = 'http://localhost:8000'

function App() {
  const [file, setFile] = useState(null)
  const [jobId, setJobId] = useState(null)
  const [jobStatus, setJobStatus] = useState(null)
  const [settings, setSettings] = useState({
    remove_silences: true,
    remove_filler_words: true,
    add_captions: true,
    optimize_hook: true,
  })
  const [isDragging, setIsDragging] = useState(false)
  const [isUploading, setIsUploading] = useState(false)
  const fileInputRef = useRef(null)

  // Poll for job status
  useEffect(() => {
    if (!jobId || !jobStatus || jobStatus.status === 'completed' || jobStatus.status === 'failed') {
      return
    }

    const interval = setInterval(async () => {
      try {
        const response = await axios.get(`${API_URL}/job/${jobId}`)
        setJobStatus(response.data)

        if (response.data.status === 'completed' || response.data.status === 'failed') {
          clearInterval(interval)
        }
      } catch (error) {
        console.error('Error fetching job status:', error)
      }
    }, 2000)

    return () => clearInterval(interval)
  }, [jobId, jobStatus])

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0]
    if (selectedFile && selectedFile.type.startsWith('video/')) {
      setFile(selectedFile)
    } else {
      alert('Please select a valid video file')
    }
  }

  const handleDragOver = (e) => {
    e.preventDefault()
    setIsDragging(true)
  }

  const handleDragLeave = (e) => {
    e.preventDefault()
    setIsDragging(false)
  }

  const handleDrop = (e) => {
    e.preventDefault()
    setIsDragging(false)

    const droppedFile = e.dataTransfer.files[0]
    if (droppedFile && droppedFile.type.startsWith('video/')) {
      setFile(droppedFile)
    } else {
      alert('Please drop a valid video file')
    }
  }

  const handleUpload = async () => {
    if (!file) {
      alert('Please select a video file first')
      return
    }

    setIsUploading(true)

    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('settings', JSON.stringify(settings))

      const response = await axios.post(`${API_URL}/upload`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })

      setJobId(response.data.job_id)
      setJobStatus({ status: 'queued', progress: 0, step: 'Initializing...' })
    } catch (error) {
      console.error('Upload error:', error)
      alert('Upload failed. Please try again.')
    } finally {
      setIsUploading(false)
    }
  }

  const handleDownload = async () => {
    if (!jobId) return

    try {
      const response = await axios.get(`${API_URL}/download/${jobId}`, {
        responseType: 'blob',
      })

      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `${file.name.replace(/\.[^/.]+$/, '')}_edited.mp4`)
      document.body.appendChild(link)
      link.click()
      link.remove()
    } catch (error) {
      console.error('Download error:', error)
      alert('Download failed. Please try again.')
    }
  }

  const handleReset = () => {
    setFile(null)
    setJobId(null)
    setJobStatus(null)
  }

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
  }

  const formatDuration = (seconds) => {
    const mins = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    return `${mins}m ${secs}s`
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-600 via-blue-600 to-indigo-700 flex items-center justify-center p-4">
      <div className="w-full max-w-4xl">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-5xl font-bold text-white mb-3 flex items-center justify-center gap-3">
            <Sparkles className="w-12 h-12" />
            AI Video Editor
          </h1>
          <p className="text-xl text-white/90">Turn your 10-hour edit into a 10-minute AI edit</p>
        </div>

        {/* Main Card */}
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl shadow-2xl p-8 border border-white/20">
          {!jobId ? (
            /* Upload Section */
            <>
              {/* Drag & Drop Zone */}
              <div
                className={`border-2 border-dashed rounded-xl p-12 text-center transition-all cursor-pointer ${
                  isDragging
                    ? 'border-white bg-white/20'
                    : 'border-white/40 hover:border-white/60 hover:bg-white/5'
                }`}
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
              >
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="video/*"
                  onChange={handleFileChange}
                  className="hidden"
                />

                <Upload className="w-16 h-16 text-white/70 mx-auto mb-4" />

                {file ? (
                  <div>
                    <p className="text-2xl font-semibold text-white mb-2">{file.name}</p>
                    <p className="text-lg text-white/70">{formatFileSize(file.size)}</p>
                  </div>
                ) : (
                  <div>
                    <p className="text-2xl font-semibold text-white mb-2">
                      Drop your video here or click to browse
                    </p>
                    <p className="text-white/70">Supports MP4, MOV, AVI and more</p>
                  </div>
                )}
              </div>

              {/* Settings */}
              <div className="mt-8 space-y-4">
                <h3 className="text-xl font-semibold text-white mb-4">Features</h3>

                <label className="flex items-center space-x-3 text-white cursor-pointer hover:bg-white/5 p-3 rounded-lg transition">
                  <input
                    type="checkbox"
                    checked={settings.remove_silences}
                    onChange={(e) =>
                      setSettings({ ...settings, remove_silences: e.target.checked })
                    }
                    className="w-5 h-5 accent-purple-500"
                  />
                  <Scissors className="w-5 h-5" />
                  <span className="flex-1">Auto-remove silences (saves 2-3 hours)</span>
                </label>

                <label className="flex items-center space-x-3 text-white cursor-pointer hover:bg-white/5 p-3 rounded-lg transition">
                  <input
                    type="checkbox"
                    checked={settings.remove_filler_words}
                    onChange={(e) =>
                      setSettings({ ...settings, remove_filler_words: e.target.checked })
                    }
                    className="w-5 h-5 accent-purple-500"
                  />
                  <MessageSquare className="w-5 h-5" />
                  <span className="flex-1">Remove filler words (um, uh, like) (saves 1-2 hours)</span>
                </label>

                <label className="flex items-center space-x-3 text-white cursor-pointer hover:bg-white/5 p-3 rounded-lg transition">
                  <input
                    type="checkbox"
                    checked={settings.add_captions}
                    onChange={(e) =>
                      setSettings({ ...settings, add_captions: e.target.checked })
                    }
                    className="w-5 h-5 accent-purple-500"
                  />
                  <FileText className="w-5 h-5" />
                  <span className="flex-1">Perfect auto-captions (saves 1 hour)</span>
                </label>

                <label className="flex items-center space-x-3 text-white cursor-pointer hover:bg-white/5 p-3 rounded-lg transition">
                  <input
                    type="checkbox"
                    checked={settings.optimize_hook}
                    onChange={(e) =>
                      setSettings({ ...settings, optimize_hook: e.target.checked })
                    }
                    className="w-5 h-5 accent-purple-500"
                  />
                  <Sparkles className="w-5 h-5" />
                  <span className="flex-1">AI hook optimizer (unique differentiator)</span>
                </label>
              </div>

              {/* Upload Button */}
              <button
                onClick={handleUpload}
                disabled={!file || isUploading}
                className="w-full mt-8 bg-gradient-to-r from-purple-500 to-indigo-600 text-white font-bold py-4 px-8 rounded-xl text-xl transition-all hover:shadow-lg hover:scale-105 disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100"
              >
                {isUploading ? 'Uploading...' : 'Start Editing ✨'}
              </button>
            </>
          ) : jobStatus && (jobStatus.status === 'queued' || jobStatus.status === 'processing') ? (
            /* Progress Section */
            <div className="text-center">
              <div className="mb-8">
                <Clock className="w-20 h-20 text-white/70 mx-auto mb-4 animate-spin" />
                <h2 className="text-3xl font-bold text-white mb-2">Processing Your Video</h2>
                <p className="text-xl text-white/70">{jobStatus.step}</p>
              </div>

              {/* Progress Bar */}
              <div className="bg-white/20 rounded-full h-6 overflow-hidden mb-4">
                <div
                  className="bg-gradient-to-r from-purple-400 to-indigo-500 h-full transition-all duration-500 ease-out flex items-center justify-center"
                  style={{ width: `${jobStatus.progress || 0}%` }}
                >
                  <span className="text-white text-sm font-semibold">
                    {jobStatus.progress || 0}%
                  </span>
                </div>
              </div>

              <p className="text-white/60 mt-6">
                This usually takes 3-5 minutes. Feel free to grab a coffee! ☕
              </p>
            </div>
          ) : jobStatus?.status === 'completed' ? (
            /* Results Section */
            <div>
              <div className="text-center mb-8">
                <CheckCircle className="w-20 h-20 text-green-400 mx-auto mb-4" />
                <h2 className="text-3xl font-bold text-white mb-2">Video Ready! 🎉</h2>
                <p className="text-xl text-white/70">Your edited video is ready to download</p>
              </div>

              {/* Stats Grid */}
              <div className="grid grid-cols-2 gap-4 mb-8">
                <div className="bg-white/10 rounded-xl p-4 backdrop-blur">
                  <p className="text-white/70 text-sm mb-1">Original Duration</p>
                  <p className="text-2xl font-bold text-white">
                    {formatDuration(jobStatus.metadata?.duration || 0)}
                  </p>
                </div>

                <div className="bg-white/10 rounded-xl p-4 backdrop-blur">
                  <p className="text-white/70 text-sm mb-1">Cuts Made</p>
                  <p className="text-2xl font-bold text-white">
                    {jobStatus.metadata?.cuts_made || 0}
                  </p>
                </div>

                <div className="bg-white/10 rounded-xl p-4 backdrop-blur">
                  <p className="text-white/70 text-sm mb-1">Silence Removed</p>
                  <p className="text-2xl font-bold text-white">
                    {formatDuration(jobStatus.metadata?.silence_duration_removed || 0)}
                  </p>
                </div>

                <div className="bg-white/10 rounded-xl p-4 backdrop-blur">
                  <p className="text-white/70 text-sm mb-1">Filler Words</p>
                  <p className="text-2xl font-bold text-white">
                    {jobStatus.metadata?.filler_words_removed || 0}
                  </p>
                </div>
              </div>

              {/* Hook Analysis */}
              {jobStatus.metadata?.hook_score > 0 && (
                <div className="bg-white/10 rounded-xl p-6 mb-8 backdrop-blur">
                  <h3 className="text-xl font-bold text-white mb-3 flex items-center gap-2">
                    <Sparkles className="w-5 h-5" />
                    AI Hook Analysis
                  </h3>

                  <div className="mb-4">
                    <p className="text-white/70 text-sm mb-2">Engagement Score</p>
                    <div className="flex items-center gap-3">
                      <div className="flex-1 bg-white/20 rounded-full h-4 overflow-hidden">
                        <div
                          className="bg-gradient-to-r from-yellow-400 to-green-500 h-full transition-all"
                          style={{ width: `${(jobStatus.metadata.hook_score / 10) * 100}%` }}
                        />
                      </div>
                      <span className="text-2xl font-bold text-white">
                        {jobStatus.metadata.hook_score}/10
                      </span>
                    </div>
                  </div>

                  {jobStatus.metadata?.hook_recommendations?.length > 0 && (
                    <div className="mb-4">
                      <p className="text-white/70 text-sm mb-2">Recommendations</p>
                      <ul className="space-y-2">
                        {jobStatus.metadata.hook_recommendations.map((rec, idx) => (
                          <li key={idx} className="text-white flex items-start gap-2">
                            <span className="text-purple-300 font-bold">{idx + 1}.</span>
                            <span>{rec}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {jobStatus.metadata?.hook_rewrite && (
                    <div>
                      <p className="text-white/70 text-sm mb-2">Suggested Hook Rewrite</p>
                      <p className="text-white italic bg-white/5 p-3 rounded-lg">
                        "{jobStatus.metadata.hook_rewrite}"
                      </p>
                    </div>
                  )}
                </div>
              )}

              {/* Action Buttons */}
              <div className="flex gap-4">
                <button
                  onClick={handleDownload}
                  className="flex-1 bg-gradient-to-r from-green-500 to-emerald-600 text-white font-bold py-4 px-8 rounded-xl text-xl transition-all hover:shadow-lg hover:scale-105 flex items-center justify-center gap-2"
                >
                  <Download className="w-6 h-6" />
                  Download Video
                </button>

                <button
                  onClick={handleReset}
                  className="flex-1 bg-white/10 backdrop-blur text-white font-bold py-4 px-8 rounded-xl text-xl transition-all hover:bg-white/20 flex items-center justify-center gap-2"
                >
                  <RefreshCw className="w-6 h-6" />
                  Edit Another
                </button>
              </div>
            </div>
          ) : (
            /* Error Section */
            <div className="text-center">
              <div className="text-red-400 mb-4 text-6xl">⚠️</div>
              <h2 className="text-3xl font-bold text-white mb-2">Processing Failed</h2>
              <p className="text-xl text-white/70 mb-8">{jobStatus?.step || 'An error occurred'}</p>

              <button
                onClick={handleReset}
                className="bg-white/10 backdrop-blur text-white font-bold py-4 px-8 rounded-xl text-xl transition-all hover:bg-white/20"
              >
                Try Again
              </button>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="text-center mt-6 text-white/60">
          <p>Powered by AI • AssemblyAI + OpenAI + FFmpeg</p>
        </div>
      </div>
    </div>
  )
}

export default App

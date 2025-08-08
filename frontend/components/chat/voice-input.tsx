'use client'

import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button'
import { Mic, MicOff, Volume2, VolumeX } from 'lucide-react'

// TypeScript declarations for SpeechRecognition API
declare global {
  interface Window {
    SpeechRecognition?: any
    webkitSpeechRecognition?: any
  }
}

interface VoiceInputProps {
  onTranscript: (text: string) => void
  isListening?: boolean
  isSpeaking?: boolean
  onToggleListening: () => void
  onToggleSpeaking: () => void
}

export function VoiceInput({ 
  onTranscript, 
  isListening = false, 
  isSpeaking = false,
  onToggleListening,
  onToggleSpeaking
}: VoiceInputProps) {
  const [isRecording, setIsRecording] = useState(false)
  const [transcript, setTranscript] = useState('')
  const [isSupported, setIsSupported] = useState(false)

  useEffect(() => {
    // Check if SpeechRecognition is supported
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    setIsSupported(!!SpeechRecognition)
  }, [])

  const startListening = () => {
    if (!isSupported) return

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    if (!SpeechRecognition) return
    
    const recognition = new SpeechRecognition()
    
    recognition.continuous = true
    recognition.interimResults = true
    recognition.lang = 'en-US'
    
    recognition.onstart = () => {
      setIsRecording(true)
      onToggleListening()
    }
    
    recognition.onresult = (event: any) => {
      let finalTranscript = ''
      let interimTranscript = ''
      
      for (let i = event.resultIndex; i < event.results.length; i++) {
        const transcript = event.results[i][0].transcript
        if (event.results[i].isFinal) {
          finalTranscript += transcript
        } else {
          interimTranscript += transcript
        }
      }
      
      setTranscript(finalTranscript + interimTranscript)
    }
    
    recognition.onend = () => {
      setIsRecording(false)
      onToggleListening()
      if (transcript.trim()) {
        onTranscript(transcript.trim())
        setTranscript('')
      }
    }
    
    recognition.start()
  }

  const stopListening = () => {
    setIsRecording(false)
    onToggleListening()
  }

  const speakText = (text: string) => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel()
      const utterance = new SpeechSynthesisUtterance(text)
      utterance.rate = 0.9
      utterance.volume = 0.8
      
      utterance.onstart = () => onToggleSpeaking()
      utterance.onend = () => onToggleSpeaking()
      
      window.speechSynthesis.speak(utterance)
    }
  }

  const stopSpeaking = () => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel()
      onToggleSpeaking()
    }
  }

  if (!isSupported) {
    return (
      <div className="text-sm text-muted-foreground">
        Voice input not supported in this browser
      </div>
    )
  }

  return (
    <div className="flex items-center space-x-2">
      <Button
        type="button"
        variant={isRecording ? "destructive" : "outline"}
        size="sm"
        onClick={isRecording ? stopListening : startListening}
        disabled={isListening}
      >
        {isRecording ? <MicOff className="h-4 w-4 mr-2" /> : <Mic className="h-4 w-4 mr-2" />}
        {isRecording ? 'Stop' : 'Voice'}
      </Button>

      <Button
        type="button"
        variant={isSpeaking ? "destructive" : "outline"}
        size="sm"
        onClick={isSpeaking ? stopSpeaking : () => speakText("Hello! I'm your AI assistant.")}
        disabled={isListening}
      >
        {isSpeaking ? <VolumeX className="h-4 w-4 mr-2" /> : <Volume2 className="h-4 w-4 mr-2" />}
        {isSpeaking ? 'Stop' : 'Speak'}
      </Button>

      {transcript && (
        <div className="flex-1 p-2 bg-muted rounded-md">
          <p className="text-sm">You said: {transcript}</p>
        </div>
      )}
    </div>
  )
} 
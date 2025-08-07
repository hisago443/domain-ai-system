'use client'

import { useState, useRef, useEffect } from 'react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { 
  Send, 
  Paperclip, 
  Mic,
  Smile,
  MoreHorizontal
} from 'lucide-react'
import { VoiceInput } from './voice-input'

interface MessageInputProps {
  onSendMessage: (message: string) => void
  isLoading?: boolean
  placeholder?: string
}

export function MessageInput({ 
  onSendMessage, 
  isLoading = false, 
  placeholder = "Type your message..." 
}: MessageInputProps) {
  const [message, setMessage] = useState('')
  const [isTyping, setIsTyping] = useState(false)
  const [isListening, setIsListening] = useState(false)
  const [isSpeaking, setIsSpeaking] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    if (!isLoading && inputRef.current) {
      inputRef.current.focus()
    }
  }, [isLoading])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (message.trim() && !isLoading) {
      onSendMessage(message.trim())
      setMessage('')
    }
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit(e)
    }
  }

  const handleFileUpload = () => {
    // TODO: Implement file upload functionality
    console.log('File upload clicked')
  }

  const handleVoiceTranscript = (transcript: string) => {
    setMessage(transcript)
  }

  const handleToggleListening = () => {
    setIsListening(!isListening)
  }

  const handleToggleSpeaking = () => {
    setIsSpeaking(!isSpeaking)
  }

  return (
    <form onSubmit={handleSubmit} className="flex items-end space-x-2">
      <div className="flex-1 relative">
        <Input
          ref={inputRef}
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder={placeholder}
          disabled={isLoading}
          className="pr-12 resize-none"
        />
        
        {/* Typing indicator */}
        {isTyping && (
          <div className="absolute bottom-2 right-2 text-xs text-muted-foreground">
            typing...
          </div>
        )}
      </div>

      {/* Action buttons */}
      <div className="flex items-center space-x-1">
        <Button
          type="button"
          variant="ghost"
          size="sm"
          onClick={handleFileUpload}
          disabled={isLoading}
        >
          <Paperclip className="h-4 w-4" />
        </Button>
        
        <VoiceInput
          onTranscript={handleVoiceTranscript}
          isListening={isListening}
          isSpeaking={isSpeaking}
          onToggleListening={handleToggleListening}
          onToggleSpeaking={handleToggleSpeaking}
        />
        
        <Button
          type="button"
          variant="ghost"
          size="sm"
          disabled={isLoading}
        >
          <Smile className="h-4 w-4" />
        </Button>
        
        <Button
          type="button"
          variant="ghost"
          size="sm"
          disabled={isLoading}
        >
          <MoreHorizontal className="h-4 w-4" />
        </Button>
      </div>

      {/* Send button */}
      <Button
        type="submit"
        size="sm"
        disabled={!message.trim() || isLoading}
        className="px-4"
      >
        <Send className="h-4 w-4" />
      </Button>
    </form>
  )
} 
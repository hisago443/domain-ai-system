'use client'

import { useState } from 'react'
import { Card, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { 
  Bot, 
  User, 
  Copy, 
  Check, 
  ExternalLink,
  ChevronDown,
  ChevronUp
} from 'lucide-react'
import { useToast } from '@/hooks/use-toast'

interface Message {
  id: string
  content: string
  role: 'user' | 'assistant'
  timestamp: Date
  domain?: string
  sources?: Array<{
    title: string
    url?: string
    content: string
    score: number
  }>
}

interface ChatMessageProps {
  message: Message
}

export function ChatMessage({ message }: ChatMessageProps) {
  const [copied, setCopied] = useState(false)
  const [showSources, setShowSources] = useState(false)
  const { toast } = useToast()

  const copyToClipboard = async () => {
    try {
      await navigator.clipboard.writeText(message.content)
      setCopied(true)
      toast({
        title: "Copied!",
        description: "Message copied to clipboard."
      })
      setTimeout(() => setCopied(false), 2000)
    } catch (err) {
      toast({
        title: "Error",
        description: "Failed to copy message.",
        variant: "destructive"
      })
    }
  }

  const formatTime = (date: Date) => {
    return date.toLocaleTimeString([], { 
      hour: '2-digit', 
      minute: '2-digit' 
    })
  }

  return (
    <div className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}>
      <Card className={`max-w-3xl ${message.role === 'user' ? 'bg-primary text-primary-foreground' : 'bg-muted'}`}>
        <CardContent className="p-4">
          {/* Message Header */}
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center space-x-2">
              {message.role === 'assistant' ? (
                <Bot className="h-4 w-4" />
              ) : (
                <User className="h-4 w-4" />
              )}
              <span className="text-sm font-medium">
                {message.role === 'assistant' ? 'AI Assistant' : 'You'}
              </span>
              {message.domain && (
                <Badge variant="outline" className="text-xs">
                  {message.domain}
                </Badge>
              )}
            </div>
            <div className="flex items-center space-x-1">
              <span className="text-xs opacity-70">
                {formatTime(message.timestamp)}
              </span>
              <Button
                variant="ghost"
                size="sm"
                onClick={copyToClipboard}
                className="h-6 w-6 p-0"
              >
                {copied ? (
                  <Check className="h-3 w-3" />
                ) : (
                  <Copy className="h-3 w-3" />
                )}
              </Button>
            </div>
          </div>

          {/* Message Content */}
          <div className="prose prose-sm max-w-none">
            <div className="whitespace-pre-wrap">{message.content}</div>
          </div>

          {/* Sources (for assistant messages) */}
          {message.role === 'assistant' && message.sources && message.sources.length > 0 && (
            <div className="mt-4 border-t pt-4">
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setShowSources(!showSources)}
                className="flex items-center space-x-1"
              >
                {showSources ? (
                  <ChevronUp className="h-3 w-3" />
                ) : (
                  <ChevronDown className="h-3 w-3" />
                )}
                <span className="text-xs">
                  Sources ({message.sources.length})
                </span>
              </Button>

              {showSources && (
                <div className="mt-2 space-y-2">
                  {message.sources.map((source, index) => (
                    <div key={index} className="text-xs bg-background/50 rounded p-2">
                      <div className="flex items-center justify-between mb-1">
                        <span className="font-medium">{source.title}</span>
                        <Badge variant="secondary" className="text-xs">
                          {Math.round(source.score * 100)}% match
                        </Badge>
                      </div>
                      <p className="text-muted-foreground line-clamp-2">
                        {source.content}
                      </p>
                      {source.url && (
                        <a
                          href={source.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="inline-flex items-center space-x-1 text-primary hover:underline mt-1"
                        >
                          <span className="text-xs">View source</span>
                          <ExternalLink className="h-3 w-3" />
                        </a>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
} 
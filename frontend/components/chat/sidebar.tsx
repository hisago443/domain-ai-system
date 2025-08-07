'use client'

import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { ScrollArea } from '@/components/ui/scroll-area'
import { 
  MessageSquare, 
  Plus, 
  Search, 
  Settings, 
  User,
  Bot,
  Trash2,
  Download,
  Upload
} from 'lucide-react'

interface Conversation {
  id: string
  title: string
  lastMessage: string
  timestamp: Date
  domain: string
  messageCount: number
}

export function Sidebar() {
  const [conversations, setConversations] = useState<Conversation[]>([
    {
      id: '1',
      title: 'Legal Contract Review',
      lastMessage: 'Can you help me review this contract?',
      timestamp: new Date(Date.now() - 1000 * 60 * 30), // 30 minutes ago
      domain: 'legal',
      messageCount: 12
    },
    {
      id: '2',
      title: 'Medical Research Query',
      lastMessage: 'What are the latest treatments for diabetes?',
      timestamp: new Date(Date.now() - 1000 * 60 * 60 * 2), // 2 hours ago
      domain: 'medical',
      messageCount: 8
    },
    {
      id: '3',
      title: 'Technical Documentation',
      lastMessage: 'How do I implement OAuth2?',
      timestamp: new Date(Date.now() - 1000 * 60 * 60 * 24), // 1 day ago
      domain: 'technical',
      messageCount: 15
    }
  ])

  const [searchQuery, setSearchQuery] = useState('')

  const filteredConversations = conversations.filter(conv =>
    conv.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
    conv.lastMessage.toLowerCase().includes(searchQuery.toLowerCase())
  )

  const formatTimestamp = (date: Date) => {
    const now = new Date()
    const diff = now.getTime() - date.getTime()
    const minutes = Math.floor(diff / (1000 * 60))
    const hours = Math.floor(diff / (1000 * 60 * 60))
    const days = Math.floor(diff / (1000 * 60 * 60 * 24))

    if (minutes < 60) return `${minutes}m ago`
    if (hours < 24) return `${hours}h ago`
    return `${days}d ago`
  }

  const getDomainIcon = (domain: string) => {
    switch (domain) {
      case 'legal':
        return '⚖️'
      case 'medical':
        return '🏥'
      case 'technical':
        return '💻'
      case 'academic':
        return '📚'
      default:
        return '🌐'
    }
  }

  return (
    <div className="w-80 border-r bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      {/* Header */}
      <div className="p-4 border-b">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold">Conversations</h2>
          <Button size="sm" variant="outline">
            <Plus className="h-4 w-4" />
          </Button>
        </div>
        
        {/* Search */}
        <div className="relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <input
            type="text"
            placeholder="Search conversations..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-2 text-sm border rounded-md bg-background focus:outline-none focus:ring-2 focus:ring-ring"
          />
        </div>
      </div>

      {/* Conversations List */}
      <ScrollArea className="flex-1">
        <div className="p-2">
          {filteredConversations.length === 0 ? (
            <div className="text-center py-8 text-muted-foreground">
              <MessageSquare className="h-12 w-12 mx-auto mb-4 opacity-50" />
              <p className="text-sm">No conversations found</p>
            </div>
          ) : (
            <div className="space-y-2">
              {filteredConversations.map((conversation) => (
                <div
                  key={conversation.id}
                  className="p-3 rounded-lg hover:bg-accent cursor-pointer transition-colors"
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center space-x-2 mb-1">
                        <span className="text-lg">{getDomainIcon(conversation.domain)}</span>
                        <h3 className="font-medium text-sm truncate">
                          {conversation.title}
                        </h3>
                      </div>
                      <p className="text-xs text-muted-foreground truncate mb-2">
                        {conversation.lastMessage}
                      </p>
                      <div className="flex items-center justify-between">
                        <span className="text-xs text-muted-foreground">
                          {formatTimestamp(conversation.timestamp)}
                        </span>
                        <Badge variant="secondary" className="text-xs">
                          {conversation.messageCount} messages
                        </Badge>
                      </div>
                    </div>
                    <Button size="sm" variant="ghost" className="ml-2">
                      <Trash2 className="h-3 w-3" />
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </ScrollArea>

      {/* Footer */}
      <div className="p-4 border-t">
        <div className="space-y-2">
          <Button variant="outline" size="sm" className="w-full justify-start">
            <Upload className="h-4 w-4 mr-2" />
            Import Conversation
          </Button>
          <Button variant="outline" size="sm" className="w-full justify-start">
            <Download className="h-4 w-4 mr-2" />
            Export All
          </Button>
          <Button variant="outline" size="sm" className="w-full justify-start">
            <Settings className="h-4 w-4 mr-2" />
            Settings
          </Button>
        </div>
      </div>
    </div>
  )
} 
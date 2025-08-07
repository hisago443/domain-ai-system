'use client'

import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { 
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { 
  Globe, 
  Briefcase, 
  Stethoscope, 
  Code, 
  BookOpen,
  Settings
} from 'lucide-react'

const domains = [
  { id: 'general', name: 'General', icon: Globe, description: 'General knowledge and assistance' },
  { id: 'legal', name: 'Legal', icon: Briefcase, description: 'Legal documents and regulations' },
  { id: 'medical', name: 'Medical', icon: Stethoscope, description: 'Medical information and procedures' },
  { id: 'technical', name: 'Technical', icon: Code, description: 'Technical documentation and code' },
  { id: 'academic', name: 'Academic', icon: BookOpen, description: 'Academic research and papers' },
]

interface DomainSelectorProps {
  selectedDomain?: string
  onDomainChange?: (domain: string) => void
}

export function DomainSelector({ selectedDomain = 'general', onDomainChange }: DomainSelectorProps) {
  const [currentDomain, setCurrentDomain] = useState(selectedDomain)

  const handleDomainChange = (domain: string) => {
    setCurrentDomain(domain)
    onDomainChange?.(domain)
  }

  const selectedDomainData = domains.find(d => d.id === currentDomain) || domains[0]
  const IconComponent = selectedDomainData.icon

  return (
    <div className="flex items-center space-x-4">
      <div className="flex items-center space-x-2">
        <IconComponent className="h-5 w-5 text-primary" />
        <span className="font-medium">Domain:</span>
      </div>
      
      <Select value={currentDomain} onValueChange={handleDomainChange}>
        <SelectTrigger className="w-48">
          <SelectValue>
            <div className="flex items-center space-x-2">
              <IconComponent className="h-4 w-4" />
              <span>{selectedDomainData.name}</span>
            </div>
          </SelectValue>
        </SelectTrigger>
        <SelectContent>
          {domains.map((domain) => {
            const DomainIcon = domain.icon
            return (
              <SelectItem key={domain.id} value={domain.id}>
                <div className="flex items-center space-x-2">
                  <DomainIcon className="h-4 w-4" />
                  <div>
                    <div className="font-medium">{domain.name}</div>
                    <div className="text-xs text-muted-foreground">{domain.description}</div>
                  </div>
                </div>
              </SelectItem>
            )
          })}
        </SelectContent>
      </Select>

      <Badge variant="secondary" className="ml-2">
        {domains.length} domains available
      </Badge>

      <Button variant="outline" size="sm">
        <Settings className="h-4 w-4 mr-2" />
        Manage
      </Button>
    </div>
  )
} 
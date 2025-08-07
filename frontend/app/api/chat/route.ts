import { NextRequest, NextResponse } from 'next/server'

export async function POST(request: NextRequest) {
  try {
    const body = await request.json()
    const { message, domain, conversation_id } = body

    if (!message) {
      return NextResponse.json(
        { error: 'Message is required' },
        { status: 400 }
      )
    }

    // TODO: Replace with actual backend API call
    // For now, simulate a response
    const response = await fetch('http://localhost:8001/rag/chat', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        query: message,
        domain_id: domain || 'general',
        conversation_id: conversation_id,
        max_results: 5,
        temperature: 0.7
      })
    })

    if (!response.ok) {
      throw new Error('Failed to get response from AI service')
    }

    const data = await response.json()
    
    return NextResponse.json({
      response: data.response,
      context_sources: data.context_sources || [],
      conversation_id: data.conversation_id
    })

  } catch (error) {
    console.error('Chat API error:', error)
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    )
  }
} 
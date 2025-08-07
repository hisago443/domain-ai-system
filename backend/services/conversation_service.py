from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
import uuid
from datetime import datetime

from models import Conversation, Message, User, Domain
from schemas import ConversationCreate, ConversationResponse, MessageCreate, MessageResponse

class ConversationService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_user_conversations(self, user_id: UUID) -> List[ConversationResponse]:
        """Get all conversations for a user"""
        conversations = self.db.query(Conversation).filter(
            Conversation.user_id == user_id,
            Conversation.is_active == True
        ).order_by(Conversation.updated_at.desc()).all()
        
        return [ConversationResponse.from_orm(conv) for conv in conversations]
    
    def get_conversation(self, conversation_id: UUID, user_id: UUID) -> ConversationResponse:
        """Get a specific conversation with messages"""
        conversation = self.db.query(Conversation).filter(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id,
            Conversation.is_active == True
        ).first()
        
        if not conversation:
            raise ValueError("Conversation not found")
        
        # Add message count to response
        response = ConversationResponse.from_orm(conversation)
        response.message_count = len(conversation.messages)
        
        return response
    
    def create_conversation(self, user_id: UUID, conversation_data: ConversationCreate) -> ConversationResponse:
        """Create a new conversation"""
        # Verify domain exists and is active
        domain = self.db.query(Domain).filter(
            Domain.id == conversation_data.domain_id,
            Domain.is_active == True
        ).first()
        
        if not domain:
            raise ValueError("Domain not found or inactive")
        
        # Create conversation
        db_conversation = Conversation(
            id=uuid.uuid4(),
            user_id=user_id,
            domain_id=conversation_data.domain_id,
            title=conversation_data.title or f"New {domain.name} Conversation",
            is_active=True,
            metadata=conversation_data.metadata
        )
        
        self.db.add(db_conversation)
        self.db.commit()
        self.db.refresh(db_conversation)
        
        return ConversationResponse.from_orm(db_conversation)
    
    def send_message(self, conversation_id: UUID, user_id: UUID, message_data: MessageCreate) -> MessageResponse:
        """Send a message in a conversation"""
        # Verify conversation exists and belongs to user
        conversation = self.db.query(Conversation).filter(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id,
            Conversation.is_active == True
        ).first()
        
        if not conversation:
            raise ValueError("Conversation not found")
        
        # Create message
        db_message = Message(
            id=uuid.uuid4(),
            conversation_id=conversation_id,
            content=message_data.content,
            role=message_data.role,
            metadata=message_data.metadata
        )
        
        self.db.add(db_message)
        
        # Update conversation timestamp
        conversation.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(db_message)
        
        return MessageResponse.from_orm(db_message)
    
    def get_conversation_messages(self, conversation_id: UUID, user_id: UUID, limit: int = 50) -> List[MessageResponse]:
        """Get messages for a conversation"""
        # Verify conversation exists and belongs to user
        conversation = self.db.query(Conversation).filter(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id,
            Conversation.is_active == True
        ).first()
        
        if not conversation:
            raise ValueError("Conversation not found")
        
        # Get messages ordered by creation time
        messages = self.db.query(Message).filter(
            Message.conversation_id == conversation_id
        ).order_by(Message.created_at.asc()).limit(limit).all()
        
        return [MessageResponse.from_orm(msg) for msg in messages]
    
    def update_conversation_title(self, conversation_id: UUID, user_id: UUID, title: str) -> ConversationResponse:
        """Update conversation title"""
        conversation = self.db.query(Conversation).filter(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id,
            Conversation.is_active == True
        ).first()
        
        if not conversation:
            raise ValueError("Conversation not found")
        
        conversation.title = title
        self.db.commit()
        self.db.refresh(conversation)
        
        return ConversationResponse.from_orm(conversation)
    
    def archive_conversation(self, conversation_id: UUID, user_id: UUID) -> bool:
        """Archive a conversation (set is_active to False)"""
        conversation = self.db.query(Conversation).filter(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id,
            Conversation.is_active == True
        ).first()
        
        if not conversation:
            raise ValueError("Conversation not found")
        
        conversation.is_active = False
        self.db.commit()
        
        return True
    
    def delete_conversation(self, conversation_id: UUID, user_id: UUID) -> bool:
        """Permanently delete a conversation and all its messages"""
        conversation = self.db.query(Conversation).filter(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id
        ).first()
        
        if not conversation:
            raise ValueError("Conversation not found")
        
        # Delete all messages first (cascade should handle this, but explicit for safety)
        self.db.query(Message).filter(Message.conversation_id == conversation_id).delete()
        
        # Delete conversation
        self.db.delete(conversation)
        self.db.commit()
        
        return True
    
    def get_conversation_stats(self, user_id: UUID) -> dict:
        """Get conversation statistics for a user"""
        # Total conversations
        total_conversations = self.db.query(Conversation).filter(
            Conversation.user_id == user_id
        ).count()
        
        # Active conversations
        active_conversations = self.db.query(Conversation).filter(
            Conversation.user_id == user_id,
            Conversation.is_active == True
        ).count()
        
        # Total messages
        total_messages = self.db.query(Message).join(Conversation).filter(
            Conversation.user_id == user_id
        ).count()
        
        # Conversations by domain
        domain_stats = self.db.query(
            Domain.name,
            Domain.domain_type,
            self.db.query(Conversation).filter(
                Conversation.user_id == user_id,
                Conversation.domain_id == Domain.id
            ).count().label('count')
        ).join(Conversation, Domain.id == Conversation.domain_id).filter(
            Conversation.user_id == user_id
        ).group_by(Domain.name, Domain.domain_type).all()
        
        return {
            "total_conversations": total_conversations,
            "active_conversations": active_conversations,
            "total_messages": total_messages,
            "conversations_by_domain": [
                {
                    "domain_name": stat.name,
                    "domain_type": stat.domain_type,
                    "conversation_count": stat.count
                }
                for stat in domain_stats
            ]
        }
    
    def search_conversations(self, user_id: UUID, query: str, limit: int = 10) -> List[ConversationResponse]:
        """Search conversations by title or message content"""
        # Search in conversation titles
        title_matches = self.db.query(Conversation).filter(
            Conversation.user_id == user_id,
            Conversation.is_active == True,
            Conversation.title.ilike(f"%{query}%")
        ).all()
        
        # Search in message content
        message_matches = self.db.query(Conversation).join(Message).filter(
            Conversation.user_id == user_id,
            Conversation.is_active == True,
            Message.content.ilike(f"%{query}%")
        ).distinct().all()
        
        # Combine and deduplicate results
        all_matches = list(set(title_matches + message_matches))
        
        # Sort by most recent and limit results
        sorted_matches = sorted(all_matches, key=lambda x: x.updated_at, reverse=True)[:limit]
        
        return [ConversationResponse.from_orm(conv) for conv in sorted_matches] 
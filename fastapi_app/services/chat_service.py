import json
import sqlite3
from datetime import datetime
from typing import List, Dict, Any, Optional
from uuid import uuid4

# Database setup
DATABASE_PATH = "chat.db"

def init_chat_database():
    """Initialize the chat database"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_sessions (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            title TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_messages (
            id TEXT PRIMARY KEY,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES chat_sessions (id)
        )
    ''')
    
    conn.commit()
    conn.close()

class ChatService:
    def __init__(self):
        init_chat_database()
    
    def create_session(self, user_id: str, title: str = "Nova Conversa") -> str:
        """Create a new chat session"""
        session_id = str(uuid4())
        
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        now = datetime.utcnow().isoformat()
        cursor.execute(
            "INSERT INTO chat_sessions (id, user_id, title, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
            (session_id, user_id, title, now, now)
        )
        
        conn.commit()
        conn.close()
        
        return session_id
    
    def get_user_sessions(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all chat sessions for a user"""
        conn = sqlite3.connect(DATABASE_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT * FROM chat_sessions WHERE user_id = ? ORDER BY updated_at DESC",
            (user_id,)
        )
        
        sessions = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return sessions
    
    def get_session_messages(self, session_id: str) -> List[Dict[str, Any]]:
        """Get all messages for a session"""
        conn = sqlite3.connect(DATABASE_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT * FROM chat_messages WHERE session_id = ? ORDER BY timestamp ASC",
            (session_id,)
        )
        
        messages = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return messages
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session data by ID"""
        conn = sqlite3.connect(DATABASE_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT * FROM chat_sessions WHERE id = ?",
            (session_id,)
        )
        
        session = cursor.fetchone()
        conn.close()
        
        return dict(session) if session else None
    
    def generate_session_title(self, first_message: str) -> str:
        """Generate a title for the session based on the first message"""
        # Simple title generation - take first 50 chars or first sentence
        if len(first_message) <= 50:
            return first_message
        
        # Try to find first sentence
        sentences = first_message.split('.')
        if sentences and len(sentences[0]) <= 50:
            return sentences[0].strip()
        
        # Fallback to first 47 chars + "..."
        return first_message[:47] + "..."
    
    def add_message(self, session_id: str, role: str, content: str) -> str:
        """Add a message to a session"""
        message_id = str(uuid4())
        
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        now = datetime.utcnow().isoformat()
        cursor.execute(
            "INSERT INTO chat_messages (id, session_id, role, content, timestamp) VALUES (?, ?, ?, ?, ?)",
            (message_id, session_id, role, content, now)
        )
        
        # Update session timestamp
        cursor.execute(
            "UPDATE chat_sessions SET updated_at = ? WHERE id = ?",
            (now, session_id)
        )
        
        conn.commit()
        conn.close()
        
        return message_id
    
    def delete_session(self, session_id: str, user_id: str) -> bool:
        """Delete a chat session and all its messages"""
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Verify session belongs to user
        cursor.execute(
            "SELECT id FROM chat_sessions WHERE id = ? AND user_id = ?",
            (session_id, user_id)
        )
        
        if not cursor.fetchone():
            conn.close()
            return False
        
        # Delete messages first
        cursor.execute("DELETE FROM chat_messages WHERE session_id = ?", (session_id,))
        
        # Delete session
        cursor.execute("DELETE FROM chat_sessions WHERE id = ?", (session_id,))
        
        conn.commit()
        conn.close()
        
        return True
    
    def update_session_title(self, session_id: str, user_id: str, title: str) -> bool:
        """Update session title"""
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE chat_sessions SET title = ?, updated_at = ? WHERE id = ? AND user_id = ?",
            (title, datetime.utcnow().isoformat(), session_id, user_id)
        )
        
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        
        return success

# Global instance
chat_service = ChatService()
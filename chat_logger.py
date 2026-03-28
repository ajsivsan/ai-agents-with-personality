"""
Chat logger that captures agent conversations in a group-chat style format.
Filters out JSON, metadata, and technical noise - just the conversations.
"""

import re
from datetime import datetime
from pathlib import Path
from typing import Optional


class ChatLogger:
    """Logs agent conversations to a file in group-chat format."""
    
    def __init__(self, log_file: str = "team_chat.log"):
        self.log_file = Path(log_file)
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._start_session()
    
    def _start_session(self):
        """Write session header."""
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(f"\n{'='*60}\n")
            f.write(f"📅 Chat Session: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"{'='*60}\n\n")
    
    def _clean_message(self, text: str) -> str:
        """Remove JSON, metadata, and technical noise from message."""
        if not text:
            return ""
        
        # Remove JSON blocks
        text = re.sub(r'\{[^{}]*\}', '', text)
        text = re.sub(r'\[[^\[\]]*\]', '', text, flags=re.DOTALL)
        
        # Remove common metadata patterns
        text = re.sub(r'```[\s\S]*?```', '[code snippet]', text)  # Replace code blocks
        text = re.sub(r'tool_use_id[:\s]*[\w-]+', '', text)
        text = re.sub(r'content_block_\w+', '', text)
        text = re.sub(r'"type":\s*"[^"]*"', '', text)
        text = re.sub(r'"name":\s*"[^"]*"', '', text)
        
        # Clean up whitespace
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r' {2,}', ' ', text)
        
        return text.strip()
    
    def _get_emoji(self, agent_name: str) -> str:
        """Get emoji for agent from personalities or default."""
        try:
            from personalities import PERSONALITIES, get_agent_emoji
            name_lower = agent_name.lower()
            for key, p in PERSONALITIES.items():
                if p["name"].lower() in name_lower:
                    return get_agent_emoji(key)
        except ImportError:
            pass
        
        if "user" in agent_name.lower():
            return "👤"
        return "🤖"
    
    def log_user(self, message: str):
        """Log user message."""
        timestamp = datetime.now().strftime("%H:%M")
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] 👤 User:\n{message}\n\n")
    
    def log_agent(self, agent_name: str, message: str):
        """Log agent message, cleaning out metadata."""
        cleaned = self._clean_message(message)
        if not cleaned:
            return
        
        timestamp = datetime.now().strftime("%H:%M")
        emoji = self._get_emoji(agent_name)
        
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] {emoji} {agent_name}:\n{cleaned}\n\n")
    
    def log_handoff(self, from_agent: str, to_agent: str, reason: Optional[str] = None):
        """Log when one agent hands off to another."""
        timestamp = datetime.now().strftime("%H:%M")
        from_emoji = self._get_emoji(from_agent)
        to_emoji = self._get_emoji(to_agent)
        
        with open(self.log_file, "a", encoding="utf-8") as f:
            if reason:
                f.write(f"[{timestamp}] {from_emoji} {from_agent} → {to_emoji} {to_agent}: {reason}\n\n")
            else:
                f.write(f"[{timestamp}] {from_emoji} {from_agent} → {to_emoji} {to_agent}\n\n")
    
    def log_separator(self, label: str = ""):
        """Add a visual separator."""
        with open(self.log_file, "a", encoding="utf-8") as f:
            if label:
                f.write(f"--- {label} ---\n\n")
            else:
                f.write(f"{'-'*40}\n\n")


# Global logger instance
_logger: Optional[ChatLogger] = None


def get_logger(log_file: str = "team_chat.log") -> ChatLogger:
    """Get or create the global chat logger."""
    global _logger
    if _logger is None:
        _logger = ChatLogger(log_file)
    return _logger

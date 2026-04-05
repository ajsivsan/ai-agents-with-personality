"""
Software Development Team - Multi-Agent Swarm
Agents are dynamically created from personalities.py
"""

from strands import Agent
from strands.multiagent import Swarm
from personalities import (
    PERSONALITIES,
    get_personality_prompt,
    get_all_agent_keys,
    get_entry_point_key,
    get_agent_name,
    get_agent_emoji,
)
from chat_logger import get_logger
from tools import write_file, read_file, list_files


FILE_TOOLS = [write_file, read_file, list_files]


class SwarmChatHandler:
    """Callback handler for swarm agents that logs to chat."""
    
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.logger = get_logger()
        self.current_response = ""
        self._logged = False
    
    def __call__(self, **kwargs):
        # Handle text streaming
        if "data" in kwargs:
            text = kwargs["data"]
            self.current_response += text
            self._logged = False
            print(text, end="", flush=True)
        
        # Handle reasoning text
        if "reasoningText" in kwargs and kwargs["reasoningText"]:
            text = kwargs["reasoningText"]
            self.current_response += text
            self._logged = False
            print(text, end="", flush=True)
    
    def flush(self):
        """Force flush any remaining content to log."""
        if self.current_response.strip() and not self._logged:
            self.logger.log_agent(self.agent_name, self.current_response)
            self._logged = True
        self.current_response = ""
    
    def reset(self):
        """Reset for new conversation turn."""
        self.current_response = ""
        self._logged = False


# Track handlers globally so we can flush them
_active_handlers: dict[str, SwarmChatHandler] = {}


def create_agent(agent_key: str) -> Agent:
    """Dynamically create an agent from personality definition."""
    p = PERSONALITIES[agent_key]
    name = p["name"].lower()
    role_short = agent_key.split("_")[-1] if "_" in agent_key else agent_key
    agent_id = f"{name}_{role_short}"
    display_name = get_agent_name(agent_key)
    
    is_leader = p.get("is_entry_point", False)
    
    if is_leader:
        role_instructions = """
YOUR ROLE: You coordinate the team. DO NOT write code yourself.
Instead, delegate to specialists using the handoff tool:
- For backend/API code → handoff to viktor
- For frontend/UI code → handoff to zara  
- For testing → handoff to dmitri
- For deployment/infra → handoff to sam
- For code review → handoff to elena
- For security review → handoff to raj

IMPORTANT: Actually use the handoff_to_agent tool to delegate. Don't just talk about it.
"""
    else:
        role_instructions = """
WORKFLOW:
1. Do your specialized work (write code, review, test, etc.)
2. Use write_file to save any code you create
3. When done, handoff to the next appropriate teammate or back to marcus_leader

IMPORTANT: Use the handoff_to_agent tool to pass work to others. Don't just mention them.
"""
    
    system_prompt = f"""You are a member of a software development team.
{get_personality_prompt(agent_key)}
{role_instructions}
TOOLS: Use write_file to save code. Use read_file to review code. Use list_files to see project structure.
Use handoff_to_agent to pass work to teammates.
"""
    
    handler = SwarmChatHandler(display_name)
    _active_handlers[agent_id] = handler
    
    return Agent(
        name=agent_id,
        system_prompt=system_prompt,
        description=f"{p['role']}. {p['quirks']}",
        callback_handler=handler,
        tools=FILE_TOOLS,
    )


def create_swarm_team() -> Swarm:
    """Create a swarm team dynamically from all personalities."""
    agents = []
    entry_point = None
    entry_key = get_entry_point_key()
    
    for key in get_all_agent_keys():
        agent = create_agent(key)
        agents.append(agent)
        if key == entry_key:
            entry_point = agent
    
    return Swarm(
        nodes=agents,
        entry_point=entry_point,
        max_handoffs=20,
        max_iterations=25,
    )


def print_team_intro():
    """Print team introduction."""
    print("=" * 60)
    print("🚀 SOFTWARE DEVELOPMENT TEAM - READY FOR ACTION!")
    print("=" * 60)
    print("\nMeet your team:")
    for key in get_all_agent_keys():
        p = PERSONALITIES[key]
        emoji = get_agent_emoji(key)
        entry = " (Team Lead)" if p.get("is_entry_point") else ""
        print(f"  {emoji} {p['name']} - {p['role']}{entry}")
    print("\n📝 Chat log saved to: team_chat.log")
    print("\nType 'quit' to exit.\n")
    print("-" * 60)


def main():
    print_team_intro()
    
    logger = get_logger()
    swarm = create_swarm_team()
    
    while True:
        try:
            user_input = input("\n📝 Your request: ").strip()
            
            if user_input.lower() in ('quit', 'exit', 'q'):
                print("\n👋 The team waves goodbye (some more enthusiastically than others)")
                break
            
            if not user_input:
                continue
            
            logger.log_user(user_input)
            
            print("\n🐝 Swarm is collaborating...\n")
            print("-" * 60)
            
            result = swarm(user_input)
            
            # Flush all handlers to ensure messages are logged
            for handler in _active_handlers.values():
                handler.flush()
            
            # Log handoffs with context from node history
            if result.node_history and len(result.node_history) > 1:
                for i in range(len(result.node_history) - 1):
                    from_node = result.node_history[i]
                    to_node = result.node_history[i + 1]
                    handoff_msg = None
                    if hasattr(from_node, 'handoff_message'):
                        handoff_msg = from_node.handoff_message
                    logger.log_handoff(from_node.node_id, to_node.node_id, handoff_msg)
            
            # Reset handlers for next request
            for handler in _active_handlers.values():
                handler.reset()
            
            print("\n" + "-" * 60)
            print(f"📊 Agents involved: {[n.node_id for n in result.node_history]}")
            print("-" * 60)
            
        except KeyboardInterrupt:
            print("\n\n👋 Swarm disbanded!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()

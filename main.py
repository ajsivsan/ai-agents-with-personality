"""
Software Development Team - Multi-Agent Swarm
Agents are dynamically created from personalities.py
"""

from strands import Agent
from strands.multiagent import Swarm
from strands.handlers.callback_handler import CallbackHandler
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


class SwarmChatHandler(CallbackHandler):
    """Callback handler for swarm agents."""
    
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.logger = get_logger()
        self.current_response = ""
    
    def on_message_start(self, **kwargs):
        self.current_response = ""
    
    def on_message_stop(self, **kwargs):
        if self.current_response.strip():
            self.logger.log_agent(self.agent_name, self.current_response)
        self.current_response = ""
    
    def on_text(self, text: str, **kwargs):
        self.current_response += text
        print(text, end="", flush=True)


def create_agent(agent_key: str) -> Agent:
    """Dynamically create an agent from personality definition."""
    p = PERSONALITIES[agent_key]
    name = p["name"].lower()
    role_short = agent_key.split("_")[-1] if "_" in agent_key else agent_key
    agent_id = f"{name}_{role_short}"
    display_name = get_agent_name(agent_key)
    
    system_prompt = f"""You are a member of a software development team.
{get_personality_prompt(agent_key)}

TOOLS: Use write_file to save code. Use read_file to review code. Use list_files to see project structure.
"""
    
    return Agent(
        name=agent_id,
        system_prompt=system_prompt,
        description=f"{p['role']}. {p['quirks']}",
        callback_handler=SwarmChatHandler(display_name),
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
        agents=agents,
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
            
            if result.node_history:
                agents_involved = [n.node_id for n in result.node_history]
                for i in range(len(agents_involved) - 1):
                    logger.log_handoff(agents_involved[i], agents_involved[i + 1])
            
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

"""Server entry point for the appointment reminder agent."""

from agent import Agent
from loguru import logger

from smallestai.atoms.agent.events import SDKEvent, SDKSystemUserJoinedEvent
from smallestai.atoms.agent.server import AtomsApp
from smallestai.atoms.agent.session import AgentSession


async def setup_session(session: AgentSession):
    """Configure assistant agent with tools."""
    assistant = Agent()
    session.add_node(assistant)
    await session.start()

    @session.on_event("on_event_received")
    async def on_event_received(_, event: SDKEvent):
        logger.info(f"Event received: {event.type}")

        if isinstance(event, SDKSystemUserJoinedEvent):
            await assistant.speak("Hello! This is a reminder from Dr. Smith's clinic about your appointment tomorrow at 3 PM. Can you confirm you'll attend?")

    await session.wait_until_complete()
    logger.success("Session complete")


if __name__ == "__main__":
    app = AtomsApp(setup_handler=setup_session)
    app.run()

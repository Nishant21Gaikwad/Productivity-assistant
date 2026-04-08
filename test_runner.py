from google.genai import types
import asyncio
from google.adk.runners import InMemoryRunner
from agents.coordinator import coordinator

async def test():
    runner = InMemoryRunner(agent=coordinator)
    msg = types.Content(parts=[types.Part(text="hii")], role="user")
    events = []
    
    await runner.session_service.create_session(app_name="default", user_id="test_user", session_id="test_id")
    
    try:
        async for evt in runner.run_async(user_id="test_user", session_id="test_id", new_message=msg):
            print(f"-- EVT TYPE: {type(evt)}")
            print(f"Author: {getattr(evt, 'author', None)} - Content: {getattr(evt, 'content', None)}")
            if hasattr(evt, "content") and evt.content and evt.content.parts:
                for p in evt.content.parts:
                    print(f"  Part: {p}")
            events.append(evt)
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"Exception: {e}")
    print(f"Total events: {len(events)}")

asyncio.run(test())

from backend.graph.graph import build_graph
from backend.graph.state import EventState


class Orchestrator:
    def __init__(self):
        self.graph = build_graph()
        self.sessions = {}

    def _load_state(self , user_id :str) -> EventState | None:
        return self.sessions.get(user_id)

    def _save_state(self, user_id:str, state:EventState):
        self.sessions[user_id] = state
    
    async def handle(self, user_id: str, message: str):
        state = self._load_state(user_id)
        if state is None:
            state = EventState()

        if state.awaiting_input:
            state.user_response = message

        result = await self.graph.ainvoke(state)

        # Convert dict → EventState
        updated_state = EventState(**result)

        self._save_state(user_id, updated_state)

        if updated_state.awaiting_input:
            return updated_state.prompt

        return "Workflow completed successfully."

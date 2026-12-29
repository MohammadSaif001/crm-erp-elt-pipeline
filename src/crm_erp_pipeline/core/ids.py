import uuid
from datetime import datetime, timezone


class RunIDGenerator:
    @staticmethod
    def stage_id(stage_name: str) -> str:
        time = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%SZ")
        uuid_str = uuid.uuid4().hex[:8]
        return f"{stage_name}_{time}_{uuid_str}"

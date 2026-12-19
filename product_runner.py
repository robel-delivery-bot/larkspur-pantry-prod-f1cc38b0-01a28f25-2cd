"""Standalone FastAPI entrypoint for a deployed product version."""
from __future__ import annotations

import json
import os
from pathlib import Path
import uvicorn

from app_shell import ProductContext, ProductRuntimeState, create_product_fastapi_app
import domain_engine


class HttpPlaceholderWorld:
    """Placeholder when product runs directly inside harness process."""
    async def call(self, tool_name: str, args: dict):
        raise RuntimeError(f"Direct HTTP world proxy not attached for {tool_name}")


def main() -> None:
    root = Path(__file__).parent
    mold = json.loads((root / "mold.json").read_text(encoding="utf-8"))
    schemas_file = root / "tool_schemas.json"
    tool_schemas = json.loads(schemas_file.read_text(encoding="utf-8")) if schemas_file.exists() else {}
    state_db = Path(os.environ.get("PRODUCT_STATE_DB", str(root / "product_state.db")))
    ctx = ProductContext(
        product_id=os.environ.get("PRODUCT_ID", mold.get("product_id", "product")),
        version=os.environ.get("PRODUCT_VERSION", mold.get("version", "1.0.0")),
        world=HttpPlaceholderWorld(),
        tool_schemas=tool_schemas,
        mold=mold,
        state=ProductRuntimeState(state_db),
    )
    app = create_product_fastapi_app(ctx, domain_engine)
    uvicorn.run(app, host="127.0.0.1", port=int(os.environ.get("PORT", "9001")))


if __name__ == "__main__":
    main()

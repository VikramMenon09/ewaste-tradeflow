"""Exercise the token lifecycle against the migrated CI test database."""

import os
import uuid

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.middleware.auth import get_current_user


@pytest.mark.skipif(os.getenv("TEST_EMBED_DATABASE") != "1", reason="requires a migrated test database")
def test_each_owner_manages_their_own_tokens():
    app = create_app()
    run = uuid.uuid4().hex
    owners = [f"fixture-{run}-a", f"fixture-{run}-b"]
    current = owners[0]
    app.dependency_overrides[get_current_user] = lambda: {"sub": current}

    with TestClient(app) as client:
        tokens = {}
        for current in owners:
            created = client.post("/api/v1/embed/tokens", json={"label": "fixture"})
            assert created.status_code == 201
            tokens[current] = created.json()["token"]

        for current in owners:
            listed = client.get("/api/v1/embed/tokens")
            assert listed.status_code == 200
            assert [item["token"] for item in listed.json()] == [tokens[current]]
            revoked = client.delete(f"/api/v1/embed/tokens/{tokens[current]}")
            assert revoked.status_code == 204
            assert client.get("/api/v1/embed/tokens").json() == []

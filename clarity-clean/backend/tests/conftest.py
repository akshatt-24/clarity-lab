import os
import tempfile

# Must be set before the app is imported.
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"
os.environ["AUTH_DISABLED"] = "true"
os.environ["CLERK_ISSUER"] = ""
os.environ["GROQ_API_KEY"] = ""
os.environ["GEMINI_API_KEY"] = ""

import pytest


@pytest.fixture(autouse=True)
def no_network_retrieval(monkeypatch):
    monkeypatch.setattr(
        "backend.app.services.report_explanation_service.retrieve_context", lambda q: []
    )

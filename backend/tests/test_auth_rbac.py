import os
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import Mock, patch
from uuid import UUID, uuid4

os.environ.setdefault("GROQ_API_KEY", "test-key-not-used")
os.environ.setdefault("DATABASE_URL", "postgresql://test:test@localhost/test")
os.environ.setdefault(
    "JWT_SECRET_KEY",
    "unit-test-secret-key-that-is-at-least-thirty-two-characters",
)

from fastapi import HTTPException
from fastapi.testclient import TestClient
from pydantic import ValidationError
from fastapi.security import HTTPAuthorizationCredentials

from main import app
from flow1_ingestion.upload_circular import routes as circular_routes
from flow2_eligibility.synthesis_and_stream import routes as eligibility_routes
from flow2_eligibility.synthesis_and_stream import service as eligibility_service
from shared.auth import repository as auth_repository
from shared.auth.dependencies import get_current_user, require_admin
from shared.auth.schemas import AuthenticatedUser, RegisterRequest
from shared.auth.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    new_session_id,
    verify_password,
)


def make_user(role: str) -> AuthenticatedUser:
    return AuthenticatedUser(
        id=1,
        email="test@example.com",
        role=role,
        created_at=datetime.now(timezone.utc),
        session_id=uuid4().hex,
    )


class AuthSecurityTests(unittest.TestCase):
    def test_custom_business_profile_can_be_used_without_udyam_number(self) -> None:
        from flow2_eligibility.synthesis_and_stream.schemas import (
            EligibilityCheckRequest,
        )

        request = EligibilityCheckRequest.model_validate(
            {
                "business_profile": {
                    "business_name": "Example Workshop",
                    "enterprise_category": "Micro",
                    "sector": "Manufacturing",
                    "state": "Jharkhand",
                },
                "question": "What credit support could fit?",
            }
        )

        assert request.business_profile is not None
        self.assertIsNone(request.udyam_number)
        self.assertIsNone(request.business_profile.udyam_number)
        self.assertIsNone(request.business_profile.annual_turnover_inr)

    def test_eligibility_request_requires_one_business_source(self) -> None:
        from flow2_eligibility.synthesis_and_stream.schemas import (
            EligibilityCheckRequest,
        )

        with self.assertRaises(ValidationError):
            EligibilityCheckRequest(question="What support could fit?")

    def test_password_hash_verifies_only_matching_password(self) -> None:
        encoded = hash_password("correct horse battery staple")

        self.assertTrue(verify_password("correct horse battery staple", encoded))
        self.assertFalse(verify_password("incorrect password", encoded))
        self.assertFalse(verify_password("anything", "invalid-hash"))

    def test_jwt_is_signed_and_contains_server_session_identity(self) -> None:
        session_id = new_session_id()
        token, _ = create_access_token(user_id=12, session_id=session_id)

        self.assertEqual(decode_access_token(token), (12, session_id))
        self.assertIsNone(decode_access_token(f"{token}tampered"))

    def test_registration_cannot_select_an_admin_role(self) -> None:
        with self.assertRaises(ValidationError):
            RegisterRequest(
                email="new-user@example.com",
                password="a-strong-password",
                role="admin",
            )

    def test_request_actor_cannot_override_audit_identity(self) -> None:
        from flow2_eligibility.synthesis_and_stream.schemas import (
            EligibilityCheckRequest,
        )

        with self.assertRaises(ValidationError):
            EligibilityCheckRequest(
                udyam_number="UDYAM-TEST-12345",
                question="Check eligibility",
                actor_id="admin@example.com",
            )

    def test_regular_user_is_denied_admin_dependency(self) -> None:
        with self.assertRaises(HTTPException) as raised:
            require_admin(make_user("user"))

        self.assertEqual(raised.exception.status_code, 403)

    def test_current_user_requires_a_live_server_session(self) -> None:
        session_id = new_session_id()
        token, _ = create_access_token(user_id=1, session_id=session_id)
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials=token,
        )
        session_user = {
            "id": 1,
            "email": "test@example.com",
            "role": "user",
            "created_at": datetime.now(timezone.utc),
            "session_id": UUID(hex=session_id),
        }

        with patch.object(
            auth_repository,
            "find_user_for_session",
            return_value=session_user,
        ):
            authenticated = get_current_user(credentials)
        self.assertEqual(authenticated.session_id, session_id)

        with patch.object(
            auth_repository,
            "find_user_for_session",
            return_value=None,
        ):
            with self.assertRaises(HTTPException) as raised:
                get_current_user(credentials)
        self.assertEqual(raised.exception.status_code, 401)


class ProtectedRouteTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)
        app.dependency_overrides.clear()

    def tearDown(self) -> None:
        app.dependency_overrides.clear()

    def test_circular_management_requires_authentication(self) -> None:
        response = self.client.get("/api/circulars")

        self.assertEqual(response.status_code, 401)

    def test_registration_rejects_client_selected_admin_role(self) -> None:
        response = self.client.post(
            "/api/auth/register",
            json={
                "email": "new-user@example.com",
                "password": "a-strong-password",
                "role": "admin",
            },
        )

        self.assertEqual(response.status_code, 422)

    def test_google_login_endpoint_is_removed(self) -> None:
        response = self.client.post("/api/auth/google", json={})

        self.assertEqual(response.status_code, 404)

    def test_user_cannot_access_admin_circular_management(self) -> None:
        app.dependency_overrides[get_current_user] = lambda: make_user("user")
        response = self.client.get("/api/circulars")

        self.assertEqual(response.status_code, 403)

    def test_admin_can_access_circular_management(self) -> None:
        app.dependency_overrides[get_current_user] = lambda: make_user("admin")
        with patch.object(circular_routes, "list_circulars_for_admin", return_value=[]):
            response = self.client.get("/api/circulars")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_eligibility_lookup_requires_authentication(self) -> None:
        response = self.client.get("/api/eligibility/businesses")

        self.assertEqual(response.status_code, 401)

    def test_authenticated_user_can_load_eligibility_profiles(self) -> None:
        app.dependency_overrides[get_current_user] = lambda: make_user("user")
        response = self.client.get("/api/eligibility/businesses")

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["items"])

    def test_user_eligibility_audit_uses_authenticated_email(self) -> None:
        app.dependency_overrides[get_current_user] = lambda: make_user("user")
        payload = {
            "udyam_number": "UDYAM-TEST-12345",
            "question": "Check eligibility",
        }
        with patch.object(
            eligibility_routes,
            "stream_eligibility_assessment",
            return_value=iter(["event: done\\ndata: {}\\n\\n"]),
        ) as assessment:
            response = self.client.post("/api/eligibility/stream", json=payload)

        self.assertEqual(response.status_code, 200)
        assessment.assert_called_once()
        self.assertEqual(assessment.call_args.kwargs["actor_id"], "test@example.com")


class CustomBusinessAssessmentTests(unittest.TestCase):
    def test_custom_profile_is_assessed_without_registry_lookup(self) -> None:
        from flow2_eligibility.synthesis_and_stream.schemas import (
            EligibilityCheckRequest,
        )

        request = EligibilityCheckRequest.model_validate(
            {
                "business_profile": {
                    "business_name": "Example Workshop",
                    "enterprise_category": "Micro",
                    "sector": "Manufacturing",
                    "state": "Jharkhand",
                    "employee_count": 8,
                },
                "question": "What credit support could fit?",
            }
        )
        groq_client = Mock()
        groq_client.chat.completions.create.return_value = [
            SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        delta=SimpleNamespace(content="## Assessment\nMore details needed.")
                    )
                ]
            )
        ]

        with (
            patch.object(eligibility_service, "mcp_get_udyam_profile") as lookup,
            patch.object(eligibility_service, "hybrid_retrieve_clauses", return_value=[]),
            patch.object(eligibility_service, "get_groq_client", return_value=groq_client),
            patch.object(
                eligibility_service,
                "record_audit_event",
                return_value={"id": 1},
            ),
        ):
            events = list(
                eligibility_service.stream_eligibility_assessment(
                    request,
                    actor_id="test@example.com",
                )
            )

        lookup.assert_not_called()
        self.assertIn("event: business_profile", events[0])
        self.assertTrue(any("event: token" in event for event in events))
        self.assertIn("event: done", events[-1])


if __name__ == "__main__":
    unittest.main()

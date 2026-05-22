import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from datetime import datetime, timezone
from backend.services.scan import run_scan

@pytest.mark.asyncio
async def test_run_scan_pipeline_success():
    # Setup
    user_id = "test_user"
    account_id = "test_account"

    mock_account = {
        "account_id": account_id,
        "gmail_email": "test@test.com",
        "label_prefix": "Scout",
        "gmail_token_encrypted": "fake_token"
    }

    mock_email = {
        "id": "123",
        "thread_id": "th1",
        "subject": "Urgent Meeting",
        "sender_name": "Boss",
        "sender_email": "boss@co.com",
        "received_at": datetime.now(timezone.utc),
        "snippet": "Meeting now",
        "is_read": False,
        "body_preview": "Body"
    }

    # Mock everything directly
    with patch("backend.services.scan.account_ref") as mock_acc_ref, \
         patch("backend.services.scan.email_ref") as mock_email_ref, \
         patch("backend.services.scan.log_ref") as mock_log_ref, \
         patch("backend.services.scan.user_ref") as mock_user_ref, \
         patch("backend.services.scan.gmail_service") as mock_gmail, \
         patch("backend.services.scan.classifier") as mock_classifier, \
         patch("backend.services.scan.rules_engine") as mock_rules, \
         patch("backend.services.scan.alerter") as mock_alerter:

        # Firestore helpers return MagicMocks (the references)
        ref_acc = MagicMock()
        mock_acc_ref.return_value = ref_acc

        ref_email = MagicMock()
        mock_email_ref.return_value = ref_email

        ref_log = MagicMock()
        mock_log_ref.return_value = ref_log

        ref_user = MagicMock()
        mock_user_ref.return_value = ref_user

        # Async methods on references
        doc_acc = MagicMock() # Use MagicMock here
        doc_acc.exists = True
        doc_acc.to_dict.return_value = mock_account
        ref_acc.get = AsyncMock(return_value=doc_acc)
        ref_acc.update = AsyncMock()

        doc_email = MagicMock() # Use MagicMock here
        doc_email.exists = False
        ref_email.get = AsyncMock(return_value=doc_email)
        ref_email.set = AsyncMock()
        ref_email.update = AsyncMock()

        ref_log.set = AsyncMock()
        ref_log.update = AsyncMock()

        # Settings chain: user_ref().collection().document().get()
        doc_settings = MagicMock()
        doc_settings.to_dict.return_value = {
            "alerts_enabled": True,
            "alert_threshold": 80,
            "telegram_token_encrypted": "fake_tg",
            "telegram_chat_id": "fake_chat"
        }
        ref_user.collection.return_value.document.return_value.get = AsyncMock(return_value=doc_settings)

        # Rules stream
        async def mock_stream():
            if False: yield None
        ref_acc.collection.return_value.where.return_value.order_by.return_value.stream.return_value = mock_stream()

        # Services
        mock_gmail.fetch_recent_emails = AsyncMock(return_value=[mock_email])
        mock_gmail.apply_label = AsyncMock(return_value=True)

        mock_classifier.classify_emails = AsyncMock(return_value=[{
            "id": "123",
            "category": "urgent",
            "priority": 90,
            "tags": ["urgent"],
            "reasoning": "AI says so"
        }])

        mock_rules.apply.side_effect = lambda rules, raw, classification: classification

        mock_alerter.send_alert = AsyncMock(return_value=True)

        # Execute
        await run_scan(user_id, account_id, "manual")

        # Verify
        assert ref_email.set.called
        assert mock_alerter.send_alert.called
        assert ref_log.update.called

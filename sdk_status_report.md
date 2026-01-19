# SDK Functionality Status Report

Based on testing performed on **January 9, 2026**.

## ✅ Validated & Working

| Feature | Status | details |
| :--- | :--- | :--- |
| **Outbound Calls** | **Working** | `client.start_outbound_call()` successfully initiates calls. Conversation IDs are returned correctly. |
| **Campaign Retrieval** | **Working** | `client.get_campaigns()` connects to the API and retrieves campaign lists. |
| **Call Logs (REST)** | **Working** | Fetching call logs via direct REST API (`requests.get`) works perfectly, providing full duration, cost, and event data. |
| **Agent Creation** | **Working** | `client.create_agent()` works (verified in previous tests). |
| **Knowledge Base (API)** | **Working** | KB creation and PDF upload via SDK methods works (verified in `test_kb_docs.py`). |

## ⚠️ Partially Working / Workarounds Required

| Feature | Issue | Root Cause | Workaround |
| :--- | :--- | :--- | :--- |
| **Call Logs (SDK)** | **Fails** | **Enum Validation Error**.<br>API returns `model: "waves_lightning_v2"`, but SDK Pydantic model only accepts `['waves', 'waves_lightning_large', ...]`. | Use **REST API** fallback (implemented in `features_test.py`). |
| **Campaign Creation** | **Blocked** | **Missing Audience API**.<br>Campaigns require an `audienceId`. The SDK (`smallestai.atoms`) has no `AudiencesApi` exposed or generated, making it impossible to create contact lists via SDK. | Create audiences via **Dashboard** or raw REST calls, then use ID in SDK. |
| **Delete Agent** | **Fails** | **404 Error**.<br>`client.delete_agent()` often returns 404 even if agent exists. | Ignore error or use Dashboard. |

## ❌ Not Supported / Hidden

| Feature | Issue | Status |
| :--- | :--- | :--- |
| **SDK Agent + KB** | **Manual Only** | **No Native Integration**.<br>Local SDK agents (`OutputAgentNode`) do *not* automatically query the KB. You must manually fetch RAG items and inject them into the prompt. | **Hidden from Docs** per request. |
| **Text Upload to KB** | **Fails** | **404 Not Found**.<br>The `upload-text` API endpoint is broken or deprecated. | Removed from examples. |

## Recommended Next Steps

1.  **For Logs:** Stick to the REST API wrapper pattern demonstrated in `features_test.py`.
2.  **For Campaigns:** Use the Dashboard to manage Audiences, then use SDK to trigger Campaigns.
3.  **For KB:** Use Platform Agents for automatic KB integration, or manually handle RAG for local agents.

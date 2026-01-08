"""
Test: ALL Knowledge Base Functions
"""

import os
import sys
from dotenv import load_dotenv
load_dotenv()

api_key = os.getenv("SMALLEST_API_KEY")
if not api_key:
    print("ERROR: SMALLEST_API_KEY not found")
    sys.exit(1)

from smallestai.atoms import AtomsClient
from smallestai.atoms.models import KnowledgebasePostRequest

print("=" * 60)
print("TEST: ALL Knowledge Base Functions")
print("=" * 60)

client = AtomsClient()
results = []

def test_endpoint(name, func):
    try:
        result = func()
        results.append((name, "✅ WORKS", type(result).__name__))
        return result
    except Exception as e:
        error = str(e)
        if "Cannot POST" in error or "Cannot GET" in error or "Cannot DELETE" in error:
            results.append((name, "❌ 404 - NOT DEPLOYED", ""))
        elif "400" in error:
            results.append((name, "✅ WORKS (400 validation)", ""))
        elif "404" in error:
            results.append((name, "✅ WORKS (not found)", ""))
        elif "500" in error:
            results.append((name, "⚠ 500 SERVER ERROR", ""))
        else:
            results.append((name, f"⚠ {str(e)[:40]}", ""))
        return None

# 1. List KBs
print("\n1. get_knowledge_bases...")
kbs_result = test_endpoint("get_knowledge_bases", lambda: client.get_knowledge_bases())

# 2. Create KB
print("2. create_knowledge_base...")
kb_id = None
def create_kb():
    global kb_id
    response = client.create_knowledge_base(
        knowledgebase_post_request=KnowledgebasePostRequest(
            name="SDK Test KB - Auto Delete",
            description="Testing"
        )
    )
    if hasattr(response, 'data'):
        kb_id = response.data.id if hasattr(response.data, 'id') else response.data
    else:
        kb_id = response
    return response
test_endpoint("create_knowledge_base", create_kb)

# 3. Get KB by ID
print("3. get_knowledge_base_by_id...")
if kb_id:
    test_endpoint("get_knowledge_base_by_id", lambda: client.get_knowledge_base_by_id(id=kb_id))
else:
    test_endpoint("get_knowledge_base_by_id", lambda: client.get_knowledge_base_by_id(id="fake"))

# 4. Upload text
print("4. upload_text_to_knowledge_base...")
test_endpoint("upload_text_to_knowledge_base", lambda: client.upload_text_to_knowledge_base(
    id=kb_id or "fake",
    knowledgebase_id_items_upload_text_post_request={"title": "Test", "content": "Test content"}
))

# 5. Upload media
print("5. upload_media_to_knowledge_base...")
test_endpoint("upload_media_to_knowledge_base", lambda: client.upload_media_to_knowledge_base(
    id=kb_id or "fake",
    media=("test.txt", b"test content")
))

# 6. Get KB items
print("6. get_knowledge_base_items...")
test_endpoint("get_knowledge_base_items", lambda: client.get_knowledge_base_items(id=kb_id or "fake"))

# 7. Delete KB item
print("7. delete_knowledge_base_item...")
test_endpoint("delete_knowledge_base_item", lambda: client.delete_knowledge_base_item(
    knowledge_base_id=kb_id or "fake",
    knowledge_base_item_id="fake-item"
))

# 8. Delete KB
print("8. delete_knowledge_base...")
if kb_id:
    test_endpoint("delete_knowledge_base", lambda: client.delete_knowledge_base(id=kb_id))
else:
    test_endpoint("delete_knowledge_base", lambda: client.delete_knowledge_base(id="fake"))

# Summary
print("\n" + "=" * 60)
print("KNOWLEDGE BASE RESULTS")
print("=" * 60)
working = 0
missing = 0
for name, status, note in results:
    print(f"  {status[:25]:25} {name}")
    if "WORKS" in status:
        working += 1
    if "404" in status:
        missing += 1

print(f"\n  Working: {working}/{len(results)}")
print(f"  Missing (404): {missing}/{len(results)}")

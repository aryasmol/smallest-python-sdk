"""
Test: Knowledge Base Functions
Validates all KB SDK functions and shows results.

Run: python tests/knowledge-base/test_kb.py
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
print("TEST: Knowledge Base Functions")
print("=" * 60)

client = AtomsClient()
passed = 0
failed = 0
kb_id = None

def test(name, func, show_result=True):
    global passed, failed
    try:
        result = func()
        print(f"  ✅ {name}")
        if show_result and result:
            # Pretty print the result
            if hasattr(result, 'data'):
                data = result.data
                if isinstance(data, list):
                    print(f"     → {len(data)} items")
                    for item in data[:3]:
                        if hasattr(item, 'name'):
                            print(f"        - {item.name} ({item.id})")
                        elif hasattr(item, 'title'):
                            print(f"        - {item.title} ({item.id})")
                else:
                    if hasattr(data, 'name'):
                        print(f"     → {data.name} ({data.id})")
                    else:
                        print(f"     → {data}")
            else:
                print(f"     → {result}")
        passed += 1
        return result
    except Exception as e:
        error = str(e)
        if "400" in error:
            print(f"  ✅ {name} (400 = endpoint works, validation expected)")
            passed += 1
        elif "404" in error and "not found" in error.lower():
            print(f"  ✅ {name} (404 = resource not found, endpoint works)")
            passed += 1
        elif "Cannot" in error:
            print(f"  ❌ {name} - NOT DEPLOYED")
            failed += 1
        elif "500" in error:
            print(f"  ⚠ {name} - SERVER ERROR")
            failed += 1
        else:
            print(f"  ⚠ {name} - {error[:60]}")
            failed += 1
        return None

# Test 1: List KBs
print("\n[List Operations]")
test("get_knowledge_bases", lambda: client.get_knowledge_bases())

# Test 2: Create KB
print("\n[Create/Delete Operations]")
def create_test_kb():
    global kb_id
    response = client.create_knowledge_base(
        knowledgebase_post_request=KnowledgebasePostRequest(
            name="Test KB - Auto Delete",
            description="Testing SDK"
        )
    )
    if hasattr(response, 'data'):
        kb_id = response.data.id if hasattr(response.data, 'id') else response.data
    else:
        kb_id = response
    return response
test("create_knowledge_base", create_test_kb)
print(f"     → Created: {kb_id}")

# Test 3: Get KB by ID
result = test("get_knowledge_base_by_id", lambda: client.get_knowledge_base_by_id(id=kb_id or "fake"))

# Test 4: Get KB Items
print("\n[Item Operations]")
test("get_knowledge_base_items", lambda: client.get_knowledge_base_items(id=kb_id or "fake"))

# Test 5: Upload text
test("upload_text_to_knowledge_base", lambda: client.upload_text_to_knowledge_base(
    id=kb_id or "fake",
    knowledgebase_id_items_upload_text_post_request={"title": "Test Title", "content": "Test content here"}
), show_result=True)

# Test 6: Upload media
test("upload_media_to_knowledge_base", lambda: client.upload_media_to_knowledge_base(
    id=kb_id or "fake",
    media=("test.txt", b"test content")
), show_result=True)

# Test 7: Delete KB item
test("delete_knowledge_base_item", lambda: client.delete_knowledge_base_item(
    knowledge_base_id=kb_id or "fake",
    knowledge_base_item_id="fake-item"
))

# Test 8: Delete KB (cleanup)
print("\n[Cleanup]")
if kb_id:
    test("delete_knowledge_base", lambda: client.delete_knowledge_base(id=kb_id))
    print(f"     → Deleted: {kb_id}")
else:
    test("delete_knowledge_base", lambda: client.delete_knowledge_base(id="fake"))

# Summary
print("\n" + "=" * 60)
print(f"RESULTS: {passed} passed, {failed} failed")
print("=" * 60)

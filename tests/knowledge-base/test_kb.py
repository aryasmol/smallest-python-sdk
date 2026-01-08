"""
Test: Knowledge Base Operations
Validates all KB functions from kb_examples.py work correctly.

Run: python tests/knowledge-base/test_kb.py

This test:
1. Creates a KB
2. Uploads text content
3. Lists items
4. Verifies content exists
5. Cleans up (deletes KB)
"""

import os
import sys
from pathlib import Path

# Add SDK to path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'smallest-python-sdk-feat-agent-sdk copy'))

from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[2] / '.env')

# Check for API key
api_key = os.getenv("SMALLEST_API_KEY")
if not api_key:
    print("ERROR: SMALLEST_API_KEY not found in environment")
    print("Set it in your .env file or export it:")
    print("  export SMALLEST_API_KEY=your_api_key")
    sys.exit(1)

from smallestai.atoms import AtomsClient
from smallestai.atoms.models import KnowledgebasePostRequest

print("=" * 60)
print("TEST: Knowledge Base Operations")
print("=" * 60)

client = AtomsClient()
kb_id = None
test_passed = True

try:
    # Test 1: Create KB
    print("\n1. Creating Knowledge Base...")
    response = client.create_knowledge_base(
        knowledgebase_post_request=KnowledgebasePostRequest(
            name="Test KB - Auto Delete",
            description="Created by test_kb.py - will be deleted"
        )
    )
    kb_id = response.data.id
    print(f"   ✓ Created KB: {kb_id}")

    # Test 2: List KBs (verify it appears)
    print("\n2. Listing Knowledge Bases...")
    kbs = client.get_knowledge_bases()
    found = any(kb.id == kb_id for kb in kbs.data)
    if found:
        print(f"   ✓ Found {len(kbs.data)} KBs, including our test KB")
    else:
        print("   ✗ Test KB not found in list")
        test_passed = False

    # Test 3: Upload text content
    print("\n3. Uploading text content...")
    client.upload_text_to_knowledge_base(
        id=kb_id,
        knowledgebase_id_items_upload_text_post_request={
            "title": "Test Item",
            "content": "This is test content. The secret code is BANANA42."
        }
    )
    print("   ✓ Uploaded text content")

    # Test 4: List items
    print("\n4. Listing KB items...")
    items = client.get_knowledge_base_items(id=kb_id)
    if items.data:
        print(f"   ✓ Found {len(items.data)} item(s):")
        for item in items.data:
            print(f"      - {item.title} ({item.id})")
    else:
        print("   ✗ No items found")
        test_passed = False

    # Test 5: Bulk upload
    print("\n5. Bulk upload (3 items)...")
    bulk_items = [
        {"title": "Business Hours", "content": "Monday-Friday 9am-6pm EST"},
        {"title": "Contact Phone", "content": "Call us at 1-800-EXAMPLE"},
        {"title": "Return Policy", "content": "30-day returns with receipt"},
    ]
    for item in bulk_items:
        client.upload_text_to_knowledge_base(
            id=kb_id,
            knowledgebase_id_items_upload_text_post_request=item
        )
    print("   ✓ Uploaded 3 items")

    # Verify total
    items_after = client.get_knowledge_base_items(id=kb_id)
    print(f"   ✓ Total items now: {len(items_after.data)}")

except Exception as e:
    print(f"\n   ✗ ERROR: {e}")
    test_passed = False

finally:
    # Cleanup: Delete KB
    if kb_id:
        print(f"\n6. Cleaning up (deleting KB {kb_id})...")
        try:
            client.delete_knowledge_base(id=kb_id)
            print("   ✓ Deleted test KB")
        except Exception as e:
            print(f"   ✗ Failed to delete: {e}")

print("\n" + "=" * 60)
if test_passed:
    print("✓ ALL TESTS PASSED")
else:
    print("✗ SOME TESTS FAILED")
print("=" * 60)

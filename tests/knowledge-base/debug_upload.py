"""
Debug: KB Upload Functions
Let's see exactly what's happening with upload errors.
"""

import os
from dotenv import load_dotenv
load_dotenv()

from smallestai.atoms import AtomsClient
from smallestai.atoms.models import KnowledgebasePostRequest

print("=" * 60)
print("DEBUG: KB Upload Functions")
print("=" * 60)

client = AtomsClient()

# Create a KB
print("\n1. Creating test KB...")
response = client.create_knowledge_base(
    knowledgebase_post_request=KnowledgebasePostRequest(
        name="Debug Test KB",
        description="Testing"
    )
)
if hasattr(response, 'data'):
    kb_id = response.data.id if hasattr(response.data, 'id') else response.data
else:
    kb_id = response
print(f"   Created: {kb_id}")

# Try text upload and show full error
print("\n2. Trying upload_text_to_knowledge_base...")
try:
    result = client.upload_text_to_knowledge_base(
        id=kb_id,
        knowledgebase_id_items_upload_text_post_request={
            "title": "Test Title",
            "content": "Test content here"
        }
    )
    print(f"   SUCCESS: {result}")
except Exception as e:
    print(f"   FULL ERROR: {e}")

# Try media upload and show full error
print("\n3. Trying upload_media_to_knowledge_base...")
try:
    result = client.upload_media_to_knowledge_base(
        id=kb_id,
        media=("test.txt", b"Test file content")
    )
    print(f"   SUCCESS: {result}")
except Exception as e:
    print(f"   FULL ERROR: {e}")

# Check items
print("\n4. Checking items...")
items = client.get_knowledge_base_items(id=kb_id)
print(f"   Items: {len(items.data)}")

# Cleanup
print("\n5. Deleting KB...")
client.delete_knowledge_base(id=kb_id)
print("   Done")

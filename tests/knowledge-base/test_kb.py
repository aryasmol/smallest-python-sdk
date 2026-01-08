"""
Test: Knowledge Base Operations
Documentation: dev/build/knowledge-base/

This test validates Knowledge Base SDK operations:
- Create knowledge base
- List knowledge bases
- Get knowledge base by ID
- Upload text content
- Get agent's default KB
- Delete knowledge base (commented out)

Run: python tests/knowledge-base/test_kb.py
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

print("=" * 60)
print("TEST: Knowledge Base Operations")
print("=" * 60)

# =============================================================================
# FROM: creating.mdx lines 11-27
# SECTION: "Creating a Knowledge Base"
# =============================================================================
from smallestai.atoms import AtomsClient
from smallestai.atoms.models import KnowledgebasePostRequest

client = AtomsClient()

print("\n1. Creating a Knowledge Base...")
try:
    response = client.create_knowledge_base(
        knowledgebase_post_request=KnowledgebasePostRequest(
            name="Test KB from Docs",
            description="Testing KB creation from documentation"
        )
    )
    kb_id = response.data.id
    print(f"   ✓ Created KB: {kb_id}")
except Exception as e:
    print(f"   ✗ Failed: {e}")
    kb_id = None
# =============================================================================
# END: creating.mdx Creating a Knowledge Base
# =============================================================================


# =============================================================================
# FROM: creating.mdx lines 38-44
# SECTION: "Listing Knowledge Bases"
# =============================================================================
print("\n2. Listing Knowledge Bases...")
try:
    kbs = client.get_knowledge_bases()
    print(f"   ✓ Found {len(kbs.data)} knowledge bases:")
    for kb in kbs.data[:5]:  # Show first 5
        print(f"      - {kb.name} ({kb.id})")
except Exception as e:
    print(f"   ✗ Failed: {e}")
# =============================================================================
# END: creating.mdx Listing Knowledge Bases
# =============================================================================


# =============================================================================
# FROM: creating.mdx lines 48-55
# SECTION: "Getting a Specific KB"
# =============================================================================
if kb_id:
    print(f"\n3. Getting KB by ID: {kb_id}...")
    try:
        kb = client.get_knowledge_base_by_id(id=kb_id)
        print(f"   ✓ Name: {kb.data.name}")
        print(f"   ✓ Description: {kb.data.description}")
    except Exception as e:
        print(f"   ✗ Failed: {e}")
# =============================================================================
# END: creating.mdx Getting a Specific KB
# =============================================================================


# =============================================================================
# FROM: overview.mdx lines 57-64, managing-documents.mdx lines 18-31
# SECTION: "Upload text content"
# =============================================================================
if kb_id:
    print(f"\n4. Uploading text content to KB...")
    try:
        client.upload_text_to_knowledge_base(
            id=kb_id,
            knowledgebase_id_items_upload_text_post_request={
                "title": "Return Policy",
                "content": "Items can be returned within 30 days of purchase. "
                           "Original receipt required. Refunds processed in 5-7 business days."
            }
        )
        print("   ✓ Uploaded text content successfully")
    except Exception as e:
        print(f"   ✗ Failed: {e}")
# =============================================================================
# END: Upload text content
# =============================================================================


# =============================================================================
# FROM: creating.mdx lines 72-78
# SECTION: "Agent's Global Knowledge Base"
# =============================================================================
print("\n5. Getting agent's default KB...")
try:
    # This requires an agent ID - skip if no agents
    agents_response = client.get_agents()
    if agents_response.data:
        agent = agents_response.data[0]
        print(f"   ✓ Agent: {agent.name} ({agent.id})")
        if hasattr(agent, 'global_knowledge_base_id') and agent.global_knowledge_base_id:
            print(f"   ✓ Default KB: {agent.global_knowledge_base_id}")
        else:
            print("   ⚠ No global_knowledge_base_id on agent")
    else:
        print("   ⚠ No agents found")
except Exception as e:
    print(f"   ✗ Failed: {e}")
# =============================================================================
# END: creating.mdx Agent's Global Knowledge Base
# =============================================================================


# =============================================================================
# FROM: creating.mdx lines 63-66
# SECTION: "Deleting a Knowledge Base"
# =============================================================================
if kb_id:
    print(f"\n6. Deleting test KB ({kb_id})...")
    try:
        client.delete_knowledge_base(id=kb_id)
        print("   ✓ Deleted KB successfully")
    except Exception as e:
        print(f"   ✗ Failed: {e}")
# =============================================================================
# END: creating.mdx Deleting a Knowledge Base
# =============================================================================


print("\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)

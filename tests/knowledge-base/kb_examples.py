"""
Knowledge Base Examples
Documentation: dev/build/knowledge-base/

This file contains all KB code examples from the documentation.
Use this as reference or upload as an example.

Code source mapping:
- Lines 17-35:  overview.mdx lines 53-70 "Quick Example"
- Lines 41-53:  usage.mdx lines 13-28 "Creating a Knowledge Base"
- Lines 59-67:  usage.mdx lines 35-40 "Listing Knowledge Bases"
- Lines 73-79:  usage.mdx lines 48-51 "Agent's Default KB"
- Lines 85-97:  usage.mdx lines 62-62 "Text Content"
- Lines 103-111: usage.mdx lines 76-77 "Media Files"
- Lines 117-128: usage.mdx lines 99-99 "Bulk Upload"
- Lines 134-141: usage.mdx lines 112 "List Items"
- Lines 147-150: usage.mdx lines 121 "Delete KB"
- Lines 156-161: usage.mdx lines 131-127 "Delete Item"
"""

from smallestai.atoms import AtomsClient
from smallestai.atoms.models import KnowledgebasePostRequest


# =============================================================================
# FROM: overview.mdx lines 53-70
# SECTION: Quick Example
# =============================================================================
def quick_example(client: AtomsClient, agent_id: str):
    """Quick example from the overview page."""
    # Get your agent's knowledge base
    agent = client.get_agent_by_id(id=agent_id).data
    kb_id = agent.global_knowledge_base_id

    # Add content
    client.upload_text_to_knowledge_base(
        id=kb_id,
        knowledgebase_id_items_upload_text_post_request={
            "title": "Return Policy",
            "content": "Items can be returned within 30 days of purchase. "
                       "Original receipt required. Refunds processed in 5-7 business days."
        }
    )


# =============================================================================
# FROM: usage.mdx lines 13-28
# SECTION: Creating a Knowledge Base
# =============================================================================
def create_knowledge_base(client: AtomsClient) -> str:
    """Create a new knowledge base."""
    response = client.create_knowledge_base(
        knowledgebase_post_request=KnowledgebasePostRequest(
            name="Product Support KB",
            description="FAQs and troubleshooting for our products"
        )
    )
    
    kb_id = response.data.id
    print(f"Created KB: {kb_id}")
    return kb_id


# =============================================================================
# FROM: usage.mdx lines 35-40
# SECTION: Listing Knowledge Bases
# =============================================================================
def list_knowledge_bases(client: AtomsClient):
    """List all knowledge bases."""
    kbs = client.get_knowledge_bases()

    for kb in kbs.data:
        print(f"{kb.name} ({kb.id})")


# =============================================================================
# FROM: usage.mdx lines 48-51
# SECTION: Agent's Default KB
# =============================================================================
def get_agent_default_kb(client: AtomsClient, agent_id: str) -> str:
    """Get an agent's default knowledge base ID."""
    agent = client.get_agent_by_id(id=agent_id).data
    default_kb = agent.global_knowledge_base_id
    return default_kb


# =============================================================================
# FROM: usage.mdx lines 62-62
# SECTION: Text Content
# =============================================================================
def upload_text_content(client: AtomsClient, kb_id: str):
    """Upload text content to a knowledge base."""
    client.upload_text_to_knowledge_base(
        id=kb_id,
        knowledgebase_id_items_upload_text_post_request={
            "title": "Return Policy",
            "content": "Items can be returned within 30 days of purchase. "
                       "Original receipt required. Refunds in 5-7 business days."
        }
    )


# =============================================================================
# FROM: usage.mdx lines 76-77
# SECTION: Media Files
# =============================================================================
def upload_media_file(client: AtomsClient, kb_id: str, file_path: str):
    """Upload a media file to a knowledge base."""
    with open(file_path, "rb") as f:
        client.upload_media_to_knowledge_base(
            id=kb_id,
            media=(file_path, f.read())
        )


# =============================================================================
# FROM: usage.mdx lines 99-99
# SECTION: Bulk Upload
# =============================================================================
def bulk_upload(client: AtomsClient, kb_id: str):
    """Upload multiple items to a knowledge base."""
    items = [
        {"title": "Business Hours", "content": "Monday-Friday 9am-6pm EST"},
        {"title": "Contact Phone", "content": "Call us at 1-800-EXAMPLE"},
        {"title": "Return Policy", "content": "30-day returns with receipt"},
    ]

    for item in items:
        client.upload_text_to_knowledge_base(
            id=kb_id,
            knowledgebase_id_items_upload_text_post_request=item
        )


# =============================================================================
# FROM: usage.mdx lines 112
# SECTION: List Items
# =============================================================================
def list_items(client: AtomsClient, kb_id: str):
    """List all items in a knowledge base."""
    items = client.get_knowledge_base_items(id=kb_id)

    for item in items.data:
        print(f"- {item.title} ({item.id})")


# =============================================================================
# FROM: usage.mdx lines 121
# SECTION: Delete KB
# =============================================================================
def delete_knowledge_base(client: AtomsClient, kb_id: str):
    """Delete an entire knowledge base."""
    client.delete_knowledge_base(id=kb_id)


# =============================================================================
# FROM: usage.mdx lines 131-127
# SECTION: Delete Item
# =============================================================================
def delete_item(client: AtomsClient, kb_id: str, item_id: str):
    """Delete a single item from a knowledge base."""
    client.delete_knowledge_base_item(
        knowledge_base_id=kb_id,
        knowledge_base_item_id=item_id
    )

"""
Knowledge Base Examples
Documentation: dev/build/knowledge-base/

This file contains working KB code examples.
Note: upload_text_to_knowledge_base returns 404 (not deployed).
"""

from smallestai.atoms import AtomsClient
from smallestai.atoms.models import KnowledgebasePostRequest


# =============================================================================
# SECTION: Create KB
# =============================================================================
def create_knowledge_base(client: AtomsClient, name: str, description: str = ""):
    """Create a new knowledge base."""
    response = client.create_knowledge_base(
        knowledgebase_post_request=KnowledgebasePostRequest(
            name=name,
            description=description
        )
    )
    # Response can be string ID or object
    if hasattr(response, 'data'):
        return response.data.id if hasattr(response.data, 'id') else response.data
    return response


# =============================================================================
# SECTION: List KBs
# =============================================================================
def list_knowledge_bases(client: AtomsClient):
    """List all knowledge bases."""
    response = client.get_knowledge_bases()
    return response.data


# =============================================================================
# SECTION: Get KB by ID
# =============================================================================
def get_knowledge_base(client: AtomsClient, kb_id: str):
    """Get a specific knowledge base."""
    response = client.get_knowledge_base_by_id(id=kb_id)
    return response.data


# =============================================================================
# SECTION: List KB Items
# =============================================================================
def list_kb_items(client: AtomsClient, kb_id: str):
    """List items in a knowledge base."""
    response = client.get_knowledge_base_items(id=kb_id)
    return response.data


# =============================================================================
# SECTION: Delete KB
# =============================================================================
def delete_knowledge_base(client: AtomsClient, kb_id: str):
    """Delete a knowledge base."""
    response = client.delete_knowledge_base(id=kb_id)
    return response


# =============================================================================
# DEMO: Run all examples
# =============================================================================
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv("SMALLEST_API_KEY")
    if not api_key:
        print("ERROR: SMALLEST_API_KEY not set")
        exit(1)
    
    client = AtomsClient()
    
    print("=" * 60)
    print("KNOWLEDGE BASE EXAMPLES")
    print("=" * 60)
    
    # 1. List existing KBs
    print("\n1. list_knowledge_bases()")
    kbs = list_knowledge_bases(client)
    print(f"   Found {len(kbs)} knowledge base(s):")
    for kb in kbs[:3]:
        print(f"   - {kb.name} ({kb.id})")
    
    # 2. Create a test KB
    print("\n2. create_knowledge_base()")
    kb_id = create_knowledge_base(client, "Example Test KB", "Created by example script")
    print(f"   Created KB: {kb_id}")
    
    # 3. Get the KB
    print("\n3. get_knowledge_base()")
    kb = get_knowledge_base(client, kb_id)
    print(f"   Retrieved: {kb.name}")
    
    # 4. List items (should be empty)
    print("\n4. list_kb_items()")
    items = list_kb_items(client, kb_id)
    print(f"   Items: {len(items)}")
    
    # 5. Delete the KB
    print("\n5. delete_knowledge_base()")
    delete_knowledge_base(client, kb_id)
    print(f"   Deleted: {kb_id}")
    
    print("\n" + "=" * 60)
    print("All examples completed!")

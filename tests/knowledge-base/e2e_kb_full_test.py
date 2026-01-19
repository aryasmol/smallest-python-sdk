#!/usr/bin/env python3
"""
E2E TEST: Knowledge Base
========================
Tests KB creation, agent linking, and verification.

Run: python3 tests/knowledge-base/e2e_kb_full_test.py
"""

import os
import sys
import time
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../smallest-python-sdk-feat-agent-sdk copy'))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '../../.env'))

from smallestai.atoms import AtomsClient

def pp(label, obj):
    print(f"\n{label}:")
    print("-" * 50)
    if isinstance(obj, dict):
        print(json.dumps(obj, indent=2, default=str))
    elif hasattr(obj, 'to_dict'):
        print(json.dumps(obj.to_dict(), indent=2, default=str))
    else:
        print(obj)

def main():
    print("=" * 70)
    print("E2E TEST: KNOWLEDGE BASE")
    print("=" * 70)
    
    client = AtomsClient()
    kb_id = None
    agent_id = None
    
    try:
        # STEP 1: Create KB
        print("\n" + "=" * 60)
        print("STEP 1: CREATE KB (using new_kb)")
        print("=" * 60)
        
        kb_name = f"E2E KB {int(time.time())}"
        kb_response = client.new_kb(name=kb_name, description="Test knowledge base")
        pp("Response", kb_response)
        
        if hasattr(kb_response, 'data'):
            kb_id = kb_response.data if isinstance(kb_response.data, str) else kb_response.data.get('_id')
        elif isinstance(kb_response, dict):
            kb_id = kb_response.get('data') if isinstance(kb_response.get('data'), str) else kb_response.get('data', {}).get('_id')
        
        print(f"\n✅ KB ID: {kb_id}")
        
        # STEP 2: Get KB Details
        print("\n" + "=" * 60)
        print("STEP 2: GET KB DETAILS")
        print("=" * 60)
        
        kb_details = client.get_knowledge_base_by_id(id=kb_id)
        pp("Response", kb_details)
        
        # STEP 3: List All KBs
        print("\n" + "=" * 60)
        print("STEP 3: LIST ALL KBS")
        print("=" * 60)
        
        all_kbs = client.get_knowledge_bases()
        pp("Response", all_kbs)
        
        # STEP 4: Create Agent with KB
        print("\n" + "=" * 60)
        print("STEP 4: CREATE AGENT WITH KB (using new_agent)")
        print("=" * 60)
        
        agent_name = f"E2E KB Agent {int(time.time())}"
        agent_response = client.new_agent(
            name=agent_name,
            prompt="You are a helpful assistant. Use your knowledge base to answer questions.",
            description="Agent with KB",
            kb_id=kb_id
        )
        pp("Response", agent_response)
        
        if hasattr(agent_response, 'data'):
            agent_id = agent_response.data if isinstance(agent_response.data, str) else agent_response.data.get('_id')
        
        print(f"\n✅ Agent ID: {agent_id}")
        
        # STEP 5: Verify Agent has KB
        print("\n" + "=" * 60)
        print("STEP 5: VERIFY AGENT HAS KB LINKED")
        print("=" * 60)
        
        agent_details = client.get_agent_by_id(id=agent_id)
        pp("Response", agent_details)
        
        linked_kb = agent_details.get("data", {}).get("globalKnowledgeBaseId")
        if linked_kb == kb_id:
            print(f"\n✅ KB linked correctly: {linked_kb}")
        else:
            print(f"\n⚠️ KB mismatch: expected {kb_id}, got {linked_kb}")
        
        # SUMMARY
        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print(f"  KB ID:    {kb_id}")
        print(f"  Agent ID: {agent_id}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        print("\n" + "=" * 60)
        print("CLEANUP")
        print("=" * 60)
        
        cleanup = input("\nDelete? (Y/n): ").strip().lower()
        if cleanup != 'n':
            if agent_id:
                try:
                    resp = client.delete_agent(id=agent_id)
                    pp("Delete Agent Response", resp)
                except Exception as e:
                    print(f"⚠️ Agent: {e}")
            if kb_id:
                try:
                    resp = client.delete_knowledge_base(id=kb_id)
                    pp("Delete KB Response", resp if resp else "No response body")
                except Exception as e:
                    print(f"⚠️ KB: {e}")
        
        print("\n" + "=" * 70)
        print("DONE")
        print("=" * 70)

if __name__ == "__main__":
    main()

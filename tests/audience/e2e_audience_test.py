#!/usr/bin/env python3
"""
E2E TEST: Audience
==================
Tests audience creation, member management, and verification.

Run: python3 tests/audience/e2e_audience_test.py
"""

import os
import sys
import time
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../smallest-python-sdk-feat-agent-sdk copy'))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '../../.env'))

from smallestai.atoms import AtomsClient

PHONE_NUMBERS = ["+916366821717", "+919353662554"]

def pp(label, obj):
    print(f"\n{label}:")
    print("-" * 50)
    if isinstance(obj, dict):
        print(json.dumps(obj, indent=2, default=str))
    else:
        print(obj)

def main():
    print("=" * 70)
    print("E2E TEST: AUDIENCE")
    print("=" * 70)
    
    client = AtomsClient()
    audience_id = None
    
    try:
        # STEP 1: Create Audience
        print("\n" + "=" * 60)
        print("STEP 1: CREATE AUDIENCE")
        print("=" * 60)
        
        audience_name = f"E2E Audience {int(time.time())}"
        print(f"Name: {audience_name}")
        print(f"Phones: {PHONE_NUMBERS}")
        
        response = client.create_audience(
            name=audience_name,
            phone_numbers=PHONE_NUMBERS,
            names=[("John", "Doe"), ("Jane", "Smith")]
        )
        pp("Response", response)
        
        audience_id = response["data"]["_id"]
        print(f"\n✅ Audience ID: {audience_id}")
        
        time.sleep(1)
        
        # STEP 2: List All Audiences
        print("\n" + "=" * 60)
        print("STEP 2: LIST ALL AUDIENCES")
        print("=" * 60)
        
        audiences = client.get_audiences()
        pp("Response", audiences)
        print(f"\n✅ Total audiences: {len(audiences.get('data', []))}")
        
        # STEP 3: Get Audience By ID
        print("\n" + "=" * 60)
        print("STEP 3: GET AUDIENCE BY ID")
        print("=" * 60)
        
        audience = client.get_audience_by_id(audience_id)
        pp("Response", audience)
        
        # STEP 4: Get Audience Members
        print("\n" + "=" * 60)
        print("STEP 4: GET AUDIENCE MEMBERS")
        print("=" * 60)
        
        members = client.get_audience_members(audience_id, page=1, offset=10)
        pp("Response", members)
        
        print(f"\n✅ Members: {members['data']['totalCount']}")
        for m in members['data']['members']:
            d = m['data']
            print(f"   - {d.get('firstName')} {d.get('lastName')}: {d.get('phoneNumber')}")
        
        # STEP 5: Add New Member
        print("\n" + "=" * 60)
        print("STEP 5: ADD NEW MEMBER")
        print("=" * 60)
        
        new_member = {"phoneNumber": "+919876543210", "firstName": "New", "lastName": "User"}
        print(f"Adding: {new_member}")
        
        add_response = client.add_audience_members(audience_id, [new_member])
        pp("Response", add_response)
        
        # STEP 6: Verify New Member
        print("\n" + "=" * 60)
        print("STEP 6: VERIFY NEW MEMBER ADDED")
        print("=" * 60)
        
        members = client.get_audience_members(audience_id, page=1, offset=10)
        pp("Response", members)
        
        print(f"\n✅ Members now: {members['data']['totalCount']}")
        
        # SUMMARY
        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print(f"  Audience ID: {audience_id}")
        print(f"  Total Members: {members['data']['totalCount']}")
        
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
            if audience_id:
                try:
                    resp = client.delete_audience(audience_id)
                    pp("Delete Audience Response", resp)
                except Exception as e:
                    print(f"⚠️ Audience: {e}")
        
        print("\n" + "=" * 70)
        print("DONE")
        print("=" * 70)

if __name__ == "__main__":
    main()

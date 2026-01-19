"""
Post-Call Analytics Test
========================
Demonstrates how to retrieve and analyze conversation logs using the SDK.

This script:
1. Lists recent conversations (if API supports)
2. Fetches detailed analytics for a specific conversation
3. Displays all available metrics: duration, latencies, transcript, recording

Usage:
    python post_call_analytics_test.py [conversation_id]
    
If no conversation_id provided, will attempt to use a sample ID.
"""

import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv

from smallestai.atoms.atoms_client import AtomsClient

load_dotenv()


def format_duration(seconds: float) -> str:
    """Format seconds into human-readable duration."""
    if seconds is None:
        return "N/A"
    mins, secs = divmod(int(seconds), 60)
    return f"{mins}m {secs}s" if mins > 0 else f"{secs}s"


def format_latency(ms: float) -> str:
    """Format latency in milliseconds."""
    if ms is None:
        return "N/A"
    return f"{ms:.1f}ms"


def print_section(title: str, width: int = 60):
    """Print a section header."""
    print(f"\n{'='*width}")
    print(f" {title}")
    print(f"{'='*width}")


def test_post_call_analytics(conversation_id: str):
    """
    Fetch and display comprehensive post-call analytics.
    
    Args:
        conversation_id: The ID of the conversation to analyze
    """
    api_key = os.getenv("SMALLEST_API_KEY")
    if not api_key:
        print("❌ SMALLEST_API_KEY not found in environment.")
        return
    
    client = AtomsClient()
    
    print_section("📞 POST-CALL ANALYTICS REPORT")
    print(f"Conversation ID: {conversation_id}")
    print(f"Retrieved at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # Fetch conversation logs
        response = client.get_conversation_logs(id=conversation_id)
        
        if not response.status:
            print(f"\n❌ Failed to retrieve logs. Response: {response}")
            return
            
        data = response.data
        if data is None:
            print("\n❌ No data returned for this conversation ID.")
            return
        
        # ============================================
        # BASIC CALL INFO
        # ============================================
        print_section("📋 CALL INFORMATION")
        print(f"  Call ID:        {data.call_id or 'N/A'}")
        print(f"  Status:         {data.status or 'N/A'}")
        print(f"  Type:           {data.type or 'N/A'}")
        print(f"  From:           {data.var_from or 'N/A'}")
        print(f"  To:             {data.to or 'N/A'}")
        print(f"  Duration:       {format_duration(data.duration)}")
        
        # ============================================
        # PERFORMANCE METRICS
        # ============================================
        print_section("⚡ PERFORMANCE METRICS")
        print(f"  Transcriber Latency (avg):  {format_latency(data.average_transcriber_latency)}")
        print(f"  Agent/LLM Latency (avg):    {format_latency(data.average_agent_latency)}")
        print(f"  Synthesizer Latency (avg):  {format_latency(data.average_synthesizer_latency)}")
        
        # Calculate total latency if all components available
        if all([data.average_transcriber_latency, data.average_agent_latency, data.average_synthesizer_latency]):
            total = data.average_transcriber_latency + data.average_agent_latency + data.average_synthesizer_latency
            print(f"  Total Round-Trip (avg):     {format_latency(total)}")
        
        # ============================================
        # RECORDING
        # ============================================
        print_section("🎙️ RECORDING")
        if data.recording_url:
            print(f"  URL: {data.recording_url}")
        else:
            print("  No recording available for this conversation.")
        
        # ============================================
        # TRANSCRIPT
        # ============================================
        print_section("📝 TRANSCRIPT")
        if data.transcript and len(data.transcript) > 0:
            for i, line in enumerate(data.transcript, 1):
                # Truncate long lines for display
                display_line = line if len(line) <= 80 else line[:77] + "..."
                print(f"  [{i:02d}] {display_line}")
        else:
            print("  No transcript available.")
        
        # ============================================
        # AGENT INFO
        # ============================================
        if data.agent:
            print_section("🤖 AGENT DETAILS")
            print(f"  Name:           {getattr(data.agent, 'name', 'N/A')}")
            print(f"  ID:             {getattr(data.agent, 'id', 'N/A')}")
        
        # ============================================
        # RAW JSON (for debugging)
        # ============================================
        print_section("🔍 RAW DATA (JSON)")
        try:
            raw_dict = data.to_dict()
            # Pretty print, truncate transcript for readability
            if 'transcript' in raw_dict and raw_dict['transcript']:
                raw_dict['transcript'] = f"[{len(raw_dict['transcript'])} lines]"
            print(json.dumps(raw_dict, indent=2, default=str))
        except Exception as e:
            print(f"  Could not serialize: {e}")
        
        print("\n✅ Analytics retrieval complete!")
        
    except Exception as e:
        print(f"\n❌ Error fetching analytics: {e}")
        import traceback
        traceback.print_exc()


def list_recent_conversations():
    """
    Attempt to list recent conversations.
    Note: This may not be available in all SDK versions.
    """
    # Check if there's a list conversations method
    client = AtomsClient()
    
    # The SDK might have a method like get_conversations or similar
    # Let's check what's available
    print("\n🔍 Checking available conversation listing methods...")
    
    # Check logs_api for available methods
    logs_methods = [m for m in dir(client.logs_api) if not m.startswith('_')]
    print(f"   Available logs_api methods: {logs_methods}")
    
    # If there's no list method, we can't proceed
    print("\n⚠️  Note: The SDK may not support listing all conversations.")
    print("   You need a specific conversation_id to retrieve analytics.")
    print("   Conversation IDs are returned when you make outbound calls.")


if __name__ == "__main__":
    print("\n" + "="*60)
    print(" 📊 Smallest AI - Post-Call Analytics Test")
    print("="*60)
    
    if len(sys.argv) > 1:
        # Use provided conversation ID
        conv_id = sys.argv[1]
        print(f"\nUsing provided conversation ID: {conv_id}")
        test_post_call_analytics(conv_id)
    else:
        # Show available methods and instructions
        print("\nUsage: python post_call_analytics_test.py <conversation_id>")
        print("\nTo get a conversation_id:")
        print("  1. Make an outbound call using start_outbound_call()")
        print("  2. The response will contain the conversation_id")
        print("  3. After the call ends, use that ID to get analytics")
        
        list_recent_conversations()
        
        # Try with a sample/test ID to show API behavior
        print("\n" + "-"*60)
        print("Testing with a sample ID to show API response structure...")
        print("-"*60)
        test_post_call_analytics("sample_test_id_12345")

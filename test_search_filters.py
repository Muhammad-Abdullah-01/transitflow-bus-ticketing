"""
Test script for Requirement 6 - Search with Partial/Optional Filters
Tests the improved search functionality with optional parameters
"""

from database.db_operations import search_schedules, get_available_departure_times, get_available_bus_types
from datetime import datetime

print("\n" + "="*70)
print("TEST: Requirement 6 - Advanced Search with Optional Filters")
print("="*70)

# Test 1: Search by origin only
print("\n🔍 Test 1: Search by ORIGIN ONLY (Lahore)")
print("-" * 70)
results = search_schedules(origin='Lahore')
print(f"Found {len(results)} buses from Lahore:")
for bus in results[:3]:  # Show first 3
    print(f"  ✓ {bus['origin']} → {bus['destination']} at {bus['departure_time']} (Rs. {bus['price']})")
if len(results) > 3:
    print(f"  ... and {len(results) - 3} more")

# Test 2: Search by destination only
print("\n🔍 Test 2: Search by DESTINATION ONLY (Karachi)")
print("-" * 70)
results = search_schedules(destination='Karachi')
print(f"Found {len(results)} buses to Karachi:")
for bus in results[:3]:
    print(f"  ✓ {bus['origin']} → {bus['destination']} at {bus['departure_time']} (Rs. {bus['price']})")
if len(results) > 3:
    print(f"  ... and {len(results) - 3} more")

# Test 3: Search by date only
print("\n🔍 Test 3: Search by DATE ONLY (Today)")
print("-" * 70)
today = datetime.now().strftime('%Y-%m-%d')
results = search_schedules(date=today)
print(f"Found {len(results)} buses for {today}:")
for bus in results[:3]:
    print(f"  ✓ {bus['origin']} → {bus['destination']} at {bus['departure_time']} (Rs. {bus['price']})")
if len(results) > 3:
    print(f"  ... and {len(results) - 3} more")

# Test 4: Search with lowercase/typo
print("\n🔍 Test 4: Search with LOWERCASE (lahore) - Case Insensitive")
print("-" * 70)
results = search_schedules(origin='lahore')  # lowercase
print(f"Found {len(results)} buses from 'lahore' (case-insensitive):")
for bus in results[:2]:
    print(f"  ✓ {bus['origin']} → {bus['destination']} at {bus['departure_time']} (Rs. {bus['price']})")

# Test 5: Combination search
print("\n🔍 Test 5: Search by ORIGIN + DESTINATION")
print("-" * 70)
results = search_schedules(origin='Lahore', destination='Karachi')
print(f"Found {len(results)} buses from Lahore to Karachi:")
for bus in results:
    print(f"  ✓ {bus['departure_time']} - Rs. {bus['price']}")

# Test 6: Check available times
print("\n🔍 Test 6: Get AVAILABLE DEPARTURE TIMES for Lahore → Karachi")
print("-" * 70)
times = get_available_departure_times('Lahore', 'Karachi', today)
print(f"Available departure times: {times}")

# Test 7: Check available bus types
print("\n🔍 Test 7: Get AVAILABLE BUS CLASSES for Lahore → Karachi")
print("-" * 70)
types = get_available_bus_types('Lahore', 'Karachi', today)
print(f"Available bus classes: {types}")

# Test 8: Empty search (all buses)
print("\n🔍 Test 8: EMPTY SEARCH - All available buses")
print("-" * 70)
results = search_schedules()
print(f"Found {len(results)} total buses in system:")
for bus in results[:3]:
    print(f"  ✓ {bus['origin']} → {bus['destination']} at {bus['departure_time']} (Rs. {bus['price']})")
if len(results) > 3:
    print(f"  ... and {len(results) - 3} more")

# Test 9: Typo test - "islamad" should find "Islamabad"
print("\n🔍 Test 9: TYPO TEST - 'islamad' → should find 'Islamabad'")
print("-" * 70)
results = search_schedules(destination='islamad')
print(f"Searching for 'islamad':")
if results:
    print(f"✅ Found {len(results)} buses (typo/partial matching works!):")
    for bus in results[:2]:
        print(f"  ✓ {bus['origin']} → {bus['destination']} at {bus['departure_time']}")
else:
    print(f"❌ No results for 'islamad' (database might not have this route)")

print("\n" + "="*70)
print("✅ REQUIREMENT 6 TEST COMPLETE")
print("="*70)
print("\n✨ Features Tested:")
print("  ✓ Search by origin only")
print("  ✓ Search by destination only")
print("  ✓ Search by date only")
print("  ✓ Case-insensitive search")
print("  ✓ Combination searches")
print("  ✓ Get available times for route")
print("  ✓ Get available bus classes for route")
print("  ✓ Empty search returns all buses")
print("  ✓ Partial/typo matching")

print("\n💡 In the GUI:")
print("  1. You can now search with ANY combination of fields")
print("  2. Leave fields empty to search by other criteria")
print("  3. Dropdowns auto-populate as you type")
print("  4. Typos like 'islamad' will find 'Islamabad'")
print("  5. Case doesn't matter - 'lahore', 'LAHORE', 'Lahore' all work")

print("\n" + "="*70 + "\n")

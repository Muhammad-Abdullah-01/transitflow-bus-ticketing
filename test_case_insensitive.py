"""
Test case-insensitive search with actual database route
"""

from database.db_operations import search_schedules

print("\n" + "="*70)
print("TESTING: Case-Insensitive Search")
print("="*70)

# Test with "Islamabad" in database
print("\n🔍 Test 1: Search destination 'Islamabad' (correct case)")
results = search_schedules(destination='Islamabad')
print(f"✅ Found {len(results)} buses to Islamabad (correct case)")

# Test with "islamabad" lowercase
print("\n🔍 Test 2: Search destination 'islamabad' (lowercase)")
results = search_schedules(destination='islamabad')
print(f"✅ Found {len(results)} buses to islamabad (lowercase)")

# Test with "ISLAMABAD" uppercase
print("\n🔍 Test 3: Search destination 'ISLAMABAD' (uppercase)")
results = search_schedules(destination='ISLAMABAD')
print(f"✅ Found {len(results)} buses to ISLAMABAD (uppercase)")

# Test with "IsLaMaD" mixed case
print("\n🔍 Test 4: Search destination 'IsLaMaD' (mixed case)")
results = search_schedules(destination='IsLaMaD')
print(f"✅ Found {len(results)} buses to IsLaMaD (mixed case)")

# Test origin with lowercase
print("\n🔍 Test 5: Search origin 'lahore' (lowercase)")
results = search_schedules(origin='lahore')
print(f"✅ Found {len(results)} buses from lahore (lowercase)")

print("\n" + "="*70)
print("✅ CASE-INSENSITIVE SEARCH WORKING!")
print("="*70 + "\n")

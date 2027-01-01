#!/bin/bash

BASE_URL="http://localhost:8000"

echo "======================================"
echo " Consistent Hashing API Test"
echo "======================================"

# 1. Check initial servers
echo -e "\n[1] Initial servers"
curl -s "$BASE_URL/nodes" | python3 -m json.tool

# 2. Route sample keys
echo -e "\n[2] Route sample keys"
for i in {1..10}; do
    curl -s "$BASE_URL/route/user-$i"
    echo
done

# 3. Add Server D
echo -e "\n[3] Adding server-D"
curl -s -X POST "$BASE_URL/nodes/server-D" | python3 -m json.tool

# 4. Route same keys again
echo -e "\n[4] Routing after adding server-D"
for i in {1..10}; do
    curl -s "$BASE_URL/route/user-$i"
    echo
done

# 5. Remove Server B
echo -e "\n[5] Removing server-B"
curl -s -X DELETE "$BASE_URL/nodes/server-B" | python3 -m json.tool

# 6. Route keys after removal
echo -e "\n[6] Routing after removing server-B"
for i in {1..10}; do
    curl -s "$BASE_URL/route/user-$i"
    echo
done

# 7. Final server list
echo -e "\n[7] Final servers"
curl -s "$BASE_URL/nodes" | python3 -m json.tool

echo -e "\n======================================"
echo " Tests completed"
echo "======================================"
# Send 5 requests with the same user ID:

for i in {1..5}; do
  echo "Request $i"
  curl -i \
    -H "X-User-ID: user123" \
    http://localhost:8000/api/data
  echo "\n"
done

# Test rate limit exceeded

curl -i \
  -H "X-User-ID: user123" \
  http://localhost:8000/api/data
#!/bin/bash
# Local testing script for LLM Quiz Solver
# Run this before deploying to verify everything works

set -e

echo "=================================="
echo "LLM Quiz Solver - Local Test Suite"
echo "=================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ .env file not found!"
    echo "Create .env with EMAIL, SECRET, and GOOGLE_API_KEY"
    exit 1
fi

# Source environment
export $(cat .env | xargs)

# Check required variables
if [ -z "$EMAIL" ] || [ -z "$SECRET" ] || [ -z "$GOOGLE_API_KEY" ]; then
    echo "❌ Missing environment variables in .env"
    echo "Required: EMAIL, SECRET, GOOGLE_API_KEY"
    exit 1
fi

echo "✅ Environment configured"
echo "   EMAIL: $EMAIL"
echo "   SECRET: ${SECRET:0:5}..."
echo "   API_KEY: ${GOOGLE_API_KEY:0:10}..."
echo ""

# Start server in background
echo "🚀 Starting server..."
python main.py &
SERVER_PID=$!

# Wait for server to start
echo "⏳ Waiting for server to start..."
sleep 5

# Function to cleanup
cleanup() {
    echo ""
    echo "🛑 Stopping server..."
    kill $SERVER_PID 2>/dev/null || true
    wait $SERVER_PID 2>/dev/null || true
}

# Set trap to cleanup on exit
trap cleanup EXIT

# Test 1: Health check
echo "=================================="
echo "Test 1: Health Check"
echo "=================================="
HEALTH=$(curl -s http://localhost:7860/healthz)
if echo "$HEALTH" | grep -q "ok"; then
    echo "✅ Health check passed"
else
    echo "❌ Health check failed"
    echo "Response: $HEALTH"
    exit 1
fi
echo ""

# Test 2: Invalid secret (should return 403)
echo "=================================="
echo "Test 2: Invalid Secret"
echo "=================================="
STATUS=$(curl -s -o /dev/null -w "%{http_code}" -X POST http://localhost:7860/solve \
    -H "Content-Type: application/json" \
    -d "{\"email\":\"test@example.com\",\"secret\":\"wrong\",\"url\":\"https://example.com\"}")

if [ "$STATUS" = "403" ]; then
    echo "✅ Correctly rejected invalid secret"
else
    echo "❌ Expected 403, got $STATUS"
    exit 1
fi
echo ""

# Test 3: Invalid JSON (should return 400)
echo "=================================="
echo "Test 3: Invalid JSON"
echo "=================================="
STATUS=$(curl -s -o /dev/null -w "%{http_code}" -X POST http://localhost:7860/solve \
    -H "Content-Type: application/json" \
    -d "not json")

if [ "$STATUS" = "400" ] || [ "$STATUS" = "422" ]; then
    echo "✅ Correctly rejected invalid JSON"
else
    echo "❌ Expected 400/422, got $STATUS"
    exit 1
fi
echo ""

# Test 4: Valid request with demo URL
echo "=================================="
echo "Test 4: Demo Quiz (Valid Request)"
echo "=================================="
echo "⚠️  This will take 30-60 seconds..."
echo "   Agent will run in background"
echo ""

RESPONSE=$(curl -s -X POST http://localhost:7860/solve \
    -H "Content-Type: application/json" \
    -d "{\"email\":\"$EMAIL\",\"secret\":\"$SECRET\",\"url\":\"https://tds-llm-analysis.s-anand.net/demo\"}")

if echo "$RESPONSE" | grep -q "ok"; then
    echo "✅ Valid request accepted"
    echo "   Response: $RESPONSE"
    echo ""
    echo "⏳ Agent is working in background..."
    echo "   Check console output for progress"
    echo "   Wait 30-60 seconds for completion"
else
    echo "❌ Valid request failed"
    echo "   Response: $RESPONSE"
    exit 1
fi
echo ""

# Wait a bit to see agent logs
sleep 10

echo "=================================="
echo "✅ All Tests Passed!"
echo "=================================="
echo ""
echo "Your endpoint is working correctly!"
echo "Next steps:"
echo "  1. Deploy to Hugging Face Spaces"
echo "  2. Test the deployed endpoint"
echo "  3. Submit Google Form"
echo ""
echo "Press Ctrl+C to stop server and exit"
echo ""

# Wait for user interrupt
wait $SERVER_PID
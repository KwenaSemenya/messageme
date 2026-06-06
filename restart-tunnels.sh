#!/usr/bin/env bash
set -e

BASE="/Users/kwenasemenya/Desktop/projects/MessageMe"

echo "→ Stopping existing tunnels and dev server..."
pkill -f cloudflared 2>/dev/null || true
lsof -ti:5173 | xargs kill -9 2>/dev/null || true
sleep 2

echo "→ Starting Cloudflare tunnels..."
cloudflared tunnel --url http://localhost:5173 > /tmp/cf-front.log 2>&1 &
cloudflared tunnel --url http://localhost:8000 > /tmp/cf-back.log 2>&1 &

echo "→ Waiting for tunnel URLs..."
for i in $(seq 1 20); do
  FRONT=$(grep -o 'https://[a-z0-9\-]*\.trycloudflare\.com' /tmp/cf-front.log 2>/dev/null | head -1)
  BACK=$(grep -o 'https://[a-z0-9\-]*\.trycloudflare\.com' /tmp/cf-back.log 2>/dev/null | head -1)
  [ -n "$FRONT" ] && [ -n "$BACK" ] && break
  sleep 1
done

if [ -z "$FRONT" ] || [ -z "$BACK" ]; then
  echo "✗ Failed to get tunnel URLs. Check /tmp/cf-front.log and /tmp/cf-back.log"
  exit 1
fi

echo "→ Updating .env with new URLs..."
cat > "$BASE/frontend/.env" <<EOF
PUBLIC_API_URL=${BACK}/api
PUBLIC_WS_URL=${BACK/https/wss}
PUBLIC_FRONTEND_URL=${FRONT}
EOF

echo "→ Starting frontend dev server..."
cd "$BASE/frontend" && npm run dev -- --port 5173 --host 0.0.0.0 > /tmp/messageme-frontend.log 2>&1 &
sleep 5

echo ""
echo "✓ All done!"
echo ""
echo "  Frontend: $FRONT"
echo "  Backend:  $BACK"
echo ""
echo "Share this link: $FRONT"

#!/bin/sh
# Fleet start-up block for the console (feature-455, FLEET-STARTUP-INFO-STANDARD v1.0).
# Runs before nginx starts; a value that is not set reads '-'.
v() { eval "printf '%s' \"\${$1:-}\""; }
val() { x=$(v "$1"); [ -n "$x" ] && printf '%s' "$x" || printf '%s' '-'; }
echo "Pi-Hub start-up"
echo "  Frontend Host: $(val FRONTEND_HOST)"
echo "  Frontend Port: $(val FRONTEND_PORT)"
echo "  Frontend UI Ver: $(val FRONTEND_UI_VER)"
echo "  Backend Host: $(val BACKEND_HOST)"
echo "  Backend Port: $(val BACKEND_PORT)"
echo "  Backend API Ver: $(val BACKEND_API_VER)"

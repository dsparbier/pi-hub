#!/bin/sh
# Runs before the image's envsubst step (/docker-entrypoint.d). The console must not
# start with a missing key or upstream: a missing value would send an unauthenticated
# proxy or a blank key. Names only the variable, never its value.
# ai-hub has no key today (its fleet config is empty), so SVC_AI_HUB_KEY is optional.
set -e
missing=""
for v in AGENT_READ_KEY AGENT_ADMIN_KEY \
         SVC_SQL_HUB_KEY SVC_DEV_HUB_KEY SVC_FIN_HUB_KEY SVC_INVEST_HUB_KEY \
         SVC_KNOWLEDGE_HUB_KEY SVC_TOOL_HUB_KEY \
         SVC_SQL_HUB_UPSTREAM SVC_DEV_HUB_UPSTREAM SVC_AI_HUB_UPSTREAM \
         SVC_FIN_HUB_UPSTREAM SVC_INVEST_HUB_UPSTREAM SVC_KNOWLEDGE_HUB_UPSTREAM \
         SVC_TOOL_HUB_UPSTREAM; do
    eval "val=\${$v:-}"
    if [ -z "$val" ]; then
        missing="$missing $v"
    fi
done
# The optional key must still be defined (it may be empty): envsubst leaves an undefined
# name as text, and nginx then refuses to start with "unknown variable".
if [ -z "${SVC_AI_HUB_KEY+x}" ]; then
    missing="$missing SVC_AI_HUB_KEY"
fi
if [ -n "$missing" ]; then
    echo "pi-hub console: refusing to start; unset:$missing" >&2
    exit 1
fi

#!/bin/bash
# =============================================================================
# COMP40660 Assignment 2 - Task 02a: Bridge Networking with 3 Alpine Containers
# =============================================================================
# Creates a custom bridge network and connects three Alpine containers to it,
# then tests inter-container connectivity with ping commands.
#
# Usage: chmod +x task02a_bridge_network.sh && ./task02a_bridge_network.sh
# =============================================================================

set -e

NETWORK_NAME="comp40660-bridge"
CONTAINER_1="alpine-edge-1"
CONTAINER_2="alpine-edge-2"
CONTAINER_3="alpine-edge-3"

echo "============================================================"
echo " COMP40660 - Task 02a: Docker Bridge Networking"
echo "============================================================"
echo ""

# ── Clean up any previous runs ───────────────────────────────────────────────
echo ">>> Cleaning up previous containers and network (if any)..."
docker rm -f "$CONTAINER_1" "$CONTAINER_2" "$CONTAINER_3" 2>/dev/null || true
docker network rm "$NETWORK_NAME" 2>/dev/null || true
echo ""

# ── Create custom bridge network ─────────────────────────────────────────────
echo ">>> Creating custom bridge network: ${NETWORK_NAME}"
docker network create \
  --driver bridge \
  --subnet 192.168.100.0/24 \
  --gateway 192.168.100.1 \
  "$NETWORK_NAME"

echo "Network details:"
docker network inspect "$NETWORK_NAME" \
  --format '  Name: {{.Name}}  Driver: {{.Driver}}  Subnet: {{range .IPAM.Config}}{{.Subnet}}{{end}}'
echo ""

# ── Start three Alpine containers on the bridge ──────────────────────────────
echo ">>> Starting three Alpine containers on ${NETWORK_NAME}..."

docker run -d \
  --name "$CONTAINER_1" \
  --network "$NETWORK_NAME" \
  --ip 192.168.100.10 \
  alpine sleep 3600

docker run -d \
  --name "$CONTAINER_2" \
  --network "$NETWORK_NAME" \
  --ip 192.168.100.11 \
  alpine sleep 3600

docker run -d \
  --name "$CONTAINER_3" \
  --network "$NETWORK_NAME" \
  --ip 192.168.100.12 \
  alpine sleep 3600

echo "Containers running:"
docker ps --filter "name=alpine-edge" \
  --format "  {{.Names}}\t{{.Status}}\t{{.Networks}}"
echo ""

# ── Test connectivity with ping ───────────────────────────────────────────────
echo ">>> Testing connectivity with ping..."
echo ""

echo "--- Ping from ${CONTAINER_1} to ${CONTAINER_2} (by IP) ---"
docker exec "$CONTAINER_1" ping -c 4 192.168.100.11
echo ""

echo "--- Ping from ${CONTAINER_1} to ${CONTAINER_3} (by IP) ---"
docker exec "$CONTAINER_1" ping -c 4 192.168.100.12
echo ""

echo "--- Ping from ${CONTAINER_2} to ${CONTAINER_3} (by container name - DNS) ---"
docker exec "$CONTAINER_2" ping -c 4 "$CONTAINER_3"
echo ""

echo "--- Ping from ${CONTAINER_3} to ${CONTAINER_1} (by container name - DNS) ---"
docker exec "$CONTAINER_3" ping -c 4 "$CONTAINER_1"
echo ""

echo "--- Full mesh: ${CONTAINER_2} to ${CONTAINER_1} ---"
docker exec "$CONTAINER_2" ping -c 4 "$CONTAINER_1"
echo ""

# ── Show network inspection ───────────────────────────────────────────────────
echo ">>> Network inspection - containers and their IPs:"
docker network inspect "$NETWORK_NAME" \
  --format '{{range $k,$v := .Containers}}  Container: {{$v.Name}}  IPv4: {{$v.IPv4Address}}
{{end}}'
echo ""

echo "============================================================"
echo " Task 02a COMPLETE: All 3 Alpine containers can ping each other"
echo "============================================================"

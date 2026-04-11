#!/bin/bash
# =============================================================================
# COMP40660 Assignment 2 - Task 02b: IPC Channel Between Two Ubuntu Containers
# =============================================================================
# Sets up the IPC-based mobile offloading scenario using Unix Domain Sockets
# shared via a Docker volume between two Ubuntu containers.
#
# Architecture:
#   Container 1 (UE/Client)   --[IPC socket via shared volume]--> Container 2 (Edge/Server)
#   Container 2 computes stats and sends results back to Container 1
#
# Usage: chmod +x task02b_ipc.sh && ./task02b_ipc.sh
# =============================================================================

set -e

VOLUME_NAME="comp40660-ipc-vol"
SERVER_IMAGE="comp40660-ipc-server"
CLIENT_IMAGE="comp40660-ipc-client"
IPC_DIR="./task02/ipc"

echo "============================================================"
echo " COMP40660 - Task 02b: IPC Channel Between Containers"
echo "============================================================"
echo ""

# ── Clean up previous runs ───────────────────────────────────────────────────
echo ">>> Cleaning up previous containers and volume..."
docker rm -f ipc-server ipc-client 2>/dev/null || true
docker volume rm "$VOLUME_NAME" 2>/dev/null || true
echo ""

# ── Build Docker images ───────────────────────────────────────────────────────
echo ">>> Building IPC Server image (Container 2 - Edge Node)..."
docker build -t "$SERVER_IMAGE" -f "${IPC_DIR}/Dockerfile.server" "$IPC_DIR"
echo ""

echo ">>> Building IPC Client image (Container 1 - UE/Mobile Device)..."
docker build -t "$CLIENT_IMAGE" -f "${IPC_DIR}/Dockerfile.client" "$IPC_DIR"
echo ""

# ── Create shared volume for the Unix socket ─────────────────────────────────
echo ">>> Creating shared Docker volume: ${VOLUME_NAME}"
docker volume create "$VOLUME_NAME"
echo ""

# ── Start the IPC Server (Container 2 / Edge Node) ───────────────────────────
echo ">>> Starting IPC Server (Container 2 - Edge Node)..."
docker run -d \
  --name ipc-server \
  -v "${VOLUME_NAME}:/ipc" \
  "$SERVER_IMAGE"

echo "Server container started. Waiting 3 seconds for socket to initialize..."
sleep 3
echo ""

# ── Run the IPC Client (Container 1 / UE) ────────────────────────────────────
echo ">>> Running IPC Client (Container 1 - UE / Mobile Device)..."
echo "    This sends 60 sensor values to the edge for computation..."
echo ""

docker run --rm \
  --name ipc-client \
  -v "${VOLUME_NAME}:/ipc" \
  "$CLIENT_IMAGE"

echo ""
echo ">>> Server logs (Container 2 output):"
echo "------------------------------------------------------------"
docker logs ipc-server
echo "------------------------------------------------------------"
echo ""

echo ">>> IPC volume details:"
docker volume inspect "$VOLUME_NAME"

echo ""
echo "============================================================"
echo " Task 02b COMPLETE: IPC offloading scenario demonstrated"
echo "============================================================"

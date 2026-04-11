#!/bin/bash
# =============================================================================
# COMP40660 Assignment 2 - Task 02: Future Offloading Scenario
# Autonomous Vehicle LiDAR Perception Offloading via MEC
# =============================================================================
set -e

VOLUME_NAME="comp40660-av-ipc-vol"
SERVER_IMAGE="comp40660-av-mec-server"
CLIENT_IMAGE="comp40660-av-mec-client"
SCENARIO_DIR="./task02/offload_future"

echo "============================================================"
echo " COMP40660 - Future Offloading: AV Perception via MEC"
echo "============================================================"
echo ""

# Clean up
docker rm -f av-mec-server av-mec-client 2>/dev/null || true
docker volume rm "$VOLUME_NAME" 2>/dev/null || true

echo ">>> Building MEC Edge Server image..."
docker build -t "$SERVER_IMAGE" \
  -f "${SCENARIO_DIR}/Dockerfile.av_server" "$SCENARIO_DIR"

echo ">>> Building AV Client image..."
docker build -t "$CLIENT_IMAGE" \
  -f "${SCENARIO_DIR}/Dockerfile.av_client" "$SCENARIO_DIR"

echo ">>> Creating shared IPC volume..."
docker volume create "$VOLUME_NAME"

echo ">>> Starting MEC Edge Server (Container 2)..."
docker run -d \
  --name av-mec-server \
  -v "${VOLUME_NAME}:/ipc" \
  "$SERVER_IMAGE"

echo "Waiting 3 seconds for server socket to initialize..."
sleep 3

echo ""
echo ">>> Starting AV Client (Container 1) - sending LiDAR frames..."
echo ""
docker run --rm \
  --name av-mec-client \
  -v "${VOLUME_NAME}:/ipc" \
  "$CLIENT_IMAGE"

echo ""
echo ">>> MEC Server logs:"
echo "------------------------------------------------------------"
docker logs av-mec-server
echo "------------------------------------------------------------"

echo ""
echo "============================================================"
echo " Future Offloading Scenario COMPLETE"
echo "============================================================"

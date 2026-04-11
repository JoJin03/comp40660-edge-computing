#!/bin/bash
# =============================================================================
# COMP40660 Assignment 2 - Master Run Script
# Runs all tasks in sequence
# =============================================================================
# Usage: ./run_all.sh <your-dockerhub-username>
# =============================================================================

DOCKERHUB_USER="${1:-your_dockerhub_username}"

echo "################################################################"
echo "#   COMP40660 Assignment 2 - Edge Computing (All Tasks)        #"
echo "################################################################"
echo ""

echo "=========================================="
echo "  TASK 01: Basic Docker Virtualization"
echo "=========================================="
bash task01/task01_basic_docker.sh "$DOCKERHUB_USER"

echo ""
echo "=========================================="
echo "  TASK 02a: Bridge Networking"
echo "=========================================="
bash task02/task02a_bridge_network.sh

echo ""
echo "=========================================="
echo "  TASK 02b: IPC Offloading (Stats)"
echo "=========================================="
bash task02/task02b_ipc.sh

echo ""
echo "=========================================="
echo "  TASK 02c: Future Offloading (AV/LiDAR)"
echo "=========================================="
bash task02/task02c_future_offload.sh

echo ""
echo "################################################################"
echo "#  ALL TASKS COMPLETE                                          #"
echo "################################################################"

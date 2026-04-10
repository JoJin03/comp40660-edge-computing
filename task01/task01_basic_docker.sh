#!/bin/bash
# =============================================================================
# COMP40660 Assignment 2 - Task 01: Basic Docker Virtualization
# =============================================================================
# This script demonstrates:
#  1. Pulling and running 3 well-known Docker images
#  2. Listing running containers, then removing all containers and images
#  3. Running Nginx with a custom HTML page
#  4. Running Ubuntu, installing a package, creating a directory and file
#  5. Committing the Ubuntu container and pushing to Docker Hub
#
# Prerequisites: Docker installed and running, Docker Hub account configured
# Usage: chmod +x task01_basic_docker.sh && ./task01_basic_docker.sh
# =============================================================================

set -e  # Exit on any error

DOCKERHUB_USER="${1:-your_dockerhub_username}"   # Pass your Docker Hub username as arg 1
GROUP_NAME="COMP40660_Group"

echo "============================================================"
echo " COMP40660 - Task 01: Basic Docker Virtualization"
echo "============================================================"
echo ""

# ── STEP 1: Pull and run 3 well-known images ─────────────────────────────────
echo ">>> STEP 1: Running 3 well-known Docker images"
echo ""

echo "--- 1a. Running hello-world ---"
docker run --name comp40660-hello hello-world
echo ""

echo "--- 1b. Running BusyBox (echo command) ---"
docker run --name comp40660-busybox busybox echo "Hello from BusyBox container!"
echo ""

echo "--- 1c. Running Alpine (print OS info) ---"
docker run --name comp40660-alpine alpine sh -c "echo 'Alpine container running' && cat /etc/alpine-release"
echo ""

echo "--- 1d. Running Redis (daemonized, then stop) ---"
docker run -d --name comp40660-redis redis
echo "Redis container started (daemonized)"
sleep 2
docker stop comp40660-redis
echo ""

# ── STEP 2: Show running containers, remove all ──────────────────────────────
echo ">>> STEP 2: Listing all containers (including stopped)"
docker ps -a
echo ""

echo ">>> Stopping all running containers..."
docker stop $(docker ps -q) 2>/dev/null || echo "No running containers to stop."

echo ">>> Removing ALL containers..."
docker rm $(docker ps -aq) 2>/dev/null || echo "No containers to remove."

echo ">>> Removing ALL images..."
docker rmi $(docker images -q) --force 2>/dev/null || echo "No images to remove."

echo ">>> List of images (should be empty):"
docker images
echo ""

# ── STEP 3: Nginx with custom HTML ───────────────────────────────────────────
echo ">>> STEP 3: Nginx with custom HTML page"

# HTML content is in nginx_custom/index.html (created separately)
# We mount it as a volume
docker run -d \
  --name comp40660-nginx \
  -p 8080:80 \
  -v "$(pwd)/../nginx_custom/html:/usr/share/nginx/html:ro" \
  nginx

echo "Nginx running on http://localhost:8080"
echo "Waiting 3 seconds then showing the page content..."
sleep 3
curl -s http://localhost:8080 | head -30
echo ""

# ── STEP 4: Ubuntu container - install package, create dir and file ──────────
echo ">>> STEP 4: Ubuntu container - install nano, create directory and file"

docker run -d --name comp40660-ubuntu ubuntu sleep infinity

echo "--- Installing nano inside Ubuntu container ---"
docker exec comp40660-ubuntu bash -c "apt-get update -qq && apt-get install -y nano iputils-ping 2>/dev/null"

echo "--- Creating group directory and file ---"
docker exec comp40660-ubuntu bash -c "
    mkdir -p /home/${GROUP_NAME} && \
    echo 'Group Members:' > /home/${GROUP_NAME}/members.txt && \
    echo '  1. [Member 1 Name] - Student ID: [ID1]' >> /home/${GROUP_NAME}/members.txt && \
    echo '  2. [Member 2 Name] - Student ID: [ID2]' >> /home/${GROUP_NAME}/members.txt && \
    echo '  3. [Member 3 Name] - Student ID: [ID3]' >> /home/${GROUP_NAME}/members.txt && \
    echo 'Course: COMP40660 - Advances in Wireless Networking' >> /home/${GROUP_NAME}/members.txt && \
    echo 'Assignment: 2 - Edge Computing' >> /home/${GROUP_NAME}/members.txt
"

echo "--- Listing the created directory ---"
docker exec comp40660-ubuntu ls -la /home/${GROUP_NAME}/

echo "--- Showing file content ---"
docker exec comp40660-ubuntu cat /home/${GROUP_NAME}/members.txt
echo ""

# ── STEP 5: Commit container and push to Docker Hub ─────────────────────────
echo ">>> STEP 5: Committing Ubuntu container and pushing to Docker Hub"

IMAGE_TAG="${DOCKERHUB_USER}/comp40660-ubuntu-edge:v1.0"

echo "Committing container to image: ${IMAGE_TAG}"
docker commit \
  -m "COMP40660 Assignment 2: Ubuntu edge container with nano, iputils-ping, and group files" \
  -a "${GROUP_NAME}" \
  comp40660-ubuntu \
  "${IMAGE_TAG}"

echo "Pushing image to Docker Hub..."
echo "NOTE: Ensure you are logged in: docker login"
docker push "${IMAGE_TAG}"

echo ""
echo "============================================================"
echo " Task 01 COMPLETE"
echo " Docker Hub image: https://hub.docker.com/r/${DOCKERHUB_USER}/comp40660-ubuntu-edge"
echo "============================================================"

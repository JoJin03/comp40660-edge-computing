================================================================================
COMP40660: Advances in Wireless Networking
Assignment 2: Edge Computing (Group Project)
University College Dublin - School of Computer Science - Spring 2026
================================================================================

GROUP MEMBERS:
  - [Member 1 Full Name]   Student ID: [XXXXXXXX]
  - [Member 2 Full Name]   Student ID: [XXXXXXXX]
  - [Member 3 Full Name]   Student ID: [XXXXXXXX]

================================================================================
DOCKER HUB IMAGES
================================================================================

1. Ubuntu Edge Container (Task 01)
   Link: https://hub.docker.com/r/[YOUR_DOCKERHUB_USERNAME]/comp40660-ubuntu-edge
   Tag:  v1.0
   Description: Ubuntu 22.04 with nano, iputils-ping installed.
                Contains /home/COMP40660_Group/members.txt with group member names.
   Pull: docker pull [YOUR_DOCKERHUB_USERNAME]/comp40660-ubuntu-edge:v1.0

2. IPC Server - Edge Node (Task 02b)
   Link: https://hub.docker.com/r/[YOUR_DOCKERHUB_USERNAME]/comp40660-ipc-server
   Tag:  v1.0
   Description: Ubuntu 22.04 running the IPC Unix Domain Socket server.
                Receives offloaded data and computes statistical analysis.
   Pull: docker pull [YOUR_DOCKERHUB_USERNAME]/comp40660-ipc-server:v1.0

3. IPC Client - UE Device (Task 02b)
   Link: https://hub.docker.com/r/[YOUR_DOCKERHUB_USERNAME]/comp40660-ipc-client
   Tag:  v1.0
   Description: Ubuntu 22.04 running the IPC client.
                Sends 60 simulated IoT sensor readings to the edge server.
   Pull: docker pull [YOUR_DOCKERHUB_USERNAME]/comp40660-ipc-client:v1.0

4. AV MEC Perception Server - Future Offloading (Task 02c)
   Link: https://hub.docker.com/r/[YOUR_DOCKERHUB_USERNAME]/comp40660-av-mec-server
   Tag:  v1.0
   Description: Ubuntu 22.04 running the autonomous vehicle LiDAR perception
                MEC edge server. Classifies objects from offloaded point clouds.
   Pull: docker pull [YOUR_DOCKERHUB_USERNAME]/comp40660-av-mec-server:v1.0

5. AV Client - Vehicle UE (Task 02c)
   Link: https://hub.docker.com/r/[YOUR_DOCKERHUB_USERNAME]/comp40660-av-mec-client
   Tag:  v1.0
   Description: Ubuntu 22.04 simulating an autonomous vehicle offloading
                LiDAR frames to the MEC edge server.
   Pull: docker pull [YOUR_DOCKERHUB_USERNAME]/comp40660-av-mec-client:v1.0

================================================================================
GITHUB REPOSITORY
================================================================================

All source code, Dockerfiles, and scripts are available at:
  https://github.com/[YOUR_GITHUB_USERNAME]/comp40660-edge-computing

================================================================================
HOW TO RUN
================================================================================

Prerequisites:
  - Docker Engine installed (https://docs.docker.com/get-docker/)
  - Docker Hub account and logged in (docker login)
  - Linux environment (Ubuntu 20.04+ or VM recommended)

Quick Start (all tasks):
  git clone https://github.com/[YOUR_GITHUB_USERNAME]/comp40660-edge-computing
  cd comp40660-edge-computing
  chmod +x run_all.sh
  ./run_all.sh YOUR_DOCKERHUB_USERNAME

Individual tasks:
  # Task 01 - Basic Docker
  chmod +x task01/task01_basic_docker.sh
  ./task01/task01_basic_docker.sh YOUR_DOCKERHUB_USERNAME

  # Task 02a - Bridge networking
  chmod +x task02/task02a_bridge_network.sh
  ./task02/task02a_bridge_network.sh

  # Task 02b - IPC offloading (statistics)
  chmod +x task02/task02b_ipc.sh
  ./task02/task02b_ipc.sh

  # Task 02c - Future offloading (autonomous vehicle)
  chmod +x task02/task02c_future_offload.sh
  ./task02/task02c_future_offload.sh

================================================================================
DIRECTORY STRUCTURE
================================================================================

comp40660-edge-computing/
├── README.txt                          <- This file
├── run_all.sh                          <- Master run script
├── task01/
│   └── task01_basic_docker.sh          <- Task 01: Basic Docker operations
├── nginx_custom/
│   └── html/
│       └── index.html                  <- Custom Nginx HTML page
├── task02/
│   ├── task02a_bridge_network.sh       <- Task 02a: Bridge networking
│   ├── task02b_ipc.sh                  <- Task 02b: IPC offloading
│   ├── task02c_future_offload.sh       <- Task 02c: Future AV offloading
│   ├── ipc/
│   │   ├── ipc_server.py               <- IPC server (edge node)
│   │   ├── ipc_client.py               <- IPC client (UE/mobile)
│   │   ├── Dockerfile.server           <- Server container Dockerfile
│   │   └── Dockerfile.client           <- Client container Dockerfile
│   └── offload_future/
│       ├── av_mec_offload.py           <- AV perception offloading logic
│       ├── Dockerfile.av_server        <- AV MEC server Dockerfile
│       └── Dockerfile.av_client        <- AV vehicle client Dockerfile

================================================================================
NOTES
================================================================================

- Replace [YOUR_DOCKERHUB_USERNAME] and [YOUR_GITHUB_USERNAME] throughout.
- Replace [Member N Full Name] and [XXXXXXXX] with actual group member names/IDs.
- All containers use Ubuntu 22.04 as the base image.
- IPC communication uses Unix Domain Sockets via a shared Docker volume.
- The bridge network uses subnet 192.168.100.0/24 with static IP assignment.

================================================================================

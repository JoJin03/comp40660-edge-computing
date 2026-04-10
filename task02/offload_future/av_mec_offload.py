#!/usr/bin/env python3
"""
=============================================================================
COMP40660 Assignment 2 - Task 02: Future Offloading Scenario
"Autonomous Vehicle Perception Offloading via MEC"
=============================================================================
SCENARIO DESCRIPTION:
  A self-driving vehicle (Container 1 / UE) generates LiDAR point cloud
  data at high frequency. Onboard compute is too constrained for real-time
  object detection in the safety-critical latency window (<10ms).

  The raw point cloud is offloaded to the nearest MEC edge node (Container 2),
  which runs a lightweight object detection pipeline:
    1. Cluster the point cloud (DBSCAN-like density grouping)
    2. Classify clusters as: Vehicle, Pedestrian, Cyclist, or Unknown
    3. Compute distance and bearing to each detected object
    4. Return a structured perception report to the vehicle

  This emulates V2X (Vehicle-to-Everything) MEC integration as defined
  in 3GPP Release 16 and ETSI MEC standards.

=============================================================================
SERVER: runs in Container 2 (MEC Edge Node)
=============================================================================
"""

import socket
import os
import json
import time
import math
import sys
import random
from typing import NamedTuple

SOCKET_PATH = "/ipc/av_mec.sock"

# Object classifier thresholds
SIZE_THRESHOLDS = {
    "Vehicle":     (3.0, 6.5),    # length range in metres
    "Pedestrian":  (0.3, 1.0),
    "Cyclist":     (1.0, 2.5),
}


class PointCluster(NamedTuple):
    x: float       # centroid x (metres from vehicle)
    y: float       # centroid y (metres from vehicle)
    size: float    # approximate bounding box diagonal (metres)
    density: int   # number of LiDAR returns


def classify_object(cluster: PointCluster) -> str:
    """Classify a LiDAR cluster based on its bounding box size."""
    s = cluster.size
    for label, (lo, hi) in SIZE_THRESHOLDS.items():
        if lo <= s < hi:
            return label
    return "Unknown"


def compute_polar(x: float, y: float) -> tuple[float, float]:
    """Compute distance and bearing to an object."""
    distance = round(math.sqrt(x**2 + y**2), 2)
    bearing  = round(math.degrees(math.atan2(y, x)), 2)
    return distance, bearing


def process_point_cloud(points: list[dict]) -> dict:
    """
    Simplified edge-side perception pipeline:
    1. Group points into clusters (by proximity).
    2. Classify each cluster.
    3. Return structured detections.
    """
    t_start = time.perf_counter()

    # Build clusters from the raw point list (simulated; in reality DBSCAN)
    clusters = []
    for p in points:
        clusters.append(PointCluster(
            x=p["x"], y=p["y"],
            size=p["bbox_diag"], density=p["returns"]
        ))

    detections = []
    priority_objects = []
    for i, cl in enumerate(clusters):
        label = classify_object(cl)
        dist, bearing = compute_polar(cl.x, cl.y)
        risk = "HIGH" if dist < 15.0 else ("MEDIUM" if dist < 40.0 else "LOW")
        det = {
            "id":       i + 1,
            "class":    label,
            "distance": dist,
            "bearing":  bearing,
            "size":     cl.size,
            "density":  cl.density,
            "risk":     risk,
        }
        detections.append(det)
        if risk == "HIGH":
            priority_objects.append(det)

    t_end = time.perf_counter()
    compute_ms = round((t_end - t_start) * 1000, 4)

    # Sort by distance (nearest first)
    detections.sort(key=lambda d: d["distance"])

    return {
        "total_objects":   len(detections),
        "high_risk_count": len(priority_objects),
        "detections":      detections,
        "priority":        priority_objects,
        "compute_time_ms": compute_ms,
        "edge_node":       "MEC-Container-2",
        "timestamp_ms":    round(time.time() * 1000),
    }


def run_server():
    if os.path.exists(SOCKET_PATH):
        os.unlink(SOCKET_PATH)
    os.makedirs(os.path.dirname(SOCKET_PATH), exist_ok=True)

    print("[MEC-SERVER] Autonomous Vehicle Perception Edge Server")
    print(f"[MEC-SERVER] Listening on: {SOCKET_PATH}")
    print("[MEC-SERVER] Awaiting LiDAR point cloud from vehicle...")
    sys.stdout.flush()

    srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    srv.bind(SOCKET_PATH)
    srv.listen(5)

    while True:
        conn, _ = srv.accept()
        try:
            raw = b""
            while True:
                chunk = conn.recv(131072)
                if not chunk:
                    break
                raw += chunk

            payload = json.loads(raw.decode())
            points  = payload.get("point_cloud", [])
            frame   = payload.get("frame_id", "?")

            print(f"\n[MEC-SERVER] Frame {frame}: received {len(points)} LiDAR points")
            sys.stdout.flush()

            result = process_point_cloud(points)

            print(f"[MEC-SERVER] Detected {result['total_objects']} objects, "
                  f"{result['high_risk_count']} HIGH-RISK")
            print("[MEC-SERVER] Detections:")
            for d in result["detections"]:
                print(f"   [{d['risk']:6s}] {d['class']:12s}  "
                      f"dist={d['distance']:5.1f}m  bearing={d['bearing']:+6.1f}°")
            print(f"[MEC-SERVER] Compute time: {result['compute_time_ms']:.4f} ms")
            sys.stdout.flush()

            conn.sendall(json.dumps(result).encode())
        except Exception as e:
            print(f"[MEC-SERVER] ERROR: {e}")
            sys.stdout.flush()
        finally:
            conn.close()


# =============================================================================
# CLIENT: runs in Container 1 (Autonomous Vehicle / UE)
# =============================================================================
def generate_lidar_frame(n_objects: int = 12, frame_id: int = 1) -> dict:
    """
    Generate a synthetic LiDAR point cloud frame with n_objects objects.
    Each object is represented as a simplified cluster descriptor.
    """
    random.seed(frame_id)  # reproducible for demo
    points = []
    for _ in range(n_objects):
        obj_type = random.choices(
            ["Vehicle", "Pedestrian", "Cyclist", "Clutter"],
            weights=[4, 3, 2, 1]
        )[0]
        size_map = {
            "Vehicle":    random.uniform(3.2, 6.2),
            "Pedestrian": random.uniform(0.35, 0.9),
            "Cyclist":    random.uniform(1.1, 2.4),
            "Clutter":    random.uniform(0.1, 0.2),
        }
        x = random.uniform(-80, 80)
        y = random.uniform(1, 100)      # always in front of vehicle
        points.append({
            "x": round(x, 2),
            "y": round(y, 2),
            "bbox_diag": round(size_map[obj_type], 3),
            "returns":   random.randint(5, 200),
        })
    return {"frame_id": frame_id, "point_cloud": points}


def run_client():
    print("[AV-CLIENT] Autonomous Vehicle - LiDAR Perception Offloading Demo")
    print(f"[AV-CLIENT] Offloading to MEC Edge Node via: {SOCKET_PATH}")
    print("[AV-CLIENT] Simulating 3 consecutive LiDAR frames...")
    sys.stdout.flush()

    for frame_id in range(1, 4):
        frame_data = generate_lidar_frame(n_objects=14, frame_id=frame_id)
        print(f"\n[AV-CLIENT] Frame {frame_id}: sending {len(frame_data['point_cloud'])} "
              f"point cloud descriptors to edge...")
        sys.stdout.flush()

        # Retry up to 10 times (server may need a moment)
        for attempt in range(10):
            try:
                t0 = time.perf_counter()
                sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                sock.connect(SOCKET_PATH)
                payload = json.dumps(frame_data).encode()
                sock.sendall(payload)
                sock.shutdown(socket.SHUT_WR)

                raw = b""
                while True:
                    chunk = sock.recv(65536)
                    if not chunk:
                        break
                    raw += chunk
                sock.close()
                rtt = (time.perf_counter() - t0) * 1000

                result = json.loads(raw.decode())
                print(f"[AV-CLIENT] Frame {frame_id} result received!")
                print(f"  Total objects detected : {result['total_objects']}")
                print(f"  HIGH-RISK objects      : {result['high_risk_count']}")
                print(f"  Edge compute time      : {result['compute_time_ms']:.4f} ms")
                print(f"  Total offload RTT      : {rtt:.4f} ms")
                if result["priority"]:
                    print("  PRIORITY ALERTS:")
                    for p in result["priority"]:
                        print(f"    -> {p['class']:12s} at {p['distance']:.1f}m "
                              f"bearing {p['bearing']:+.1f}deg [RISK: {p['risk']}]")
                sys.stdout.flush()
                break
            except (FileNotFoundError, ConnectionRefusedError):
                if attempt == 9:
                    print(f"[AV-CLIENT] ERROR: Could not connect after 10 attempts")
                    sys.exit(1)
                print(f"[AV-CLIENT] Waiting for server (attempt {attempt+1}/10)...")
                time.sleep(2)
                sys.stdout.flush()

        time.sleep(0.5)  # Simulate inter-frame gap

    print("\n[AV-CLIENT] All frames processed. Offloading demo complete.")
    sys.stdout.flush()


# =============================================================================
# Entry point - determined by environment variable
# =============================================================================
if __name__ == "__main__":
    role = os.environ.get("AV_ROLE", "client").lower()
    if role == "server":
        run_server()
    else:
        run_client()

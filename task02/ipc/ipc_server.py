#!/usr/bin/env python3
"""
=============================================================================
COMP40660 Assignment 2 - Task 02b: IPC Server (Container 2 - Edge Node)
=============================================================================
This server runs inside Container 2 (the Edge node).

Protocol:
  1. Receives a JSON list of numeric values from Container 1 (the UE/client).
  2. Computes mean, median, and standard deviation of the received values.
  3. Sends the computed statistics back to Container 1 via the same socket.

Unix Domain Socket path: /ipc/comp40660.sock
  (mounted via a shared Docker volume between the two containers)
=============================================================================
"""

import socket
import os
import json
import statistics
import time
import sys

SOCKET_PATH = "/ipc/comp40660.sock"


def compute_statistics(values: list[float]) -> dict:
    """Compute mean, median, and standard deviation of a list of values."""
    n = len(values)
    mean_val   = statistics.mean(values)
    median_val = statistics.median(values)
    stdev_val  = statistics.stdev(values) if n > 1 else 0.0

    return {
        "count":  n,
        "mean":   round(mean_val, 6),
        "median": round(median_val, 6),
        "stdev":  round(stdev_val, 6),
        "min":    round(min(values), 6),
        "max":    round(max(values), 6),
    }


def main():
    # Remove stale socket file if it exists
    if os.path.exists(SOCKET_PATH):
        os.unlink(SOCKET_PATH)

    # Ensure the directory exists
    os.makedirs(os.path.dirname(SOCKET_PATH), exist_ok=True)

    print("[SERVER] COMP40660 Edge IPC Server starting...")
    print(f"[SERVER] Listening on Unix socket: {SOCKET_PATH}")
    print("[SERVER] Waiting for offloading requests from Container 1...")
    sys.stdout.flush()

    # Create Unix Domain Socket (SOCK_STREAM = TCP-like, reliable)
    server_sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    server_sock.bind(SOCKET_PATH)
    server_sock.listen(5)

    session = 0

    while True:
        print(f"\n[SERVER] Waiting for connection (session #{session + 1})...")
        sys.stdout.flush()

        conn, _ = server_sock.accept()
        session += 1

        try:
            t_recv_start = time.perf_counter()

            # Receive data - read until the connection is closed for sending
            raw_data = b""
            while True:
                chunk = conn.recv(65536)
                if not chunk:
                    break
                raw_data += chunk

            t_recv_end = time.perf_counter()

            if not raw_data:
                print("[SERVER] Empty message received, skipping.")
                continue

            # Parse the incoming JSON payload
            payload = json.loads(raw_data.decode("utf-8"))
            values = payload.get("values", [])
            task   = payload.get("task", "statistics")

            print(f"[SERVER] Session #{session}: Received {len(values)} values from Container 1")
            print(f"[SERVER] Task type: {task}")
            print(f"[SERVER] Data receive time: {(t_recv_end - t_recv_start)*1000:.3f} ms")
            print(f"[SERVER] First 10 values: {values[:10]}")
            sys.stdout.flush()

            # Compute statistics
            t_compute_start = time.perf_counter()
            stats = compute_statistics(values)
            t_compute_end = time.perf_counter()
            compute_time = (t_compute_end - t_compute_start) * 1000

            print(f"[SERVER] Computation time: {compute_time:.4f} ms")
            print(f"[SERVER] Results:")
            print(f"           Count  : {stats['count']}")
            print(f"           Mean   : {stats['mean']:.6f}")
            print(f"           Median : {stats['median']:.6f}")
            print(f"           Std Dev: {stats['stdev']:.6f}")
            print(f"           Min    : {stats['min']:.6f}")
            print(f"           Max    : {stats['max']:.6f}")
            sys.stdout.flush()

            # Build response
            response = {
                "session":           session,
                "task":              task,
                "stats":             stats,
                "compute_time_ms":   round(compute_time, 4),
                "receive_time_ms":   round((t_recv_end - t_recv_start) * 1000, 4),
                "status":            "success",
                "edge_node":         "container-2",
            }

            # Re-open connection for response (protocol: reconnect for response)
            # Actually we respond on the same connection
            response_json = json.dumps(response).encode("utf-8")
            conn.sendall(response_json)
            print(f"[SERVER] Response sent back to Container 1 ({len(response_json)} bytes)")
            sys.stdout.flush()

        except json.JSONDecodeError as e:
            print(f"[SERVER] ERROR: Failed to parse JSON: {e}")
            sys.stdout.flush()
        except Exception as e:
            print(f"[SERVER] ERROR: {e}")
            sys.stdout.flush()
        finally:
            conn.close()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
=============================================================================
COMP40660 Assignment 2 - Task 02b: IPC Client (Container 1 - UE/Mobile Device)
=============================================================================
This client runs inside Container 1 (simulating the User Equipment / mobile device).

Protocol:
  1. Generates 50+ parametric sensor values (simulated IoT telemetry).
  2. Sends the values to Container 2 (the Edge server) via Unix Domain Socket.
  3. Receives and displays the computed statistics from Container 2.

This emulates a mobile offloading scenario:
  - The UE (Container 1) cannot compute statistics locally (battery/CPU constrained).
  - The raw data is offloaded to the MEC edge node (Container 2).
  - Processed results are returned to the UE.

Unix Domain Socket path: /ipc/comp40660.sock
=============================================================================
"""

import socket
import json
import random
import time
import sys
import math

SOCKET_PATH = "/ipc/comp40660.sock"
NUM_VALUES  = 60   # Send 60 parametric values (>= 50 as required)


def generate_sensor_data(n: int) -> list[float]:
    """
    Generate n simulated IoT sensor readings.
    Simulates temperature readings (Celsius) with realistic noise:
      - Base temperature: 22°C
      - Diurnal variation: sinusoidal ±5°C
      - Random noise: ±1.5°C Gaussian
    """
    values = []
    for i in range(n):
        # Simulate a 24-hour sinusoidal temperature cycle
        hour = (i / n) * 24
        base       = 22.0
        diurnal    = 5.0 * math.sin(2 * math.pi * (hour - 6) / 24)
        noise      = random.gauss(0, 1.5)
        temp       = base + diurnal + noise
        values.append(round(temp, 4))
    return values


def send_offload_request(values: list[float], task: str = "statistics") -> dict:
    """
    Connect to the IPC server (Container 2) and send a computation offloading request.
    Returns the response dictionary with computed statistics.
    """
    payload = json.dumps({
        "task":   task,
        "values": values,
        "source": "container-1",
        "count":  len(values),
    }).encode("utf-8")

    t_total_start = time.perf_counter()

    # Connect to the Unix Domain Socket
    client_sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    client_sock.connect(SOCKET_PATH)

    t_connect_end = time.perf_counter()

    # Send payload
    client_sock.sendall(payload)
    client_sock.shutdown(socket.SHUT_WR)  # Signal end of send

    t_send_end = time.perf_counter()

    # Receive response
    raw_response = b""
    while True:
        chunk = client_sock.recv(65536)
        if not chunk:
            break
        raw_response += chunk

    t_recv_end = time.perf_counter()
    client_sock.close()

    response = json.loads(raw_response.decode("utf-8"))
    response["total_rtt_ms"] = round((t_recv_end - t_total_start) * 1000, 4)
    response["send_time_ms"] = round((t_send_end - t_connect_end) * 1000, 4)

    return response


def display_results(values: list[float], response: dict):
    """Pretty-print the offloading results at Container 1."""
    stats = response.get("stats", {})
    print("\n" + "=" * 60)
    print(" COMP40660 - Mobile Offloading Results (Container 1)")
    print("=" * 60)
    print(f"\n  Task          : {response.get('task', 'N/A')}")
    print(f"  Session       : #{response.get('session', '?')}")
    print(f"  Values sent   : {len(values)}")
    print(f"  Edge node     : {response.get('edge_node', 'N/A')}")
    print()
    print("  --- Data Sent ---")
    print(f"  Values        : {values}")
    print()
    print("  --- Statistics (computed at Edge / Container 2) ---")
    print(f"  Count         : {stats.get('count', 'N/A')}")
    print(f"  Mean          : {stats.get('mean', 'N/A'):.6f}")
    print(f"  Median        : {stats.get('median', 'N/A'):.6f}")
    print(f"  Std Deviation : {stats.get('stdev', 'N/A'):.6f}")
    print(f"  Minimum       : {stats.get('min', 'N/A'):.6f}")
    print(f"  Maximum       : {stats.get('max', 'N/A'):.6f}")
    print()
    print("  --- Performance ---")
    print(f"  Compute time at edge  : {response.get('compute_time_ms', 'N/A')} ms")
    print(f"  Receive time at edge  : {response.get('receive_time_ms', 'N/A')} ms")
    print(f"  Data send time (UE)   : {response.get('send_time_ms', 'N/A')} ms")
    print(f"  Total RTT             : {response.get('total_rtt_ms', 'N/A')} ms")
    print(f"  Offload status        : {response.get('status', 'N/A').upper()}")
    print("=" * 60 + "\n")


def main():
    print("[CLIENT] COMP40660 UE/Client (Container 1) - Mobile Offloading Demo")
    print(f"[CLIENT] Generating {NUM_VALUES} sensor readings...")

    # Generate simulated sensor data
    values = generate_sensor_data(NUM_VALUES)
    print(f"[CLIENT] Generated values (first 10): {values[:10]}")
    print(f"[CLIENT] Sending to edge node via IPC socket: {SOCKET_PATH}")
    sys.stdout.flush()

    # Retry connection up to 10 times (server may not be ready yet)
    max_retries = 10
    for attempt in range(1, max_retries + 1):
        try:
            response = send_offload_request(values, task="iot_temperature_stats")
            break
        except (FileNotFoundError, ConnectionRefusedError) as e:
            if attempt == max_retries:
                print(f"[CLIENT] ERROR: Could not connect after {max_retries} attempts: {e}")
                sys.exit(1)
            print(f"[CLIENT] Server not ready (attempt {attempt}/{max_retries}), retrying in 2s...")
            time.sleep(2)

    # Display results back at Container 1
    display_results(values, response)


if __name__ == "__main__":
    main()

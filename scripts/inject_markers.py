#!/usr/bin/env python3
import json
import os

def inject_markers_into_cast(cast_path, markers):
    print(f"Injecting markers into {cast_path}...")
    if not os.path.exists(cast_path):
        print(f"Error: {cast_path} does not exist.")
        return
        
    try:
        with open(cast_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
    except Exception as e:
        print(f"Failed to read cast file: {e}")
        return

    header = None
    events = []  # list of tuples: (timestamp, event_line_str)
    
    # Strip any existing markers of type "m" to avoid duplication
    for line in lines:
        line_str = line.strip()
        if not line_str:
            continue
        try:
            data = json.loads(line_str)
            if isinstance(data, dict):
                header = line_str
            elif isinstance(data, list):
                if len(data) >= 2 and data[1] == "m":
                    # Skip existing marker event to prevent duplicates
                    continue
                timestamp = float(data[0])
                events.append((timestamp, line_str))
            else:
                events.append((0.0, line_str))
        except Exception:
            events.append((0.0, line_str))
            
    # Add new markers
    for timestamp, label in markers:
        marker_event = [timestamp, "m", label]
        events.append((timestamp, json.dumps(marker_event)))
        
    # Sort chronologically by timestamp
    events.sort(key=lambda x: x[0])
    
    try:
        with open(cast_path, "w", encoding="utf-8") as f:
            if header:
                f.write(header + "\n")
            for _, event_str in events:
                f.write(event_str + "\n")
        print(f"Successfully injected {len(markers)} markers into {cast_path}!")
    except Exception as e:
        print(f"Failed to write updated cast file: {e}")

def main():
    cast_path = "demo_walkthrough.cast"
    
    # Precise timeline start timestamps (matching loop entries)
    markers = [
        (1.5, "Phase 1: Planning & Requirements"),
        (18.5, "Phase 2: Design & Architecture"),
        (25.2, "Phase 3: Development & Coding"),
        (37.0, "Phase 4: Code Review & QA"),
        (59.7, "Phase 5: Testing"),
        (78.4, "Phase 6: CI/CD & Deployment"),
        (90.4, "Phase 7: Operations & SRE"),
        (97.3, "Phase 8: Security & Governance")
    ]
    
    inject_markers_into_cast(cast_path, markers)

if __name__ == "__main__":
    main()

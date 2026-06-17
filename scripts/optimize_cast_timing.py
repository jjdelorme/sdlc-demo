#!/usr/bin/env python3
import sys
import os
import json

def optimize_cast(input_path, output_path=None):
    if not output_path:
        output_path = input_path

    print(f"Optimizing asciicast: {input_path} -> {output_path}")
    if not os.path.exists(input_path):
        print(f"Error: file not found: {input_path}")
        return False

    try:
        with open(input_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
    except Exception as e:
        print(f"Failed to read input cast file: {e}")
        return False

    if not lines:
        print("Error: empty cast file.")
        return False

    # First line must be the header
    try:
        header = json.loads(lines[0].strip())
        if not isinstance(header, dict):
            raise ValueError("Header is not a JSON object")
    except Exception as e:
        print(f"Error: invalid asciicast header on line 1: {e}")
        return False

    new_events = []
    prev_orig_time = None
    accum_time = 0.0

    # Read and parse event lines
    for idx, line in enumerate(lines[1:], start=2):
        line_str = line.strip()
        if not line_str:
            continue
        try:
            event = json.loads(line_str)
            if not isinstance(event, list) or len(event) < 3:
                # Keep non-standard lines as-is
                new_events.append(line_str)
                continue
            
            orig_time = float(event[0])
            event_type = event[1]
            event_data = event[2]

            if prev_orig_time is None:
                # First event
                dt = orig_time
                prev_orig_time = orig_time
            else:
                dt = orig_time - prev_orig_time
                prev_orig_time = orig_time

            # Apply timing optimization rules
            dt_new = dt

            if event_type == "o":  # Terminal output
                if dt > 3.0:
                    # Compress thinking/wait/build gaps to exactly 3.0 seconds
                    dt_new = 3.0
                    print(f"Line {idx}: Compressed gap of {dt:.2f}s down to 3.0s")
                elif 0.02 < dt <= 0.25 and len(event_data) <= 2:
                    # Normalize keyboard typing speed
                    dt_new = 0.05
            elif event_type == "m":  # Markers
                # Maintain or scale markers cleanly
                if dt > 3.0:
                    dt_new = 3.0

            accum_time += dt_new
            event[0] = round(accum_time, 6)
            new_events.append(json.dumps(event))

        except Exception as e:
            # If any parsing issue, fallback to original line
            new_events.append(line_str)

    # Write optimized cast
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(json.dumps(header) + "\n")
            for ev_str in new_events:
                f.write(ev_str + "\n")
        print(f"Successfully optimized and saved! Total runtime compressed from {prev_orig_time:.2f}s to {accum_time:.2f}s.")
        return True
    except Exception as e:
        print(f"Failed to write optimized cast: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 optimize_cast_timing.py <path_to_cast_file> [output_path]")
        sys.exit(1)
    
    in_file = sys.argv[1]
    out_file = sys.argv[2] if len(sys.argv) > 2 else None
    success = optimize_cast(in_file, out_file)
    sys.exit(0 if success else 1)

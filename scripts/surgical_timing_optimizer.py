#!/usr/bin/env python3
import sys
import os
import json
import re

def surgical_optimize_cast(input_path, output_path=None):
    if not output_path:
        output_path = input_path

    print(f"Surgically optimizing asciicast: {input_path} -> {output_path}")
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

    # Parse header
    try:
        header = json.loads(lines[0].strip())
    except Exception as e:
        print(f"Error: invalid asciicast header on line 1: {e}")
        return False

    new_events = []
    prev_orig_time = None
    accum_time = 0.0

    model_active = False
    
    # State tracking metrics
    user_keystroke_count = 0
    model_frame_count = 0
    total_original_duration = 0.0

    # Indicators for model-active states
    model_keywords = [
        "Thinking...", "Generating...", "Working...", "Performing...", "Testing...", "Loading...",
        "dotnet build", "dotnet test", "git add", "git commit", "git tag",
        "Evaluating alternative", "Modernizing the legacy", "Testing (", "succeeded in",
        "[SRE Healing]", "[SRE Action]", "[SRE Diagnostic]"
    ]

    for idx, line in enumerate(lines[1:], start=2):
        line_str = line.strip()
        if not line_str:
            continue
        try:
            event = json.loads(line_str)
            if not isinstance(event, list) or len(event) < 3:
                new_events.append(line_str)
                continue
            
            orig_time = float(event[0])
            event_type = event[1]
            event_data = event[2]

            if prev_orig_time is None:
                dt = orig_time
                prev_orig_time = orig_time
            else:
                dt = orig_time - prev_orig_time
                prev_orig_time = orig_time

            total_original_duration += dt
            dt_new = dt

            # Only optimize terminal output events
            if event_type == "o":
                # 1. Detect if model is actively working/generating
                has_braille_spinner = any('\u2800' <= char <= '\u28ff' for char in event_data)
                has_model_keywords = any(kw in event_data for kw in model_keywords)
                
                # Check if this is a massive chunk of text being printed rapidly (definitely model output)
                is_large_chunk = len(event_data) > 120 or (len(event_data) > 40 and dt < 0.01)

                if has_braille_spinner or has_model_keywords or is_large_chunk:
                    if not model_active:
                        print(f"Line {idx}: Model activity detected (Braille: {has_braille_spinner}, Keywords: {has_model_keywords}, LargeChunk: {is_large_chunk}). Switching to MODEL_ACTIVE.")
                        model_active = True

                # 2. Detect transitions back to idle/user typing state
                # If we hit a very long quiet gap, or we see the main prompt returning
                is_prompt_return = (event_data == ">" or event_data == " >" or " B> " in event_data) and len(event_data) < 15
                if dt > 3.5 or is_prompt_return:
                    if model_active:
                        print(f"Line {idx}: Long quiet gap ({dt:.2f}s) or prompt return detected. Switching to USER_TYPING.")
                        model_active = False

                # 3. Apply surgical timing rules based on state
                if model_active:
                    model_frame_count += 1
                    if dt > 1.2:
                        # Compress long thinking, build, or compile gaps down to a snappy 0.15 seconds
                        dt_new = 0.15
                        # print(f"Line {idx} [MODEL_ACTIVE]: Compressed gap of {dt:.2f}s down to 0.15s")
                    else:
                        # Speed up printing/spinner updates by 8x (divide dt by 8)
                        dt_new = dt * 0.125
                else:
                    user_keystroke_count += 1
                    # User is typing or reading the screen
                    if dt > 3.0:
                        # Hesitation/reading pause: compress to a perfect 1.2s (gives time to read, but keeps it moving!)
                        dt_new = 1.2
                        # print(f"Line {idx} [USER_TYPING]: Compressed hesitation gap of {dt:.2f}s down to 1.2s")
                    elif dt > 0.4:
                        # Typing pause between characters: cap at 0.4s to maintain organic rhythm without awkward hangs
                        dt_new = 0.4

            elif event_type == "m":  # Markers
                if dt > 2.0:
                    dt_new = 1.0

            accum_time += dt_new
            event[0] = round(accum_time, 6)
            new_events.append(json.dumps(event))

        except Exception as e:
            new_events.append(line_str)

    # Write optimized cast
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(json.dumps(header) + "\n")
            for ev_str in new_events:
                f.write(ev_str + "\n")
        
        print("\n=================== OPTIMIZATION SUMMARY ===================")
        print(f"Input file:               {input_path}")
        print(f"Output file:              {output_path}")
        print(f"Original Video Duration:  {total_original_duration:.2f}s ({total_original_duration/60:.2f} minutes)")
        print(f"Surgical Video Duration:  {accum_time:.2f}s ({accum_time/60:.2f} minutes)")
        print(f"Total Time Saved:         {total_original_duration - accum_time:.2f}s ({(total_original_duration - accum_time)/60:.2f} minutes)")
        print(f"Compression Ratio:        {total_original_duration / accum_time:.2f}x faster overall")
        print(f"Keystrokes Kept Natural:  {user_keystroke_count} events")
        print(f"Model Frames Accelerated: {model_frame_count} events")
        print("============================================================\n")
        return True
    except Exception as e:
        print(f"Failed to write optimized cast: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 surgical_timing_optimizer.py <path_to_cast_file> [output_path]")
        sys.exit(1)
    
    in_file = sys.argv[1]
    out_file = sys.argv[2] if len(sys.argv) > 2 else None
    success = surgical_optimize_cast(in_file, out_file)
    sys.exit(0 if success else 1)

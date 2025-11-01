import subprocess
import time
import identify
import utils
def timebased_mute(timestamps_list, duration):
    if not timestamps_list:
        return

    print("time-based mute active...")

    try:
        while True:
            if not playing_linux():
                time.sleep(0.5)
                continue

            current_pos = utils.time_to_seconds(get_current_position_linux())

            duration = utils.time_to_seconds(duration) 
            if duration and current_pos >= duration:
                break

            mute_now = any(start <= current_pos <= end for start, end in timestamps_list)
            if mute_now:
                print(mute_now)
            mute_state = "true" if mute_now else "false"

            subprocess.run(["pactl", "set-sink-mute", "@DEFAULT_SINK@", mute_state])

            time.sleep(0.3)

    finally:

        subprocess.run(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "false"])
        print("Time-based mute stopped, audio unmuted.")

def get_current_position_linux():
    return subprocess.run([
            "playerctl", "metadata",
            '--format={{duration(position)}}'
        ], 
        capture_output=True, text=True).stdout.strip()

def playing_linux():
    return (subprocess.run(["playerctl", "status"], capture_output=True, text=True).stdout.strip()!="Paused")


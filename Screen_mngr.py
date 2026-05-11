# import time
# def display(Mode, line=None, track=None, artist=None):
#     match Mode:
#         case "STANDBY":
#             display_out("Spotify Loading")
#         case "Title":
#             display_out(f"{track} by {artist}")
#         case "Lyric":
#             display_out(line)
# def display_out(line):
#     print(line)




import serial
import serial.tools.list_ports
import time

# ── Serial config ──────────────────────────────────────────────
BAUD_RATE = 9600
PORT = None  # Set to e.g. "COM3" or "/dev/ttyUSB0" to skip auto-detect

def find_port():
    """Auto-detect the first available serial port."""
    ports = serial.tools.list_ports.comports()
    if ports:
        return ports[0].device
    return None

def init_serial():
    global PORT
    if PORT is None:
        PORT = find_port()
    if PORT is None:
        print("No serial port found. Running in print-only mode.")
        return None
    try:
        s = serial.Serial(PORT, BAUD_RATE, timeout=1)
        time.sleep(2)  # Wait for device to reset after connection
        print(f"Serial connected on {PORT} at {BAUD_RATE} baud.")
        return s
    except serial.SerialException as e:
        print(f"Serial init failed: {e}. Running in print-only mode.")
        return None

ser = init_serial()

# ── Internal state ─────────────────────────────────────────────
_paused = False

# ── Serial send ────────────────────────────────────────────────
def send(text):
    """Send a string over serial terminated with newline. Falls back to print."""
    if ser and ser.is_open:
        try:
            ser.write((text + "\n").encode("utf-8"))
        except serial.SerialException as e:
            print(f"Serial write error: {e}")
            print(text)
    else:
        print(text)

# ── Public API ─────────────────────────────────────────────────
def display(mode, line=None, track=None, artist=None):
    global _paused
    match mode:
        case "STANDBY":
            _paused = False
            send("STANDBY")

        case "Title":
            _paused = False
            send(f"TRACK:{track} by {artist}")

        case "Lyric":
            if not _paused:
                print(f"Sending {line}")
                if line == "<<NOTES>>":
                    send("NOTES")
                else:
                    send(f"LYRIC:{line}")

        case "PAUSED":
            _paused = True
            send("PAUSED")

        case "RESUMED":
            _paused = False
            send("RESUMED")

def is_paused():
    """Returns True if playback is currently paused."""
    return _paused

def close():
    """Call on program exit to cleanly close the serial port."""
    if ser and ser.is_open:
        ser.close()
        print("Serial port closed.")

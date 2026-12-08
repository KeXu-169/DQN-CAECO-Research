# esp_link.py - giao tiep Serial co so thu tu voi ESP32-S3
import time, serial
class ESP:
    def __init__(self, port, baud=115200):
        self.ser = serial.Serial(port, baud, timeout=3); time.sleep(3); self.ser.reset_input_buffer(); self.seq = 0
    def ask(self, cmd, values, fmt="{:.6f}"):
        self.seq += 1; sid = self.seq
        msg = (f"{cmd},{sid}," + ",".join(fmt.format(v) for v in values) + "\n").encode()
        for _ in range(5):
            self.ser.write(msg); t_end = time.time() + 5
            while time.time() < t_end:
                line = self.ser.readline().decode(errors="ignore").strip(); p = line.split(",")
                if len(p) == 3 and all(x.lstrip("-").isdigit() for x in p):
                    if int(p[0]) == sid: return int(p[1]), int(p[2])
                    continue
                if line: print("ESP32 tra ve:", line)
        raise SystemExit("ESP32 khong phan hoi: kiem tra USB CDC On Boot = Enabled, dung cong COM, da dong Serial Monitor")

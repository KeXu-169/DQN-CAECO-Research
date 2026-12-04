# esp32_resources.py - do tai nguyen ESP32-S3 khi chay GRU + DQN
# Dung: python esp32_resources.py COM5
import sys, numpy as np
from esp_link import ESP
esp = ESP(sys.argv[1])
X = np.load("test_windows.npy")[:50]
heap_total, flash_total = esp.ask("H", [0])
free0, _ = esp.ask("M", [0])
tg = [esp.ask("G", w.flatten(), fmt="{:.4f}")[1] for w in X]
td = [esp.ask("D", [1, 1, 0, 0, 0.12, 1, 0.05])[1] for _ in range(50)]
free1, minfree = esp.ask("M", [0])
g, dq = np.median(tg) / 1e3, np.median(td) / 1e3
used_peak = heap_total - minfree
print(f"Tong heap / con trong        : {heap_total/1024:.1f} KB / {free1/1024:.1f} KB (thap nhat {minfree/1024:.1f} KB)")
print(f"Heap dang dung (dinh)        : {used_peak/1024:.1f} KB = {used_peak/heap_total*100:.1f} %")
print(f"Dung luong flash cua chip    : {flash_total/1024/1024:.0f} MB")
print(f"Thoi gian suy luan           : GRU {g:.2f} ms, DQN {dq:.2f} ms")
print(f"Ty le CPU dung (chu ky 600 s): {(g + dq) / 600000 * 100:.4f} %")
print("Gui kem 2 dong 'Sketch uses ...' va 'Global variables use ...' trong khung Output cua Arduino IDE")

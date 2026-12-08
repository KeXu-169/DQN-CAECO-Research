// edge_ai_esp32.ino - Chay GRU va DQN-CAECO tren ESP32-S3 (thay vai tro suy luan cua Edge)
// Lenh DQN: "D,<id>,s1..s7\n"            -> "<id>,<hanh dong 0-3>,<us>"
// Lenh replay 114 chu ky (logic quyet dinh cua Edge):
//   "I,<id>,<phut lan goi Cloud gan nhat>\n"  -> khoi tao trang thai
//   "R,<id>,<phut>,pN,pW,pD,net,cpu,ram\n"     -> "<id>,<hanh dong>,<us>,<severity*1e4>,<cooldown*1e4>,<so canh bao lien tiep>"
// Lenh "H,<id>,0" -> "<id>,<tong heap (byte)>,<dung luong flash (byte)>"
// Lenh bo nho: "M,<id>,0\n"        -> "<id>,<heap trong (byte)>,<heap trong thap nhat (byte)>"
// Lenh GRU: "G,<id>,x1..x165\n"          -> "<id>,<nhan 0-2>,<us>"   (15 mau x 11 dac trung, gia tri tho chua chuan hoa)
#include "dqn_weights.h"
#include "gru_weights.h"
#include <math.h>
#define H 64
static float h1[128], h2[128];
int dqn_act(const float *x) {
  float q[4];
  for (int i = 0; i < 128; i++) { float s = DQN_B1[i]; for (int j = 0; j < 7; j++) s += DQN_W1[i*7+j]*x[j]; h1[i] = s > 0 ? s : 0; }
  for (int i = 0; i < 128; i++) { float s = DQN_B2[i]; for (int j = 0; j < 128; j++) s += DQN_W2[i*128+j]*h1[j]; h2[i] = s > 0 ? s : 0; }
  int best = 0;
  for (int i = 0; i < 4; i++) { float s = DQN_B3[i]; for (int j = 0; j < 128; j++) s += DQN_W3[i*128+j]*h2[j]; q[i] = s; if (s > q[best]) best = i; }
  return best;
}
static inline float sigm(float v) { return 1.0f / (1.0f + expf(-v)); }
// 1 buoc GRU (ONNX, linear_before_reset=1, thu tu cong z, r, h)
static void gru_step(const float *W, const float *R, const float *B, int nin, const float *x, float *h) {
  static float gx[3*H], gh[3*H], hn[H];
  for (int i = 0; i < 3*H; i++) {
    float a = B[i], b = B[3*H+i];
    for (int j = 0; j < nin; j++) a += W[i*nin+j]*x[j];
    for (int j = 0; j < H; j++)   b += R[i*H+j]*h[j];
    gx[i] = a; gh[i] = b;
  }
  for (int i = 0; i < H; i++) {
    float z = sigm(gx[i] + gh[i]), r = sigm(gx[H+i] + gh[H+i]);
    float n = tanhf(gx[2*H+i] + r*gh[2*H+i]);
    hn[i] = (1 - z)*n + z*h[i];
  }
  for (int i = 0; i < H; i++) h[i] = hn[i];
}
int gru_classify(const float *raw) {        // raw: 15 x 11
  float ha[H] = {0}, hb[H] = {0}, x[11];
  for (int t = 0; t < 15; t++) {
    for (int k = 0; k < 11; k++) x[k] = (raw[t*11+k] - GRU_MEAN[k]) / GRU_SCALE[k];
    gru_step(GRU1_W, GRU1_R, GRU1_B, 11, x, ha);
    gru_step(GRU2_W, GRU2_R, GRU2_B, H, ha, hb);
  }
  int best = 0; float lg[3];
  for (int c = 0; c < 3; c++) { float s = GRU_FC_B[c]; for (int j = 0; j < H; j++) s += GRU_FC_W[c*H+j]*hb[j]; lg[c] = s; if (s > lg[best]) best = c; }
  return best;
}
static float buf[166];
// ---- Trang thai van hanh giong Edge ----
static float last_call_min = -1e9; static int consec = 0;
static const float SEV_W[3] = {0.0f, 0.5f, 1.0f};
void edge_cycle(long id, const float *v) {      // v: phut, pN, pW, pD, net, cpu, ram
  int64_t t0 = esp_timer_get_time();
  int c = 0; for (int i = 1; i < 3; i++) if (v[1+i] > v[1+c]) c = i;
  float sev = 0; for (int i = 0; i < 3; i++) sev += v[1+i] * SEV_W[i];
  consec = (c > 0) ? (consec < 20 ? consec + 1 : 20) : 0;
  float mins = v[0] - last_call_min; if (mins > 120.0f) mins = 120.0f;
  float st[7] = {SEV_W[c], sev, v[4], v[5], v[6], mins / 120.0f, consec / 20.0f};
  int a = dqn_act(st);
  if (a > 0) last_call_min = v[0];               // P1, P2, P3 deu tinh la lan goi Cloud
  int64_t dt = esp_timer_get_time() - t0;
  Serial.printf("%ld,%d,%lld,%ld,%ld,%d\n", id, a, dt, lroundf(sev * 1e4f), lroundf(st[5] * 1e4f), consec);
}
void setup() { Serial.setRxBufferSize(4096); Serial.begin(115200); Serial.setTimeout(3000); }
void loop() {
  if (!Serial.available()) return;
  String line = Serial.readStringUntil('\n'); line.trim(); if (line.length() < 3) return;
  char cmd = line[0]; int k = 0, start = 2, need = (cmd == 'G') ? 166 : (cmd == 'M' || cmd == 'I' || cmd == 'H') ? 2 : (cmd == 'R') ? 8 : 8;
  for (int i = 2; i <= (int)line.length() && k < need; i++)
    if (i == (int)line.length() || line[i] == ',') { buf[k++] = line.substring(start, i).toFloat(); start = i + 1; }
  if (k != need || (cmd != 'G' && cmd != 'D' && cmd != 'M' && cmd != 'I' && cmd != 'R' && cmd != 'H')) { Serial.println("ERR"); return; }
  long id = (long)buf[0];
  if (cmd == 'I') { last_call_min = buf[1]; consec = 0; Serial.printf("%ld,0,0\n", id); return; }
  if (cmd == 'R') { edge_cycle(id, buf + 1); return; }
  if (cmd == 'H') { Serial.printf("%ld,%u,%u\n", id, (unsigned)ESP.getHeapSize(), (unsigned)ESP.getFlashChipSize()); return; }
  if (cmd == 'M') { Serial.printf("%ld,%u,%u\n", id, (unsigned)ESP.getFreeHeap(), (unsigned)ESP.getMinFreeHeap()); return; }
  int64_t t0 = esp_timer_get_time();
  int out = (cmd == 'G') ? gru_classify(buf + 1) : dqn_act(buf + 1);
  int64_t dt = esp_timer_get_time() - t0;
  Serial.printf("%ld,%d,%lld\n", id, out, dt);
}

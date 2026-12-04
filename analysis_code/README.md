# Code thực nghiệm bổ sung DQN-CAECO

Chạy bằng Python 3.11, cần: stable-baselines3, gymnasium, torch, onnxruntime, numpy, pandas, scipy, matplotlib, python-docx.

## Thứ tự chạy

| Bước | Lệnh | Ra file |
|---|---|---|
| 1. Tạo chuỗi dữ liệu thật 10 phút | `python prepare_trace.py` | `trace_steps.npz` |
| 2. Huấn luyện nhiều seed (A3) | `python train_seeds.py sim 0` ... `python train_seeds.py trace 9` | `models/dqn_sim_seed*.zip`, `models/dqn_trace_seed*.zip` |
| 3. Dò tham số rule (A2) | `python tune_rule.py sim`, `python tune_rule_cv.py` | `results/A2_rule_grid_sim.csv`, `results/A2_rule_cv_*.csv` |
| 4. So sánh trên mô phỏng (A2, A3, A6) | `python exp_sim.py` | `results/A2A3_sim_table.csv`, `results/A6_sim_stats.csv` |
| 5. So sánh trên dữ liệu thật (A1, A6) | `python exp_trace.py` | `results/A1_trace_test_table.csv`, `results/A6_trace_test_*.csv` |
| 6. Huấn luyện DQN có xét mạng | `python train_net.py 0` ... `python train_net.py 9` | `models/dqn_net_seed*.zip` |
| 7. Kịch bản mạng và tải Edge (A4, A5) | `python exp_net.py` | `results/A4A5_net_*.csv`, `results/A6_net_stats.csv` |
| 8. Ablation, độ nhạy reward (B1, B2) | `python ablation.py` | `results/B1B2_*.csv` |
| 9. Nhiều Edge node (B5) | `python b5_multinode.py` | `results/B5_multinode.csv` |
| 10. Vẽ hình | `python make_figs.py` | `figures/` |
| 11. Xuất file Word | `python report.py` | `Ket_qua_thuc_nghiem_bo_sung.docx` |

## Các file chính

- `env.py`, `config.py`: môi trường mô phỏng của luận văn (giữ nguyên).
- `trace_env.py`: môi trường chạy trên chuỗi dữ liệu thật.
- `net_model.py`, `env_net.py`: mô hình mạng 5 mức (thời gian phản hồi lấy theo số đo trên Raspberry Pi 5) và môi trường có xét mạng.
- `tuned.py`: đọc tham số rule tốt nhất đã dò.
- `results_v1/`: kết quả lần chạy đầu (5 seed, mô hình mạng chưa hiệu chỉnh) để đối chiếu.
- `policies.py`, `policies_net.py`: các rule-based dùng để so sánh.
- `metrics.py`, `stats_utils.py`: tính chỉ số, bootstrap CI, Wilcoxon.
- `pi_tests/`: script chạy trên Raspberry Pi 5 (`pi_load_test.py`: tải nền bằng stress-ng; `pi_net_test.py`: giả lập mạng bằng tc netem, chạy với sudo).
- `results/pi_*.csv`: kết quả đo trên Raspberry Pi 5.

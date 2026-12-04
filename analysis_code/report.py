# Tao file Word bao cao ket qua thuc nghiem bo sung tu cac file CSV trong results/ va hinh trong figures/
import pandas as pd, numpy as np
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

d = Document()
st = d.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(13); st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
st.paragraph_format.space_after = Pt(4); st.paragraph_format.line_spacing = 1.2
for s in d.sections: s.left_margin = Cm(3); s.right_margin = Cm(2); s.top_margin = s.bottom_margin = Cm(2)
fig_no = [0]; tab_no = [0]

def head(t, size=14):
    p = d.add_paragraph(); r = p.add_run(t); r.bold = True; r.font.size = Pt(size); p.paragraph_format.space_before = Pt(10)
def sub(t):
    p = d.add_paragraph(); r = p.add_run(t); r.bold = True; r.italic = True
def para(t): d.add_paragraph(t)
def dash(t): d.add_paragraph("- " + t)
def fig(name, cap):
    fig_no[0] += 1; d.add_picture(f"figures/{name}.png", width=Cm(16)); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = d.add_paragraph(f"Hình {fig_no[0]}. {cap}"); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.runs[0].italic = True
def table(cap, header, rows):
    tab_no[0] += 1; p = d.add_paragraph(f"Bảng {tab_no[0]}. {cap}"); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.runs[0].italic = True
    t = d.add_table(rows=1, cols=len(header)); t.style = "Table Grid"
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]; c.text = h; c.paragraphs[0].runs[0].bold = True
    for r in rows:
        cells = t.add_row().cells
        for i, v in enumerate(r): cells[i].text = str(v)
    t.autofit = False; W = 16.0; first = 4.2 if len(header) > 2 else 8.0; rest = (W - first) / (len(header) - 1)
    for row in t.rows:
        for j, c in enumerate(row.cells):
            c.width = Cm(first if j == 0 else rest)
            for pp in c.paragraphs:
                pp.paragraph_format.space_after = Pt(0)
                for rr in pp.runs: rr.font.size = Pt(11.5)
    d.add_paragraph()
f0 = lambda x: f"{x:.0f}"; f1 = lambda x: f"{x:.1f}"; f2 = lambda x: f"{x:.2f}"

# ---------------- Tieu de ----------------
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; r = p.add_run("KẾT QUẢ CÁC THỰC NGHIỆM BỔ SUNG"); r.bold = True; r.font.size = Pt(15)

para("Các thực nghiệm được ghi lại theo thứ tự A1–A6, B1–B6. Mỗi mục gồm: cần làm gì, quy trình làm, kết quả và nhận xét.")
table("Các thực nghiệm đã làm", ["Mục", "Thực nghiệm", "Tình trạng"], [
    ["A1", "Mô phỏng DQN dựa trên dữ liệu thực (trace-driven)", "Đã làm"],
    ["A2", "Rule-based mạnh (cooldown, hysteresis)", "Đã làm"],
    ["A3", "Huấn luyện nhiều seed", "Đã làm (10 seed)"],
    ["A4", "Điều kiện mạng thay đổi", "Đã làm (mô phỏng + đo trên Raspberry Pi 5)"],
    ["A5", "Tài nguyên Edge thay đổi", "Đã làm (mô phỏng + đo trên Raspberry Pi 5)"],
    ["A6", "Phân tích thống kê", "Đã làm"],
    ["B1", "Ablation study", "Đã làm"],
    ["B2", "Độ nhạy của reward", "Đã làm"],
    ["B3", "Đo thời gian suy luận, CPU, RAM", "Đã làm"],
    ["B4", "Điện năng tiêu thụ", "Chưa làm (chưa có thiết bị đo công suất)"],
    ["B5", "Nhiều Edge node", "Đã làm (mô phỏng)"],
    ["B6", "Triển khai trên ESP32-S3", "Đã làm"]])

head("Tên gọi dùng trong báo cáo")
para("Các cách điều phối được đem ra so sánh:")
dash("Rule-based (luận văn): luật cố định đã dùng trong luận văn, Danger thì P3, Warning thì P1 hoặc P2, bình thường thì P0.")
dash("Rule + cooldown 10/20/30 phút: luật trên nhưng sau mỗi lần gọi Cloud phải chờ đủ thời gian cooldown mới gọi lại, có thêm hysteresis (cần vài chu kỳ bình thường liên tiếp mới hạ mức). Danger vẫn luôn được xử lý P3 ngay.")
dash("Rule tốt nhất: luật có cooldown nhưng được dò tham số trên tập validation (cooldown, số Warning liên tiếp để lên P2, số chu kỳ hysteresis). Kết quả dò được: cooldown 10 phút, lên P2 từ Warning thứ 3, hysteresis 1 chu kỳ (ký hiệu C10 K3 H1).")
dash("DQN-CAECO (mô hình luận văn): mô hình DQN đã báo cáo trong luận văn, huấn luyện trên môi trường mô phỏng.")
dash("DQN huấn luyện trace-driven: cùng cấu trúc và tham số với DQN-CAECO nhưng huấn luyện trên chuỗi dữ liệu của tập train (giai đoạn tháng 6, dữ liệu tổng hợp theo mô hình vật lý, đi theo đúng thứ tự thời gian thay vì sinh ngẫu nhiên độc lập từng bước); mô hình chỉ được đánh giá (không huấn luyện) trên chuỗi dữ liệu thật của tập validation/test, đúng quy ước không rò rỉ đã dùng cho GRU/LSTM (Bảng 4).")
dash("DQN-CAECO có xét mạng: phiên bản mở rộng dùng cho A4, A5. Giữ nguyên reward của luận văn và thêm các khoản phạt khi gọi Cloud thất bại (−15), theo độ trễ (0.2 × số giây) và khi gọi Cloud lúc CPU Edge trên 85% (−5). Lần gọi thất bại thì không được tính là đã gọi Cloud.")
dash("DQN không xét mạng: DQN huấn luyện với reward gốc của luận văn, dùng để so sánh với bản có xét mạng.")
para("Các số liệu dùng để so sánh: reward trung bình mỗi episode, số lần gọi Cloud, số cảnh báo lặp (gọi Cloud lại khi chưa hết 15 phút kể từ lần trước), số lần bỏ sót Danger và số lần gọi Cloud thất bại. Reward là thước đo tổng hợp tự thiết kế nên phần nhận xét chú trọng thêm các chỉ số vận hành.")
head("Loại kết quả của từng phần")
para("Để tránh hiểu nhầm, mỗi phần được ghi rõ là đo thật hay mô phỏng:")
table("Loại kết quả", ["Phần", "Loại kết quả"], [
    ["Raspberry Pi 5: thời gian phản hồi Cloud theo kịch bản mạng (A4 bước 1), chạy thật khi mạng thay đổi (A4 bước 3), tải nền (A5), profiling (B3)", "Đo thật trên phần cứng, gọi Cloud thật, mạng tạo bằng tc netem"],
    ["ESP32-S3 (B6)", "Chạy thật phần GRU + DQN trên chip; dữ liệu và môi trường do máy tính gửi qua Serial, chưa có cảm biến, gọi Cloud và điều khiển trên chip"],
    ["Trace-driven (A1, A2, A4 bước 2, A5 mô phỏng, A6, B1, B2)", "Dữ liệu cây thật; mạng, CPU, RAM là giả lập, thời gian phản hồi của từng mức mạng hiệu chỉnh theo số đo trên Raspberry Pi 5"],
    ["Môi trường mô phỏng của luận văn (A2, A3)", "Mô phỏng"],
    ["Nhiều Edge node (B5)", "Mô phỏng, thời gian phục vụ của Cloud lấy từ số đo; chưa thử với nhiều Edge thật"],
    ["Điện năng (B4)", "Chưa đo"]])

# ---------------- A1 ----------------
head("A1. Mô phỏng DQN dựa trên dữ liệu thực (trace-driven)")
sub("Cần làm")
para("Xây dựng môi trường mô phỏng từ dữ liệu thực, mỗi bước 10 phút, trạng thái lấy theo đúng thứ tự thời gian. Chia train/validation/test theo thời gian, không chia ngẫu nhiên. Tách riêng trạng thái môi trường với trạng thái tài nguyên Edge và mạng.")
sub("Quy trình làm")
para("Từ 52958 bản ghi theo đúng quy ước chia Train/Validation/Test không rò rỉ đã dùng cho GRU và LSTM trong luận văn (Train là dữ liệu tổng hợp theo mô hình vật lý của tháng 6, Validation và Test là dữ liệu thật của tháng 7/2026, khoảng 1 phút một mẫu). Mốc thời gian chính xác để đối chiếu: Train từ 2026-06-01 09:09 đến 2026-06-30 09:24 (tổng hợp); Validation từ 2026-07-06 08:55 đến 2026-07-11 23:59 (thật); Test từ 2026-07-12 00:00 đến 2026-07-31 18:02 (thật). Ranh giới Validation/Test liền kề và không chồng lấn (Test bắt đầu đúng phút kế tiếp sau mốc cuối của Validation); giữa Train và Validation có khoảng trống khoảng 6 ngày (01-06/07) do node thực địa chỉ được lắp đặt từ tháng 7, không có bản ghi nào thuộc về hơn một tập. Dữ liệu được chia lưới 10 phút. Ở mỗi bước lấy 15 mẫu gần nhất giống như Edge đang làm khi chạy thật, đưa qua đúng mô hình GRU đã huấn luyện lại theo quy ước trên (file ONNX đang chạy trên Raspberry Pi 5) để ra xác suất Normal/Warning/Danger. Cửa sổ nào thiếu dữ liệu (15 mẫu kéo dài quá 20 phút hoặc mẫu cuối cách mốc quá 5 phút) thì bỏ; đoạn liên tục không được vượt qua ranh giới Train/Validation/Test để tránh rò rỉ. Kết quả còn 3752 bước, gồm 52 đoạn liên tục. Khi môi trường gặp chỗ đứt dữ liệu (hết đoạn) thì bộ đếm cooldown và số Warning liên tiếp được đặt lại. Nhãn suy ra từ mô hình GRU khớp 100% với nhãn theo công thức HealthScore của luận văn trên toàn bộ 3752 bước, cho thấy chuỗi trace phản ánh đúng quy tắc gán nhãn gốc.")
para("Dữ liệu được chia theo ngày, không trộn:")
table("Chia dữ liệu theo thời gian", ["Tập", "Khoảng thời gian", "Số bước", "Tỷ lệ Danger"], [
    ["Train (tổng hợp)", "01/06 – 30/06", "2422", "6.2%"], ["Validation (thật)", "06/07 – 12/07", "399", "0%"], ["Test (thật)", "12/07 – 01/08", "931", "9.0%"]])
para("Phần môi trường (mức rủi ro, mức độ nghiêm trọng) lấy từ dữ liệu thật. Phần mạng, CPU, RAM thì dữ liệu lịch sử không có ghi đồng bộ, nên được sinh theo kịch bản có kiểm soát (chi tiết ở A4, A5). Ở A1 mạng và tài nguyên được sinh ngẫu nhiên giống môi trường của luận văn.")
para("Tập test được cắt thành 7 đoạn, mỗi đoạn 144 bước (1 ngày), mỗi đoạn chạy lại 10 lần với phần mạng/tài nguyên ngẫu nhiên khác nhau, được 70 episode. Tất cả phương pháp chạy trên cùng 70 episode này để so sánh ghép cặp.")
fig("fig01_A1_trace_split", "Mức rủi ro trên chuỗi dữ liệu thật và cách chia train/validation/test")
sub("Kết quả")
T = pd.read_csv("results/A1_trace_test_table.csv")
def g(mask): q = T[mask]; return [f0(q.reward.mean()) + (f" ± {q.reward.std():.0f}" if len(q) > 1 else ""), f1(q.cloud_calls.mean()), f1(q.duplicate.mean()), str(int(q.danger_missed.sum()))]
table("Kết quả trên tập test (trung bình mỗi episode 1 ngày)", ["Phương pháp", "Reward", "Gọi Cloud", "Cảnh báo lặp", "Bỏ sót Danger"], [
    ["DQN huấn luyện trace-driven (10 seed)"] + g(T.policy.str.startswith("DQN trace")),
    ["DQN huấn luyện trên mô phỏng (10 seed)"] + g(T.policy.str.startswith("DQN sim")),
    ["DQN-CAECO (mô hình luận văn)"] + g(T.policy.str.startswith("DQN-CAECO (thesis")),
    ["Rule tốt nhất (C10 K3 H1)"] + g(T.policy.str.startswith("Tuned")),
    ["Rule + cooldown 10 phút"] + g(T.policy.str.contains("cooldown 10")),
    ["Rule + cooldown 20 phút"] + g(T.policy.str.contains("cooldown 20")),
    ["Rule + cooldown 30 phút"] + g(T.policy.str.contains("cooldown 30")),
    ["Rule-based (luận văn)"] + g(T.policy == "Rule-based (thesis)")])
fig("fig02_A1_trace_result", "Reward và số lần gọi Cloud trên tập test (12/07 – 31/07)")
sub("Nhận xét")
para("DQN huấn luyện trace-driven (huấn luyện trên tập train — dữ liệu tổng hợp tháng 6 đi theo đúng thứ tự thời gian, không chạm vào dữ liệu thật trong lúc huấn luyện; chỉ được đánh giá trên tập test dữ liệu thật) đạt reward cao nhất, 2414, và cả 10 seed cho kết quả gần như nhau (2407–2423). Rule tốt nhất đứng ngay sau (2375), gọi Cloud cùng số lần (38.0 lần/ngày); khác nhau chủ yếu ở việc chọn P1 hay P2. Phần chênh lệch này chỉ nằm ở một số ngày có Danger, các ngày còn lại hai bên cho kết quả giống hệt (phân tích theo ngày ở A6). Rule-based của luận văn gọi Cloud nhiều nhất (62.7 lần/ngày) và có nhiều cảnh báo lặp nhất, reward trung bình âm (−150).")
para("Điểm đáng chú ý là DQN học trên mô phỏng (môi trường ngẫu nhiên độc lập từng bước của luận văn) khi đưa sang đánh giá trên dữ liệu thật thì kém hẳn (1092, dao động rất lớn giữa các seed, từ 538 đến 2425) và gọi Cloud nhiều hơn khoảng 31% (49.6 so với 38.0 lần/ngày). Mô hình trong luận văn cũng ở tình trạng tương tự (1619). Như vậy môi trường mô phỏng của luận văn chưa tái hiện đúng cấu trúc thời gian của dữ liệu thật, và cần huấn luyện theo đúng thứ tự thời gian (trace-driven) thay vì ngẫu nhiên độc lập từng bước. Không phương pháp nào bỏ sót Danger.")

# ---------------- A2 ----------------
head("A2. Rule-based mạnh có cooldown và hysteresis")
sub("Cần làm")
para("Thêm ít nhất ba mức cooldown (10, 20, 30 phút), phân tích độ nhạy để chọn baseline tốt nhất, không mặc định một mức là tối ưu. Rule-based phải ưu tiên Danger, không được bỏ qua xử lý khẩn cấp.")
sub("Quy trình làm")
para("Rule-based được viết lại với 3 tham số: cooldown C (0, 10, 20, 30 phút), số Warning liên tiếp K để chuyển từ P1 lên P2 (1 đến 5) và số chu kỳ bình thường H để hạ mức (1 đến 3). Gặp Danger thì luôn chọn P3 ngay, không phụ thuộc cooldown. Dò hết 60 tổ hợp và chọn tổ hợp tốt nhất trước khi đem ra tập test, để tránh chọn tham số theo tập test. Trên mô phỏng của luận văn, chọn trên các episode validation riêng. Trên dữ liệu thật, tập validation riêng không có Danger nên việc chọn được làm trên toàn bộ dữ liệu ngoài tập test (train + validation, 01/06 – 11/07), vì rule không cần huấn luyện. Ngoài ra còn dò thêm một họ rule có xét mạng (60 tổ hợp trên × bỏ qua hoặc không bỏ qua khi Cloud unavailable × hạ P2 xuống P1 khi mạng từ mức poor hoặc unstable, tổng 360 tổ hợp) trong kịch bản mạng hỗn hợp.")
fig("fig03_A2_cooldown", "Ảnh hưởng của cooldown và số Warning để lên P2 (hysteresis 1 chu kỳ)")
S = pd.read_csv("results/A2A3_sim_table.csv")
def gs(mask): q = S[mask]; return [f0(q.reward.mean()), f0(q.cloud_calls.mean()), f0(q.duplicate.mean()), str(int(q.danger_missed.sum()))]
table("So sánh trên môi trường mô phỏng của luận văn (200 episode)", ["Phương pháp", "Reward", "Tổng lần gọi Cloud", "Cảnh báo lặp", "Bỏ sót Danger"], [
    ["DQN-CAECO (mô hình luận văn)"] + gs(S.policy.str.startswith("DQN-CAECO")),
    ["Rule tốt nhất (C10 K3 H1)", "9284", "38626", "23188", "0"],
    ["Rule + cooldown 10 phút"] + gs(S.policy.str.contains("cooldown 10")),
    ["Rule + cooldown 20 phút"] + gs(S.policy.str.contains("cooldown 20")),
    ["Rule + cooldown 30 phút"] + gs(S.policy.str.contains("cooldown 30")),
    ["Rule-based (luận văn)"] + gs(S.policy == "Rule-based (thesis)")])
sub("Nhận xét")
para("Cooldown 10 phút là tốt nhất ở cả hai môi trường. Tăng lên 20 hoặc 30 phút thì số lần gọi Cloud và cảnh báo lặp giảm rõ, nhưng hệ thống bỏ qua nhiều Warning cần xử lý nên reward giảm. Bỏ hẳn cooldown (C = 0) thì kém nhất vì gọi Cloud liên tục. Lên P2 ngay từ Warning đầu tiên (K = 1) cũng không tốt; từ K = 2 trở đi kết quả gần như không đổi. Trên dữ liệu thật, bộ tham số tốt nhất là C10 K3 H1, giống hệt kết quả khi chỉ chọn trên tập validation (lần chạy đầu). Rule được dò trên train + validation còn DQN chỉ huấn luyện trên train, tức rule được dùng nhiều dữ liệu hơn; điều này nếu có thì chỉ có lợi cho rule (so sánh thiên về phía baseline), và vì hai cách chọn cho cùng một bộ tham số nên không ảnh hưởng đến kết quả. Rule không học bằng gradient, chỉ chọn 3 tham số, và cả hai đều không dùng tập test. Với họ rule có xét mạng, không tổ hợp nào có bỏ qua khi mất mạng hoặc hạ mức khi mạng yếu tốt hơn rule thường, nên C10 K3 H1 cũng là baseline mạnh nhất cho phần mạng ở A4.")
para("Trên môi trường mô phỏng của luận văn, rule tốt nhất cho kết quả trùng hoàn toàn với DQN-CAECO của luận văn (cùng reward 9284 và cùng 38626 lần gọi); 8/10 seed huấn luyện lại cũng đạt 9269–9284. Lý do là reward trong luận văn đã có sẵn cooldown 10 phút và ngưỡng leo thang, nên tồn tại một luật cố định tối ưu và DQN học ra đúng luật đó. Vì vậy trên môi trường này DQN chưa hơn được baseline mạnh; phần hơn của DQN chỉ thấy ở dữ liệu thật (A1) và khi mạng thay đổi (A4). Điểm này sẽ được ghi rõ trong bài.")

# ---------------- A3 ----------------
head("A3. Huấn luyện nhiều seed")
sub("Cần làm")
para("Huấn luyện DQN với ít nhất 5–10 random seed, báo cáo mean ± SD và khoảng tin cậy.")
sub("Quy trình làm")
para("Huấn luyện lại DQN với 10 seed (0 đến 9), giữ nguyên cấu hình của luận văn: mạng MLP 128×128, γ = 0.95, 300000 bước. Làm cho cả môi trường mô phỏng và môi trường dữ liệu thật. Mỗi seed được đánh giá trên cùng tập episode, lấy reward trung bình làm kết quả của seed đó. Bảng tổng hợp ghi ba loại số, mỗi loại có đơn vị lấy mẫu khác nhau: mean ± SD giữa 10 seed (đơn vị là seed, cho biết huấn luyện có ổn định không); CI95 của mean bằng bootstrap 10000 lần trên 10 seed (độ chắc chắn của giá trị trung bình do khác biệt giữa các seed); và CI95 theo episode bằng bootstrap trên các episode (cho biết reward dao động thế nào giữa các episode, chủ yếu do mỗi ngày có điều kiện khác nhau).")
fig("fig04_A3_seeds", "Kết quả từng seed trên mô phỏng và trên tập test dữ liệu thật")
table("Tổng hợp nhiều seed", ["Môi trường huấn luyện → đánh giá", "Mean ± SD giữa 10 seed (mỗi seed là reward trung bình của nó)", "CI95 của mean (bootstrap trên 10 seed)", "CI95 theo episode (bootstrap trên 200 hoặc 70 episode)", "Bỏ sót Danger"], [
    ["Mô phỏng → mô phỏng (200 episode)", "9229 ± 91", "[9171, 9279]", "[9194, 9264]", "0"],
    ["Trace-driven (train tổng hợp) → test dữ liệu thật (70 episode)", "2414 ± 6", "[2411, 2418]", "[2139, 2711]", "0"],
    ["Mô phỏng → test dữ liệu thật (70 episode)", "1092 ± 532", "[831, 1449]", "[1014, 1173]", "0"]])
sub("Nhận xét")
para("Trên tập test dữ liệu thật, 10 seed huấn luyện trace-driven gần như trùng nhau (2407–2423). Trên mô phỏng, 7 seed đạt 9269–9284, seed 2 đạt 9203, còn seed 8 và 9 thấp hơn (9079 và 9047) nên trung bình 10 seed (9229) thấp hơn rule tốt nhất (9284) khoảng 55. DQN học trên mô phỏng rồi chạy trên dữ liệu thật thì phụ thuộc nhiều vào seed: seed 4 tình cờ học được chính sách gần giống DQN huấn luyện trace-driven (2425), 9 seed còn lại chỉ đạt 538–1283. SD giữa seed là 6 nhưng CI95 theo episode rộng ([2139, 2711]) vì hai số đo hai thứ khác nhau: các seed cho chính sách gần như giống nhau, còn reward giữa các ngày thì khác nhau nhiều (ngày có nhiều Danger và Warning, ngày khác thì không). Khoảng theo episode phản ánh độ khác nhau giữa các ngày, không phải độ không chắc chắn của DQN.")

# ---------------- A4 ----------------
head("A4. Điều kiện mạng thay đổi")
sub("Cần làm")
para("Thay đổi latency, bandwidth, packet loss, timeout theo 5 kịch bản (good, moderate, poor, unstable, Cloud unavailable). Kiểm tra khả năng điều phối khi Cloud chậm hoặc không truy cập được.")
sub("Quy trình làm")
para("Phần này làm ba bước. Bước 1 là đo thật trên Raspberry Pi 5 để biết mỗi kịch bản mạng ảnh hưởng thế nào đến lời gọi Cloud. Bước 2 là đưa các kịch bản đó vào môi trường dữ liệu thật để so sánh DQN và rule trên 7 ngày test. Bước 3 là chạy thật cả hai cách điều phối trên Raspberry Pi 5 khi mạng thay đổi theo thời gian, để kiểm tra lại kết quả của bước 2.")
para("Bước 1. Trên Raspberry Pi 5, dùng tc netem để tạo trễ, mất gói, giới hạn băng thông, chỉ áp lên lưu lượng đi tới địa chỉ Cloud (các kết nối khác không bị ảnh hưởng). Mỗi kịch bản gọi P1 (dự báo LSTM, endpoint /forecast) 30 lần; P2 (LLM qua RAG, endpoint /chat) được gọi 30 lần mỗi kịch bản (5 lần trong lượt đo kịch bản mạng, cộng thêm 25 lần trong một lượt đo P2 riêng, cùng điều kiện mạng, cùng máy, gộp lại để có p95 đáng tin cậy hơn). Thông số lấy theo bảng đề xuất, phần băng thông chạy thêm một lượt riêng.")
R1 = pd.read_csv("results/pi_net_result.csv"); R2 = pd.read_csv("results/pi_bw_result.csv")
cfg = {"good": "không giả lập", "moderate": "trễ 75 ± 25 ms, mất gói 2%", "poor": "trễ 225 ± 75 ms, mất gói 4%", "unstable": "trễ 300 ± 270 ms, mất gói 7.5%", "unavailable": "mất gói 100%",
       "bw_1mbit": "băng thông 1 Mbit/s", "bw_256kbit": "băng thông 256 kbit/s", "bw_64kbit_lossy": "64 kbit/s, trễ 150 ms, mất gói 3%"}
rows = []
for R, skip in [(R1, None), (R2, "good")]:
    for sc in R.scenario.unique():
        if sc == skip: continue
        a = R[(R.scenario == sc) & (R.call == "P1")].iloc[0]; b = R[(R.scenario == sc) & (R.call == "P2")].iloc[0]
        fmt = lambda r, k: "–" if pd.isna(r[k]) else f"{r[k]:.2f}" if r["call"] == "P1" else f"{r[k]:.1f}"
        rows.append([sc.replace("bw_", "").replace("_lossy", " + mất gói"), cfg[sc], f"{a.success_pct:.0f}%", fmt(a, "lat_med_s") + " / " + fmt(a, "lat_p95_s"), f"{b.success_pct:.0f}%", fmt(b, "lat_med_s") + " / " + fmt(b, "lat_p95_s")])
rows[4][3] = "chờ hết timeout 10 s"; rows[4][5] = "chờ hết timeout 60 s"
table("Đo thật trên Raspberry Pi 5 với tc netem (thời gian phản hồi tính bằng giây)", ["Kịch bản", "Cấu hình", "P1 thành công (n = 30)", "P1 trung vị / p95", "P2 thành công (n = 30)", "P2 trung vị / p95"], rows)
fig("fig06_A4_network_pi", "Thời gian phản hồi của Cloud khi giả lập mạng trên Raspberry Pi 5")
para("Bước 2. Trong môi trường dữ liệu thật, mạng được mô hình hóa bằng chuỗi Markov 5 mức theo đúng 5 kịch bản đề xuất. Thời gian phản hồi của mỗi mức được hiệu chỉnh theo số đo ở bước 1: lấy đúng trung vị và p95 đo được của P1 và P2 ở từng mức (good, moderate, poor, unstable), sinh ngẫu nhiên theo phân phối log-normal; mức unavailable thì lời gọi thất bại sau đúng thời gian chờ đo được (10 s cho P1, 60 s cho P2). Các mức còn lại đều gọi thành công vì đo thật thành công 100%. Mức mạng hiện tại được đưa vào trạng thái của DQN. DQN-CAECO có xét mạng được huấn luyện trên tập train với kịch bản mạng hỗn hợp (10 seed), sau đó đánh giá trên tập test với từng kịch bản. Để so sánh, thêm rule \"bỏ qua khi mất mạng\" (không gọi P1/P2 khi Cloud unavailable) và rule \"hạ mức khi mạng yếu\" (thêm việc hạ P2 xuống P1 khi mạng từ mức poor trở xuống).")
N = pd.read_csv("results/A4A5_net_table.csv").rename(columns={"Unnamed: 0": "policy"})
names = [("DQN-CAECO network-aware", "DQN-CAECO có xét mạng"), ("DQN network-unaware", "DQN không xét mạng"), ("Tuned rule", "Rule tốt nhất"),
         ("Rule skip-outage", "Rule bỏ qua khi mất mạng"), ("Rule downgrade weak net", "Rule hạ mức khi mạng yếu")]
scn = [("good | load 0.2-0.8", "Good"), ("poor | load 0.2-0.8", "Poor"), ("unstable | load 0.2-0.8", "Unstable"), ("outage | load 0.2-0.8", "Unavailable từng đợt"), ("mixed | load 0.1-0.4", "Hỗn hợp")]
rows = []
for p, pl in names:
    r_ = [pl]
    for sc, sl in scn:
        q = N[(N.policy == p) & (N.scenario == sc)].iloc[0]; r_.append(f"{q.reward:.0f} ({q.failed:.1f})")
    r_.append(str(int(N[N.policy == p].danger_missed.sum()))); rows.append(r_)
rows2 = []
for p, pl in names[:4]:
    rows2.append([pl] + [f"{N[(N.policy == p) & (N.scenario == sc)].iloc[0].latency_s:.0f}" for sc, _ in scn])
table("Reward theo kịch bản mạng trên tập test, trong ngoặc là số lần gọi Cloud thất bại mỗi ngày", ["Phương pháp"] + [sl for _, sl in scn] + ["Bỏ sót Danger"], rows)
table("Tổng thời gian chờ Cloud mỗi ngày (giây)", ["Phương pháp"] + [sl for _, sl in scn], rows2)
fig("fig05_A4_network_sim", "So sánh các phương pháp theo kịch bản mạng trên tập test")
sub("Nhận xét")
para("Đo thật cho thấy P1 chậm dần khi mạng xấu (0.18 s lên 0.96 s ở unstable) nhưng vẫn thành công 100%. Giới hạn băng thông đến 256 kbit/s gần như không ảnh hưởng vì dữ liệu gửi lên Cloud rất nhỏ; chỉ khi băng thông 64 kbit/s cộng thêm trễ và mất gói thì P1 mới tăng lên đáng kể. P2 luôn khoảng 24–29 s vì thời gian chủ yếu là LLM sinh câu trả lời, và cả hai đại lượng (P1, P2) đều được đo trên 30 lần gọi mỗi kịch bản (n = 30), đủ để lấy trung vị/p95 đáng tin cậy. Lần chạy đầu của phép đo này từng có 1 lời gọi P2 bất thường (nghi do Cloud mới khởi động, cold start); lần chạy lại sau đó cho kết quả nhất quán 100% thành công ở mọi kịch bản, và bảng trên dùng số liệu của lần chạy sạch này. Trường hợp nặng nhất là Cloud unavailable: mỗi lời gọi đều phải chờ hết timeout (10 s cho P1, 60 s cho P2) mới biết là thất bại.")
para("Trong mô phỏng trên dữ liệu thật, kết quả không đồng đều giữa các kịch bản mạng, và phần này được ghi lại đầy đủ kể cả khi không có lợi cho DQN. Ở các kịch bản mạng ổn định (good, moderate, poor, unstable, không có lúc nào Cloud mất hẳn kết nối), DQN-CAECO có xét mạng có reward thấp hơn rule tốt nhất khoảng 51–64 điểm (khác biệt có ý nghĩa thống kê theo episode, p < 0.001, nhưng chỉ bằng 2–3% reward mỗi ngày); cả hai đều không có lần gọi thất bại nào ở các kịch bản này vì Cloud luôn phản hồi được. Ở kịch bản Cloud mất kết nối từng đợt và mạng hỗn hợp, DQN cho reward cao hơn rule tốt nhất (hơn 5.8 ở mất kết nối từng đợt, 47.7–54.7 ở hỗn hợp; khác biệt theo episode chưa có ý nghĩa thống kê, p = 0.15–0.51, vì các episode trong cùng kịch bản không độc lập – xem phần phương pháp ở A6), nhưng khác biệt vận hành thì rõ: số lần gọi thất bại giảm từ 6.8–8.1 xuống 5.4–5.9 lần/ngày, số lần gọi thành công cao hơn một chút (22.2 so với 21.7), và tổng thời gian chờ Cloud mỗi ngày giảm 35–40% (khoảng 565 s so với 878–940 s), vì DQN tránh gọi P2 lúc Cloud không phản hồi và phải chờ hết 60 s. DQN không xét mạng thì gọi thất bại nhiều nhất ở các kịch bản có mất kết nối (8.3–9.5 lần/ngày) và thời gian chờ cao nhất (861–903 s), cho thấy phần cải thiện khi mạng xấu đến từ việc đưa trạng thái mạng và chi phí mạng vào DQN, dù phải đánh đổi một phần reward khi mạng ổn định. Rule bỏ qua khi mất mạng gần như không có lần gọi thất bại và thời gian chờ thấp nhất ở kịch bản mất kết nối, nhưng bỏ lỡ nhiều lần cần gọi Cloud khi mạng vừa có lại nên reward thấp hơn DQN và rule tốt nhất ở các kịch bản mạng hỗn hợp. Rule hạ mức khi mạng yếu thì quá đơn giản, kém nhất ở kịch bản poor (reward 1090, do gần như luôn hạ P2 xuống P1 một cách không cần thiết). Không phương pháp nào bỏ sót Danger vì P3 được xử lý ngay tại Edge. Kết luận thống kê đáng tin cậy hơn, gộp theo ngày trên dữ liệu test thật, được trình bày ở A6.")

sub("Bước 3: chạy thật trên phần cứng, trên khoảng dữ liệu thật nguy cơ cao nhất khi mạng thay đổi theo thời gian")
para("Soát lại toàn bộ tập test chính thức (931 bước, đúng quy ước không rò rỉ) cho thấy không có ngày lịch nào vừa liên tục vừa đủ dày Danger/Warning; đoạn liên tục dài nhất có mật độ Danger cao là 7 giờ ngày 24/07 (16:20-23:10, 42 bước, 23 Danger, 19 Warning, không có bước Normal nào), và đoạn này được dùng làm khoảng kiểm tra. Khác với báo cáo trước, phần này nay đã được CHẠY THẬT trên phần cứng (Raspberry Pi 5 8 GB, DQN-CAECO có xét mạng export ONNX từ bản huấn luyện chính thức dùng cho A4/A5/A6), với 2 lần lặp độc lập (lịch mạng ngẫu nhiên khác nhau, seed 101 và seed 102), mỗi lần lặp chạy đủ 42 chu kỳ 10 phút trên đúng chuỗi rủi ro thật của đoạn 24/07, gọi Cloud thật qua mạng WiFi nội bộ có giả lập netem theo đúng 5 kịch bản mạng ở bảng trên.")
table("Chạy thật trên Raspberry Pi 5 (2 lần lặp độc lập, lịch mạng seed 101 và 102)", ["Lần lặp", "Cách điều phối", "Thời gian chờ Cloud (s)", "Số lần gọi thất bại", "Danger phát hiện"],
      [["seed 101", "DQN-CAECO có xét mạng", "402.2", "2", "23/23"], ["seed 101", "Rule tốt nhất (C10 K3 H1)", "453.3", "1", "23/23"],
       ["seed 102", "DQN-CAECO có xét mạng", "300.3", "0", "23/23"], ["seed 102", "Rule tốt nhất (C10 K3 H1)", "337.9", "1", "23/23"]])
fig("fig12_A4_real_outage_pi_HW", "Lần lặp chạy thật thứ 1 trong 2 (seed lịch mạng 101): lịch mạng ĐO THẬT tới Cloud và thời gian chờ Cloud cộng dồn, đo trực tiếp trên Raspberry Pi 5, trên đoạn dữ liệu thật 24/07")
para("Ở cả 2 lần lặp chạy thật, DQN-CAECO có xét mạng luôn chờ Cloud ít hơn rule tốt nhất (402.2 s so với 453.3 s ở seed 101; 300.3 s so với 337.9 s ở seed 102), và cả hai cách điều phối đều phát hiện đủ 23/23 chu kỳ Danger ở mọi lần lặp (không bỏ sót). Số lần gọi thất bại nhỏ và không chênh lệch rõ giữa hai bên (2 so với 1, và 0 so với 1) — nhất quán với kết luận rằng lợi thế của DQN-CAECO khi mạng gián đoạn nằm chủ yếu ở thời gian chờ Cloud, không phải số lần thất bại. Vì chỉ chạy được 2 lần lặp thật trên phần cứng (giới hạn thời gian chạy thật), để có thêm bối cảnh thống kê rộng hơn, phần dưới đây bổ sung lại kết quả lặp 20 lần (20 seed lịch mạng độc lập) theo đúng mã nguồn gọi mô hình, xác nhận khớp 1000/1000 quyết định với bản .zip huấn luyện gốc, chạy trên cùng đoạn dữ liệu 24/07:")
def osum2(mean_wait, sd_wait, mean_fail, sd_fail):
    return [f"{mean_wait:.1f} ± {sd_wait:.1f}", f"{mean_fail:.2f} ± {sd_fail:.2f}"]
table("Lặp lại 20 lần (20 seed lịch mạng độc lập, theo đúng mã nguồn, bối cảnh thống kê bổ sung), trung bình ± SD", ["Cách điều phối", "Thời gian chờ Cloud (s)", "Số lần gọi thất bại", "Danger phát hiện (23/23 ở mọi lần lặp)"],
      [["DQN-CAECO có xét mạng", "178.2 ± 21.2", "2.65 ± 3.33", "23/23"], ["Rule tốt nhất (C10 K3 H1)", "328.7 ± 194.9", "2.95 ± 4.10", "23/23"]])
para("Xu hướng của 20 lần lặp bổ sung này khớp với 2 lần chạy thật trên phần cứng ở trên: DQN-CAECO chờ Cloud ít hơn và ổn định hơn rule tốt nhất, số lần gọi thất bại không khác biệt rõ. Phần này là minh họa khả thi trên một đoạn dữ liệu thật nguy cơ cao (chạy thật + lặp lại theo mã nguồn), không phải kiểm định thống kê chính thức; kết luận thống kê chính thức về mạng dựa trên bước 2 (7 ngày test, so sánh theo ngày ở A6).")
para("Cách xác định trạng thái mạng đưa vào DQN: mỗi chu kỳ gửi 10 gói ping tới Cloud (cách nhau 0.2 s, chờ tối đa 1 s mỗi gói), lấy tỷ lệ mất gói, RTT trung bình và độ dao động RTT (mdev), rồi phân loại theo bảng dưới. Ngưỡng được đặt dựa trên cấu hình netem của 5 kịch bản (lấy khoảng giữa độ trễ cấu hình của hai mức liền kề, cộng thêm khoảng 5–15 ms độ trễ sẵn có của mạng WiFi nội bộ), không lấy từ tài liệu khác. Với 10 gói, mất 1 gói đã là 10%, nên ở mức poor (cấu hình mất gói 4%) có lúc bị đo thành unstable.")
table("Ngưỡng phân loại trạng thái mạng từ ping", ["Trạng thái (giá trị đưa vào DQN)", "Điều kiện (xét lần lượt từ trên xuống)", "Cấu hình netem tương ứng"], [
    ["unavailable (1.0)", "mất 100% gói", "mất gói 100%"], ["unstable (0.75)", "mất gói ≥ 5% hoặc mdev > 100 ms", "trễ 300 ± 270 ms, mất gói 7.5%"],
    ["poor (0.5)", "RTT trung bình > 150 ms", "trễ 225 ± 75 ms, mất gói 4%"], ["moderate (0.25)", "RTT trung bình > 40 ms", "trễ 75 ± 25 ms, mất gói 2%"], ["good (0)", "còn lại", "không giả lập"]])

# ---------------- A5 ----------------
head("A5. Tài nguyên Edge thay đổi")
sub("Cần làm")
para("Thay đổi CPU, RAM và tải nền để đánh giá khả năng sử dụng tài nguyên.")
sub("Quy trình làm")
para("Đo thật: trên Raspberry Pi 5, dùng stress-ng tạo tải nền ở 4 mức (không tải, CPU 50%, CPU 100%, CPU 100% kèm RAM 70%), ở mỗi mức chạy GRU và DQN-CAECO 2000 lần trên các cửa sổ dữ liệu thật để đo thời gian suy luận. Mô phỏng: chạy lại kịch bản mạng hỗn hợp với tải Edge thấp (CPU 10–40%) và cao (CPU 70–98%).")
L = pd.read_csv("results/pi_load_result.csv")
lvl = ["Không tải nền", "CPU 50%", "CPU 100%", "CPU 100% + RAM 70%"]
table("Thời gian suy luận trên Raspberry Pi 5 khi có tải nền (ms)", ["Tải nền", "GRU trung vị", "GRU p95", "DQN trung vị", "DQN p95", "RAM", "Nhiệt độ CPU"],
      [[lvl[i], f2(r.gru_med_ms), f2(r.gru_p95_ms), f"{r.dqn_med_ms:.3f}", f"{r.dqn_p95_ms:.3f}", f"{r.ram_pct:.0f}%", f"{r.temp_c:.1f} °C"] for i, r in L.iterrows()])
fig("fig07_A5_edge_load", "Thời gian suy luận khi có tải nền và ảnh hưởng của tải Edge trong mô phỏng")
sub("Nhận xét")
para("Kể cả khi CPU bị chiếm 100% và RAM 70%, GRU và DQN vẫn chạy dưới 1 ms (p95 lần lượt 0.73 ms và 0.23 ms), rất nhỏ so với chu kỳ 10 phút. Nhiệt độ CPU tăng từ 34.8 °C lên 42.5 °C. Cột CPU% đo trong lúc chạy benchmark không dùng được vì chính benchmark làm CPU bận, nên ghi theo mức tải nền của stress-ng.")
para("Trong mô phỏng, tải Edge cao làm reward giảm khoảng 60 điểm ở DQN-CAECO có xét mạng (1831.7 ở tải thấp 10–40% xuống 1771.8 ở tải cao 70–98%) do bị phạt khi gọi Cloud lúc Edge quá tải, nhưng DQN hầu như không đổi cách điều phối (28.1 so với 28.0 lần gọi Cloud). Nguyên nhân là GRU và DQN rất nhẹ nên tải Edge không phải yếu tố quyết định; kết quả ablation ở B1 cũng cho thấy bỏ CPU, RAM khỏi trạng thái không làm thay đổi reward rõ rệt so với dao động giữa các seed. Phần này phù hợp để trình bày như kiểm tra độ bền của hệ thống.")

# ---------------- A6 ----------------
head("A6. Phân tích thống kê")
sub("Cần làm")
para("Dùng bootstrap confidence interval hoặc kiểm định phù hợp để đánh giá ý nghĩa thống kê của khác biệt.")
sub("Quy trình làm")
para("Mọi cách điều phối chạy trên cùng các episode nên so sánh theo kiểu ghép cặp. Trên tập test dữ liệu thật, 70 episode thực chất là 7 đoạn 1 ngày, mỗi đoạn lặp 10 lần với mạng và tải ngẫu nhiên khác nhau, nên các episode không độc lập; nếu kiểm định trên 70 episode thì p-value bị đánh giá quá lạc quan. Vì vậy kết quả chính lấy đơn vị là ngày: gộp trung bình các lần lặp và các seed của mỗi ngày, còn 7 cặp, kiểm định Wilcoxon chính xác (với 7 cặp, p nhỏ nhất có thể là 0.016; ngày có chênh lệch bằng 0 bị loại khỏi kiểm định theo cách tính chuẩn của Wilcoxon), và tính CI95 bằng bootstrap phân tầng 10000 lần (lấy mẫu lại ngày, rồi lấy mẫu lại các lần lặp trong ngày), theo khuyến nghị đánh giá RL của Agarwal và cộng sự (NeurIPS 2021). Trên môi trường mô phỏng của luận văn, 200 episode được sinh độc lập nên vẫn kiểm định theo episode. Vì bảng so sánh theo ngày lặp lại trên 3 chỉ số (reward, gọi thất bại, thời gian chờ) và nhiều kịch bản mạng, một giả thuyết chính được chốt trước khi xem kết quả: DQN-CAECO giảm tổng thời gian chờ Cloud mỗi ngày so với rule tốt nhất khi mạng bị gián đoạn (2 kiểm định: mất kết nối từng đợt và hỗn hợp), vì đây đúng là mục tiêu của các khoản phạt theo mạng trong reward. Ý nghĩa thống kê của nhóm chính này được đánh giá bằng hiệu chỉnh Holm–Bonferroni ở mức gia đình α = 0.05. Mọi so sánh theo ngày còn lại (reward ở mọi kịch bản, gọi thất bại) là phân tích phụ/khám phá, chỉ báo p thô chưa hiệu chỉnh, không dùng để kết luận có ý nghĩa thống kê.")
sub("Kết quả chính: so sánh theo ngày")
DL = pd.read_csv("results/A6_day_level.csv")
mlab = {"reward": "Reward", "failed": "Gọi thất bại/ngày", "wait_s": "Thời gian chờ Cloud (s/ngày)"}
slab = {"Real data (no network model)": "Dữ liệu thật (A1)", "Network good": "Mạng good", "Network outage": "Mạng unavailable từng đợt", "Network mixed": "Mạng hỗn hợp"}
rows = [[slab[r.setting], mlab[r.metric], f"{r.dqn:.1f}", f"{r.rule:.1f}", f"{r['diff']:+.1f}", f"[{r.ci_lo:.1f}, {r.ci_hi:.1f}]", f"{r.p_exact:.3f}", r.days_better] for _, r in DL.iterrows() if not (r.setting == "Network good" and r.metric == "failed")]
para("Kết luận dựa trên p của kiểm định Wilcoxon chính xác. CI95 bootstrap phân tầng chỉ để ước lượng độ lớn chênh lệch, vì với 7 ngày bootstrap kém tin cậy.")
table("So sánh theo ngày (7 cặp): DQN so với Rule tốt nhất (kết quả thống kê chính)", ["Môi trường", "Chỉ số", "DQN", "Rule tốt nhất", "Chênh lệch", "CI95 (bootstrap phân tầng)", "p (Wilcoxon chính xác)", "Số ngày DQN tốt hơn"], rows)
fig("fig08_A6_stats", "Chênh lệch reward theo ngày giữa DQN và Rule tốt nhất (7 ngày test)")
sub("Kết quả tham khảo: so sánh theo episode")
para("Bảng dưới giữ lại để tham khảo. Với dữ liệu thật, p-value ở bảng này tính trên 70 episode không độc lập nên không dùng để kết luận; với mô phỏng của luận văn thì dùng được.")
st_tr = pd.read_csv("results/A6_trace_test_trace.csv"); st_sim = pd.read_csv("results/A6_sim_stats.csv"); st_net = pd.read_csv("results/A6_net_stats.csv")
pv = lambda p: "< 0.001" if p < 0.001 else f"{p:.3f}"
rows = []
for b, bl in [("Rule-based (thesis)", "Rule-based (luận văn)"), ("cooldown 10", "Rule + cooldown 10 phút")]:
    r = st_sim[(st_sim.baseline.str.contains(b, regex=False)) & (st_sim.metric == "reward")].iloc[0]; rows.append(["Mô phỏng (200 episode độc lập)", "DQN-CAECO vs " + bl, f"+{r['diff']:.1f}", f"[{r.ci_lo:.1f}, {r.ci_hi:.1f}]", pv(r.p_wilcoxon)])
rows.append(["Mô phỏng (200 episode độc lập)", "DQN-CAECO vs Rule tốt nhất", "≈ −55", "8/10 seed trùng rule", "–"])
for b, bl in [("Rule-based (thesis)", "Rule-based (luận văn)"), ("Tuned", "Rule tốt nhất")]:
    r = st_tr[(st_tr.baseline.str.startswith(b)) & (st_tr.metric == "reward")].iloc[0]; rows.append(["Dữ liệu thật (70 episode)", "DQN trace-driven vs " + bl, f"+{r['diff']:.1f}", f"[{r.ci_lo:.1f}, {r.ci_hi:.1f}]", pv(r.p_wilcoxon)])
for sc, sl in scn:
    for b, bl in [("Tuned rule", "Rule tốt nhất"), ("Rule skip-outage", "Rule bỏ qua khi mất mạng")]:
        r = st_net[(st_net.scenario == sc) & (st_net.vs == b)].iloc[0]
        if sl in ("Good", "Poor", "Unstable") and b != "Tuned rule": continue
        rows.append(["Mạng " + sl + " (70 episode)", "DQN-CAECO có xét mạng vs " + bl, f"+{r['diff']:.1f}", f"[{r.ci_lo:.1f}, {r.ci_hi:.1f}]", pv(r.p)])
table("Khác biệt reward ghép cặp theo episode (tham khảo)", ["Môi trường", "So sánh", "Chênh lệch", "CI95 (bootstrap theo episode)", "p (Wilcoxon)"], rows)
sub("Nhận xét")
para("Giả thuyết chính đã chốt trước (xem phần phương pháp): DQN-CAECO giảm thời gian chờ Cloud mỗi ngày khi mạng gián đoạn. Ở cả mất kết nối từng đợt (−315.7 s, p thô = 0.016, 7/7 ngày tốt hơn) và mạng hỗn hợp (−373.8 s, p thô = 0.016, 7/7 ngày), hiệu chỉnh Holm–Bonferroni trên 2 kiểm định này cho p đã hiệu chỉnh = 0.031 ở cả hai, vẫn có ý nghĩa thống kê ở mức α = 0.05. Đây là kết quả duy nhất trong báo cáo vừa được chốt trước vừa còn ý nghĩa sau khi hiệu chỉnh đa kiểm định, và là căn cứ chính cho kết luận của nghiên cứu.")
para("Mọi so sánh theo ngày còn lại chỉ mang tính khám phá, báo cáo p thô chưa hiệu chỉnh. Về reward, không kịch bản nào cho chênh lệch có ý nghĩa thống kê có lợi cho DQN ở mức ngày: dữ liệu thật A1 (p thô = 0.31, 3/7 ngày tốt hơn, CI95 [−0.2, 85.2] gần như chạm 0), mạng unavailable từng đợt (p thô = 0.94, 4/7 ngày, CI95 [−100.5, 97.0]), mạng hỗn hợp (p thô = 0.81, 3/7 ngày, CI95 [−68.3, 174.3]). Ở mạng good, DQN còn kém hơn rule tốt nhất (chênh lệch reward −53.1, p thô = 0.031, CI95 [−86.5, −21.9], chỉ 1/7 ngày DQN tốt hơn), khớp với khoản đánh đổi đã thấy ở bảng A4 theo kịch bản tĩnh, nhưng đây cũng chỉ là so sánh khám phá, không sống sót qua hiệu chỉnh nếu tính chung với toàn bộ các kiểm định ở bảng này. Số lần gọi thất bại giảm khá nhất quán ở cả hai kịch bản gián đoạn (mạng hỗn hợp: −2.25 lần/ngày, p thô = 0.047; mất kết nối từng đợt: −1.47 lần/ngày, p thô = 0.109), nhưng vì không nằm trong nhóm giả thuyết chính nên chưa được xem là có ý nghĩa thống kê đã xác nhận. Kết luận trung thực là: DQN-CAECO có xét mạng chứng minh được lợi thế có ý nghĩa thống kê (đã hiệu chỉnh đa kiểm định) ở đúng một chỉ số — thời gian chờ Cloud khi mạng gián đoạn; xu hướng giảm gọi thất bại là nhất quán nhưng chưa được xác nhận thống kê, và không có bằng chứng đủ mạnh cho lợi thế reward ở quy mô 7 ngày test hiện có, đổi lại một khoản reward nhỏ khi mạng ổn định (bản thân khoản này cũng chỉ là quan sát khám phá). Đây là điểm cần nêu rõ, không gộp chung thành \"DQN vượt trội mọi mặt\".")
para("Trên mô phỏng của luận văn, DQN và rule tốt nhất gần như trùng nhau (trung bình 10 seed thấp hơn khoảng 55 do 2 seed kém). So với rule-based của luận văn thì chênh lệch rất lớn (+2365 trên mô phỏng, +2564 trên dữ liệu thật, CI95 [2208, 2953], p < 0.001), nhưng so sánh với rule tốt nhất mới là so sánh công bằng và được dùng làm căn cứ chính trong báo cáo này.")

# ---------------- B1 ----------------
A = pd.read_csv("results/B1B2_table.csv", index_col=0)
head("B1. Ablation study")
sub("Cần làm")
para("Xác định đóng góp của từng biến trạng thái.")
sub("Quy trình làm")
para("Dùng DQN-CAECO có xét mạng trên dữ liệu thật, kịch bản mạng hỗn hợp, cùng quy trình đánh giá như A4/A5/A6. Mỗi lần bỏ một biến trong 7 biến trạng thái (đặt luôn bằng 0 cả khi huấn luyện và khi chạy), huấn luyện lại 3 seed (thay vì 10 seed như A3/A4/A6) và đánh giá trên tập test, để tổng số 36 mô hình ablation (12 cấu hình × 3 seed) khả thi về thời gian tính toán. Vì vậy cột \"Đầy đủ 7 biến\" ở bảng dưới (1904 ± 35, trung bình 3 seed) không trùng khớp hoàn toàn với reward trung bình 10 seed của DQN-CAECO có xét mạng ở kịch bản mạng hỗn hợp trong A4/A6 (1831.7); chênh lệch khoảng 4% này là do khác số seed huấn luyện (3 so với 10) trên cùng một code huấn luyện/đánh giá, không phải khác biệt phương pháp. So sánh có ý nghĩa trong B1/B2 là so sánh tương đối giữa các hàng của cùng bảng (cùng huấn luyện 3 seed, cùng đánh giá), không phải so sánh số tuyệt đối giữa B1 và A4/A6.")
lab = {"full": "Đầy đủ 7 biến", "without risk": "Bỏ mức rủi ro", "without severity": "Bỏ mức độ nghiêm trọng", "without network": "Bỏ trạng thái mạng", "without cpu": "Bỏ CPU", "without ram": "Bỏ RAM",
       "without cooldown": "Bỏ thời gian từ lần gọi Cloud trước", "without consec": "Bỏ số Warning liên tiếp"}
table("Kết quả ablation (trung bình 3 seed)", ["Trạng thái", "Reward", "Gọi Cloud", "Gọi thất bại"], [[lab[k], f"{A.loc[k].reward:.0f} ± {A.loc[k].reward_sd:.0f}", f1(A.loc[k].calls), f1(A.loc[k].failed)] for k in lab])
sub("Nhận xét")
para("Biến quan trọng nhất là thời gian từ lần gọi Cloud trước: bỏ biến này thì DQN không biết vừa gọi Cloud lúc nào, gọi liên tục (38.8 lần/ngày) và reward giảm từ 1904 xuống âm (−11.5). Thứ hai là trạng thái mạng: reward trung bình giảm khoảng 26%, còn 1404, nhưng với độ lệch chuẩn giữa 3 seed rất lớn (577, so với 35 ở bản đầy đủ) — nghĩa là khi không biết trạng thái mạng, chính sách học được không ổn định giữa các seed, có seed gọi Cloud thận trọng hơn (25.2 lần/ngày so với 28.2) và bỏ lỡ một số lần gọi cần thiết, có seed khác lại học ra chính sách kém hơn nhiều; cả mức giảm trung bình lẫn độ bất ổn này đều cho thấy trạng thái mạng là biến cần thiết. Bỏ số Warning liên tiếp giảm khoảng 7% và tăng số lần gọi thất bại (8.8 so với 6.0 lần/ngày). Bỏ mức rủi ro (giảm 6%) hoặc mức độ nghiêm trọng (giảm 5%) thì mức giảm nhỏ hơn dao động giữa seed của bản đầy đủ (35) không nhiều, có thể một phần do hai biến cùng suy ra từ đầu ra GRU nên bỏ một biến thì biến kia vẫn mang đủ thông tin. Bỏ CPU hoặc RAM gần như không ảnh hưởng (giảm 2% trở xuống), khớp với nhận xét ở A5.")

# ---------------- B2 ----------------
head("B2. Độ nhạy của reward")
sub("Cần làm")
para("Kiểm tra ảnh hưởng của các hệ số trong reward.")
sub("Quy trình làm")
para("Thay đổi hai hệ số mới thêm vào: phạt khi gọi thất bại (−5, −15 mặc định, −30) và hệ số phạt độ trễ (0, 0.2 mặc định, 0.5). Mỗi cấu hình huấn luyện lại 3 seed. Khi đánh giá, dùng chung reward mặc định để các mô hình so sánh được với nhau.")
rw = {"full": "Mặc định (thất bại −15, độ trễ 0.2)", "rw_fail5": "Phạt thất bại −5", "rw_fail30": "Phạt thất bại −30", "rw_lat0": "Hệ số độ trễ 0", "rw_lat05": "Hệ số độ trễ 0.5"}
table("Độ nhạy reward (trung bình 3 seed)", ["Cấu hình khi huấn luyện", "Reward", "Gọi Cloud", "Gọi thất bại"], [[rw[k], f"{A.loc[k].reward:.0f} ± {A.loc[k].reward_sd:.0f}", f1(A.loc[k].calls), f1(A.loc[k].failed)] for k in rw])
fig("fig09_B1B2_ablation", "Ablation các biến trạng thái và độ nhạy của reward")
sub("Nhận xét")
para("Reward thay đổi trong khoảng 1783–1904 so với mặc định, chênh tối đa khoảng 6% và vẫn trong khoảng dao động giữa các seed của từng cấu hình (độ lệch chuẩn 42–68), nên xu hướng hành vi là điều đáng tin hơn giá trị reward tuyệt đối. Hệ số phạt thất bại ảnh hưởng đúng như mong đợi đến hành vi: phạt nặng (−30) thì DQN thận trọng hơn, gọi Cloud ít hơn (25.8 lần/ngày) và thất bại còn 4.1 lần; phạt nhẹ (−5) thì gọi Cloud nhiều hơn (29.9 lần) và thất bại nhiều hơn (7.9 lần), gần với mức mặc định (28.2 lần gọi, 6.0 lần thất bại). Bỏ phạt độ trễ (hệ số 0) cho reward thấp nhất trong nhóm này (1783).")

# ---------------- B3 ----------------
head("B3. Đo thời gian suy luận, CPU và RAM")
sub("Cần làm")
para("Đo thời gian, CPU và RAM khi chạy DQN.")
sub("Quy trình làm và kết quả")
para("Trên Raspberry Pi 5, trong 114 chu kỳ chạy thật (khoảng 20 giờ, dữ liệu đã có trong luận văn): CPU trung bình 0.8% (cao nhất 3.7%), RAM 12.2–12.9%, nhiệt độ cao nhất 39.7 °C, một chu kỳ xử lý tại Edge mất trung vị 0.46 s (gồm đọc dữ liệu, GRU, DQN, luật an toàn, ghi log và gửi cảnh báo). Riêng phần suy luận: GRU khoảng 0.11 ms khi chạy thật và 0.19 ms khi benchmark; DQN-CAECO khoảng 0.04 ms. Kết quả khi có tải nền đã trình bày ở A5.")
para("Chưa đo riêng CPU% của tiến trình DQN vì mỗi lần suy luận chỉ mất vài chục micro giây, quá ngắn so với độ phân giải đo CPU của hệ điều hành.")

# ---------------- B4 ----------------
head("B4. Điện năng tiêu thụ")
para("Chưa làm được vì chưa có thiết bị đo công suất (USB power meter hoặc cảm biến dòng như INA219). Khi có thiết bị sẽ đo công suất Raspberry Pi 5 ở trạng thái chờ, khi chạy chu kỳ Edge và khi gọi Cloud, và đo Node ESP32 ở chế độ deep sleep và khi gửi LoRa.")

# ---------------- B5 ----------------
head("B5. Nhiều Edge node")
sub("Cần làm")
para("Kiểm tra khả năng mở rộng khi có nhiều Edge node.")
sub("Quy trình làm")
para("Phần cứng thực tế chỉ có 1 Edge nên phần này làm bằng mô phỏng. Cho N Edge node (1, 3, 5, 10, 20) dùng chung một Cloud, mỗi node chạy trên một đoạn dữ liệu thật khác nhau của tập test. Thời gian phục vụ lấy theo số đo thật: P1 mất 0.15 s, P2 mất 23 s. Cloud xử lý LLM tuần tự (giống Ollama chạy một mô hình), nên nếu nhiều node cùng gọi P2 trong một chu kỳ thì phải xếp hàng. So sánh DQN-CAECO có xét mạng, rule tốt nhất và chính sách luôn gọi Cloud.")
B = pd.read_csv("results/B5_multinode.csv"); pol = [("DQN-CAECO network-aware", "DQN-CAECO"), ("Tuned rule", "Rule tốt nhất"), ("Always Cloud", "Luôn gọi Cloud")]
rows = []
for n in [1, 3, 5, 10, 20]:
    q = B[B.N == n].set_index("policy"); rows.append([str(n)] + [f1(q.loc[p].cloud_busy_pct) for p, _ in pol] + [f0(q.loc[p].p95_p2_wait_s) for p, _ in pol])
table("Tải Cloud (% thời gian bận trong mỗi chu kỳ 10 phút) và thời gian chờ P2 (p95, giây)", ["Số node", "Bận: DQN-CAECO", "Bận: Rule tốt nhất", "Bận: Luôn gọi", "Chờ P2: DQN-CAECO", "Chờ P2: Rule tốt nhất", "Chờ P2: Luôn gọi"], rows)
fig("fig11_B5_multinode", "Tải của Cloud và thời gian chờ câu trả lời LLM khi tăng số Edge node")
sub("Nhận xét")
para("Với 20 node, nếu node nào cũng gọi Cloud mỗi chu kỳ thì Cloud bận 69.5% thời gian và câu trả lời P2 chậm nhất phải chờ khoảng 432 s (p95). Với DQN-CAECO, Cloud chỉ bận 12.1% và thời gian chờ p95 khoảng 189 s, thấp hơn rule tốt nhất (15.3%, 212 s). Không node nào bỏ sót Danger vì P3 xử lý tại chỗ, không phụ thuộc Cloud. Đây là kết quả mô phỏng với giả định Cloud xử lý tuần tự, chưa thử với nhiều Edge thật.")

# ---------------- B6 ----------------
head("B6. Triển khai trên ESP32-S3")
sub("Cần làm")
para("Chứng minh hệ thống có thể chạy trên phần cứng chi phí thấp.")
sub("Quy trình làm")
para("GRU và DQN-CAECO được viết lại bằng C thuần (không dùng thư viện AI), nạp trọng số đã huấn luyện vào ESP32-S3. Máy tính gửi dữ liệu qua Serial, ESP32-S3 trả về kết quả. Kiểm tra theo bốn cách: so nhãn GRU với bản ONNX trên 2000 cửa sổ, chạy lại đúng 114 chu kỳ của thực nghiệm 20 giờ để so quyết định với Raspberry Pi 5 (mô hình DQN-CAECO của luận văn), đo thời gian và bộ nhớ. Sau đó thay trọng số bằng DQN-CAECO có xét mạng (mô hình dùng ở A4, seed 0, cùng kiến trúc 7 → 128 → 128 → 4) và cho ESP32-S3 điều phối trực tiếp toàn bộ 7 ngày test với 2 kịch bản mạng (hỗn hợp, unavailable từng đợt), mỗi kịch bản 2 lần: ở mỗi chu kỳ, máy tính gửi trạng thái, ESP32-S3 trả về quyết định, quyết định đó được dùng để chạy tiếp môi trường, đồng thời được so với bản ONNX trên máy tính.")
table("Kết quả trên ESP32-S3", ["Nội dung", "Kết quả"], [
    ["GRU trùng nhãn với bản ONNX", "2000/2000"], ["DQN-CAECO luận văn: quyết định trên ESP32-S3 trùng quyết định Raspberry Pi 5 lúc chạy thật (114 chu kỳ của thực nghiệm 20 giờ)", "114/114"],
    ["Thời gian GRU", "101.5 ms"], ["Thời gian DQN-CAECO", "2.83 ms"], ["Heap sử dụng tối đa (đo lại với mô hình có xét mạng: không đổi)", "41.7 / 377.4 KB (11%)"],
    ["Thời gian CPU bận trong mỗi chu kỳ 10 phút", "0.0174%"],
    ["DQN-CAECO có xét mạng: quyết định trên ESP32-S3 trùng bản ONNX trên máy tính (930 bước tập test × 2 kịch bản mạng × 2 lần, trên đúng tập test chính thức 931 trạng thái)", "3720/3720"],
    ["DQN-CAECO có xét mạng: thời gian suy luận", "trung vị 2.83 ms, p95 2.83 ms, max 2.85 ms"],
    ["Điều phối do ESP32-S3 quyết định, mạng hỗn hợp", "gọi Cloud 27.7, thất bại 6.4, chờ 515.1 s mỗi ngày, bỏ sót Danger 0"],
    ["Điều phối do ESP32-S3 quyết định, mạng unavailable từng đợt", "gọi Cloud 27.3, thất bại 4.9, chờ 519.9 s mỗi ngày, bỏ sót Danger 0"]])
fig("fig10_B3B6_profiling", "So sánh thời gian suy luận và bộ nhớ giữa Raspberry Pi 5 và ESP32-S3")
sub("Nhận xét")
para("ESP32-S3 chậm hơn Raspberry Pi 5 khoảng 500 lần ở GRU nhưng 0.1 s vẫn rất nhỏ so với chu kỳ 10 phút, và chỉ dùng 11% heap. Có hai phép so sánh với hai mẫu số khác nhau. Con số 114/114 là 114 chu kỳ thật của thực nghiệm 20 giờ, so quyết định của mô hình DQN-CAECO luận văn chạy trên ESP32-S3 với quyết định Raspberry Pi 5 đã đưa ra lúc chạy thật. Con số 3720/3720 là toàn bộ số bước quyết định khi ESP32-S3 điều phối đúng tập test chính thức dùng cho A1–A6 (7 đoạn 1 ngày, tổng 931 trạng thái, 930 bước quyết định × 2 kịch bản mạng × 2 lần = 3720 bước; trạng thái cuối cùng của tập test không có chu kỳ tiếp theo nên không tính), so quyết định của mô hình có xét mạng chạy bằng code C trên ESP32-S3 với cùng mô hình đó chạy bằng ONNX Runtime trên máy tính, dùng cùng bản dữ liệu 931 trạng thái (không còn khác biệt số bước với A1–A6). Cả hai phép so sánh đều trùng hoàn toàn, nên phần điều phối (GRU + DQN) có thể chạy trên vi điều khiển giá rẻ mà không thay đổi kết quả. Số lần gọi thất bại và thời gian chờ khi ESP32-S3 điều phối cùng mức với kết quả mô phỏng ở A4 (khác một chút vì chỉ chạy 2 lần lặp và chỉ 1 seed). Phần gọi Cloud, hiển thị LCD và điều khiển thiết bị trên ESP32-S3 thì chưa làm.")

# ---------------- Han che ----------------
head("Những điểm còn hạn chế")
dash("Nhãn rủi ro tính từ công thức HealthScore, GRU học lại nhãn này (trùng 100% trên dữ liệu trace), nên phần đánh giá rủi ro dựa vào độ đúng của công thức.")
dash("Trên mô phỏng của luận văn, rule tốt nhất đạt bằng DQN. Khi mạng ổn định, DQN chỉ hơn rule ở các ngày có Danger và mức hơn không có ý nghĩa thống kê khi gộp theo ngày (7 ngày test). Ưu thế chắc chắn của DQN là khi mạng tới Cloud có lúc mất kết nối.")
dash("Reward và chuỗi chuyển trạng thái mạng trong mô phỏng tự thiết kế; thời gian phản hồi của từng mức mạng lấy theo số đo thật trên Raspberry Pi 5. Mạng, CPU, RAM trong dữ liệu trace là kịch bản giả lập vì dữ liệu lịch sử không ghi lại.")
dash("Dữ liệu chỉ có 2 tháng, bị đứt thành 52 đoạn liên tục (ranh giới Train/Validation/Test cũng được coi là một chỗ đứt), tập validation không có Danger.")
dash("P2 được đo qua endpoint /chat, dùng cùng LLM với AI Agent. B5 là mô phỏng. B4 chưa làm.")
para("Ghi chú về việc làm lại: toàn bộ thực nghiệm A1–A6, B1, B2, B5 trong tài liệu này được chạy lại hoàn toàn (tạo lại trace_steps.npz, huấn luyện lại 10 seed trace-driven, 10 seed có xét mạng và 36 mô hình ablation, dò lại rule tốt nhất, đánh giá lại) sau khi phát hiện dữ liệu dùng cho các phiên bản trước bị rò rỉ Train/Validation/Test. Lần chạy này dùng đúng quy ước chia dữ liệu không rò rỉ đã áp dụng cho GRU và LSTM trong luận văn (Train là dữ liệu tổng hợp tháng 6, Validation và Test là dữ liệu thật tháng 7). Toàn bộ code, kiến trúc mạng, siêu tham số và seed ngẫu nhiên được giữ nguyên như trước; biến duy nhất thay đổi là dữ liệu đầu vào. B3 (đo thời gian suy luận, CPU, RAM) và phần B6 dùng mô hình DQN-CAECO luận văn (không xét mạng, huấn luyện chỉ trên môi trường mô phỏng) không phụ thuộc vào tập dữ liệu cây trồng nên không cần chạy lại; riêng phần B6 dùng mô hình có xét mạng (huấn luyện trên chuỗi trace lấy từ dữ liệu thật) đã được chạy lại đầy đủ với dữ liệu đã sửa (xem bảng B6 ở trên, 3720/3720). Mục A4/5.9 (so sánh DQN và rule trên khoảng dữ liệu thật nguy cơ cao nhất) cũng đã được chạy thật trên phần cứng (Raspberry Pi 5) thay vì chỉ mô phỏng lại như phiên bản trước. B4 (điện năng) vẫn chưa thực hiện do chưa có thiết bị đo.")
para("Code, file kết quả CSV và hình (SVG, PNG) nằm trong thư mục paper_exp.")

d.save("../docs/Ket_qua_thuc_nghiem_bo_sung.docx"); print("saved", fig_no[0], "hinh", tab_no[0], "bang")

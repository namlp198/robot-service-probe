# Đặt linh kiện, board A

Board 80 × 45 mm, 4 lớp, lắp SMT mặt trên. Mặt dưới chỉ có test point và hai cầu hàn 120 Ω.

Tọa độ dưới đây tính từ góc trên bên trái, nhìn từ mặt trên. Ảnh: [mặt trên](../outputs/board-top.png), [mặt dưới](../outputs/board-bottom.png), [3D](../outputs/board-3d.png), [bản vẽ có tên linh kiện](../outputs/board-placement.pdf).

## 1. Vị trí và lý do

| Khối | Vị trí | Lý do |
|---|---|---|
| J1 | Cạnh ngắn bên trái, thân nhô 1 mm | Chân 1 (VIN) ở dưới, tín hiệu SWD ở trên, nên nguồn và SWD tách nhau ngay từ connector |
| Đường VIN | Dải dưới, trái sang phải: F1, D1, Q1, Q2, C3, C4–C7, U2, L1 | Đi theo chiều dòng điện, không cắt qua SWD |
| CAN | Dải giữa bên trái: D6, L3, U10, Y1, U9 | ESD rồi transceiver sát J1; thạch anh cách U9 0.7 mm |
| SWD, UART | Góc trên bên trái: D4, D5, U5, U6 | Giữa J1 và J2; bus switch quay phía target về hai connector |
| J2, JP1, JP2, J3 | Cạnh dài phía trên | Cắm được từ trên khi mở nắp |
| USB-C | Cạnh dài phía trên, x = 50 | Gần chân USB của ESP32 (góc trên trái module) |
| Chọn nguồn 5 V, buck 3.3 V | Giữa board, dưới USB-C | Giữa hai nguồn vào và tải |
| ESP32 | Bên phải, đầu cắm anten U.FL phía cạnh phải | Đối diện J1; cách L1 19 mm, L2 21 mm |
| Nút, LED | Góc dưới bên phải | Bấm và nhìn từ mặt trên |

`checks/check_placement.py` đo 36 yêu cầu. Giới hạn trong script là mục tiêu tự đặt, vì datasheet chỉ ghi "càng gần càng tốt".

ESD D4 cách J2 8.5 mm, xa hơn J1 (4.8 mm). Chấp nhận vì J2 chỉ dùng trên bàn.

## 2. Stackup

JLCPCB `JLC04161H-7628`, dày 1.6 mm:

| Lớp | Dày (mm) | Dùng cho |
|---|---|---|
| F.Cu | 0.035 | Linh kiện, tín hiệu |
| Prepreg 7628, εr 4.4 | 0.2104 | |
| In1.Cu | 0.0152 | GND liền |
| Lõi, εr 4.6 | 1.065 | |
| In2.Cu | 0.0152 | 3V3 và GND |
| Prepreg 7628, εr 4.4 | 0.2104 | |
| B.Cu | 0.035 | Tín hiệu |

Nguồn: [trang trở kháng của JLCPCB](https://jlcpcb.com/impedance), mở ngày 2026-12-29. Lớp phủ xanh: dày 0.015 mm trên dây, εr 3.8.

## 3. Luật thiết kế

| Nhóm net | Khoảng cách | Bề rộng mặc định | Net |
|---|---|---|---|
| VIN60 | 0.6 mm | 1.0 mm | VIN, VIN_F, VIN_MID, VIN_P, PGATE, BUCK_SW, BUCK_BST |
| SHELL | 1.0 mm | 1.0 mm | SHELL |
| Power | 0.2 mm | 0.8 mm | +5V, +3V3, VBUS, 5V_BUCK, BUCK3_SW |
| Còn lại | 0.15 mm | 0.2 mm | |

- 0.6 mm theo IPC-2221, dây ngoài không phủ, 51–100 V. Con số này lấy từ kiến thức chung, chưa mở được bản tiêu chuẩn.
- Hai ngoại lệ 0.2 mm trong `robot-service-probe.kicad_dru`: BUCK_BST với BUCK_SW (chênh khoảng 5 V), PGATE với VIN_MID (D2 giữ dưới 13 V).

## 4. Đi dây

`tools/route_board.py` đi dây: các cặp USB, CAN và vùng đồng nguồn khai báo tay trong file, phần còn lại do `tools/router.mjs` tự đi. Chạy lại cho ra cùng kết quả.

| Lớp | Nội dung |
|---|---|
| F.Cu | Linh kiện, vùng đồng nguồn, tín hiệu, GND |
| In1.Cu | Một vùng GND liền, không có dây |
| In2.Cu | 3V3 ở giữa và bên phải; 5V và 5V_BUCK quanh buck; GND ở vùng VIN và J1 |
| B.Cu | Tín hiệu, GND; một vùng VIN_P ngắn nối Q2 với tụ vào |

| Yêu cầu | Kết quả đo |
|---|---|
| GND liền dưới SWD, USB, buck | In1 là một mảnh, khe dài nhất dưới 8 mm |
| SWCLK và SWO tách nhau, GND ở giữa | Khe nhỏ nhất 0.62 mm, hai lớp ngoài đổ GND |
| SWD xa nút đóng cắt của buck | Trên 2 mm khi cùng lớp |
| USB 90 Ω | 0.25 mm, khe 0.2 mm: tính ra 93 Ω; lệch chiều dài 0.4 mm |
| CANH/CANL | 0.25 mm, khe 1.65 mm: tính ra 114 Ω (đích 120 Ω ±15 %); đoạn J1 tới choke dài 10–13 mm |
| Bề rộng nguồn theo dòng | Điện trở từng đường tính từ đồng thật, bảng dưới |
| Via tản nhiệt | U2: 6 via, U1: 12 via |
| Lỗ bắt vít M2.5 không chạm GND | Hai lớp ngoài không có đồng trong bán kính 3.19 mm; vòng đệm M2.5 bán kính 3.0 mm. Hai lớp trong: 2.34 mm, cách thành lỗ 1 mm |

| Đường | Điện trở | Sụt áp |
|---|---|---|
| J1 → F1 → Q1 → Q2 → U2 (chỉ phần đồng) | 2.3 mΩ | 2.3 mV ở 1 A |
| L1 → U4 (5V_BUCK) | 9.4 mΩ | 9.4 mV ở 1 A |
| USB-C → U4 (VBUS) | 15 mΩ | 8 mV ở 0.5 A |
| U4 → U3 (+5V) | 5.6 mΩ | 5.6 mV ở 1 A |
| L2 → ESP32 (+3V3) | 3.7 mΩ | 3.7 mV ở 1 A |

Trở kháng tính bằng chương trình giải trường 2D trong `checks/impedance.mjs`, sai số khoảng 3 %, dùng stackup ở mục 2. USB của ESP32-S3 chỉ chạy 12 Mbit/s nên sai lệch nhỏ không ảnh hưởng.

Vài dây tín hiệu ở B.Cu chạy qua ranh giới giữa các vùng nguồn trên In2. GND ở ngay cạnh dây trên B.Cu, và In1 vẫn liền.

## 5. DRC và script kiểm tra

- `kicad-cli pcb drc --schematic-parity --severity-all`: 0 lỗi, 0 cảnh báo, 0 kết nối hở, khớp schematic.
- `python checks/check_drc_full.py` bật thêm 5 loại kiểm KiCad mặc định bỏ qua: 3 cảnh báo tên footprint (JP1, JP2, U8) và 2 cảnh báo dây rẽ lệch tâm via tối đa 0.15 mm. Chấp nhận, lý do nằm trong script.
- `checks/check_routing.py` đo các yêu cầu ở mục 4.
- Chân nào không đủ chỗ cho hai nan tản nhiệt thì được nối thẳng (pad SMD nhỏ) hoặc bỏ nối trên riêng lớp đó (lỗ xuyên). `route_board.py` tự làm và in ra danh sách.

## 6. Footprint đã đối chiếu bản vẽ hãng

- **J1:** bản vẽ Molex SD-43045-001. Lỗ 1.02 mm, hàng cách 3.00 mm, chốt định vị cách 4.32 mm và 2.15 mm, khoảng cách hai chốt 16.70 mm, chân 1 cùng phía. Chốt cách mép board 3.7 mm (tối đa 10.16 mm).
- **J2:** bản vẽ Samtec FTSH-1XX-XX-XXX-DV-XXX rev H. KiCad có pad 2.40 mm, Samtec yêu cầu 2.79 mm, nên board dùng footprint riêng `PinHeader_2x07_P1.27mm_Samtec_FTSH-107`.
- J1 và J4 là bản sao của KiCad, chỉ cắt silkscreen nằm ngoài mép board.

## 7. Còn mở

- Ảnh 3D: J1, USB-C, ESP32, nút và cầu chì là khối đơn giản, vì thư viện trên máy không có model. Không dùng để thiết kế vỏ.
- Mật độ cao nên tên linh kiện nhỏ chỉ có trên bản vẽ lắp ráp, không in lên board.

# Dây nối J1: đầu cắm PT → board

Đầu cắm phía máy là Amphenol PT06E-14-19P(SR), MIL-DTL-26482, cỡ 14-19. Đây là loại **lắp trên cáp**, nên máy có một đoạn cáp ngắn ra khỏi vỏ. Trên board là header Molex Micro-Fit 43045-1600, 16 chân. Bảng này nối hai đầu dây.

Phía robot là **tiếp điểm cái** (PT02E-14-19S), phía máy là **đực** (PT06E-14-19P(SR)), để phía robot không hở chân có điện.

Đã duyệt ở Cổng 2. Board B phải dùng đúng cột "Chữ PT".

| Tiếp điểm (đề bài) | Tín hiệu | Chữ PT | Chân Micro-Fit |
|---|---|---|---|
| P1 | VIN | D | 1 |
| P2 | GND nguồn | B | 9 |
| 1 | CANH | L | 3 |
| 2 | CANL | M | 11 |
| 3 | GND | P | 2 |
| 4 | T_VCP_RX (vào robot) | H | 5 |
| 5 | T_VCP_TX (từ robot) | J | 13 |
| 6 | GND | F | 4 |
| 7 | T_SWDIO | U | 8 |
| 8 | GND | V | 7 |
| 9 | T_SWCLK | G | 16 |
| 10 | GND | S | 15 |
| 11 | T_SWO | N | 6 |
| 12 | T_NRST | T | 14 |
| 13 | VTREF | A | 12 |
| 14 | PLUG_DET (GND trong máy) | K | 10 |
| - | Để trống, không cắm tiếp điểm | C, E, R | - |
| - | SHELL: vỏ kim loại hoặc lưới chống nhiễu của cáp | vỏ | J5 (pad hàn dây) |

## Lý do sắp xếp

- Ba vị trí cạnh D (C, E, R) để trống, nên pin cong hoặc nước không đưa 24–48 V vào tín hiệu 3.3 V. Các vị trí kế tiếp (B, P, S, F) đều là GND.
- Trên Micro-Fit, ba chân quanh VIN (2, 9, 10) đều là GND.
- CANH và CANL nằm cạnh nhau, xoắn đôi. SWCLK cạnh GND (S, F), SWDIO cạnh GND (V): xoắn mỗi dây với GND của nó.
- Dây VIN xoắn với P2.

Vị trí chữ lấy từ hình mặt cắm trong catalog Amphenol PT. Trước khi làm dây phải đối chiếu với chữ khắc trên connector thật.

## Vỏ kim loại

J5 nối vỏ PT với GND qua R44 (1 MΩ, 1206) song song C41 (4.7 nF, 1 kV, 1206). R44 xả tĩnh điện chậm, C41 dẫn xung ESD và nhiễu cao tần. Không có dòng một chiều đáng kể giữa vỏ robot và GND.

Ước tính với xung ESD 8 kV (tụ 150 pF): điện áp trên C41 khoảng 250 V, thấp hơn 1 kV.

## Còn mở

- **Không có chân GND tiếp xúc trước.** Cắm nóng dựa vào khởi động mềm và ESD.
- Sau khi rút, chân VIN phía máy (đực) còn điện áp tụ trong thời gian ngắn.
- Đã đối chiếu footprint và chân 1 với bản vẽ Molex SD-43045-001: khớp.

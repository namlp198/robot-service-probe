# Dây nối J1: vỏ máy → board

J1 thật nằm trên vỏ máy (Amphenol PT, MIL-DTL-26482, cỡ 14-19). Trên board là header Molex Micro-Fit 43045-1600, 16 chân. Bảng này nối hai đầu dây.

Phía robot là **tiếp điểm cái** (PT02E-14-19S), phía máy là **đực** (PT06E-14-19P(SR)), để phía robot không hở chân có điện.

**Đề xuất, chưa duyệt.** Cột "Chữ PT" còn phải khớp với board B; chốt ở Cổng 2.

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

## Lý do sắp xếp

- Ba vị trí cạnh D (C, E, R) để trống, nên pin cong hoặc nước không đưa 24–48 V vào tín hiệu 3.3 V. Các vị trí kế tiếp (B, P, S, F) đều là GND.
- Trên Micro-Fit, ba chân quanh VIN (2, 9, 10) đều là GND.
- CANH và CANL nằm cạnh nhau, xoắn đôi. SWCLK cạnh GND (S, F), SWDIO cạnh GND (V): xoắn mỗi dây với GND của nó.
- Dây VIN xoắn với P2.

Vị trí chữ lấy từ hình mặt cắm trong catalog Amphenol PT. Trước khi làm dây phải đối chiếu với chữ khắc trên connector thật.

## Còn mở

- **Vỏ kim loại của PT:** chưa nối vào GND. Có thể nối thẳng, qua RC, hoặc để hở.
- **Không có chân GND tiếp xúc trước.** Cắm nóng dựa vào khởi động mềm và ESD.
- Sau khi rút, chân VIN phía máy (đực) còn điện áp tụ trong thời gian ngắn.
- Bản vẽ và cách đánh số chân 1 của Molex: `CHƯA XÁC MINH`.

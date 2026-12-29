# Review độc lập, board A

Ngày 2026-12-29. Người review là một subagent mới, chỉ nhận mục 2 của đề bài, netlist, PDF, ảnh board và datasheet; không được xem lý do thiết kế. Board được review là commit `979cebc`. Kết quả: 0 lỗi nghiêm trọng, 1 lỗi lớn, 6 lỗi nhỏ.

| # | Mức | Phát hiện và bằng chứng | Xử lý |
|---|---|---|---|
| 1 | Lớn | `CAN_STB` (U10.8) chỉ do U9.9 (XSTBY) điều khiển. Khi ESP32 reset hoặc treo sau khi đã bật CAN, U9 giữ nguyên ngõ ra nên U10 vẫn hoạt động, trái mục 2.7 | **Đã sửa.** IO38 (U1.31) điều khiển U10.8, R29 kéo lên, U9.9 bỏ trống. Phần firmware phải làm: xem dưới |
| 2 | Nhỏ | Điện trở không có sai số, nhiều R và C không có mã đặt hàng | **Đã sửa.** 121 linh kiện đều có hãng, mã, số LCSC; điện trở 1 %. `checks/check_bom.py` kiểm lại |
| 3 | Nhỏ | Mạch hạn dòng cắm nóng chỉ sẵn sàng lại sau khoảng 1 giây vì tụ cổng phải xả | **Chấp nhận.** Rút ra thì chờ 5 giây rồi mới cắm lại (lúc đầu ghi 2 giây, review lần hai cho thấy chưa đủ); ghi vào bring-up, đo ở 24 V và 48 V |
| 4 | Nhỏ | Dây B.Cu chạy qua ranh giới các vùng nguồn trên In2 | **Chấp nhận.** Tín hiệu chậm, GND nằm ngay cạnh trên B.Cu, In1 liền một mảnh |
| 5 | Nhỏ | SMCJ60CA kẹp 96.8 V, chỉ cách giới hạn 100 V của U2, Q1, Q2 là 3.2 V | **Chấp nhận, còn rủi ro.** Đã tính ở `calculations.md` mục 3; đo xung khi bring-up |
| 6 | Nhỏ | L3 và R31/R32 thay thế nhau nhưng board không ghi | **Đã sửa.** Mặt dưới in `FIT L3 OR R31+R32` |
| 7 | Nhỏ | TP1 nằm trước cầu chì F1; chạm đầu đo xuống GND là ngắn mạch thẳng nguồn robot | **Đã sửa.** TP1 nối `VIN_F`, sau F1 |

Sau khi sửa, board được đi dây lại và chạy lại mọi kiểm tra. Rev 0.4 đã được review độc lập lần hai, xem dưới.

## Lỗi tìm thấy sau review: đồng dưới đầu vít

Tìm thấy khi review board B, sửa ở rev 0.4. Trên rev 0.3, đồng GND hai mặt ngoài bắt đầu cách tâm lỗ H1–H4 chỉ 1.55 mm. Đầu vít kim loại có thể cạ qua lớp phủ và nối vỏ máy với GND, bỏ qua mạch RC giữa `SHELL` và GND.

- Thêm vùng cấm đồng bán kính 3.2 mm quanh 4 lỗ, trên F.Cu và B.Cu. In1 và In2 giữ nguyên.
- Bỏ 4 via GND ở mép và 2 via GND của C24 nằm trong vùng này; thêm 1 via cho C24, nên C24 vẫn có 2 via.
- Mọi dây, pad và linh kiện khác giữ nguyên so với rev 0.3.
- `checks/check_routing.py` có thêm phép kiểm này; nó báo lỗi trên rev 0.3 và đạt trên rev 0.4.

## Review độc lập lần hai: rev 0.4

Ngày 2026-12-29, commit `6735f7e`, một subagent mới, cùng loại tài liệu như lần đầu. Kết quả: **0 lỗi nghiêm trọng, 0 lỗi lớn được xác nhận.** Từng phát hiện đã được đo hoặc tra lại.

| # | Mức | Phát hiện và bằng chứng | Kết luận |
|---|---|---|---|
| 1 | Lớn nếu sai | Không có thư viện JLCPCB nên không chứng minh được góc xoay trong `cpl-jlcpcb.csv` | **Đã kiểm từ trước.** 120 linh kiện đã so với thư viện JLCPCB ([fabrication.md](fabrication.md) mục 3). Vẫn phải xem hình xem trước |
| 2 | Nhỏ | Cắm lại nhanh thì mạch hạn dòng không làm việc: `VIN_P` giữ `PGATE` | **Đúng.** Chờ 2 giây là chưa đủ, xấu nhất cần 2.6 giây. Đã đổi thành 5 giây trong tài liệu hai board và thêm vào `calc.py` |
| 3 | Nhỏ | ESP32 treo khi IO38 thấp thì U10 không về standby | **Đã biết.** Cần watchdog trong firmware, xem dưới |
| 4 | Nhỏ | `VBUS` ở U4.6: tụ gần nhất C15 100 nF cách 5.5 mm, có đoạn B.Cu 0.2 mm | **Đúng, chấp nhận.** Đo lại: C15 cách 5.48 mm, 3.2 mm dây 0.2 mm trên B.Cu. Đo gợn khi chuyển sang USB lúc bring-up; đi lại dây nếu có bản mới |
| 5 | Nhỏ | Dây B.Cu qua ranh giới vùng nguồn trên In2 | **Đã chấp nhận** ở lần đầu, #4 |
| 6 | Nhỏ | Cột Rating trong BOM: C14, C26, C33 ghi 25 V (thật là 50 V); C34, C35 ghi "C0G" thay vì điện áp | **Đã sửa ở rev 0.5.** Đã so mọi Rating của tụ với LCSC. Không đổi hàng được mua |

Tìm thêm khi kiểm chứng, reviewer không nêu:

| # | Mức | Phát hiện | Kết luận |
|---|---|---|---|
| 7 | Nhỏ | D1, D3, U8 trong BOM ghi sai hãng so với mã LCSC | **Đã sửa ở rev 0.5.** Đã đọc datasheet của hãng thật, mạch vẫn đúng ([parts.md](parts.md) mục 1.1) |
| 8 | Nhỏ | Đồng In1, In2 cách thành lỗ vít 0.2 mm. Ở H3, lớp In2 là `+3V3`. Ren vít cào vào thành lỗ có thể nối GND hoặc `+3V3` với vỏ máy | **Đã sửa ở rev 0.5.** Đồng lớp trong cách thành lỗ 1 mm; `check_routing.py` đo lại, phép đo này báo FAIL trên rev 0.4 |

Rev 0.5 chỉ đổi những điểm trên: 1565 dây và via, mọi pad và vị trí linh kiện giống rev 0.4; Gerber của hai lớp đồng ngoài, mask, paste và file khoan không đổi. Bản này đã chạy lại mọi kiểm tra, chưa review độc lập lần ba.

## Phần firmware phải làm cho lỗi 1

Phần cứng tự đưa transceiver về standby khi: mất nguồn, nhấn RESET, U7 kéo EN, hoặc reset cấp lõi và cấp hệ thống (watchdog phần cứng). Các mức này reset cả GPIO (datasheet ESP32-S3, mục về reset: "Core Reset").

`esp_restart()` và panic mặc định của ESP-IDF chỉ reset CPU cùng một số ngoại vi, **không** reset GPIO (`esp_system/port/soc/esp32s3/system_internal.c`, v5.4). Khi đó IO38 giữ mức cũ. Vì vậy firmware phải:

1. Đặt IO38 = 1 sớm nhất có thể khi khởi động, trước khi cấu hình SPI; tốt nhất là trong bootloader.
2. Đăng ký `esp_register_shutdown_handler()` để đặt IO38 = 1 trước `esp_restart()`. Hàm này không chạy khi panic.
3. Bật watchdog. Bước cuối phải là reset cấp lõi hoặc cấp hệ thống, không phải reset CPU.

Từ lúc ESP32 treo đến lúc watchdog hết giờ, transceiver vẫn hoạt động. Trong khoảng đó U9 chỉ có thể gửi nốt khung đã xếp hàng, và U10 tự nhả bus nếu TXD ở mức dominant quá 1.2–4.0 ms (datasheet TCAN3413, tTXD_DTO).

## Điều reviewer không kiểm được

- Bản vẽ của J1 và L2: đã đối chiếu riêng sau đó, khớp ([layout.md](layout.md) mục 6, [parts.md](parts.md)).
- Y1: đã đọc trước đó, nhưng lần này không tải lại được từ LCSC.
- Errata SPI của MCP2518FD: giới hạn 17 MHz đã ghi ở `calculations.md`.

# File sản xuất, board A rev 0.5

Xuất lại ngày 2026-12-29. **Không dùng bộ rev 0.4 trở về trước**: đồng quá sát lỗ vít ([review.md](review.md)). So với rev 0.4 chỉ đổi hai lớp trong quanh lỗ vít, số rev in ở mặt dưới, và chữ trong BOM; vị trí lắp và mã LCSC giữ nguyên. **Chưa đặt hàng, chưa gửi file cho ai.** Chưa phải bản "sẵn sàng sản xuất": xem mục 5.

## 1. File trong `outputs/fab/`

| File | Nội dung |
|---|---|
| `robot-service-probe-gerbers.zip` | 10 Gerber, 2 file khoan (có mạ, không mạ), 1 file job. Bản giải nén ở `gerbers/` |
| `bom.csv` | 120 linh kiện, 66 dòng, có hãng, mã, số LCSC |
| `cpl-jlcpcb.csv` | Vị trí lắp, góc xoay theo thư viện JLCPCB |
| `positions-kicad.csv` | Vị trí lắp, góc xoay theo KiCad, dùng cho xưởng khác |
| `*-drl_map.pdf` | Bản vẽ lỗ khoan để xem |

Thứ tự lớp: `F_Cu.gtl`, `GND.g1`, `PWR.g2`, `B_Cu.gbl`.

## 2. Thông số đặt board

| Mục | Giá trị |
|---|---|
| Kích thước, số lớp | 80 × 45 mm, 4 lớp, dày 1.6 mm |
| Stackup | JLC04161H-7628 |
| Đồng ngoài / trong | 35 µm / 15.2 µm |
| Bề mặt | ENIG |
| Via | Phủ sơn hai mặt (tented) |
| Dây và khe nhỏ nhất | 0.2 mm / 0.15 mm |
| Lỗ nhỏ nhất | 0.2 mm, 18 lỗ ở pad nhiệt của U1 và U2; còn lại từ 0.3 mm |
| Lắp ráp | Một mặt (trên) |

Trước khi trả tiền, xem lỗ 0.2 mm có bị tính phụ phí không. Tôi chưa kiểm bảng giá.

## 3. Góc xoay

Thư viện JLCPCB vẽ nhiều linh kiện khác góc với KiCad. 19 mã linh kiện cần chỉnh góc hoặc gốc tọa độ, liệt kê trong `tools/jlc_placement.yaml`. **Dùng `positions-kicad.csv` cho JLCPCB sẽ lắp sai nhiều IC.**

Các góc lấy từ vị trí chân trong JLCEDA/EasyEDA Official Library ([lceda.cn](https://lceda.cn/), [easyeda.com](https://easyeda.com)). Đã đặt chân của thư viện theo `cpl-jlcpcb.csv` rồi so với pad trong Gerber: cả 120 linh kiện đúng chân. D8 và D9 trong thư viện đánh số chân ngược với KiCad (chân 1 là anode), nên đã so theo cực, không theo số.

Vẫn phải nhìn hình xem trước của JLCPCB trước khi xác nhận, nhất là: U1–U10, Q1–Q3, D2, D3, D7–D9, C3, J1, J2, J4.

## 4. Không có trong BOM

- L3 không lắp; R31 và R32 thay cho nó. Pad của L3 vẫn có lỗ quét kem hàn.
- Anten Wi-Fi 2.4 GHz có đầu cắm cho U1: chưa chọn mã.
- Hai nắp jumper 2.54 mm cho JP1 (TX) và JP2 (OFF), bình thường để hở.
- Cáp STDC14 → MIPI10 để thử với Nucleo: lấy từ bộ STLINK-V3SET, xem [bringup.md](bringup.md) mục 5.
- Dây J1 và đầu PT06E-14-19P(SR): [j1-harness.md](j1-harness.md).
- J1, J3, JP1, JP2 là linh kiện xuyên lỗ. Có trong BOM; xưởng hàn hoặc tự hàn thì chọn khi đặt.

## 5. Còn mở

- Chưa thử trên phần cứng. Nên làm ít board trước, theo [bringup.md](bringup.md).
- Tồn kho và giá phải kiểm lại trên JLCPCB. L1 (SRN6045TA-330M) lần xem gần nhất còn 231 con.
- D1, D3, U8 là hàng của hãng thay thế, cùng thứ tự chân ([parts.md](parts.md) mục 1.1).
- Vít M2.5: đầu vít, vòng đệm và trụ đỡ không quá **6 mm** đường kính.
- Các rủi ro thiết kế: [review.md](review.md), [layout.md](layout.md) mục 7, [calculations.md](calculations.md) mục 3 và 10.

## 6. Xuất lại

```
python tools/export_fab.py
python checks/check_fab.py
```

`export_fab.py` dừng khi DRC có lỗi và thay toàn bộ `outputs/fab/`. `check_fab.py` dựng lại các net chỉ từ Gerber và file khoan, rồi so với schematic; nó cũng so BOM, vị trí lắp và số lỗ.

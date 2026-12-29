# Tech stack

## Languages

Python 3 (script dựng và kiểm tra), JavaScript chạy bằng Node.js (đọc Gerber, trở kháng, đường nguồn). Không có firmware.

## Frameworks and libraries

PyYAML; `pcbnew` đi kèm KiCad; thư viện symbol và footprint của KiCad cộng `lib/` của project.

## Toolchain and versions

KiCad 10.0.7, Python 3.12, Node.js 24 trên máy phát triển; CI dùng ảnh `kicad/kicad:10.0.7` với Python và Node.js của
Debian trong ảnh. Board 4 lớp, JLCPCB `JLC04161H-7628` 1.6 mm ([layout.md](layout.md)). Linh kiện và chân:
[parts.md](parts.md), [pin-crosscheck.md](pin-crosscheck.md).

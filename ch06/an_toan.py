"""Phát hiện che khuất qua nhịp khối: báo động nhầm và bỏ sót."""
from math import exp

tau = 10.0                          # nhịp trung bình của mạng thật, phút
print("ngưỡng t (phút)  báo động nhầm mỗi khối e^-t/tau   kẻ tấn công q kịp ra khối trước t")
print("                                                  q=0,05    q=0,10    q=0,30")
for t in (60, 90, 120):
    print(f"{t:>10}        {exp(-t / tau):.2e}                     "
          + "    ".join(f"{1 - exp(-q * t / tau):.3f}" for q in (0.05, 0.1, 0.3)))
print("số lần báo động nhầm trung bình mỗi năm (52 560 khối)")
for t in (60, 90, 120):
    print(f"  t = {t}: {52560 * exp(-t / tau):.2f}")
print("thời gian để kẻ tấn công tạo 6 xác nhận giả (giờ)")
for q in (0.05, 0.1, 0.3):
    print(f"  q = {q}: {6 * tau / q / 60:.1f}")

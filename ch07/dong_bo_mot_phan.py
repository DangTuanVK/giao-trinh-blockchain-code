"""Thời gian chờ cố định và tăng gấp đôi khi độ trễ thật lớn hơn dự kiến."""
from ch07.pbft import cum

print("độ trễ   chờ cố định 500 ms      chờ gấp đôi sau mỗi lượt")
for tre in (50, 150, 300, 1000):
    dong = []
    for cho in (lambda l: 500, lambda l: 500 * 2 ** l):
        m, ds = cum(4, tre=lambda a, b, r: tre, cho=cho)
        for x in ds:
            x.bat_dau()
        m.chay(60_000)
        assert len({x.chot[2] for x in ds if x.chot}) <= 1
        dong.append(f"lượt {ds[1].chot[1]}, {ds[1].chot[0]} ms"
                    if all(x.chot for x in ds) else "chưa chốt sau 60 s")
    print(f"{tre:>4} ms   {dong[0]:<22}  {dong[1]}")

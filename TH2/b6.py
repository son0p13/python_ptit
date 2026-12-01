n=int(input())
danh_sach=[]
for i in range(n):
    ho_ten=input().strip()
    diem_thi=input().strip()
    dan_toc=input().strip()
    khu_vuc=input().strip()
    ht = ho_ten.split()
    ht_chuan_hoa= " ".join([word.capitalize() for word in ht])
    diem_kv = 0.0
    if khu_vuc == "1":
        diem_kv = 1.5
    if khu_vuc == "2":
        diem_kv = 1.0
    if khu_vuc == "3":
        diem_kv = 0.0
    diem_dt = 0.0
    if dan_toc == "Kinh":
        diem_dt = 0.0
    else:
        diem_dt = 1.5
    tong_diem = float(diem_thi) + diem_kv + diem_dt
    trang_thai = "Do"if tong_diem >= 20.5 else "Truot"
    ma_tss = f"TS{i:02d}"
    danh_sach.append({
        "ma_tss": ma_tss,
        "ho_ten": ht_chuan_hoa,
        "diem_thi": diem_thi,
        "diem_kv": diem_kv,
        "diem_dt": diem_dt,
        "tong_diem": tong_diem,
        "trang_thai": trang_thai
    })
    danh_sach.sort(key=lambda x: (-x["tong_diem"], x["ma_tss"]))
    for ts in danh_sach:
        print(f"{ts['ma_tss']} {ts['ho_ten']} {ts['diem_kv']:.1f} {ts['diem_dt']:.1f} {ts['tong_diem']:.1f} {ts['trang_thai']}")
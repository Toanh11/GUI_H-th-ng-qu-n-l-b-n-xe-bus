
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime
import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",      # đổi mật khẩu MySQL của bạn ở đây
    "database": "QuanLyXeBuyt",
    "port": 3307,
}

TABLES = {
    "TRAM_DUNG": {
        "title": "Quản lý trạm dừng",
        "pk": ["MaTram"],
        "columns": ["MaTram", "TenTram", "DiaChi", "KinhDo", "ViDo"],
    },
    "XE_BUYT": {
        "title": "Quản lý xe buýt",
        "pk": ["BienSo"],
        "columns": ["BienSo", "LoaiXe", "LoaiNhienLieu", "TrangThai"],
    },
    "NHAN_VIEN": {
        "title": "Quản lý nhân viên",
        "pk": ["MaNV"],
        "columns": ["MaNV", "HoTen", "LoaiNV", "MaBangLai", "SDT", "TrangThai"],
    },
    "TUYEN_XE": {
        "title": "Quản lý tuyến xe",
        "pk": ["MaTuyen"],
        "columns": ["MaTuyen", "TenTuyen", "GiaVe", "GioMoBen", "GioDongBen", "TanSuat"],
    },
    "LO_TRINH": {
        "title": "Quản lý lộ trình",
        "pk": ["MaTuyen", "MaTram", "STT_Tram", "Chieu"],
        "columns": ["MaTuyen", "MaTram", "STT_Tram", "Chieu", "KhoangCach"],
    },
    "CHUYEN_XE": {
        "title": "Quản lý chuyến xe",
        "pk": ["MaChuyen"],
        "columns": ["MaChuyen", "MaTuyen", "BienSo", "MaTaiXe", "MaPhuXe", "GioXuat_DK", "GioXuat_TT", "GioVe_TT", "TrangThai_GPS"],
    },
    "DOANH_THU": {
        "title": "Quản lý doanh thu",
        "pk": ["MaChuyen"],
        "columns": ["MaChuyen", "SoVeLuot", "SoLuotVeThang", "GiaTriDinhMuc_The", "TongDoanhThu"],
        "readonly_on_insert": ["TongDoanhThu"],  # trigger tự tính khi INSERT
    },
}

REPORTS = {
    "Xe đang bảo dưỡng": """
        SELECT BienSo, LoaiXe, LoaiNhienLieu
        FROM XE_BUYT
        WHERE TrangThai = 'Bảo dưỡng'
    """,
    "Danh sách chuyến xe và tuyến": """
        SELECT CX.MaChuyen, TX.TenTuyen, CX.BienSo, CX.GioXuat_DK
        FROM CHUYEN_XE CX
        JOIN TUYEN_XE TX ON CX.MaTuyen = TX.MaTuyen
        ORDER BY CX.GioXuat_DK
    """,
    "Chi tiết chuyến xe": """
        SELECT CX.MaChuyen, TX.TenTuyen, XB.LoaiXe, NV.HoTen AS TenTaiXe,
               CX.GioXuat_DK, CX.GioXuat_TT, CX.TrangThai_GPS
        FROM CHUYEN_XE CX
        JOIN TUYEN_XE TX ON CX.MaTuyen = TX.MaTuyen
        JOIN XE_BUYT XB ON CX.BienSo = XB.BienSo
        JOIN NHAN_VIEN NV ON CX.MaTaiXe = NV.MaNV
        ORDER BY CX.MaChuyen
    """,
    "Số chuyến theo từng tuyến": """
        SELECT TX.MaTuyen, TX.TenTuyen, COUNT(CX.MaChuyen) AS SoLuongChuyen
        FROM TUYEN_XE TX
        LEFT JOIN CHUYEN_XE CX ON TX.MaTuyen = CX.MaTuyen
        GROUP BY TX.MaTuyen, TX.TenTuyen
        ORDER BY SoLuongChuyen DESC
    """,
    "Doanh thu theo tuyến": """
        SELECT TX.MaTuyen, TX.TenTuyen,
               COALESCE(SUM((DT.SoVeLuot * TX.GiaVe) + (DT.SoLuotVeThang * DT.GiaTriDinhMuc_The)), 0) AS TongDoanhThuTuyen
        FROM TUYEN_XE TX
        LEFT JOIN CHUYEN_XE CX ON TX.MaTuyen = CX.MaTuyen
        LEFT JOIN DOANH_THU DT ON DT.MaChuyen = CX.MaChuyen
        GROUP BY TX.MaTuyen, TX.TenTuyen
        ORDER BY TongDoanhThuTuyen DESC
    """,
    "Chi tiết doanh thu đúng theo giá tuyến hiện tại": """
        SELECT DT.MaChuyen, TX.MaTuyen, TX.TenTuyen, TX.GiaVe,
               DT.SoVeLuot, DT.SoLuotVeThang, DT.GiaTriDinhMuc_The,
               ((DT.SoVeLuot * TX.GiaVe) + (DT.SoLuotVeThang * DT.GiaTriDinhMuc_The)) AS TongDoanhThuDung
        FROM DOANH_THU DT
        JOIN CHUYEN_XE CX ON DT.MaChuyen = CX.MaChuyen
        JOIN TUYEN_XE TX ON CX.MaTuyen = TX.MaTuyen
        ORDER BY DT.MaChuyen
    """,
}


def get_conn():
    return mysql.connector.connect(**DB_CONFIG)


def normalize_value(value: str):
    value = value.strip()
    if value == "" or value.upper() == "NULL":
        return None
    return value


class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Đăng nhập CSDL")
        # Cho phép kéo giãn cửa sổ đăng nhập và đặt kích thước lớn hơn
        self.geometry("720x480")
        self.minsize(600, 420)
        self.resizable(True, True)
        self.configure(bg="#f5f6fa")

        card = ttk.Frame(self, padding=32)
        card.pack(expand=True, fill="both", padx=46, pady=40)
        card.columnconfigure(1, weight=1)

        ttk.Label(card, text="Quản lý bến xe buýt", font=("Segoe UI", 24, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(0, 28), sticky="ew"
        )

        self.vars = {}
        fields = [("host", "Host"), ("user", "User"), ("password", "Password"), ("database", "Database"), ("port", "Port")]
        for i, (key, label) in enumerate(fields, start=1):
            ttk.Label(card, text=label, width=12, font=("Segoe UI", 11)).grid(
                row=i, column=0, sticky="w", padx=(0, 12), pady=8
            )
            var = tk.StringVar(value=str(DB_CONFIG[key]))
            entry = ttk.Entry(card, textvariable=var, show="*" if key == "password" else "", font=("Segoe UI", 11))
            entry.grid(row=i, column=1, sticky="ew", pady=8)
            self.vars[key] = var

        ttk.Button(card, text="Kết nối", command=self.try_login).grid(
            row=6, column=0, columnspan=2, sticky="ew", pady=(24, 0), ipady=6
        )
        ttk.Label(card, text="Gợi ý: chạy DB EXEC.sql rồi EX DATA.sql trước.", foreground="#666").grid(
            row=7, column=0, columnspan=2, pady=(14, 0), sticky="w"
        )

    def try_login(self):
        global DB_CONFIG
        cfg = {k: v.get() for k, v in self.vars.items()}
        cfg["port"] = int(cfg.get("port") or 3306)
        DB_CONFIG = cfg
        try:
            conn = get_conn()
            conn.close()
        except Error as e:
            messagebox.showerror("Lỗi kết nối", str(e))
            return
        self.destroy()
        app = BusManagementApp()
        app.mainloop()


class BusManagementApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("GUI quản lý hoạt động bến xe buýt")
        self.geometry("1250x760")
        self.minsize(1050, 640)

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview", rowheight=28, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.configure("TButton", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 18, "bold"))

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)

        self.frames = {}
        self.create_dashboard()
        for table in TABLES:
            self.create_crud_tab(table)
        self.create_report_tab()

    def query(self, sql, params=None, fetch=False):
        conn = get_conn()
        cur = conn.cursor()
        try:
            cur.execute(sql, params or [])
            if fetch:
                rows = cur.fetchall()
                cols = [desc[0] for desc in cur.description] if cur.description else []
                return cols, rows
            conn.commit()
        finally:
            cur.close()
            conn.close()

    def recalc_revenue(self, ma_chuyen=None, ma_tuyen=None):
        """Tính lại TongDoanhThu theo công thức hiện tại:
        SoVeLuot * GiaVe của tuyến + SoLuotVeThang * GiaTriDinhMuc_The.
        Dùng sau khi sửa giá tuyến hoặc sửa số vé trong DOANH_THU.
        """
        conditions = []
        params = []
        if ma_chuyen:
            conditions.append("DT.MaChuyen = %s")
            params.append(ma_chuyen)
        if ma_tuyen:
            conditions.append("CX.MaTuyen = %s")
            params.append(ma_tuyen)
        where_sql = ""
        if conditions:
            where_sql = "WHERE " + " AND ".join(conditions)

        sql = f"""
            UPDATE DOANH_THU DT
            JOIN CHUYEN_XE CX ON DT.MaChuyen = CX.MaChuyen
            JOIN TUYEN_XE TX ON CX.MaTuyen = TX.MaTuyen
            SET DT.TongDoanhThu = (DT.SoVeLuot * TX.GiaVe) + (DT.SoLuotVeThang * DT.GiaTriDinhMuc_The)
            {where_sql}
        """
        self.query(sql, params)

    def create_dashboard(self):
        frame = ttk.Frame(self, padding=20)
        self.notebook.add(frame, text="Tổng quan")
        ttk.Label(frame, text="Dashboard quản lý bến xe buýt", style="Header.TLabel").pack(anchor="w", pady=(0, 18))

        grid = ttk.Frame(frame)
        grid.pack(fill="x")

        items = [
            ("TRAM_DUNG", "Trạm dừng"),
            ("TUYEN_XE", "Tuyến xe"),
            ("XE_BUYT", "Xe buýt"),
            ("NHAN_VIEN", "Nhân viên"),
            ("CHUYEN_XE", "Chuyến xe"),
            ("DOANH_THU", "Bản ghi doanh thu"),
        ]
        for i, (table, label) in enumerate(items):
            card = ttk.Frame(grid, padding=18, relief="ridge")
            card.grid(row=i // 3, column=i % 3, sticky="nsew", padx=8, pady=8)
            grid.columnconfigure(i % 3, weight=1)
            ttk.Label(card, text=label, font=("Segoe UI", 12, "bold")).pack(anchor="w")
            var = tk.StringVar(value="...")
            ttk.Label(card, textvariable=var, font=("Segoe UI", 24, "bold")).pack(anchor="w", pady=(10, 0))
            try:
                _, rows = self.query(f"SELECT COUNT(*) FROM {table}", fetch=True)
                var.set(str(rows[0][0]))
            except Exception:
                var.set("?")

        ttk.Button(frame, text="Làm mới dashboard", command=lambda: self.refresh_all()).pack(anchor="w", pady=18)

    def refresh_all(self):
        current = self.notebook.index(self.notebook.select())
        self.destroy()
        app = BusManagementApp()
        app.notebook.select(current)
        app.mainloop()

    def create_crud_tab(self, table):
        meta = TABLES[table]
        frame = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(frame, text=table)
        self.frames[table] = frame

        top = ttk.Frame(frame)
        top.pack(fill="x", pady=(0, 8))
        ttk.Label(top, text=meta["title"], style="Header.TLabel").pack(side="left")

        search_var = tk.StringVar()
        ttk.Label(top, text="Tìm kiếm:").pack(side="right", padx=(8, 4))
        search_entry = ttk.Entry(top, textvariable=search_var, width=28)
        search_entry.pack(side="right")

        columns = meta["columns"]
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        tree.pack(side="top", fill="both", expand=True)
        vsb.place(in_=tree, relx=1.0, rely=0, relheight=1.0, anchor="ne")
        hsb.pack(fill="x")
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, minwidth=90, width=max(110, len(col) * 13), anchor="w")

        form = ttk.LabelFrame(frame, text="Thông tin", padding=10)
        form.pack(fill="x", pady=10)
        entries = {}
        for i, col in enumerate(columns):
            ttk.Label(form, text=col).grid(row=i // 4, column=(i % 4) * 2, sticky="w", padx=5, pady=5)
            var = tk.StringVar()
            ent = ttk.Entry(form, textvariable=var, width=26)
            ent.grid(row=i // 4, column=(i % 4) * 2 + 1, sticky="ew", padx=5, pady=5)
            entries[col] = var

        btns = ttk.Frame(frame)
        btns.pack(fill="x")

        def load_data():
            for item in tree.get_children():
                tree.delete(item)
            kw = search_var.get().strip()
            if kw:
                where = " OR ".join([f"CAST({c} AS CHAR) LIKE %s" for c in columns])
                params = [f"%{kw}%"] * len(columns)
                sql = f"SELECT {', '.join(columns)} FROM {table} WHERE {where}"
            else:
                sql = f"SELECT {', '.join(columns)} FROM {table}"
                params = []
            try:
                _, rows = self.query(sql, params, fetch=True)
                for row in rows:
                    tree.insert("", "end", values=["" if v is None else v for v in row])
            except Error as e:
                messagebox.showerror("Lỗi tải dữ liệu", str(e))

        def clear_form():
            for var in entries.values():
                var.set("")

        def on_select(_event=None):
            selected = tree.selection()
            if not selected:
                return
            values = tree.item(selected[0], "values")
            for col, val in zip(columns, values):
                entries[col].set(val)

        def insert_row():
            insert_cols = [c for c in columns if c not in meta.get("readonly_on_insert", [])]
            vals = [normalize_value(entries[c].get()) for c in insert_cols]
            placeholders = ", ".join(["%s"] * len(insert_cols))
            sql = f"INSERT INTO {table} ({', '.join(insert_cols)}) VALUES ({placeholders})"
            try:
                self.query(sql, vals)
                if table == "DOANH_THU":
                    self.recalc_revenue(ma_chuyen=entries["MaChuyen"].get().strip())
                messagebox.showinfo("Thành công", "Đã thêm dữ liệu.")
                load_data()
                clear_form()
            except Error as e:
                messagebox.showerror("Lỗi thêm", str(e))

        def update_row():
            pk = meta["pk"]
            set_cols = [c for c in columns if c not in pk]
            set_clause = ", ".join([f"{c}=%s" for c in set_cols])
            where = " AND ".join([f"{c}=%s" for c in pk])
            vals = [normalize_value(entries[c].get()) for c in set_cols] + [normalize_value(entries[c].get()) for c in pk]
            sql = f"UPDATE {table} SET {set_clause} WHERE {where}"
            try:
                self.query(sql, vals)
                if table == "DOANH_THU":
                    self.recalc_revenue(ma_chuyen=entries["MaChuyen"].get().strip())
                elif table == "TUYEN_XE":
                    self.recalc_revenue(ma_tuyen=entries["MaTuyen"].get().strip())
                messagebox.showinfo("Thành công", "Đã cập nhật dữ liệu.")
                load_data()
            except Error as e:
                messagebox.showerror("Lỗi cập nhật", str(e))

        def delete_row():
            if not messagebox.askyesno("Xác nhận", "Bạn chắc chắn muốn xóa dòng này?"):
                return
            pk = meta["pk"]
            where = " AND ".join([f"{c}=%s" for c in pk])
            vals = [normalize_value(entries[c].get()) for c in pk]
            sql = f"DELETE FROM {table} WHERE {where}"
            try:
                self.query(sql, vals)
                messagebox.showinfo("Thành công", "Đã xóa dữ liệu.")
                load_data()
                clear_form()
            except Error as e:
                messagebox.showerror("Lỗi xóa", str(e))

        def update_route_price():
            if table != "TUYEN_XE":
                return

            ma_tuyen = entries["MaTuyen"].get().strip()
            ten_tuyen = entries["TenTuyen"].get().strip()
            gia_cu = entries["GiaVe"].get().strip()

            if not ma_tuyen:
                selected = tree.selection()
                if selected:
                    values = tree.item(selected[0], "values")
                    for col, val in zip(columns, values):
                        entries[col].set(val)
                    ma_tuyen = entries["MaTuyen"].get().strip()
                    ten_tuyen = entries["TenTuyen"].get().strip()
                    gia_cu = entries["GiaVe"].get().strip()

            if not ma_tuyen:
                messagebox.showwarning("Thiếu tuyến", "Hãy chọn một tuyến xe trước khi sửa giá.")
                return

            new_price = simpledialog.askstring(
                "Sửa giá tuyến",
                f"Tuyến: {ma_tuyen} - {ten_tuyen}\nGiá hiện tại: {gia_cu}\n\nNhập giá vé mới:",
                parent=self,
                initialvalue=gia_cu,
            )
            if new_price is None:
                return
            new_price = new_price.strip().replace(",", "")
            try:
                price_value = float(new_price)
                if price_value < 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Giá không hợp lệ", "Giá vé phải là số không âm, ví dụ: 8000")
                return

            # Nếu nhập 8000.0 thì lưu thành 8000 cho đẹp.
            if price_value.is_integer():
                price_value = int(price_value)

            try:
                self.query("UPDATE TUYEN_XE SET GiaVe=%s WHERE MaTuyen=%s", [price_value, ma_tuyen])
                self.recalc_revenue(ma_tuyen=ma_tuyen)
                messagebox.showinfo("Thành công", f"Đã sửa giá tuyến {ma_tuyen} thành {price_value} và tính lại doanh thu liên quan.")
                entries["GiaVe"].set(str(price_value))
                load_data()
            except Error as e:
                messagebox.showerror("Lỗi sửa giá", str(e))

        ttk.Button(btns, text="Làm mới", command=load_data).pack(side="left", padx=4)
        ttk.Button(btns, text="Thêm", command=insert_row).pack(side="left", padx=4)
        ttk.Button(btns, text="Sửa", command=update_row).pack(side="left", padx=4)
        if table == "TUYEN_XE":
            ttk.Button(btns, text="Sửa giá tuyến", command=update_route_price).pack(side="left", padx=4)
        if table == "DOANH_THU":
            def recalc_all_revenue():
                try:
                    self.recalc_revenue()
                    messagebox.showinfo("Thành công", "Đã tính lại toàn bộ doanh thu.")
                    load_data()
                except Error as e:
                    messagebox.showerror("Lỗi tính lại doanh thu", str(e))
            ttk.Button(btns, text="Tính lại doanh thu", command=recalc_all_revenue).pack(side="left", padx=4)
        ttk.Button(btns, text="Xóa", command=delete_row).pack(side="left", padx=4)
        ttk.Button(btns, text="Xóa form", command=clear_form).pack(side="left", padx=4)

        tree.bind("<<TreeviewSelect>>", on_select)
        search_var.trace_add("write", lambda *_: load_data())
        load_data()

    def create_report_tab(self):
        frame = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(frame, text="Báo cáo")
        ttk.Label(frame, text="Báo cáo / truy vấn mẫu", style="Header.TLabel").pack(anchor="w", pady=(0, 8))

        control = ttk.Frame(frame)
        control.pack(fill="x", pady=(0, 8))
        report_var = tk.StringVar(value=list(REPORTS.keys())[0])
        ttk.Combobox(control, textvariable=report_var, values=list(REPORTS.keys()), state="readonly", width=40).pack(side="left", padx=(0, 8))
        ttk.Button(control, text="Chạy báo cáo", command=lambda: run_report()).pack(side="left")

        tree_frame = ttk.Frame(frame)
        tree_frame.pack(fill="both", expand=True)
        tree = ttk.Treeview(tree_frame, show="headings")
        tree.pack(fill="both", expand=True, side="left")
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        vsb.pack(side="right", fill="y")
        tree.configure(yscrollcommand=vsb.set)

        def run_report():
            sql = REPORTS[report_var.get()]
            try:
                cols, rows = self.query(sql, fetch=True)
            except Error as e:
                messagebox.showerror("Lỗi báo cáo", str(e))
                return
            tree.delete(*tree.get_children())
            tree["columns"] = cols
            for col in cols:
                tree.heading(col, text=col)
                tree.column(col, width=max(130, len(col) * 13), anchor="w")
            for row in rows:
                tree.insert("", "end", values=["" if v is None else v for v in row])

        run_report()


if __name__ == "__main__":
    LoginWindow().mainloop()

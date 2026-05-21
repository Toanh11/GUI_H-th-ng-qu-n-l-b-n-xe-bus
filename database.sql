CREATE DATABASE IF NOT EXISTS QuanLyXeBuyt;
USE QuanLyXeBuyt;
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS DOANH_THU;
DROP TABLE IF EXISTS CHUYEN_XE;
DROP TABLE IF EXISTS LO_TRINH;
DROP TABLE IF EXISTS TUYEN_XE;
DROP TABLE IF EXISTS NHAN_VIEN;
DROP TABLE IF EXISTS XE_BUYT;
DROP TABLE IF EXISTS TRAM_DUNG;
SET FOREIGN_KEY_CHECKS = 1;
CREATE TABLE TRAM_DUNG (
    MaTram VARCHAR(10) PRIMARY KEY,
    TenTram VARCHAR(100) NOT NULL,
    DiaChi VARCHAR(255),
    KinhDo FLOAT,
    ViDo FLOAT
);
CREATE TABLE XE_BUYT (
    BienSo VARCHAR(15) PRIMARY KEY,
    LoaiXe VARCHAR(50),
    LoaiNhienLieu VARCHAR(50),
    TrangThai VARCHAR(20)
);
CREATE TABLE NHAN_VIEN (
    MaNV VARCHAR(10) PRIMARY KEY,
    HoTen VARCHAR(50) NOT NULL,
    LoaiNV VARCHAR(20), 
    MaBangLai VARCHAR(20) UNIQUE NULL,
    SDT VARCHAR(15),
    TrangThai VARCHAR(20) DEFAULT 'Sẵn sàng'
);
CREATE TABLE TUYEN_XE (
    MaTuyen VARCHAR(10) PRIMARY KEY,
    TenTuyen VARCHAR(100) NOT NULL,
    GiaVe INT CHECK (GiaVe > 0),
    GioMoBen TIME NOT NULL,
    GioDongBen TIME NOT NULL,
    TanSuat INT NOT NULL 
);
CREATE TABLE LO_TRINH (
    MaTuyen VARCHAR(10), 
    MaTram VARCHAR(10),
    STT_Tram INT,
    Chieu VARCHAR(5),
    KhoangCach FLOAT,
    PRIMARY KEY (MaTuyen, MaTram, STT_Tram, Chieu), 
    FOREIGN KEY (MaTuyen) REFERENCES TUYEN_XE(MaTuyen),
    FOREIGN KEY (MaTram) REFERENCES TRAM_DUNG(MaTram)
);
CREATE TABLE CHUYEN_XE (
    MaChuyen VARCHAR(10) PRIMARY KEY,
    MaTuyen VARCHAR(10), 
    BienSo VARCHAR(15), 
    MaTaiXe VARCHAR(10), 
    MaPhuXe VARCHAR(10), 
    GioXuat_DK DATETIME NOT NULL, 
    GioXuat_TT DATETIME NULL, 
    GioVe_TT DATETIME NULL,
    TrangThai_GPS VARCHAR(50) DEFAULT 'Online',
    FOREIGN KEY (MaTuyen) REFERENCES TUYEN_XE(MaTuyen),
    FOREIGN KEY (BienSo) REFERENCES XE_BUYT(BienSo),
    FOREIGN KEY (MaTaiXe) REFERENCES NHAN_VIEN(MaNV), 
    FOREIGN KEY (MaPhuXe) REFERENCES NHAN_VIEN(MaNV)
);
CREATE TABLE DOANH_THU (
    MaChuyen VARCHAR(10) PRIMARY KEY,
    SoVeLuot INT DEFAULT 0, 
    SoLuotVeThang INT DEFAULT 0, 
    GiaTriDinhMuc_The INT DEFAULT 5000, 
    TongDoanhThu INT DEFAULT 0, 
    FOREIGN KEY (MaChuyen) REFERENCES CHUYEN_XE(MaChuyen) 
);
DELIMITER //
CREATE TRIGGER trg_TinhDoanhThu_Insert
BEFORE INSERT ON DOANH_THU
FOR EACH ROW
BEGIN
    DECLARE v_GiaVe INT;
    SELECT TX.GiaVe INTO v_GiaVe 
    FROM TUYEN_XE TX
    JOIN CHUYEN_XE CX ON TX.MaTuyen = CX.MaTuyen
    WHERE CX.MaChuyen = NEW.MaChuyen;
    SET NEW.TongDoanhThu = (NEW.SoVeLuot * v_GiaVe) + (NEW.SoLuotVeThang * NEW.GiaTriDinhMuc_The);
END //
DELIMITER ;
INSERT INTO TRAM_DUNG (MaTram, TenTram, DiaChi, KinhDo, ViDo) VALUES
('T01', 'Điểm trung chuyển Cầu Giấy', 'Cầu Giấy, Hà Nội', 21.0285, 105.8048),
('T02', 'ĐH Giao thông Vận tải', 'Ngọc Khánh, Ba Đình, Hà Nội', 21.0291, 105.8035),
('T03', 'Bến xe Mỹ Đình', 'Phạm Hùng, Nam Từ Liêm, Hà Nội', 21.0284, 105.7777),
('T04', 'Bến xe Giáp Bát', 'Giải Phóng, Hoàng Mai, Hà Nội', 20.9820, 105.8410),
('T05', 'Học viện Công nghệ Bưu chính Viễn thông', 'Trần Phú, Hà Đông, Hà Nội', 20.9810, 105.7874),
('T06', 'Ngã Tư Sở', 'Thanh Xuân, Hà Nội', 20.9982, 105.8115),
('T07', 'Ga Hà Nội', 'Lê Duẩn, Hoàn Kiếm, Hà Nội', 21.0245, 105.8412),
('T08', 'Bến xe Nước Ngầm', 'Hoàng Liệt, Hoàng Mai, Hà Nội', 20.9585, 105.8432),
('T09', 'Công viên Thống Nhất', 'Trần Nhân Tông, Hà Nội', 21.0163, 105.8450),
('T10', 'ĐH Bách Khoa Hà Nội', 'Đại Cồ Việt, Hai Bà Trưng, Hà Nội', 21.0070, 105.8430),
('T11', 'Bến xe Yên Nghĩa', 'Quốc lộ 6, Hà Đông, Hà Nội', 20.9525, 105.7480),
('T12', 'Khu đô thị Times City', 'Minh Khai, Hai Bà Trưng, Hà Nội', 20.9961, 105.8679),
('T13', 'Khu đô thị Ocean Park', 'Gia Lâm, Hà Nội', 20.9940, 105.9345),
('T14', 'Sân bay Nội Bài', 'Sóc Sơn, Hà Nội', 21.2187, 105.8042),
('T15', 'Bến xe Nam Thăng Long', 'Phạm Văn Đồng, Hà Nội', 21.0720, 105.7850);
INSERT INTO TUYEN_XE (MaTuyen, TenTuyen, GiaVe, GioMoBen, GioDongBen, TanSuat) VALUES
('01', 'Bến xe Gia Lâm - Bến xe Yên Nghĩa', 7000, '05:00:00', '21:00:00', 10),
('02', 'Bác Cổ - Bến xe Yên Nghĩa', 7000, '05:05:00', '22:30:00', 15),
('21A', 'Bến xe Giáp Bát - Bến xe Yên Nghĩa', 7000, '05:00:00', '21:00:00', 10),
('26', 'Mai Động - SVĐ Quốc gia Mỹ Đình', 7000, '05:00:00', '22:30:00', 12),
('32', 'Bến xe Giáp Bát - Nhổn', 7000, '05:00:00', '22:30:00', 10),
('55A', 'Khu đô thị Times City - Cầu Giấy', 7000, '05:00:00', '21:00:00', 15),
('68', 'Trung tâm thương mại Mê Linh - Sân bay Nội Bài', 40000, '05:30:00', '22:00:00', 30),
('86', 'Ga Hà Nội - Sân bay Nội Bài', 45000, '05:30:00', '21:30:00', 45),
('103A', 'Bến xe Mỹ Đình - Hương Sơn', 9000, '05:00:00', '20:00:00', 20),
('E01', 'Bến xe Mỹ Đình - KĐT Ocean Park', 8000, '05:00:00', '21:00:00', 15),
('E03', 'KĐT Ocean Park - Bến xe Mỹ Đình', 8000, '05:00:00', '21:00:00', 15),
('E05', 'Long Biên - KĐT Smart City', 8000, '05:00:00', '21:00:00', 15),
('BRT01', 'Bến xe Yên Nghĩa - Kim Mã', 7000, '05:00:00', '22:00:00', 5),
('16', 'Bến xe Mỹ Đình - Bến xe Nước Ngầm', 7000, '05:00:00', '21:00:00', 15),
('09B', 'Bờ Hồ - Bến xe Mỹ Đình', 7000, '05:10:00', '21:00:00', 15);
INSERT INTO NHAN_VIEN (MaNV, HoTen, LoaiNV, MaBangLai, SDT, TrangThai) VALUES
('NV01', 'Nguyễn Trọng Đức', 'Tài xế', 'GPLX-E-00123', '0912345678', 'Sẵn sàng'),
('NV02', 'Trần Thị Mai', 'Phụ xe', NULL, '0987654321', 'Sẵn sàng'),
('NV03', 'Lê Sỹ Sơn', 'Tài xế', 'GPLX-E-00124', '0901234567', 'Sẵn sàng'),
('NV04', 'Phạm Quỳnh Anh', 'Phụ xe', NULL, '0977888999', 'Sẵn sàng'),
('NV05', 'Hoàng Đình Hải', 'Tài xế', 'GPLX-D-00125', '0911222333', 'Nghỉ phép'),
('NV06', 'Vũ Kim Dung', 'Phụ xe', NULL, '0944555666', 'Sẵn sàng'),
('NV07', 'Đặng Văn Quyết', 'Tài xế', 'GPLX-D-00126', '0933444555', 'Sẵn sàng'),
('NV08', 'Bùi Xuân Lộc', 'Phụ xe', NULL, '0966777888', 'Sẵn sàng'),
('NV09', 'Ngô Thanh Sơn', 'Tài xế', 'GPLX-E-00127', '0922333444', 'Sẵn sàng'),
('NV10', 'Lý Thu Trà', 'Phụ xe', NULL, '0911111222', 'Sẵn sàng'),
('NV11', 'Đoàn Văn Hậu', 'Tài xế', 'GPLX-E-00128', '0911333555', 'Sẵn sàng'),
('NV12', 'Mai Thị Liên', 'Phụ xe', NULL, '0911444666', 'Nghỉ phép'),
('NV13', 'Trịnh Xuân Hùng', 'Tài xế', 'GPLX-D-00129', '0911555777', 'Sẵn sàng'),
('NV14', 'Đào Đức Hùng', 'Phụ xe', NULL, '0911666888', 'Sẵn sàng'),
('NV15', 'Phan Khắc Tệp', 'Tài xế', 'GPLX-E-00130', '0911777999', 'Sẵn sàng');
INSERT INTO XE_BUYT (BienSo, LoaiXe, LoaiNhienLieu, TrangThai) VALUES
('29B-101.11', 'Bus', 'Diesel', 'Hoạt động'),
('29B-101.12', 'Bus', 'Diesel', 'Hoạt động'),
('29B-202.22', 'Bus', 'Diesel', 'Hoạt động'),
('29B-202.23', 'Bus', 'Diesel', 'Bảo dưỡng'),
('29B-303.33', 'Bus', 'CNG (Khí nén)', 'Hoạt động'),
('29B-303.34', 'Bus', 'CNG (Khí nén)', 'Hoạt động'),
('29F-001.01', 'Bus điện (VinBus)', 'Điện', 'Hoạt động'),
('29F-001.02', 'Bus điện (VinBus)', 'Điện', 'Hoạt động'),
('29F-001.03', 'Bus điện (VinBus)', 'Điện', 'Bảo dưỡng'),
('29B-404.44', 'Bus(BRT)', 'Diesel', 'Hoạt động'),
('29B-404.45', 'Bus(BRT)', 'Diesel', 'Hoạt động'),
('29B-505.55', 'Bus chất lượng cao', 'Diesel', 'Hoạt động'),
('29B-505.56', 'Bus chất lượng cao', 'Diesel', 'Hoạt động'),
('29B-606.66', 'Bus(Mini bus)', 'Diesel', 'Hoạt động'),
('29B-606.67', 'Bus(Mini bus)', 'Diesel', 'Hoạt động');
INSERT INTO LO_TRINH (MaTuyen, MaTram, STT_Tram, Chieu, KhoangCach) VALUES
('21A', 'T04', 1, 'Di', 0.0),
('21A', 'T10', 2, 'Di', 2.5),
('21A', 'T06', 3, 'Di', 3.0),
('21A', 'T05', 4, 'Di', 4.1),
('21A', 'T11', 5, 'Di', 5.2),
('86', 'T07', 1, 'Di', 0.0),
('86', 'T01', 2, 'Di', 4.5),
('86', 'T14', 3, 'Di', 25.5),
('BRT01', 'T11', 1, 'Di', 0.0),
('BRT01', 'T02', 2, 'Di', 12.5),
('E01', 'T03', 1, 'Di', 0.0),
('E01', 'T06', 2, 'Di', 6.5),
('E01', 'T12', 3, 'Di', 5.0),
('E01', 'T13', 4, 'Di', 10.0),
('32', 'T04', 1, 'Di', 0.0);
Thêm dữ liệu mẫu cho bảng chuyến xe:
INSERT INTO CHUYEN_XE (MaChuyen, MaTuyen, BienSo, MaTaiXe, MaPhuXe, GioXuat_DK, GioXuat_TT, GioVe_TT, TrangThai_GPS) VALUES
('C001', '21A', '29B-101.11', 'NV01', 'NV02', '2026-05-15 05:00:00', '2026-05-15 05:02:00', '2026-05-15 06:15:00', 'Online'),
('C002', '21A', '29B-101.12', 'NV03', 'NV04', '2026-05-15 05:10:00', '2026-05-15 05:15:00', '2026-05-15 06:30:00', 'Online'),
('C003', 'E01', '29F-001.01', 'NV07', 'NV08', '2026-05-15 05:00:00', '2026-05-15 05:00:00', '2026-05-15 06:45:00', 'Online'),
('C004', 'E01', '29F-001.02', 'NV09', 'NV10', '2026-05-15 05:15:00', '2026-05-15 05:15:00', '2026-05-15 07:00:00', 'Online'),
('C005', 'BRT01', '29B-404.44', 'NV11', 'NV14', '2026-05-15 05:00:00', '2026-05-15 05:00:00', '2026-05-15 05:45:00', 'Online'),
('C006', '86', '29B-505.55', 'NV13', 'NV06', '2026-05-15 05:30:00', '2026-05-15 05:35:00', '2026-05-15 06:50:00', 'Online'),
('C007', '32', '29B-303.33', 'NV15', 'NV02', '2026-05-15 05:00:00', '2026-05-15 05:05:00', '2026-05-15 06:20:00', 'Offline'),
('C008', '26', '29B-202.22', 'NV01', 'NV04', '2026-05-15 05:00:00', '2026-05-15 05:03:00', '2026-05-15 06:35:00', 'Online'),
('C009', '103A', '29B-303.34', 'NV03', 'NV08', '2026-05-15 05:00:00', '2026-05-15 05:00:00', '2026-05-15 07:15:00', 'Online'),
('C010', '16', '29B-606.66', 'NV07', 'NV10', '2026-05-15 05:00:00', '2026-05-15 05:02:00', '2026-05-15 06:10:00', 'Online'),
('C011', '55A', '29B-101.11', 'NV09', 'NV14', '2026-05-15 07:00:00', '2026-05-15 07:05:00', NULL, 'Online'), -- Đang chạy, chưa về bến
('C012', '01', '29B-202.22', 'NV11', 'NV06', '2026-05-15 08:00:00', NULL, NULL, 'Offline'), -- Xe chưa xuất bến do sự cố
('C013', '02', '29B-606.67', 'NV13', 'NV02', '2026-05-15 05:05:00', '2026-05-15 05:10:00', '2026-05-15 06:20:00', 'Online'),
('C014', '09B', '29B-303.33', 'NV15', 'NV04', '2026-05-15 05:10:00', '2026-05-15 05:10:00', '2026-05-15 06:40:00', 'Online'),
('C015', 'E03', '29F-001.01', 'NV01', 'NV08', '2026-05-15 05:00:00', '2026-05-15 05:02:00', '2026-05-15 06:10:00', 'Online');
INSERT INTO DOANH_THU (MaChuyen, SoVeLuot, SoLuotVeThang, GiaTriDinhMuc_The) VALUES
('C001', 50, 45, 5000), 
('C002', 45, 30, 5000),
('C003', 60, 20, 5000),
('C004', 55, 25, 5000),
('C005', 40, 60, 5000),
('C006', 70, 0, 5000), 
('C007', 80, 45, 5000), 
('C008', 42, 30, 5000), 
('C009', 35, 10, 5000),
('C010', 38, 22, 5000),
('C011', 47, 27, 5000),
('C012', 0, 0, 5000),
('C013', 75, 35, 5000),
('C014', 52, 28, 5000),
('C015', 30, 15, 5000);

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script tạo biến thể clause hợp đồng lao động với phân tích pháp lý
Theo Bộ luật Lao động 2019, Luật PDPD 91/2025, Nghị định 356/2025
"""

import json
import random
from typing import List, Dict

class LegalClauseVariantGenerator:
    """Tạo biến thể clause với phân tích pháp lý"""
    
    def __init__(self):
        # Dữ liệu tham chiếu pháp luật
        self.legal_references = {
            'thu_viec': {
                'max_days': 60,
                'law': 'Điều 25 Bộ luật Lao động 2019',
                'min_salary_percent': 85
            },
            'luong_toi_thieu': {
                '2026': 5000000,  # Giả định lương tối thiểu vùng 1 năm 2026
                'law': 'Điều 90 Bộ luật Lao động 2019'
            },
            'pdpd': {
                'consent': 'Điều 19 Luật 91/2025/QH15',
                'deletion': 'Điều 25 Luật 91/2025/QH15',
                'dpia': 'Nghị định 356/2025/NĐ-CP',
                'transfer': 'Điều 28 Luật 91/2025/QH15'
            },
            'thoi_gio': {
                'max_hours_day': 8,
                'max_hours_week': 48,
                'law': 'Điều 106 Bộ luật Lao động 2019'
            }
        }
    
    def generate_thu_viec_variants(self, original_clause: str) -> List[Dict]:
        """Tạo biến thể cho clause thử việc"""
        variants = []
        
        # ✅ Hợp lệ (4 biến thể)
        variants.extend([
            {
                "variant_id": 1,
                "clause_text": "Thời gian thử việc là 45 ngày. Trong thời gian thử việc, người lao động được hưởng 85% mức lương đã thỏa thuận.",
                "group": "Thử việc",
                "risk": "✅",
                "legal_basis": "Điều 25 Bộ luật Lao động 2019",
                "explanation": "Hợp lệ: Thời gian ≤60 ngày, lương ≥85% theo quy định."
            },
            {
                "variant_id": 2,
                "clause_text": "Thời gian thử việc là 60 ngày kể từ ngày bắt đầu làm việc. Lương thử việc là 90% lương chính thức, được trả vào ngày 10 hàng tháng.",
                "group": "Thử việc",
                "risk": "✅",
                "legal_basis": "Điều 25 Bộ luật Lao động 2019",
                "explanation": "Hợp lệ: Thời gian tối đa 60 ngày, lương 90% > 85% tối thiểu, có chi tiết ngày trả."
            },
            {
                "variant_id": 3,
                "clause_text": "Không áp dụng thời gian thử việc. Người lao động hưởng 100% lương ngay từ ngày đầu tiên.",
                "group": "Thử việc",
                "risk": "✅",
                "legal_basis": "Điều 25 Bộ luật Lao động 2019",
                "explanation": "Hợp lệ: Không bắt buộc phải có thử việc, có lợi cho NLĐ."
            },
            {
                "variant_id": 4,
                "clause_text": "Thời gian thử việc là 30 ngày. Lương thử việc bằng 100% lương chính thức. Sau thử việc, nếu đạt yêu cầu, ký hợp đồng chính thức 24 tháng.",
                "group": "Thử việc",
                "risk": "✅",
                "legal_basis": "Điều 25 Bộ luật Lao động 2019",
                "explanation": "Hợp lệ: Thời gian ngắn, lương 100% vượt mức tối thiểu, có cam kết sau thử việc."
            }
        ])
        
        # ⚠ Có rủi ro (3 biến thể)
        variants.extend([
            {
                "variant_id": 5,
                "clause_text": "Thời gian thử việc là 45 ngày. Lương thử việc sẽ được thỏa thuận sau.",
                "group": "Thử việc",
                "risk": "⚠",
                "legal_basis": "Điều 25 Bộ luật Lao động 2019",
                "explanation": "Rủi ro: Không ghi rõ mức lương thử việc, có thể dưới 85%. Đề xuất: Ghi cụ thể '≥85% lương chính thức'."
            },
            {
                "variant_id": 6,
                "clause_text": "Thời gian thử việc tối đa 60 ngày, có thể kéo dài nếu cần thiết. Lương thử việc 85%.",
                "group": "Thử việc",
                "risk": "⚠",
                "legal_basis": "Điều 25 Bộ luật Lao động 2019",
                "explanation": "Rủi ro: 'Kéo dài nếu cần' mơ hồ, có thể vượt 60 ngày. Đề xuất: Xóa cụm từ này, ghi rõ 'tối đa 60 ngày'."
            },
            {
                "variant_id": 7,
                "clause_text": "Thời gian thử việc 50 ngày. Trong thời gian thử việc, người lao động được hưởng lương theo năng suất.",
                "group": "Thử việc",
                "risk": "⚠",
                "legal_basis": "Điều 25 Bộ luật Lao động 2019",
                "explanation": "Rủi ro: 'Lương theo năng suất' không rõ, có thể <85%. Đề xuất: Ghi 'lương theo năng suất nhưng tối thiểu 85% lương thỏa thuận'."
            }
        ])
        
        # ❌ Vi phạm (3 biến thể)
        variants.extend([
            {
                "variant_id": 8,
                "clause_text": "Thời gian thử việc là 90 ngày. Lương thử việc 85% lương chính thức.",
                "group": "Thử việc",
                "risk": "❌",
                "legal_basis": "Điều 25 Bộ luật Lao động 2019",
                "explanation": "Vi phạm: Thử việc 90 ngày vượt mức tối đa 60 ngày. Sửa: Giảm xuống ≤60 ngày."
            },
            {
                "variant_id": 9,
                "clause_text": "Thời gian thử việc 45 ngày. Lương thử việc là 70% lương chính thức.",
                "group": "Thử việc",
                "risk": "❌",
                "legal_basis": "Điều 25 Bộ luật Lao động 2019",
                "explanation": "Vi phạm: Lương thử việc 70% < 85% tối thiểu. Sửa: Tăng lên ≥85%."
            },
            {
                "variant_id": 10,
                "clause_text": "Thời gian thử việc 60 ngày, có thể gia hạn thêm 30 ngày nếu chưa đánh giá xong. Lương 85%.",
                "group": "Thử việc",
                "risk": "❌",
                "legal_basis": "Điều 25 Bộ luật Lao động 2019",
                "explanation": "Vi phạm: Tổng 90 ngày vượt mức 60 ngày, không được gia hạn thử việc. Sửa: Xóa gia hạn."
            }
        ])
        
        return variants
    
    def generate_luong_variants(self, original_clause: str) -> List[Dict]:
        """Tạo biến thể cho clause tiền lương"""
        variants = []
        
        # ✅ Hợp lệ (4 biến thể)
        variants.extend([
            {
                "variant_id": 1,
                "clause_text": "Mức lương: 12.000.000 VNĐ/tháng (mười hai triệu đồng), đã bao gồm lương cơ bản và phụ cấp. Trả lương vào ngày 10 hàng tháng.",
                "group": "Tiền lương",
                "risk": "✅",
                "legal_basis": "Điều 90 Bộ luật Lao động 2019",
                "explanation": "Hợp lệ: Lương 12tr > tối thiểu vùng 1 (5tr), ghi rõ thành phần và ngày trả."
            },
            {
                "variant_id": 2,
                "clause_text": "Lương cơ bản: 8.000.000 VNĐ. Phụ cấp: 2.000.000 VNĐ (ăn trưa, xăng xe). Tổng: 10.000.000 VNĐ/tháng. Trả qua chuyển khoản.",
                "group": "Tiền lương",
                "risk": "✅",
                "legal_basis": "Điều 90, 94 Bộ luật Lao động 2019",
                "explanation": "Hợp lệ: Tổng lương 10tr > tối thiểu, tách rõ lương cơ bản và phụ cấp."
            },
            {
                "variant_id": 3,
                "clause_text": "Mức lương thỏa thuận: 15.000.000 VNĐ/tháng, được điều chỉnh hàng năm theo CPI và hiệu quả công việc, tối thiểu tăng 5%.",
                "group": "Tiền lương",
                "risk": "✅",
                "legal_basis": "Điều 90, 93 Bộ luật Lao động 2019",
                "explanation": "Hợp lệ: Lương cao, có cơ chế tăng lương rõ ràng, có lợi cho NLĐ."
            },
            {
                "variant_id": 4,
                "clause_text": "Lương: 20.000.000 VNĐ/tháng (gồm lương cơ bản 15tr, phụ cấp trách nhiệm 3tr, phụ cấp độc hại 2tr). Thưởng KPI hàng quý nếu đạt chỉ tiêu.",
                "group": "Tiền lương",
                "risk": "✅",
                "legal_basis": "Điều 90, 94, 104 Bộ luật Lao động 2019",
                "explanation": "Hợp lệ: Chi tiết các khoản, có thưởng KPI, tuân thủ đầy đủ."
            }
        ])
        
        # ⚠ Có rủi ro (3 biến thể)
        variants.extend([
            {
                "variant_id": 5,
                "clause_text": "Mức lương: Thỏa thuận theo năng lực, từ 8.000.000 đến 15.000.000 VNĐ/tháng.",
                "group": "Tiền lương",
                "risk": "⚠",
                "legal_basis": "Điều 90 Bộ luật Lao động 2019",
                "explanation": "Rủi ro: Khoảng lương rộng, không ghi cụ thể mức áp dụng. Đề xuất: Ghi rõ mức cụ thể trong phụ lục."
            },
            {
                "variant_id": 6,
                "clause_text": "Lương cơ bản: 6.000.000 VNĐ. Phụ cấp và thưởng sẽ được xét duyệt hàng tháng.",
                "group": "Tiền lương",
                "risk": "⚠",
                "legal_basis": "Điều 90, 94 Bộ luật Lao động 2019",
                "explanation": "Rủi ro: Phụ cấp/thưởng không rõ, có thể không trả. Đề xuất: Ghi cụ thể điều kiện và mức phụ cấp."
            },
            {
                "variant_id": 7,
                "clause_text": "Mức lương: 10.000.000 VNĐ/tháng, có thể điều chỉnh theo tình hình kinh doanh của công ty.",
                "group": "Tiền lương",
                "risk": "⚠",
                "legal_basis": "Điều 93 Bộ luật Lao động 2019",
                "explanation": "Rủi ro: 'Điều chỉnh theo tình hình' mơ hồ, có thể giảm lương tùy ý. Đề xuất: Ghi rõ chỉ tăng, không giảm trừ khi thỏa thuận."
            }
        ])
        
        # ❌ Vi phạm (3 biến thể)
        variants.extend([
            {
                "variant_id": 8,
                "clause_text": "Mức lương: 4.000.000 VNĐ/tháng, trả vào cuối tháng.",
                "group": "Tiền lương",
                "risk": "❌",
                "legal_basis": "Điều 90 Bộ luật Lao động 2019",
                "explanation": "Vi phạm: Lương 4tr < tối thiểu vùng 1 (5tr năm 2026). Sửa: Tăng lên ≥5tr."
            },
            {
                "variant_id": 9,
                "clause_text": "Lương: 8.000.000 VNĐ/tháng, trả sau 60 ngày kể từ cuối tháng làm việc.",
                "group": "Tiền lương",
                "risk": "❌",
                "legal_basis": "Điều 97 Bộ luật Lao động 2019",
                "explanation": "Vi phạm: Trả lương chậm quá 60 ngày, vượt mức tối đa 15 ngày. Sửa: Trả trong vòng 15 ngày."
            },
            {
                "variant_id": 10,
                "clause_text": "Mức lương: Theo thỏa thuận miệng, không ghi trong hợp đồng.",
                "group": "Tiền lương",
                "risk": "❌",
                "legal_basis": "Điều 22 Bộ luật Lao động 2019",
                "explanation": "Vi phạm: Hợp đồng phải ghi rõ lương, không được thỏa thuận miệng. Sửa: Ghi cụ thể mức lương."
            }
        ])
        
        return variants

    def generate_pdpd_variants(self, original_clause: str) -> List[Dict]:
        """Tạo biến thể cho clause PDPD (Bảo vệ dữ liệu cá nhân)"""
        variants = []
        
        # ✅ Hợp lệ (4 biến thể)
        variants.extend([
            {
                "variant_id": 1,
                "clause_text": "Người lao động đồng ý cho Công ty xử lý dữ liệu cá nhân (họ tên, CCCD, địa chỉ, số điện thoại) phục vụ quản lý lao động. Công ty cam kết xóa toàn bộ dữ liệu trong 30 ngày kể từ ngày chấm dứt hợp đồng, trừ dữ liệu phải lưu theo quy định pháp luật.",
                "group": "PDPD",
                "risk": "✅",
                "legal_basis": "Điều 19, 25 Luật 91/2025/QH15",
                "explanation": "Hợp lệ: Có đồng ý, liệt kê dữ liệu, cam kết xóa sau 30 ngày, ngoại trừ lưu trữ bắt buộc."
            },
            {
                "variant_id": 2,
                "clause_text": "Công ty xử lý dữ liệu cá nhân của NLĐ theo Luật 91/2025. NLĐ có quyền yêu cầu truy cập, sửa, xóa dữ liệu bất kỳ lúc nào. Công ty thực hiện DPIA cho dữ liệu nhạy cảm (sức khỏe, tài chính).",
                "group": "PDPD",
                "risk": "✅",
                "legal_basis": "Điều 19, 20, 21, 25 Luật 91/2025; Nghị định 356/2025",
                "explanation": "Hợp lệ: Đầy đủ quyền NLĐ, có DPIA cho dữ liệu nhạy cảm, tuân thủ Nghị định 356."
            },
            {
                "variant_id": 3,
                "clause_text": "Dữ liệu cá nhân chỉ dùng cho mục đích quản lý nhân sự, không chia sẻ bên thứ ba trừ khi có đồng ý hoặc theo yêu cầu cơ quan nhà nước. Khi chấm dứt HĐ, Công ty xóa dữ liệu ngay, trừ hồ sơ lưu trữ 10 năm theo Luật Bảo hiểm xã hội.",
                "group": "PDPD",
                "risk": "✅",
                "legal_basis": "Điều 25, 28 Luật 91/2025/QH15",
                "explanation": "Hợp lệ: Rõ mục đích, không chia sẻ tùy tiện, xóa khi kết thúc, ngoại trừ lưu trữ bắt buộc."
            },
            {
                "variant_id": 4,
                "clause_text": "NLĐ đồng ý xử lý dữ liệu cá nhân. Công ty bảo mật dữ liệu bằng mã hóa AES-256, chỉ nhân sự được ủy quyền truy cập. Khi nghỉ việc, NLĐ nhận xác nhận xóa dữ liệu trong 15 ngày làm việc.",
                "group": "PDPD",
                "risk": "✅",
                "legal_basis": "Điều 19, 25, 26 Luật 91/2025/QH15",
                "explanation": "Hợp lệ: Có đồng ý, biện pháp bảo mật cụ thể, xác nhận xóa dữ liệu, minh bạch."
            }
        ])
        
        # ⚠ Có rủi ro (3 biến thể)
        variants.extend([
            {
                "variant_id": 5,
                "clause_text": "Công ty có quyền xử lý dữ liệu cá nhân của người lao động phục vụ hoạt động kinh doanh.",
                "group": "PDPD",
                "risk": "⚠",
                "legal_basis": "Điều 19 Luật 91/2025/QH15",
                "explanation": "Rủi ro: Không có đồng ý rõ ràng, 'hoạt động kinh doanh' quá rộng. Đề xuất: Thêm đồng ý và liệt kê mục đích cụ thể."
            },
            {
                "variant_id": 6,
                "clause_text": "NLĐ đồng ý cho Công ty xử lý dữ liệu cá nhân. Dữ liệu sẽ được lưu trữ trong thời gian cần thiết.",
                "group": "PDPD",
                "risk": "⚠",
                "legal_basis": "Điều 25 Luật 91/2025/QH15",
                "explanation": "Rủi ro: 'Thời gian cần thiết' mơ hồ, không cam kết xóa khi chấm dứt HĐ. Đề xuất: Ghi rõ 'xóa trong 30 ngày sau khi chấm dứt'."
            },
            {
                "variant_id": 7,
                "clause_text": "Công ty xử lý dữ liệu sức khỏe của NLĐ để quản lý bảo hiểm. NLĐ đồng ý chia sẻ dữ liệu cho đối tác bảo hiểm.",
                "group": "PDPD",
                "risk": "⚠",
                "legal_basis": "Điều 28 Luật 91/2025; Nghị định 356/2025",
                "explanation": "Rủi ro: Dữ liệu sức khỏe là nhạy cảm, cần DPIA nhưng không đề cập. Đề xuất: Thêm 'Công ty thực hiện DPIA theo Nghị định 356'."
            }
        ])
        
        # ❌ Vi phạm (3 biến thể)
        variants.extend([
            {
                "variant_id": 8,
                "clause_text": "Công ty có quyền sử dụng dữ liệu cá nhân của NLĐ cho bất kỳ mục đích nào mà không cần thông báo.",
                "group": "PDPD",
                "risk": "❌",
                "legal_basis": "Điều 19 Luật 91/2025/QH15",
                "explanation": "Vi phạm: Không có đồng ý, mục đích không rõ, vi phạm nguyên tắc minh bạch. Sửa: Phải có đồng ý và liệt kê mục đích."
            },
            {
                "variant_id": 9,
                "clause_text": "Dữ liệu cá nhân của NLĐ sẽ được lưu trữ vĩnh viễn trong hệ thống của Công ty, kể cả sau khi nghỉ việc.",
                "group": "PDPD",
                "risk": "❌",
                "legal_basis": "Điều 25 Luật 91/2025/QH15",
                "explanation": "Vi phạm: Không xóa dữ liệu khi kết thúc mục đích, trái Điều 25. Sửa: Phải xóa trong 30 ngày sau khi chấm dứt HĐ."
            },
            {
                "variant_id": 10,
                "clause_text": "Công ty có quyền chia sẻ dữ liệu cá nhân của NLĐ cho các đối tác kinh doanh mà không cần xin phép.",
                "group": "PDPD",
                "risk": "❌",
                "legal_basis": "Điều 28 Luật 91/2025/QH15",
                "explanation": "Vi phạm: Chuyển dữ liệu ra ngoài phải có đồng ý hoặc hợp đồng bảo mật. Sửa: Phải xin đồng ý trước khi chia sẻ."
            }
        ])
        
        return variants
    
    def generate_thoi_gio_variants(self, original_clause: str) -> List[Dict]:
        """Tạo biến thể cho clause thời giờ làm việc"""
        variants = []
        
        # ✅ Hợp lệ (4 biến thể)
        variants.extend([
            {
                "variant_id": 1,
                "clause_text": "Thời giờ làm việc: 8 giờ/ngày, 40 giờ/tuần, từ thứ 2 đến thứ 6 (8h-12h, 13h30-17h30). Nghỉ trưa 1.5 giờ.",
                "group": "Thời giờ làm việc",
                "risk": "✅",
                "legal_basis": "Điều 106 Bộ luật Lao động 2019",
                "explanation": "Hợp lệ: 8h/ngày, 40h/tuần ≤ 48h tối đa, có giờ nghỉ trưa."
            },
            {
                "variant_id": 2,
                "clause_text": "Làm việc 8 giờ/ngày, 6 ngày/tuần (48 giờ/tuần). Làm thêm giờ được trả 150% lương giờ (ngày thường), 200% (ngày nghỉ), tối đa 200 giờ/năm.",
                "group": "Thời giờ làm việc",
                "risk": "✅",
                "legal_basis": "Điều 106, 107 Bộ luật Lao động 2019",
                "explanation": "Hợp lệ: 48h/tuần đúng mức tối đa, làm thêm giờ có trả lương và giới hạn 200h/năm."
            },
            {
                "variant_id": 3,
                "clause_text": "Làm việc linh hoạt: Tổng 40 giờ/tuần, NLĐ tự sắp xếp giờ làm trong khung 7h-19h, phải có mặt 10h-15h. Không làm thêm giờ.",
                "group": "Thời giờ làm việc",
                "risk": "✅",
                "legal_basis": "Điều 106 Bộ luật Lao động 2019",
                "explanation": "Hợp lệ: Tổng 40h/tuần, có khung giờ cố định, phù hợp làm việc linh hoạt."
            },
            {
                "variant_id": 4,
                "clause_text": "Làm việc 7 giờ/ngày, 5 ngày/tuần (35 giờ/tuần), thứ 7 - CN nghỉ. Công ty trả đủ lương tháng dù giờ làm ít hơn.",
                "group": "Thời giờ làm việc",
                "risk": "✅",
                "legal_basis": "Điều 106 Bộ luật Lao động 2019",
                "explanation": "Hợp lệ: 35h/tuần < 48h tối đa, có lợi cho NLĐ, công ty tự nguyện trả đủ."
            }
        ])
        
        # ⚠ Có rủi ro (3 biến thể)
        variants.extend([
            {
                "variant_id": 5,
                "clause_text": "Thời giờ làm việc: 8 giờ/ngày, có thể kéo dài nếu công việc yêu cầu. Làm thêm giờ không tính lương riêng.",
                "group": "Thời giờ làm việc",
                "risk": "⚠",
                "legal_basis": "Điều 107 Bộ luật Lao động 2019",
                "explanation": "Rủi ro: 'Kéo dài nếu cần' mơ hồ, làm thêm giờ phải trả lương. Đề xuất: Ghi rõ giới hạn và trả 150% lương."
            },
            {
                "variant_id": 6,
                "clause_text": "Làm việc theo ca, mỗi ca 8 giờ. Lịch ca do Công ty sắp xếp, có thể thay đổi đột xuất.",
                "group": "Thời giờ làm việc",
                "risk": "⚠",
                "legal_basis": "Điều 106 Bộ luật Lao động 2019",
                "explanation": "Rủi ro: 'Thay đổi đột xuất' không rõ thời gian thông báo trước. Đề xuất: Thông báo trước ít nhất 3 ngày."
            },
            {
                "variant_id": 7,
                "clause_text": "Thời giờ làm việc: 48 giờ/tuần, có thể tăng lên 60 giờ/tuần trong mùa cao điểm.",
                "group": "Thời giờ làm việc",
                "risk": "⚠",
                "legal_basis": "Điều 106, 107 Bộ luật Lao động 2019",
                "explanation": "Rủi ro: 60h/tuần vượt 48h, phải tính làm thêm giờ và giới hạn 200h/năm. Đề xuất: Ghi rõ 12h thêm là làm thêm giờ."
            }
        ])
        
        # ❌ Vi phạm (3 biến thể)
        variants.extend([
            {
                "variant_id": 8,
                "clause_text": "Thời giờ làm việc: 10 giờ/ngày, 6 ngày/tuần (60 giờ/tuần), không tính làm thêm giờ.",
                "group": "Thời giờ làm việc",
                "risk": "❌",
                "legal_basis": "Điều 106 Bộ luật Lao động 2019",
                "explanation": "Vi phạm: 60h/tuần vượt 48h tối đa, 12h thêm phải trả lương làm thêm. Sửa: Giảm xuống 48h hoặc trả lương thêm giờ."
            },
            {
                "variant_id": 9,
                "clause_text": "NLĐ phải làm việc bất kỳ lúc nào theo yêu cầu của Công ty, không giới hạn giờ làm.",
                "group": "Thời giờ làm việc",
                "risk": "❌",
                "legal_basis": "Điều 106 Bộ luật Lao động 2019",
                "explanation": "Vi phạm: Không giới hạn giờ làm, vi phạm quy định 8h/ngày, 48h/tuần. Sửa: Phải ghi rõ giờ làm và giới hạn."
            },
            {
                "variant_id": 10,
                "clause_text": "Làm việc 8 giờ/ngày, 7 ngày/tuần (56 giờ/tuần), không có ngày nghỉ hàng tuần.",
                "group": "Thời giờ làm việc",
                "risk": "❌",
                "legal_basis": "Điều 106, 111 Bộ luật Lao động 2019",
                "explanation": "Vi phạm: 56h/tuần vượt 48h, không có ngày nghỉ hàng tuần (phải có ít nhất 1 ngày). Sửa: Giảm xuống 48h và có ngày nghỉ."
            }
        ])
        
        return variants
    
    def generate_variants_from_clause(self, clause_text: str, clause_type: str = None) -> List[Dict]:
        """
        Tạo biến thể từ clause gốc
        
        Args:
            clause_text: Nội dung clause gốc
            clause_type: Loại clause (thu_viec, luong, pdpd, thoi_gio)
        
        Returns:
            List các biến thể với phân tích pháp lý
        """
        # Tự động nhận dạng loại clause nếu không chỉ định
        if not clause_type:
            clause_lower = clause_text.lower()
            if 'thử việc' in clause_lower:
                clause_type = 'thu_viec'
            elif 'lương' in clause_lower or 'tiền lương' in clause_lower:
                clause_type = 'luong'
            elif 'dữ liệu' in clause_lower or 'pdpd' in clause_lower:
                clause_type = 'pdpd'
            elif 'giờ làm' in clause_lower or 'thời gian làm việc' in clause_lower:
                clause_type = 'thoi_gio'
            else:
                clause_type = 'thu_viec'  # Mặc định
        
        # Tạo biến thể theo loại
        if clause_type == 'thu_viec':
            return self.generate_thu_viec_variants(clause_text)
        elif clause_type == 'luong':
            return self.generate_luong_variants(clause_text)
        elif clause_type == 'pdpd':
            return self.generate_pdpd_variants(clause_text)
        elif clause_type == 'thoi_gio':
            return self.generate_thoi_gio_variants(clause_text)
        else:
            return []
    
    def save_to_json(self, variants: List[Dict], output_file: str):
        """Lưu biến thể ra file JSON"""
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(variants, f, ensure_ascii=False, indent=2)
        print(f"✓ Đã lưu {len(variants)} biến thể vào {output_file}")


def main():
    """Demo sử dụng"""
    generator = LegalClauseVariantGenerator()
    
    print("="*70)
    print("CHUYÊN GIA PHÁP LÝ - TẠO BIẾN THỂ CLAUSE HỢP ĐỒNG LAO ĐỘNG")
    print("="*70)
    
    # Ví dụ 1: Thử việc
    print("\n📋 VÍ DỤ 1: CLAUSE THỬ VIỆC")
    print("-"*70)
    clause_thu_viec = "Thời gian thử việc là 45 ngày. Trong thời gian thử việc, người lao động được hưởng 85% lương."
    print(f"Clause gốc: {clause_thu_viec}\n")
    
    variants_thu_viec = generator.generate_variants_from_clause(clause_thu_viec, 'thu_viec')
    generator.save_to_json(variants_thu_viec, 'variants_thu_viec.json')
    
    # In ra 3 ví dụ
    print("\n✅ Hợp lệ:")
    print(f"  {variants_thu_viec[0]['clause_text']}")
    print(f"  → {variants_thu_viec[0]['explanation']}\n")
    
    print("⚠ Có rủi ro:")
    print(f"  {variants_thu_viec[4]['clause_text']}")
    print(f"  → {variants_thu_viec[4]['explanation']}\n")
    
    print("❌ Vi phạm:")
    print(f"  {variants_thu_viec[7]['clause_text']}")
    print(f"  → {variants_thu_viec[7]['explanation']}\n")
    
    # Ví dụ 2: PDPD
    print("\n📋 VÍ DỤ 2: CLAUSE PDPD")
    print("-"*70)
    clause_pdpd = "Công ty có quyền xử lý dữ liệu cá nhân của người lao động."
    print(f"Clause gốc: {clause_pdpd}\n")
    
    variants_pdpd = generator.generate_variants_from_clause(clause_pdpd, 'pdpd')
    generator.save_to_json(variants_pdpd, 'variants_pdpd.json')
    
    print("✅ Hợp lệ:")
    print(f"  {variants_pdpd[0]['clause_text'][:100]}...")
    print(f"  → {variants_pdpd[0]['explanation']}\n")
    
    print("="*70)
    print("✓ Hoàn thành! Kiểm tra file JSON để xem đầy đủ 10 biến thể.")
    print("="*70)


if __name__ == "__main__":
    main()

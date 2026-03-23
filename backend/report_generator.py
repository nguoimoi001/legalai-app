"""
Report Generator Service
Generates PDF and Excel reports for contract analysis results.
"""

import io
import os
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path

# PDF generation
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image as RLImage
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Excel generation
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, PieChart, Reference

# Database models
from sqlalchemy.orm import Session
from models import Contract, Clause, User


class ReportGenerator:
    """Generate PDF and Excel reports for contract analysis."""
    
    # Risk level colors
    RISK_COLORS = {
        "low": colors.HexColor("#4CAF50"),      # Green
        "medium": colors.HexColor("#FF9800"),   # Orange
        "high": colors.HexColor("#F44336"),     # Red
    }
    
    RISK_LABELS = {
        "low": "Thấp",
        "medium": "Trung bình",
        "high": "Cao",
    }
    
    def __init__(self):
        """Initialize report generator."""
        pass
    
    # ==================== PDF GENERATION ====================
    
    def generate_pdf(self, contract: Contract, clauses: List[Clause], 
                     user: Optional[User] = None) -> bytes:
        """
        Generate PDF report for contract analysis.
        
        Args:
            contract: Contract object
            clauses: List of analyzed clauses
            user: User who requested the report (optional)
            
        Returns:
            PDF file as bytes
        """
        buffer = io.BytesIO()
        
        # Create PDF document
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18,
        )
        
        # Container for PDF elements
        story = []
        
        # Styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor("#1976D2"),
            spaceAfter=30,
            alignment=TA_CENTER,
        )
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor("#1976D2"),
            spaceAfter=12,
        )
        normal_style = styles['Normal']
        
        # Title
        story.append(Paragraph("BÁO CÁO PHÂN TÍCH HỢP ĐỒNG LAO ĐỘNG", title_style))
        story.append(Spacer(1, 0.2*inch))
        
        # Contract info
        story.append(Paragraph("THÔNG TIN HỢP ĐỒNG", heading_style))
        contract_info = [
            ["Tên file:", contract.file_name],
            ["Ngày upload:", contract.uploaded_at.strftime("%d/%m/%Y %H:%M") if contract.uploaded_at else "N/A"],
            ["Ngày phân tích:", contract.processing_completed_at.strftime("%d/%m/%Y %H:%M") if contract.processing_completed_at else "N/A"],
            ["Trạng thái:", self._get_status_label(contract.status)],
            ["Tổng số điều khoản:", str(contract.total_clauses or 0)],
        ]
        
        if user:
            contract_info.insert(0, ["Người yêu cầu:", user.full_name or user.email])
        
        info_table = Table(contract_info, colWidths=[2*inch, 4*inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor("#E3F2FD")),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ]))
        story.append(info_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Risk summary
        story.append(Paragraph("TỔNG QUAN RỦI RO", heading_style))
        
        risk_data = [
            ["Mức độ rủi ro", "Số lượng", "Tỷ lệ"],
            [
                "Cao",
                str(contract.risk_high_count or 0),
                f"{self._calc_percentage(contract.risk_high_count, contract.total_clauses)}%"
            ],
            [
                "Trung bình",
                str(contract.risk_medium_count or 0),
                f"{self._calc_percentage(contract.risk_medium_count, contract.total_clauses)}%"
            ],
            [
                "Thấp",
                str(contract.risk_low_count or 0),
                f"{self._calc_percentage(contract.risk_low_count, contract.total_clauses)}%"
            ],
        ]
        
        risk_table = Table(risk_data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
        risk_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1976D2")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor("#FFEBEE")),
            ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor("#FFF3E0")),
            ('BACKGROUND', (0, 3), (-1, 3), colors.HexColor("#E8F5E9")),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ]))
        story.append(risk_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Overall risk score
        overall_score = contract.overall_risk_score or 0
        score_text = f"<b>Điểm rủi ro tổng thể:</b> {overall_score:.2f}/1.0"
        story.append(Paragraph(score_text, normal_style))
        story.append(Spacer(1, 0.3*inch))
        
        # Page break before clauses
        story.append(PageBreak())
        
        # Clause analysis
        story.append(Paragraph("CHI TIẾT PHÂN TÍCH ĐIỀU KHOẢN", heading_style))
        story.append(Spacer(1, 0.2*inch))
        
        # Sort clauses by risk level (high first)
        sorted_clauses = sorted(
            clauses,
            key=lambda c: (
                0 if c.risk_level == "high" else 1 if c.risk_level == "medium" else 2,
                c.clause_number
            )
        )
        
        for clause in sorted_clauses:
            self._add_clause_to_story(story, clause, styles)
            story.append(Spacer(1, 0.2*inch))
        
        # Footer
        story.append(Spacer(1, 0.5*inch))
        footer_text = f"<i>Báo cáo được tạo tự động bởi LegalAI vào {datetime.now().strftime('%d/%m/%Y %H:%M')}</i>"
        story.append(Paragraph(footer_text, ParagraphStyle(
            'Footer',
            parent=normal_style,
            fontSize=8,
            textColor=colors.grey,
            alignment=TA_CENTER,
        )))
        
        # Build PDF
        doc.build(story)
        
        # Get PDF bytes
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        return pdf_bytes
    
    def _add_clause_to_story(self, story: List, clause: Clause, styles):
        """Add a clause analysis to PDF story."""
        # Clause header
        risk_color = self.RISK_COLORS.get(clause.risk_level, colors.grey)
        risk_label = self.RISK_LABELS.get(clause.risk_level, clause.risk_level)
        
        header_text = f"<b>Điều khoản #{clause.clause_number}</b> - Rủi ro: <font color='{risk_color.hexval()}'><b>{risk_label}</b></font>"
        story.append(Paragraph(header_text, styles['Heading3']))
        story.append(Spacer(1, 0.1*inch))
        
        # Clause text
        clause_text = f"<i>{clause.clause_content[:500]}{'...' if len(clause.clause_content) > 500 else ''}</i>"
        story.append(Paragraph(clause_text, styles['Normal']))
        story.append(Spacer(1, 0.1*inch))
        
        # Analysis details
        details = [
            ["Danh mục:", clause.category or "N/A"],
            ["Điểm rủi ro:", f"{clause.risk_score:.2f}/1.0"],
        ]
        
        details_table = Table(details, colWidths=[1.5*inch, 4.5*inch])
        details_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
        ]))
        story.append(details_table)
        story.append(Spacer(1, 0.1*inch))
        
        # Explanation
        if clause.explanation:
            story.append(Paragraph("<b>Giải thích:</b>", styles['Normal']))
            story.append(Paragraph(clause.explanation, styles['Normal']))
            story.append(Spacer(1, 0.1*inch))
        
        # Legal references
        if clause.legal_references:
            refs_text = ", ".join(clause.legal_references) if isinstance(clause.legal_references, list) else clause.legal_references
            story.append(Paragraph(f"<b>Tham chiếu pháp lý:</b> {refs_text}", styles['Normal']))
        
        # Separator
        story.append(Spacer(1, 0.05*inch))
        story.append(Paragraph("<hr/>", styles['Normal']))
    
    # ==================== EXCEL GENERATION ====================
    
    def generate_excel(self, contract: Contract, clauses: List[Clause],
                      user: Optional[User] = None) -> bytes:
        """
        Generate Excel report for contract analysis.
        
        Args:
            contract: Contract object
            clauses: List of analyzed clauses
            user: User who requested the report (optional)
            
        Returns:
            Excel file as bytes
        """
        wb = Workbook()
        
        # Remove default sheet
        wb.remove(wb.active)
        
        # Sheet 1: Summary
        self._create_summary_sheet(wb, contract, user)
        
        # Sheet 2: Clause Details
        self._create_clauses_sheet(wb, clauses)
        
        # Sheet 3: Risk Analysis
        self._create_risk_analysis_sheet(wb, contract, clauses)
        
        # Save to bytes
        buffer = io.BytesIO()
        wb.save(buffer)
        excel_bytes = buffer.getvalue()
        buffer.close()
        
        return excel_bytes
    
    def _create_summary_sheet(self, wb: Workbook, contract: Contract, user: Optional[User]):
        """Create summary sheet in Excel."""
        ws = wb.create_sheet("Tổng quan")
        
        # Title
        ws['A1'] = "BÁO CÁO PHÂN TÍCH HỢP ĐỒNG LAO ĐỘNG"
        ws['A1'].font = Font(size=16, bold=True, color="1976D2")
        ws.merge_cells('A1:D1')
        
        # Contract info
        row = 3
        info_data = [
            ("Tên file:", contract.file_name),
            ("Ngày upload:", contract.uploaded_at.strftime("%d/%m/%Y %H:%M") if contract.uploaded_at else "N/A"),
            ("Ngày phân tích:", contract.processing_completed_at.strftime("%d/%m/%Y %H:%M") if contract.processing_completed_at else "N/A"),
            ("Trạng thái:", self._get_status_label(contract.status)),
            ("Tổng số điều khoản:", contract.total_clauses or 0),
        ]
        
        if user:
            info_data.insert(0, ("Người yêu cầu:", user.full_name or user.email))
        
        for label, value in info_data:
            ws[f'A{row}'] = label
            ws[f'A{row}'].font = Font(bold=True)
            ws[f'B{row}'] = value
            row += 1
        
        # Risk summary
        row += 2
        ws[f'A{row}'] = "TỔNG QUAN RỦI RO"
        ws[f'A{row}'].font = Font(size=14, bold=True, color="1976D2")
        ws.merge_cells(f'A{row}:D{row}')
        
        row += 1
        headers = ["Mức độ rủi ro", "Số lượng", "Tỷ lệ"]
        for col, header in enumerate(headers, start=1):
            cell = ws.cell(row=row, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="1976D2", end_color="1976D2", fill_type="solid")
            cell.font = Font(bold=True, color="FFFFFF")
        
        row += 1
        risk_data = [
            ("Cao", contract.risk_high_count or 0, self._calc_percentage(contract.risk_high_count, contract.total_clauses)),
            ("Trung bình", contract.risk_medium_count or 0, self._calc_percentage(contract.risk_medium_count, contract.total_clauses)),
            ("Thấp", contract.risk_low_count or 0, self._calc_percentage(contract.risk_low_count, contract.total_clauses)),
        ]
        
        for risk_label, count, percentage in risk_data:
            ws.cell(row=row, column=1, value=risk_label)
            ws.cell(row=row, column=2, value=count)
            ws.cell(row=row, column=3, value=f"{percentage}%")
            row += 1
        
        # Overall score
        row += 1
        ws[f'A{row}'] = "Điểm rủi ro tổng thể:"
        ws[f'A{row}'].font = Font(bold=True)
        ws[f'B{row}'] = f"{contract.overall_risk_score or 0:.2f}/1.0"
        
        # Auto-size columns
        for col in range(1, 5):
            ws.column_dimensions[get_column_letter(col)].width = 20
    
    def _create_clauses_sheet(self, wb: Workbook, clauses: List[Clause]):
        """Create clauses detail sheet in Excel."""
        ws = wb.create_sheet("Chi tiết điều khoản")
        
        # Headers
        headers = ["STT", "Điều khoản", "Danh mục", "Rủi ro", "Điểm", "Giải thích", "Tham chiếu pháp lý"]
        for col, header in enumerate(headers, start=1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="1976D2", end_color="1976D2", fill_type="solid")
            cell.font = Font(bold=True, color="FFFFFF")
        
        # Data
        sorted_clauses = sorted(
            clauses,
            key=lambda c: (
                0 if c.risk_level == "high" else 1 if c.risk_level == "medium" else 2,
                c.clause_number
            )
        )
        
        for row, clause in enumerate(sorted_clauses, start=2):
            ws.cell(row=row, column=1, value=clause.clause_number)
            ws.cell(row=row, column=2, value=clause.clause_content[:200] + "..." if len(clause.clause_content) > 200 else clause.clause_content)
            ws.cell(row=row, column=3, value=clause.category or "N/A")
            ws.cell(row=row, column=4, value=self.RISK_LABELS.get(clause.risk_level, clause.risk_level))
            ws.cell(row=row, column=5, value=f"{clause.risk_score:.2f}")
            ws.cell(row=row, column=6, value=clause.explanation or "")
            
            refs = clause.legal_references
            refs_text = ", ".join(refs) if isinstance(refs, list) else (refs or "")
            ws.cell(row=row, column=7, value=refs_text)
            
            # Color code by risk
            risk_colors = {
                "high": "FFEBEE",
                "medium": "FFF3E0",
                "low": "E8F5E9",
            }
            fill_color = risk_colors.get(clause.risk_level, "FFFFFF")
            for col in range(1, 8):
                ws.cell(row=row, column=col).fill = PatternFill(
                    start_color=fill_color, end_color=fill_color, fill_type="solid"
                )
        
        # Auto-size columns
        ws.column_dimensions['A'].width = 8
        ws.column_dimensions['B'].width = 40
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 12
        ws.column_dimensions['E'].width = 10
        ws.column_dimensions['F'].width = 50
        ws.column_dimensions['G'].width = 30
    
    def _create_risk_analysis_sheet(self, wb: Workbook, contract: Contract, clauses: List[Clause]):
        """Create risk analysis sheet with charts."""
        ws = wb.create_sheet("Phân tích rủi ro")
        
        # Title
        ws['A1'] = "PHÂN TÍCH RỦI RO"
        ws['A1'].font = Font(size=14, bold=True, color="1976D2")
        
        # Risk distribution data
        ws['A3'] = "Phân bố rủi ro"
        ws['A3'].font = Font(bold=True)
        
        ws['A4'] = "Mức độ"
        ws['B4'] = "Số lượng"
        for cell in [ws['A4'], ws['B4']]:
            cell.font = Font(bold=True)
        
        ws['A5'] = "Cao"
        ws['B5'] = contract.risk_high_count or 0
        ws['A6'] = "Trung bình"
        ws['B6'] = contract.risk_medium_count or 0
        ws['A7'] = "Thấp"
        ws['B7'] = contract.risk_low_count or 0
        
        # Category distribution
        ws['D3'] = "Phân bố theo danh mục"
        ws['D3'].font = Font(bold=True)
        
        category_counts = {}
        for clause in clauses:
            cat = clause.category or "Khác"
            category_counts[cat] = category_counts.get(cat, 0) + 1
        
        ws['D4'] = "Danh mục"
        ws['E4'] = "Số lượng"
        for cell in [ws['D4'], ws['E4']]:
            cell.font = Font(bold=True)
        
        row = 5
        for cat, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True):
            ws[f'D{row}'] = cat
            ws[f'E{row}'] = count
            row += 1
    
    # ==================== HELPER METHODS ====================
    
    @staticmethod
    def _get_status_label(status: str) -> str:
        """Get Vietnamese label for status."""
        labels = {
            "pending": "Chờ xử lý",
            "processing": "Đang xử lý",
            "completed": "Hoàn thành",
            "failed": "Thất bại",
            "cancelled": "Đã hủy",
        }
        return labels.get(status, status)
    
    @staticmethod
    def _calc_percentage(count: Optional[int], total: Optional[int]) -> float:
        """Calculate percentage."""
        if not total or total == 0:
            return 0.0
        return round((count or 0) / total * 100, 1)


# Singleton instance
_report_generator = None


def get_report_generator() -> ReportGenerator:
    """Get singleton report generator instance."""
    global _report_generator
    if _report_generator is None:
        _report_generator = ReportGenerator()
    return _report_generator

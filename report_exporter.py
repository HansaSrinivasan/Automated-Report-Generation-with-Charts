"""
Report Exporter Module
Generates downloadable PDF reports with text content and charts.
"""

import os
import tempfile
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib.colors import HexColor
import plotly.io as pio
import plotly.graph_objects as go
from io import BytesIO
import base64

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ReportExporter:
    """
    A class to export generated reports to PDF format.
    
    Features:
    - Generate professional PDF reports
    - Include text content and charts
    - Customizable styling and formatting
    - Support for multiple sections
    - Automatic page breaks and layout
    """
    
    def __init__(self, output_dir: str = "output"):
        """
        Initialize the ReportExporter.
        
        Args:
            output_dir (str): Directory to save generated reports
        """
        self.output_dir = output_dir
        self._ensure_output_dir()
        logger.info("ReportExporter initialized")
    
    def _ensure_output_dir(self):
        """Ensure the output directory exists."""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            logger.info(f"Created output directory: {self.output_dir}")
    
    def create_pdf_report(self, report_data: Dict[str, Any], charts: List[Dict]) -> str:
        """
        Create a comprehensive PDF report.
        
        Args:
            report_data (Dict[str, Any]): Report data including AI insights
            charts (List[Dict]): List of generated charts
            
        Returns:
            str: Path to the generated PDF file
        """
        try:
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"automated_report_{timestamp}.pdf"
            filepath = os.path.join(self.output_dir, filename)
            
            # Create PDF document
            doc = SimpleDocTemplate(
                filepath,
                pagesize=A4,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )
            
            # Build content
            story = []
            story.extend(self._create_title_page(report_data))
            story.append(PageBreak())
            
            # Add table of contents
            # Remove explicit Table of Contents per requested format
            
            # Structured sections (auto-generated)
            if 'ai_insights' in report_data:
                story.extend(self._create_section(
                    "Structured Sections (Auto-generated)",
                    self._combine_insights(report_data['ai_insights'])
                ))
                story.append(PageBreak())

            # Visuals (charts/tables)
            if charts:
                story.extend(self._create_charts_section(charts))
                story.append(PageBreak())
            
            # References
            if 'ai_insights' in report_data and 'references' in report_data['ai_insights']:
                story.extend(self._create_section(
                    "References", 
                    report_data['ai_insights']['references']
                ))
            
            # Title & Metadata already included on first page
            
            # Build PDF
            doc.build(story)
            
            logger.info(f"PDF report generated successfully: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error creating PDF report: {str(e)}")
            raise e
    
    def _create_title_page(self, report_data: Dict[str, Any]) -> List:
        """Create the title page of the report."""
        story = []
        
        # Get styles
        styles = getSampleStyleSheet()
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=HexColor('#2E86AB')
        )
        
        story.append(Paragraph("Automated Report Generation System", title_style))
        story.append(Spacer(1, 20))
        
        # Subtitle
        subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=styles['Heading2'],
            fontSize=16,
            spaceAfter=20,
            alignment=TA_CENTER,
            textColor=HexColor('#666666')
        )
        
        story.append(Paragraph("AI-Powered Business Intelligence Report", subtitle_style))
        story.append(Spacer(1, 30))
        
        # Report metadata
        metadata = report_data.get('metadata', {})
        report_date = metadata.get('timestamp', datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        file_count = metadata.get('file_count', 0)
        tone = metadata.get('tone', 'Formal')
        
        info_style = ParagraphStyle(
            'InfoStyle',
            parent=styles['Normal'],
            fontSize=12,
            spaceAfter=10,
            alignment=TA_LEFT
        )
        
        story.append(Paragraph(f"<b>Report Generated:</b> {report_date}", info_style))
        story.append(Paragraph(f"<b>Documents Processed:</b> {file_count}", info_style))
        story.append(Paragraph(f"<b>Report Tone:</b> {tone}", info_style))
        # Language removed per new requirements
        
        story.append(Spacer(1, 50))
        
        # Footer
        footer_style = ParagraphStyle(
            'FooterStyle',
            parent=styles['Normal'],
            fontSize=10,
            alignment=TA_CENTER,
            textColor=HexColor('#999999')
        )
        
        story.append(Paragraph("Generated by Automated Report Generation System", footer_style))
        story.append(Paragraph("Powered by AI and Machine Learning", footer_style))
        
        return story
    
    # Removed explicit TOC helper per requested format

    def _combine_insights(self, insights: Dict[str, str]) -> str:
        """Combine all AI sections into one structured block."""
        parts = []
        ordering = [
            ("Executive Summary", insights.get('executive_summary', '')),
            ("Key Insights", insights.get('key_insights', '')),
            ("Recommendations", insights.get('recommendations', '')),
            ("Risk Analysis", insights.get('risks', '')),
        ]
        for title, text in ordering:
            if text:
                parts.append(f"<b>{title}</b>\n\n{text}")
        return "\n\n".join(parts)
    
    def _create_section(self, title: str, content: str) -> List:
        """Create a report section with title and content."""
        story = []
        
        styles = getSampleStyleSheet()
        
        # Section title
        title_style = ParagraphStyle(
            'SectionTitle',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=15,
            spaceBefore=20,
            textColor=HexColor('#2E86AB')
        )
        
        story.append(Paragraph(title, title_style))
        
        # Section content
        content_style = ParagraphStyle(
            'SectionContent',
            parent=styles['Normal'],
            fontSize=11,
            spaceAfter=12,
            alignment=TA_JUSTIFY,
            leftIndent=10
        )
        
        # Split content into paragraphs
        paragraphs = content.split('\n\n')
        for para in paragraphs:
            if para.strip():
                story.append(Paragraph(para.strip(), content_style))
        
        return story
    
    def _create_charts_section(self, charts: List[Dict]) -> List:
        """Create a section for charts and visualizations."""
        story = []
        
        styles = getSampleStyleSheet()
        
        # Section title
        title_style = ParagraphStyle(
            'SectionTitle',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=15,
            spaceBefore=20,
            textColor=HexColor('#2E86AB')
        )
        
        story.append(Paragraph("Data Visualizations", title_style))
        
        # Chart descriptions
        desc_style = ParagraphStyle(
            'ChartDesc',
            parent=styles['Normal'],
            fontSize=11,
            spaceAfter=15,
            alignment=TA_LEFT
        )
        
        story.append(Paragraph(
            "The following charts and visualizations were automatically generated from the uploaded data:",
            desc_style
        ))
        
        # Add each chart
        for i, chart in enumerate(charts, 1):
            try:
                # Chart title
                chart_title_style = ParagraphStyle(
                    'ChartTitle',
                    parent=styles['Heading2'],
                    fontSize=14,
                    spaceAfter=10,
                    spaceBefore=20,
                    textColor=HexColor('#4A90E2')
                )
                
                story.append(Paragraph(f"Chart {i}: {chart.get('title', 'Untitled Chart')}", chart_title_style))
                
                # Convert Plotly chart to image
                chart_image = self._plotly_to_image(chart['figure'])
                if chart_image:
                    story.append(Image(chart_image, width=6*inch, height=4*inch))
                    story.append(Spacer(1, 20))
                
            except Exception as e:
                logger.error(f"Error adding chart {i} to PDF: {str(e)}")
                error_para = Paragraph(f"Error displaying chart {i}: {str(e)}", desc_style)
                story.append(error_para)
        
        return story
    
    def _plotly_to_image(self, fig) -> Optional[BytesIO]:
        """Convert Plotly figure to image bytes."""
        try:
            # Convert to image (requires kaleido). Fallback to None if unavailable.
            img_bytes = pio.to_image(fig, format="png", width=800, height=600)
            
            # Create BytesIO object
            img_buffer = BytesIO(img_bytes)
            img_buffer.seek(0)
            
            return img_buffer
            
        except Exception as e:
            logger.error(f"Error converting Plotly chart to image: {str(e)}")
            return None
    
    def _create_metadata_section(self, report_data: Dict[str, Any]) -> List:
        """Create metadata section."""
        story = []
        
        styles = getSampleStyleSheet()
        
        # Section title
        title_style = ParagraphStyle(
            'SectionTitle',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=15,
            spaceBefore=20,
            textColor=HexColor('#2E86AB')
        )
        
        story.append(Paragraph("Report Metadata", title_style))
        
        # Metadata content
        meta_style = ParagraphStyle(
            'MetaStyle',
            parent=styles['Normal'],
            fontSize=10,
            spaceAfter=8,
            alignment=TA_LEFT
        )
        
        metadata = report_data.get('metadata', {})
        
        # Report generation info
        story.append(Paragraph("<b>Report Generation Information:</b>", meta_style))
        story.append(Paragraph(f"Generated on: {metadata.get('timestamp', 'Unknown')}", meta_style))
        story.append(Paragraph(f"Documents processed: {metadata.get('file_count', 0)}", meta_style))
        story.append(Paragraph(f"Report tone: {metadata.get('tone', 'Unknown')}", meta_style))
        story.append(Paragraph(f"Language: {metadata.get('language', 'Unknown')}", meta_style))
        
        story.append(Spacer(1, 15))
        
        # Data sources info
        if 'extracted_data' in report_data:
            story.append(Paragraph("<b>Data Sources:</b>", meta_style))
            for filename, data in report_data['extracted_data'].items():
                success_status = "✓" if data.get('success', False) else "✗"
                story.append(Paragraph(f"{success_status} {filename}", meta_style))
        
        story.append(Spacer(1, 15))
        
        # Web data info
        if 'web_data' in report_data and report_data['web_data']:
            story.append(Paragraph("<b>Additional Web Information:</b> Included", meta_style))
        else:
            story.append(Paragraph("<b>Additional Web Information:</b> Not included", meta_style))
        
        return story
    
    def create_summary_report(self, report_data: Dict[str, Any]) -> str:
        """
        Create a summary version of the report (text only, no charts).
        
        Args:
            report_data (Dict[str, Any]): Report data
            
        Returns:
            str: Path to the summary PDF file
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"summary_report_{timestamp}.pdf"
            filepath = os.path.join(self.output_dir, filename)
            
            doc = SimpleDocTemplate(filepath, pagesize=A4)
            story = []
            
            # Add title
            styles = getSampleStyleSheet()
            story.append(Paragraph("Report Summary", styles['Title']))
            story.append(Spacer(1, 20))
            
            # Add AI insights only
            if 'ai_insights' in report_data:
                insights = report_data['ai_insights']
                
                for section_name, section_content in insights.items():
                    if section_content and 'Error generating' not in section_content:
                        story.append(Paragraph(section_name.replace('_', ' ').title(), styles['Heading2']))
                        story.append(Paragraph(section_content, styles['Normal']))
                        story.append(Spacer(1, 15))
            
            doc.build(story)
            
            logger.info(f"Summary report generated: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error creating summary report: {str(e)}")
            raise e
    
    def get_report_info(self, filepath: str) -> Dict[str, Any]:
        """
        Get information about a generated report.
        
        Args:
            filepath (str): Path to the report file
            
        Returns:
            Dict[str, Any]: Report information
        """
        try:
            if not os.path.exists(filepath):
                return {'error': 'File not found'}
            
            file_size = os.path.getsize(filepath)
            file_modified = datetime.fromtimestamp(os.path.getmtime(filepath))
            
            return {
                'filepath': filepath,
                'filename': os.path.basename(filepath),
                'size_bytes': file_size,
                'size_mb': round(file_size / (1024 * 1024), 2),
                'created': file_modified.strftime("%Y-%m-%d %H:%M:%S"),
                'exists': True
            }
            
        except Exception as e:
            logger.error(f"Error getting report info: {str(e)}")
            return {'error': str(e)}

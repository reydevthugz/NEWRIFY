import csv
import io
import json
import os
from datetime import datetime

from mysql.connector import Error as MySQLError
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.config.database import get_connection
from app.config.settings import EXPORTS_DIR

class ExportService:
    def __init__(self, db_manager=None):
        self.db_manager = db_manager
    
    def export_analysis_history_pdf(self, user_id, filename=None):
        """Export user's analysis history to PDF with charts and comprehensive analysis"""
        try:
            if filename is None:
                filename = f"analysis_history_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            
            # Get user's analysis history
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT ah.text_content, ah.prediction_score, ah.prediction_label,
                       ah.model_used, ah.source_url, ah.source_credibility,
                       ah.analyzed_at, u.username
                FROM analysis_history ah
                JOIN users u ON ah.user_id = u.id
                WHERE ah.user_id = %s
                ORDER BY ah.analyzed_at DESC
            """, (user_id,))
            
            history_data = cursor.fetchall()
            conn.close()
            
            if not history_data:
                return False, "No analysis history found"
            
            # Create PDF
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=letter)
            styles = getSampleStyleSheet()
            
            # Custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                spaceAfter=30,
                alignment=1  # Center alignment
            )
            
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=16,
                spaceAfter=12,
                textColor=colors.HexColor('#2C3E50')
            )
            
            normal_style = ParagraphStyle(
                'CustomNormal',
                parent=styles['Normal'],
                fontSize=10,
                spaceAfter=8,
                textColor=colors.HexColor('#34495E')
            )
            
            story = []
            
            # Title and Header
            story.append(Paragraph("NEWRIFY Analysis Report", title_style))
            story.append(Spacer(1, 20))
            
            # User info and summary
            username = history_data[0][7]
            story.append(Paragraph(f"<b>User:</b> {username}", normal_style))
            story.append(Paragraph(f"<b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", normal_style))
            story.append(Paragraph(f"<b>Total Analyses:</b> {len(history_data)}", normal_style))
            story.append(Spacer(1, 20))
            
            # Summary Statistics
            story.append(Paragraph("Summary Statistics", heading_style))
            
            # Calculate statistics
            scores = [record[1] for record in history_data]
            avg_score = sum(scores) / len(scores)
            fake_count = sum(1 for record in history_data if record[2].lower() == 'fake')
            real_count = len(history_data) - fake_count
            
            # Create summary table
            summary_data = [
                ["Metric", "Value"],
                ["Average Credibility Score", f"{avg_score:.1f}%"],
                ["Total Analyses", str(len(history_data))],
                ["Fake News Detected", str(fake_count)],
                ["Real News Detected", str(real_count)],
                ["Fake News Percentage", f"{(fake_count/len(history_data)*100):.1f}%"]
            ]
            
            summary_table = Table(summary_data, colWidths=[200, 200])
            summary_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498DB')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ECF0F1')),
                ('TEXTCOLOR', (0, 1), (-1, -1), colors.HexColor('#2C3E50')),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#BDC3C7')),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            
            story.append(summary_table)
            story.append(Spacer(1, 20))
            
            # Detailed Analysis History
            story.append(Paragraph("Detailed Analysis History", heading_style))
            
            for i, record in enumerate(history_data):
                text_content, pred_score, pred_label, model_used, source_url, source_cred, analyzed_at, _ = record
                
                # Create a card-like section for each analysis
                analysis_data = [
                    [Paragraph(f"<b>Analysis #{i+1}</b>", normal_style), ""],
                    ["Date", analyzed_at],
                    ["Credibility Score", f"{pred_score:.1f}%"],
                    ["Verdict", pred_label],
                ]
                
                if model_used:
                    analysis_data.append(["Model Used", model_used])
                if source_url:
                    analysis_data.append(["Source URL", source_url])
                if source_cred:
                    analysis_data.append(["Source Credibility", f"{source_cred:.1f}%"])
                
                # Add text content
                display_text = text_content[:500] + "..." if len(text_content) > 500 else text_content
                analysis_data.append(["Text Analyzed", display_text])
                
                analysis_table = Table(analysis_data, colWidths=[120, 380])
                analysis_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498DB')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ECF0F1')),
                    ('TEXTCOLOR', (0, 1), (-1, -1), colors.HexColor('#2C3E50')),
                    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 1), (-1, -1), 10),
                    ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#BDC3C7')),
                    ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                    ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('PADDING', (0, 0), (-1, -1), 6),
                ]))
                
                story.append(analysis_table)
                story.append(Spacer(1, 15))
            
            # Add footer with disclaimer
            story.append(Spacer(1, 20))
            disclaimer_style = ParagraphStyle(
                'Disclaimer',
                parent=styles['Normal'],
                fontSize=8,
                textColor=colors.HexColor('#7F8C8D'),
                alignment=1
            )
            story.append(Paragraph(
                "This report is generated automatically by NEWRIFY. " +
                "The analysis results are based on machine learning models and should be " +
                "used as a reference only. Always verify important information from reliable sources.",
                disclaimer_style
            ))
            
            doc.build(story)
            
            # Save to file
            with open(filename, 'wb') as f:
                f.write(buffer.getvalue())
            
            return True, filename
            
        except Exception as e:
            return False, f"Export failed: {str(e)}"
    
    def export_analysis_history_csv(self, user_id, filename=None):
        """Export user's analysis history to CSV with comprehensive data"""
        try:
            if filename is None:
                filename = f"analysis_history_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
            # Get user's analysis history with additional details
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT
                    ah.id,
                    ah.text_content,
                    ah.prediction_score,
                    ah.prediction_label,
                    ah.model_used,
                    ah.source_url,
                    ah.source_credibility,
                    ah.analyzed_at,
                    u.username,
                    u.email,
                    CASE
                        WHEN ah.prediction_score >= 70 THEN 'High'
                        WHEN ah.prediction_score >= 40 THEN 'Medium'
                        ELSE 'Low'
                    END as confidence_level,
                    CASE
                        WHEN ah.source_credibility >= 70 THEN 'High'
                        WHEN ah.source_credibility >= 40 THEN 'Medium'
                        ELSE 'Low'
                    END as source_reliability
                FROM analysis_history ah
                JOIN users u ON ah.user_id = u.id
                WHERE ah.user_id = %s
                ORDER BY ah.analyzed_at DESC
            """, (user_id,))
            
            history_data = cursor.fetchall()
            conn.close()
            
            if not history_data:
                return False, "No analysis history found"
            
            # Write CSV with comprehensive headers
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                # Write metadata header
                writer.writerow(['NEWRIFY Analysis Export'])
                writer.writerow(['Generated:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
                writer.writerow(['User:', history_data[0][8]])  # username
                writer.writerow(['Email:', history_data[0][9]])  # email
                writer.writerow([])  # Empty row for separation
                
                # Write column headers
                writer.writerow([
                    'Analysis ID',
                    'Text Content',
                    'Credibility Score (%)',
                    'Verdict',
                    'Model Used',
                    'Source URL',
                    'Source Credibility (%)',
                    'Analysis Date',
                    'Confidence Level',
                    'Source Reliability'
                ])
                
                # Write data rows
                for record in history_data:
                    writer.writerow([
                        record[0],  # id
                        record[1],  # text_content
                        f"{record[2]:.1f}",  # prediction_score
                        record[3],  # prediction_label
                        record[4] or "Auto",  # model_used
                        record[5] or "",  # source_url
                        f"{record[6]:.1f}" if record[6] else "",  # source_credibility
                        record[7],  # analyzed_at
                        record[10],  # confidence_level
                        record[11] if record[6] else "N/A"  # source_reliability
                    ])
                
                # Write summary statistics
                writer.writerow([])  # Empty row for separation
                writer.writerow(['Summary Statistics'])
                
                # Calculate statistics
                scores = [float(record[2]) for record in history_data]
                avg_score = sum(scores) / len(scores)
                fake_count = sum(1 for record in history_data if record[3].lower() == 'fake')
                real_count = len(history_data) - fake_count
                
                writer.writerow(['Total Analyses:', len(history_data)])
                writer.writerow(['Average Credibility Score:', f"{avg_score:.1f}%"])
                writer.writerow(['Fake News Detected:', fake_count])
                writer.writerow(['Real News Detected:', real_count])
                writer.writerow(['Fake News Percentage:', f"{(fake_count/len(history_data)*100):.1f}%"])
            
            return True, filename
            
        except Exception as e:
            return False, f"Export failed: {str(e)}"
    
    def export_analysis_results(self, analysis_id, format='csv', progress_callback=None):
        """Export analysis results to specified format"""
        try:
            if progress_callback:
                progress_callback(10, "Preparing export...")
            
            # Get analysis results
            conn = get_connection()
            cursor = conn.cursor()
            
            try:
                cursor.execute("""
                    SELECT a.*, u.username, n.title as news_title, n.url as news_url
                    FROM analysis_history a
                    LEFT JOIN users u ON a.user_id = u.id
                    LEFT JOIN news_feeds n ON a.source_url = n.url
                    WHERE a.id = %s
                """, (analysis_id,))
                result = cursor.fetchone()
                
                if not result:
                    if progress_callback:
                        progress_callback(0, "Analysis not found")
                    return False, "Analysis not found"
                
                if progress_callback:
                    progress_callback(30, "Processing data...")
                
                # Create export directory if it doesn't exist
                export_dir = str(EXPORTS_DIR)
                os.makedirs(export_dir, exist_ok=True)
                
                # Generate filename
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"analysis_{analysis_id}_{timestamp}"
                
                if format.lower() == 'csv':
                    filepath = os.path.join(export_dir, f"{filename}.csv")
                    if progress_callback:
                        progress_callback(50, "Writing CSV file...")
                    
                    with open(filepath, 'w', newline='', encoding='utf-8') as f:
                        writer = csv.writer(f)
                        writer.writerow([
                            'Analysis ID', 'User', 'News Title', 'URL',
                            'Credibility Score', 'Analysis Date', 'Analysis Time',
                            'Keywords', 'Sentiment', 'Source Reliability'
                        ])
                        writer.writerow([
                            result[0],  # analysis_id
                            result[1],  # username
                            result[2],  # news_title
                            result[3],  # news_url
                            result[4],  # credibility_score
                            result[5],  # analyzed_at
                            result[6],  # analysis_time
                            result[7],  # keywords
                            result[8],  # sentiment
                            result[9]   # source_reliability
                        ])
                
                elif format.lower() == 'json':
                    filepath = os.path.join(export_dir, f"{filename}.json")
                    if progress_callback:
                        progress_callback(50, "Writing JSON file...")
                    
                    export_data = {
                        'analysis_id': result[0],
                        'user': result[1],
                        'news_title': result[2],
                        'url': result[3],
                        'credibility_score': result[4],
                        'analyzed_at': result[5],
                        'analysis_time': result[6],
                        'keywords': result[7],
                        'sentiment': result[8],
                        'source_reliability': result[9]
                    }
                    
                    with open(filepath, 'w', encoding='utf-8') as f:
                        json.dump(export_data, f, indent=4)
                
                else:
                    if progress_callback:
                        progress_callback(0, "Unsupported format")
                    return False, "Unsupported format"
                
                if progress_callback:
                    progress_callback(100, f"Export completed: {filepath}")
                
                return True, filepath
                
            except MySQLError as e:
                if progress_callback:
                    progress_callback(0, f"Database error: {str(e)}")
                return False, f"Database error: {str(e)}"
            finally:
                conn.close()
                
        except Exception as e:
            if progress_callback:
                progress_callback(0, f"Export error: {str(e)}")
            return False, f"Export error: {str(e)}"
    
    def export_all_analyses(self, format='csv', progress_callback=None):
        """Export all analyses to specified format"""
        try:
            if progress_callback:
                progress_callback(10, "Preparing bulk export...")
            
            # Get all analyses
            conn = get_connection()
            cursor = conn.cursor()
            
            try:
                cursor.execute("""
                    SELECT a.*, u.username, n.title as news_title, n.url as news_url
                    FROM analysis_history a
                    LEFT JOIN users u ON a.user_id = u.id
                    LEFT JOIN news_feeds n ON a.source_url = n.url
                    ORDER BY a.analyzed_at DESC
                """)
                results = cursor.fetchall()
                
                if not results:
                    if progress_callback:
                        progress_callback(0, "No analyses found")
                    return False, "No analyses found"
                
                if progress_callback:
                    progress_callback(30, "Processing data...")
                
                # Create export directory if it doesn't exist
                export_dir = str(EXPORTS_DIR)
                os.makedirs(export_dir, exist_ok=True)
                
                # Generate filename
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"all_analyses_{timestamp}"
                
                if format.lower() == 'csv':
                    filepath = os.path.join(export_dir, f"{filename}.csv")
                    if progress_callback:
                        progress_callback(50, "Writing CSV file...")
                    
                    with open(filepath, 'w', newline='', encoding='utf-8') as f:
                        writer = csv.writer(f)
                        writer.writerow([
                            'Analysis ID', 'User', 'News Title', 'URL',
                            'Credibility Score', 'Analysis Date', 'Analysis Time',
                            'Keywords', 'Sentiment', 'Source Reliability'
                        ])
                        
                        for i, result in enumerate(results):
                            if progress_callback:
                                progress = 50 + (i * 40 // len(results))
                                progress_callback(progress, f"Writing record {i+1}/{len(results)}")
                            
                            writer.writerow([
                                result[0],  # analysis_id
                                result[1],  # username
                                result[2],  # news_title
                                result[3],  # news_url
                                result[4],  # credibility_score
                                result[5],  # analyzed_at
                                result[6],  # analysis_time
                                result[7],  # keywords
                                result[8],  # sentiment
                                result[9]   # source_reliability
                            ])
                
                elif format.lower() == 'json':
                    filepath = os.path.join(export_dir, f"{filename}.json")
                    if progress_callback:
                        progress_callback(50, "Writing JSON file...")
                    
                    export_data = []
                    for i, result in enumerate(results):
                        if progress_callback:
                            progress = 50 + (i * 40 // len(results))
                            progress_callback(progress, f"Processing record {i+1}/{len(results)}")
                        
                        export_data.append({
                            'analysis_id': result[0],
                            'user': result[1],
                            'news_title': result[2],
                            'url': result[3],
                            'credibility_score': result[4],
                            'analyzed_at': result[5],
                            'analysis_time': result[6],
                            'keywords': result[7],
                            'sentiment': result[8],
                            'source_reliability': result[9]
                        })
                    
                    with open(filepath, 'w', encoding='utf-8') as f:
                        json.dump(export_data, f, indent=4)
                
                else:
                    if progress_callback:
                        progress_callback(0, "Unsupported format")
                    return False, "Unsupported format"
                
                if progress_callback:
                    progress_callback(100, f"Export completed: {filepath}")
                
                return True, filepath
                
            except MySQLError as e:
                if progress_callback:
                    progress_callback(0, f"Database error: {str(e)}")
                return False, f"Database error: {str(e)}"
            finally:
                conn.close()
                
        except Exception as e:
            if progress_callback:
                progress_callback(0, f"Export error: {str(e)}")
            return False, f"Export error: {str(e)}"

ExportManager = ExportService

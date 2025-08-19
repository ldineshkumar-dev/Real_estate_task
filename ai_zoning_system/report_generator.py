"""
AI-Powered Report Generation System
Creates professional zoning compliance reports with visualizations
"""

import io
import base64
from datetime import datetime
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import seaborn as sns
from fpdf import FPDF
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.barcharts import VerticalBarChart
import json
from typing import Dict, List, Any, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

class PropertyReport:
    """Comprehensive property analysis report"""
    
    def __init__(self, property_analysis, zoning_rules, additional_data: Optional[Dict] = None):
        self.analysis = property_analysis
        self.zoning_rules = zoning_rules
        self.additional_data = additional_data or {}
        self.generation_timestamp = datetime.now()
    
    def generate_executive_summary(self) -> str:
        """Generate AI-powered executive summary"""
        
        # Determine overall compliance status
        compliance = self.analysis.compliance_status
        compliant_items = sum(1 for status in compliance.values() if status)
        total_items = len(compliance)
        compliance_percentage = (compliant_items / total_items * 100) if total_items > 0 else 100
        
        # Generate summary based on analysis
        summary_parts = []
        
        # Property overview
        summary_parts.append(
            f"This analysis covers the property at {self.analysis.address}, "
            f"which is zoned {self.analysis.zone_id} ({self.analysis.zone_name})."
        )
        
        # Lot characteristics
        summary_parts.append(
            f"The property has a total lot area of {self.analysis.lot_area:,.1f} m² "
            f"with {self.analysis.frontage:.1f} m frontage."
        )
        
        # Building potential
        summary_parts.append(
            f"Maximum buildable area is {self.analysis.max_buildable_area:,.1f} m² "
            f"({self.analysis.coverage_percentage:.0f}% lot coverage) "
            f"with a maximum building height of {self.analysis.max_building_height:.1f} m."
        )
        
        # Compliance status
        if compliance_percentage >= 90:
            compliance_text = "The property demonstrates excellent zoning compliance."
        elif compliance_percentage >= 75:
            compliance_text = "The property shows good compliance with minor considerations."
        elif compliance_percentage >= 50:
            compliance_text = "The property has moderate compliance with several items requiring attention."
        else:
            compliance_text = "The property has significant compliance challenges that need to be addressed."
        
        summary_parts.append(compliance_text)
        
        # Special considerations
        considerations = []
        if self.analysis.is_conservation_area:
            considerations.append("conservation area restrictions")
        if self.analysis.is_heritage_property:
            considerations.append("heritage property requirements")
        if self.analysis.arborist_required:
            considerations.append("arborist report requirements")
        
        if considerations:
            summary_parts.append(
                f"Special considerations include: {', '.join(considerations)}."
            )
        
        # Confidence and recommendations
        summary_parts.append(
            f"This analysis has a confidence score of {self.analysis.confidence_score:.1%}. "
            f"Professional verification is recommended for official applications."
        )
        
        return " ".join(summary_parts)

class AdvancedReportGenerator:
    """Advanced AI-powered report generation system"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom report styles"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1,  # Center
            textColor=colors.darkblue
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceBefore=20,
            spaceAfter=10,
            textColor=colors.darkblue,
            borderWidth=1,
            borderColor=colors.darkblue,
            borderPadding=5
        ))
    
    def generate_comprehensive_report(self, property_analysis, output_path: str, 
                                    format_type: str = "pdf") -> str:
        """Generate comprehensive zoning report in specified format"""
        
        if format_type.lower() == "pdf":
            return self._generate_pdf_report(property_analysis, output_path)
        elif format_type.lower() == "html":
            return self._generate_html_report(property_analysis, output_path)
        elif format_type.lower() == "json":
            return self._generate_json_report(property_analysis, output_path)
        elif format_type.lower() == "csv":
            return self._generate_csv_report(property_analysis, output_path)
        else:
            raise ValueError(f"Unsupported format: {format_type}")
    
    def _generate_pdf_report(self, analysis, output_path: str) -> str:
        """Generate professional PDF report"""
        
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        story = []
        
        # Title
        title = Paragraph("Zoning Compliance Analysis Report", self.styles['CustomTitle'])
        story.append(title)
        story.append(Spacer(1, 20))
        
        # Property Information Section
        story.append(Paragraph("Property Information", self.styles['SectionHeader']))
        
        property_data = [
            ["Address:", analysis.address],
            ["Coordinates:", f"{analysis.coordinates[0]:.6f}, {analysis.coordinates[1]:.6f}"],
            ["Zone:", f"{analysis.zone_id} - {analysis.zone_name}"],
            ["Analysis Date:", analysis.analysis_timestamp.split('T')[0]],
            ["Confidence Score:", f"{analysis.confidence_score:.1%}"]
        ]
        
        property_table = Table(property_data, colWidths=[2*inch, 4*inch])
        property_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightblue),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('BACKGROUND', (1, 0), (1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(property_table)
        story.append(Spacer(1, 20))
        
        # Lot Characteristics
        story.append(Paragraph("Lot Characteristics", self.styles['SectionHeader']))
        
        lot_data = [
            ["Lot Area:", f"{analysis.lot_area:,.1f} m²"],
            ["Frontage:", f"{analysis.frontage:.1f} m"],
            ["Depth:", f"{analysis.depth:.1f} m"],
            ["Shape:", "Rectangular (estimated)"]
        ]
        
        lot_table = Table(lot_data, colWidths=[2*inch, 4*inch])
        lot_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgreen),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('BACKGROUND', (1, 0), (1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(lot_table)
        story.append(Spacer(1, 20))
        
        # Zoning Requirements
        story.append(Paragraph("Zoning Requirements & Building Potential", self.styles['SectionHeader']))
        
        zoning_data = [
            ["Maximum Buildable Area:", f"{analysis.max_buildable_area:,.1f} m²"],
            ["Maximum Height:", f"{analysis.max_building_height:.1f} m"],
            ["Maximum Coverage:", f"{analysis.coverage_percentage:.0f}%"],
            ["Front Setback:", f"{analysis.setbacks.get('front', 0):.1f} m"],
            ["Side Setback (Primary):", f"{analysis.setbacks.get('side_primary', 0):.1f} m"],
            ["Rear Setback:", f"{analysis.setbacks.get('rear', 0):.1f} m"]
        ]
        
        zoning_table = Table(zoning_data, colWidths=[2.5*inch, 3.5*inch])
        zoning_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightyellow),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('BACKGROUND', (1, 0), (1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(zoning_table)
        story.append(Spacer(1, 20))
        
        # Special Considerations
        story.append(Paragraph("Special Considerations", self.styles['SectionHeader']))
        
        considerations = []
        if analysis.is_conservation_area:
            considerations.append("✓ Property is within a Conservation Area")
        else:
            considerations.append("• Property is not in a Conservation Area")
            
        if analysis.is_heritage_property:
            considerations.append("⚠ Property has Heritage Designation")
        else:
            considerations.append("• Property has no Heritage Designation")
            
        if analysis.arborist_required:
            considerations.append("🌳 Arborist Report Required")
        else:
            considerations.append("• No Arborist Report Required")
        
        for consideration in considerations:
            story.append(Paragraph(consideration, self.styles['Normal']))
        
        story.append(Spacer(1, 20))
        
        # Recommendations
        if analysis.recommendations:
            story.append(Paragraph("AI-Generated Recommendations", self.styles['SectionHeader']))
            
            for i, recommendation in enumerate(analysis.recommendations, 1):
                story.append(Paragraph(f"{i}. {recommendation}", self.styles['Normal']))
            
            story.append(Spacer(1, 20))
        
        # Executive Summary
        report = PropertyReport(analysis, None)
        summary = report.generate_executive_summary()
        
        story.append(Paragraph("Executive Summary", self.styles['SectionHeader']))
        story.append(Paragraph(summary, self.styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Disclaimer
        story.append(Paragraph("Important Disclaimer", self.styles['SectionHeader']))
        disclaimer = """
        This report is generated by an AI-powered system based on available data and municipal zoning 
        regulations. While every effort has been made to ensure accuracy, this analysis should not be 
        considered as official municipal guidance. Property owners should consult with the Town of 
        Oakville Planning Department and qualified professionals before making any development decisions. 
        Zoning regulations are subject to change, and special circumstances may apply that are not 
        reflected in this automated analysis.
        """
        story.append(Paragraph(disclaimer, self.styles['Normal']))
        
        # Build PDF
        doc.build(story)
        
        return output_path
    
    def _generate_html_report(self, analysis, output_path: str) -> str:
        """Generate interactive HTML report"""
        
        html_content = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Zoning Analysis Report - {analysis.address}</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
            <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
            <style>
                .header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 2rem 0;
                }}
                .confidence-score {{
                    font-size: 2rem;
                    font-weight: bold;
                    color: #28a745;
                }}
                .card-custom {{
                    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                    border-radius: 10px;
                    margin-bottom: 1.5rem;
                }}
            </style>
        </head>
        <body>
            <div class="header text-center">
                <div class="container">
                    <h1>AI-Powered Zoning Analysis Report</h1>
                    <h2>{analysis.address}</h2>
                    <p>Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
                </div>
            </div>
            
            <div class="container my-5">
                <!-- Confidence Score -->
                <div class="row mb-4">
                    <div class="col-12 text-center">
                        <div class="card card-custom">
                            <div class="card-body">
                                <h3>Analysis Confidence Score</h3>
                                <div class="confidence-score">{analysis.confidence_score:.1%}</div>
                                <p class="text-muted">Based on data availability and AI model certainty</p>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Property Overview -->
                <div class="row">
                    <div class="col-md-6">
                        <div class="card card-custom">
                            <div class="card-header">
                                <h4>Property Information</h4>
                            </div>
                            <div class="card-body">
                                <table class="table">
                                    <tr><td><strong>Address:</strong></td><td>{analysis.address}</td></tr>
                                    <tr><td><strong>Zone:</strong></td><td>{analysis.zone_id} - {analysis.zone_name}</td></tr>
                                    <tr><td><strong>Coordinates:</strong></td><td>{analysis.coordinates[0]:.6f}, {analysis.coordinates[1]:.6f}</td></tr>
                                    <tr><td><strong>Lot Area:</strong></td><td>{analysis.lot_area:,.1f} m²</td></tr>
                                    <tr><td><strong>Frontage:</strong></td><td>{analysis.frontage:.1f} m</td></tr>
                                </table>
                            </div>
                        </div>
                    </div>
                    
                    <div class="col-md-6">
                        <div class="card card-custom">
                            <div class="card-header">
                                <h4>Building Potential</h4>
                            </div>
                            <div class="card-body">
                                <table class="table">
                                    <tr><td><strong>Max Buildable Area:</strong></td><td>{analysis.max_buildable_area:,.1f} m²</td></tr>
                                    <tr><td><strong>Max Height:</strong></td><td>{analysis.max_building_height:.1f} m</td></tr>
                                    <tr><td><strong>Coverage Limit:</strong></td><td>{analysis.coverage_percentage:.0f}%</td></tr>
                                </table>
                                
                                <h6>Setback Requirements:</h6>
                                <ul class="list-unstyled">
        """
        
        for setback_type, value in analysis.setbacks.items():
            html_content += f"<li><strong>{setback_type.replace('_', ' ').title()}:</strong> {value:.1f} m</li>"
        
        html_content += f"""
                                </ul>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Special Considerations -->
                <div class="card card-custom">
                    <div class="card-header">
                        <h4>Special Considerations</h4>
                    </div>
                    <div class="card-body">
                        <div class="row">
                            <div class="col-md-4 text-center">
                                <div class="p-3">
                                    <i class="fas fa-leaf fa-3x {'text-success' if analysis.is_conservation_area else 'text-muted'}"></i>
                                    <h6>Conservation Area</h6>
                                    <p>{'Yes' if analysis.is_conservation_area else 'No'}</p>
                                </div>
                            </div>
                            <div class="col-md-4 text-center">
                                <div class="p-3">
                                    <i class="fas fa-landmark fa-3x {'text-warning' if analysis.is_heritage_property else 'text-muted'}"></i>
                                    <h6>Heritage Property</h6>
                                    <p>{'Yes' if analysis.is_heritage_property else 'No'}</p>
                                </div>
                            </div>
                            <div class="col-md-4 text-center">
                                <div class="p-3">
                                    <i class="fas fa-tree fa-3x {'text-info' if analysis.arborist_required else 'text-muted'}"></i>
                                    <h6>Arborist Required</h6>
                                    <p>{'Yes' if analysis.arborist_required else 'No'}</p>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
        """
        
        # Add recommendations if available
        if analysis.recommendations:
            html_content += """
                <div class="card card-custom">
                    <div class="card-header">
                        <h4>AI-Generated Recommendations</h4>
                    </div>
                    <div class="card-body">
                        <ol>
            """
            for recommendation in analysis.recommendations:
                html_content += f"<li>{recommendation}</li>"
            
            html_content += """
                        </ol>
                    </div>
                </div>
            """
        
        # Executive Summary
        report = PropertyReport(analysis, None)
        summary = report.generate_executive_summary()
        
        html_content += f"""
                <div class="card card-custom">
                    <div class="card-header">
                        <h4>Executive Summary</h4>
                    </div>
                    <div class="card-body">
                        <p>{summary}</p>
                    </div>
                </div>
                
                <!-- Disclaimer -->
                <div class="alert alert-warning" role="alert">
                    <h5>Important Disclaimer</h5>
                    <p>This report is generated by an AI-powered system based on available data and municipal zoning 
                    regulations. While every effort has been made to ensure accuracy, this analysis should not be 
                    considered as official municipal guidance. Property owners should consult with the Town of 
                    Oakville Planning Department and qualified professionals before making any development decisions.</p>
                </div>
            </div>
            
            <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
            <script src="https://kit.fontawesome.com/your-fontawesome-kit.js"></script>
        </body>
        </html>
        """
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return output_path
    
    def _generate_json_report(self, analysis, output_path: str) -> str:
        """Generate structured JSON report"""
        
        # Convert analysis to dictionary
        report_data = {
            "property_analysis": {
                "address": analysis.address,
                "normalized_address": analysis.normalized_address,
                "coordinates": {
                    "latitude": analysis.coordinates[0],
                    "longitude": analysis.coordinates[1]
                },
                "zone_information": {
                    "zone_id": analysis.zone_id,
                    "zone_name": analysis.zone_name
                },
                "lot_characteristics": {
                    "area_sqm": analysis.lot_area,
                    "frontage_m": analysis.frontage,
                    "depth_m": analysis.depth
                },
                "building_potential": {
                    "max_buildable_area_sqm": analysis.max_buildable_area,
                    "max_building_height_m": analysis.max_building_height,
                    "coverage_percentage": analysis.coverage_percentage,
                    "setbacks_m": analysis.setbacks
                },
                "special_provisions": analysis.special_provisions,
                "environmental_considerations": {
                    "is_conservation_area": analysis.is_conservation_area,
                    "is_heritage_property": analysis.is_heritage_property,
                    "arborist_required": analysis.arborist_required
                },
                "compliance_status": analysis.compliance_status,
                "recommendations": analysis.recommendations,
                "analysis_metadata": {
                    "confidence_score": analysis.confidence_score,
                    "timestamp": analysis.analysis_timestamp,
                    "generated_by": "AI-Powered Zoning Calculator v2.0"
                }
            },
            "executive_summary": PropertyReport(analysis, None).generate_executive_summary(),
            "generation_timestamp": datetime.now().isoformat()
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        return output_path
    
    def _generate_csv_report(self, analysis, output_path: str) -> str:
        """Generate CSV report for data analysis"""
        
        # Create comprehensive data structure for CSV
        csv_data = {
            'Address': [analysis.address],
            'Zone_ID': [analysis.zone_id],
            'Zone_Name': [analysis.zone_name],
            'Latitude': [analysis.coordinates[0]],
            'Longitude': [analysis.coordinates[1]],
            'Lot_Area_sqm': [analysis.lot_area],
            'Frontage_m': [analysis.frontage],
            'Depth_m': [analysis.depth],
            'Max_Buildable_Area_sqm': [analysis.max_buildable_area],
            'Max_Height_m': [analysis.max_building_height],
            'Coverage_Percentage': [analysis.coverage_percentage],
            'Front_Setback_m': [analysis.setbacks.get('front', 0)],
            'Side_Setback_Primary_m': [analysis.setbacks.get('side_primary', 0)],
            'Side_Setback_Secondary_m': [analysis.setbacks.get('side_secondary', 0)],
            'Rear_Setback_m': [analysis.setbacks.get('rear', 0)],
            'Is_Conservation_Area': [analysis.is_conservation_area],
            'Is_Heritage_Property': [analysis.is_heritage_property],
            'Arborist_Required': [analysis.arborist_required],
            'Confidence_Score': [analysis.confidence_score],
            'Analysis_Timestamp': [analysis.analysis_timestamp],
            'Recommendations_Count': [len(analysis.recommendations)],
            'Special_Provisions': ['; '.join(analysis.special_provisions)]
        }
        
        # Add compliance status columns
        for rule, status in analysis.compliance_status.items():
            csv_data[f'Compliant_{rule.title()}'] = [status]
        
        df = pd.DataFrame(csv_data)
        df.to_csv(output_path, index=False)
        
        return output_path
    
    def create_visualization_charts(self, analysis) -> Dict[str, str]:
        """Create visualization charts for the analysis"""
        
        charts = {}
        
        # 1. Lot Utilization Chart
        fig_utilization = go.Figure()
        
        total_area = analysis.lot_area
        buildable_area = analysis.max_buildable_area
        unbuildable_area = total_area - buildable_area
        
        fig_utilization.add_trace(go.Bar(
            x=['Buildable Area', 'Unbuildable Area'],
            y=[buildable_area, unbuildable_area],
            marker_color=['#2E8B57', '#CD5C5C'],
            text=[f'{buildable_area:.1f} m²', f'{unbuildable_area:.1f} m²'],
            textposition='auto'
        ))
        
        fig_utilization.update_layout(
            title='Lot Area Utilization',
            xaxis_title='Area Type',
            yaxis_title='Area (m²)',
            showlegend=False
        )
        
        charts['utilization'] = fig_utilization.to_json()
        
        # 2. Setback Requirements Chart
        setbacks = analysis.setbacks
        if setbacks:
            fig_setbacks = go.Figure()
            
            setback_names = list(setbacks.keys())
            setback_values = list(setbacks.values())
            
            fig_setbacks.add_trace(go.Bar(
                x=setback_names,
                y=setback_values,
                marker_color='#4682B4',
                text=[f'{v:.1f} m' for v in setback_values],
                textposition='auto'
            ))
            
            fig_setbacks.update_layout(
                title='Required Setbacks',
                xaxis_title='Setback Type',
                yaxis_title='Distance (m)',
                showlegend=False
            )
            
            charts['setbacks'] = fig_setbacks.to_json()
        
        return charts

class ReportManager:
    """Manages report generation and storage"""
    
    def __init__(self, output_directory: str = "reports"):
        self.output_directory = output_directory
        self.generator = AdvancedReportGenerator()
        
        # Create output directory if it doesn't exist
        import os
        os.makedirs(output_directory, exist_ok=True)
    
    def generate_all_formats(self, property_analysis, base_filename: str) -> Dict[str, str]:
        """Generate reports in all available formats"""
        
        import os
        generated_reports = {}
        
        formats = {
            'pdf': 'pdf',
            'html': 'html',
            'json': 'json',
            'csv': 'csv'
        }
        
        for format_name, extension in formats.items():
            output_path = os.path.join(
                self.output_directory, 
                f"{base_filename}.{extension}"
            )
            
            try:
                generated_path = self.generator.generate_comprehensive_report(
                    property_analysis, output_path, format_name
                )
                generated_reports[format_name] = generated_path
                logger.info(f"Generated {format_name.upper()} report: {generated_path}")
                
            except Exception as e:
                logger.error(f"Failed to generate {format_name} report: {e}")
                generated_reports[format_name] = None
        
        return generated_reports
    
    def create_summary_dashboard(self, multiple_analyses: List) -> str:
        """Create a dashboard summarizing multiple property analyses"""
        
        if not multiple_analyses:
            return ""
        
        # Create comparative analysis
        comparison_data = []
        for analysis in multiple_analyses:
            comparison_data.append({
                'address': analysis.address,
                'zone': analysis.zone_id,
                'lot_area': analysis.lot_area,
                'max_buildable': analysis.max_buildable_area,
                'coverage': analysis.coverage_percentage,
                'confidence': analysis.confidence_score
            })
        
        df = pd.DataFrame(comparison_data)
        
        # Generate comparison charts
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Lot Areas', 'Buildable Areas', 'Coverage Limits', 'Confidence Scores')
        )
        
        # Lot areas
        fig.add_trace(
            go.Bar(x=df['address'], y=df['lot_area'], name='Lot Area'),
            row=1, col=1
        )
        
        # Buildable areas
        fig.add_trace(
            go.Bar(x=df['address'], y=df['max_buildable'], name='Max Buildable'),
            row=1, col=2
        )
        
        # Coverage limits
        fig.add_trace(
            go.Bar(x=df['address'], y=df['coverage'], name='Coverage %'),
            row=2, col=1
        )
        
        # Confidence scores
        fig.add_trace(
            go.Bar(x=df['address'], y=df['confidence'], name='Confidence'),
            row=2, col=2
        )
        
        fig.update_layout(height=800, showlegend=False, title_text="Property Comparison Dashboard")
        
        dashboard_path = os.path.join(self.output_directory, "comparison_dashboard.html")
        fig.write_html(dashboard_path)
        
        return dashboard_path
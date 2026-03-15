"""
Report generation for metadata removal operations
"""
import json
import os
from datetime import datetime
from typing import Dict, List, Optional


class Reporter:
    """Generate reports for metadata removal operations"""
    
    def __init__(self):
        """Initialize reporter"""
        self.reports = []
    
    def create_report(self, file_path: str, metadata_before: Dict, 
                     metadata_after: Dict, success: bool, 
                     error: Optional[str] = None) -> Dict:
        """Create a report for a single file operation"""
        report = {
            'file_path': file_path,
            'timestamp': datetime.now().isoformat(),
            'success': success,
            'metadata_before': metadata_before,
            'metadata_after': metadata_after,
            'metadata_removed': len(metadata_before) - len(metadata_after),
            'error': error
        }
        
        self.reports.append(report)
        return report
    
    def create_batch_report(self, results: Dict, file_list: List[str]) -> Dict:
        """Create a summary report for batch processing"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'total_files': results.get('total', 0),
                'processed': results.get('processed', 0),
                'successful': results.get('successful', 0),
                'failed': results.get('failed', 0)
            },
            'files': file_list,
            'errors': results.get('errors', [])
        }
        
        return report
    
    def save_report_json(self, report: Dict, output_path: str) -> bool:
        """Save report as JSON file"""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            return True
        except Exception:
            return False
    
    def save_report_html(self, report: Dict, output_path: str) -> bool:
        """Save report as HTML file"""
        try:
            html_content = self._generate_html_report(report)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            return True
        except Exception:
            return False
    
    def _generate_html_report(self, report: Dict) -> str:
        """Generate HTML report content"""
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Metadata Removal Report</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
            padding: 20px;
            color: #333;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 2em;
            margin-bottom: 10px;
        }}
        
        .summary {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 30px;
            background: #f8f9fa;
        }}
        
        .stat-card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            text-align: center;
        }}
        
        .stat-card h3 {{
            color: #667eea;
            font-size: 2em;
            margin-bottom: 10px;
        }}
        
        .stat-card p {{
            color: #666;
            font-size: 0.9em;
            text-transform: uppercase;
        }}
        
        .details {{
            padding: 30px;
        }}
        
        .file-item {{
            background: #f8f9fa;
            padding: 15px;
            margin-bottom: 15px;
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }}
        
        .file-item.error {{
            border-left-color: #e74c3c;
        }}
        
        .file-path {{
            font-weight: bold;
            color: #333;
            margin-bottom: 5px;
        }}
        
        .error-message {{
            color: #e74c3c;
            font-size: 0.9em;
            margin-top: 5px;
        }}
        
        .success {{
            color: #27ae60;
        }}
        
        .failed {{
            color: #e74c3c;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔒 Metadata Removal Report</h1>
            <p>Generated on {report.get('timestamp', 'N/A')}</p>
        </div>
        
        <div class="summary">
            <div class="stat-card">
                <h3>{report['summary']['total_files']}</h3>
                <p>Total Files</p>
            </div>
            <div class="stat-card">
                <h3 class="success">{report['summary']['successful']}</h3>
                <p>Successful</p>
            </div>
            <div class="stat-card">
                <h3 class="failed">{report['summary']['failed']}</h3>
                <p>Failed</p>
            </div>
        </div>
        
        <div class="details">
            <h2 style="margin-bottom: 20px;">Processed Files</h2>
"""
        
        # Add file details
        if report.get('errors'):
            for error in report['errors']:
                html += f"""
            <div class="file-item error">
                <div class="file-path">{error.get('file', 'Unknown')}</div>
                <div class="error-message">❌ Error: {error.get('error', 'Unknown error')}</div>
            </div>
"""
        
        for file_path in report.get('files', []):
            if not any(error.get('file') == file_path for error in report.get('errors', [])):
                html += f"""
            <div class="file-item">
                <div class="file-path">{file_path}</div>
                <div style="color: #27ae60; margin-top: 5px;">✓ Metadata successfully removed</div>
            </div>
"""
        
        html += """
        </div>
    </div>
</body>
</html>
"""
        return html
    
    def get_summary_text(self, report: Dict) -> str:
        """Get a text summary of the report"""
        summary = f"""
Metadata Removal Report
Generated: {report.get('timestamp', 'N/A')}

Summary:
- Total Files: {report['summary']['total_files']}
- Successful: {report['summary']['successful']}
- Failed: {report['summary']['failed']}

"""
        
        if report.get('errors'):
            summary += "\nErrors:\n"
            for error in report['errors']:
                summary += f"- {error.get('file', 'Unknown')}: {error.get('error', 'Unknown error')}\n"
        
        return summary

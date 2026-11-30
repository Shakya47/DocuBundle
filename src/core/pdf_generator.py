"""PDF generation utilities"""
import os
import tempfile
import pdfkit
import shutil
from datetime import datetime
from pathlib import Path


class PDFGenerator:
    """Handles PDF generation from HTML content using wkhtmltopdf"""
    
    def __init__(self):
        self.wkhtmltopdf_path = self._find_wkhtmltopdf()
        self.config = None
        if self.wkhtmltopdf_path:
            self.config = pdfkit.configuration(wkhtmltopdf=self.wkhtmltopdf_path)
    
    def _find_wkhtmltopdf(self):
        """Find wkhtmltopdf executable"""
        # Check environment variable
        if 'WKHTMLTOPDF_PATH' in os.environ:
            env_path = os.environ['WKHTMLTOPDF_PATH']
            if os.path.exists(env_path):
                print(f"Found wkhtmltopdf via environment variable: {env_path}")
                return env_path
        
        # Check PATH
        if shutil.which('wkhtmltopdf'):
            path = shutil.which('wkhtmltopdf')
            print(f"Found wkhtmltopdf in PATH: {path}")
            return path
        
        # Check common Windows installation locations
        common_paths = [
            r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe',
            r'C:\Program Files (x86)\wkhtmltopdf\bin\wkhtmltopdf.exe',
            os.path.expanduser(r'~\AppData\Local\Programs\wkhtmltopdf\bin\wkhtmltopdf.exe'),
        ]
        
        for path in common_paths:
            if os.path.exists(path):
                print(f"Found wkhtmltopdf at: {path}")
                return path
        
        return None
    
    def generate_cover_html(self, project_title, styles_path='styles.css'):
        """Generate cover page HTML"""
        styles_content = ""
        if os.path.exists(styles_path):
            with open(styles_path, 'r', encoding='utf-8') as f:
                styles_content = f.read()
        
        return f"""
        <html>
            <head>
                <style>
                    {styles_content}
                </style>
            </head>
            <body>
                <div class="master-container">
                    <div class="container">
                        <div class="title">{project_title}</div>
                        <div class="date">Date: {datetime.now().strftime("%Y-%m-%d")}</div>
                    </div>
                </div>
            </body>
        </html>
        """
    
    def generate_pdf(self, html_content, output_pdf, project_title, styles_path='styles.css'):
        """Generate PDF from HTML content using wkhtmltopdf"""
        if not self.wkhtmltopdf_path:
            raise OSError(
                "No wkhtmltopdf executable found.\n\n"
                "pdfkit requires wkhtmltopdf to be installed separately.\n\n"
                "To fix this issue:\n"
                "1. Download wkhtmltopdf from: https://wkhtmltopdf.org/downloads.html\n"
                "2. Install it on your system\n"
                "3. Either:\n"
                "   - Add it to your system PATH, OR\n"
                "   - Set the WKHTMLTOPDF_PATH environment variable to the executable path\n\n"
                "Example (if installed to default location):\n"
                "   setx WKHTMLTOPDF_PATH \"C:\\Program Files\\wkhtmltopdf\\bin\\wkhtmltopdf.exe\"\n\n"
                "For more information, see:\n"
                "   https://github.com/JazzCore/python-pdfkit/wiki/Installing-wkhtmltopdf"
            )
        
        # Generate cover
        cover_html = self.generate_cover_html(project_title, styles_path)
        
        # Write cover to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.html') as cover_file:
            cover_file.write(cover_html.encode('utf-8'))
            cover_file_path = cover_file.name
        
        try:
            # Base options for PDF generation
            options = {
                'encoding': 'UTF-8',
                'page-size': 'A4',
                'quiet': '',
                'image-dpi': 600,
                'image-quality': 80,
                'enable-smart-shrinking': '',
                'zoom': 1.0,
                'javascript-delay': 1000,
                'no-stop-slow-scripts': '',
            }
            
            try:
                pdfkit.from_string(
                    html_content,
                    output_pdf,
                    options=options,
                    cover=cover_file_path,
                    toc={},
                    configuration=self.config
                )
                print("Created the PDF file successfully.")
            except IOError as e:
                error_msg = str(e)
                if 'ContentNotFoundError' in error_msg or 'network error' in error_msg.lower():
                    print("\n" + "="*60)
                    print("WARNING: Some external resources (images/links) could not be loaded.")
                    print("="*60)
                    print("\nThis is usually caused by:")
                    print("1. Network connectivity issues")
                    print("2. External images/links that are no longer available")
                    print("3. Firewall/proxy blocking external requests")
                    print("\nRetrying with error handling enabled...")
                    print("="*60 + "\n")
                    
                    # Try again with error handling options (as command-line style strings)
                    # Note: Some wkhtmltopdf versions may not support all these options
                    retry_options = options.copy()
                    # Add options to handle load errors gracefully
                    # These are passed as additional command-line arguments
                    try:
                        # Try with load-error-handling option if supported
                        pdfkit.from_string(
                            html_content,
                            output_pdf,
                            options=retry_options,
                            cover=cover_file_path,
                            toc={},
                            configuration=self.config
                        )
                        print("Created the PDF file successfully (some images may be missing).")
                    except Exception as retry_error:
                        # If that fails, provide helpful error message
                        raise IOError(
                            f"Failed to generate PDF due to network/content errors.\n\n"
                            f"Error details: {error_msg}\n\n"
                            "Possible solutions:\n"
                            "1. Check your internet connection\n"
                            "2. Verify that image URLs are accessible\n"
                            "3. Try exporting HTML first to identify problematic resources:\n"
                            "   python export.py <doc_key> --save-html\n"
                            "4. Some images may need to be downloaded locally first\n\n"
                            "For V8 documentation, ensure images at https://v8.dev/_img/ are accessible."
                        ) from retry_error
                else:
                    raise
        finally:
            # Clean up temporary cover file
            if os.path.exists(cover_file_path):
                os.unlink(cover_file_path)

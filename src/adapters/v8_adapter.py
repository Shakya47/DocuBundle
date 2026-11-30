"""V8 Engine documentation adapter"""
from src.adapters.base_adapter import BaseAdapter
import re


class V8Adapter(BaseAdapter):
    """Adapter for V8 Engine documentation"""
    
    def __init__(self, config, doc_key='v8'):
        super().__init__(config, doc_key)
    
    def process_files(self):
        """Process all documentation files and generate HTML"""
        # First get the HTML from base adapter
        html_all_content, toc_html, html_all_pages_content = super().process_files()
        
        # V8 uses markdown image syntax, so we need to convert those to absolute URLs
        # Pattern: ![alt](path) or [![alt](path)](link)
        html_all_content = self._process_markdown_images(html_all_content)
        
        return html_all_content, toc_html, html_all_pages_content
    
    def _process_markdown_images(self, html_content):
        """Convert markdown image syntax to absolute URLs in HTML"""
        if not self.config.get('change_img_url', False) or not self.image_handler.base_path:
            return html_content
        
        base_url = self.image_handler.base_path  # Should be "https://v8.dev"
        
        # Pattern for markdown images in HTML: <img src="path" alt="...">
        # V8 images are hosted at https://v8.dev/_img/docs/...
        def replace_img_src(match):
            src = match.group(1)
            # If it's already an absolute URL, skip it
            if src.startswith('http://') or src.startswith('https://'):
                return match.group(0)
            
            # Handle different path formats
            if src.startswith('/_img/'):
                # Already has /_img/ prefix, e.g., /_img/docs/hidden-classes/drawing-one.svg
                # Just prepend the base URL (https://v8.dev)
                absolute_path = f"{base_url}{src}"
            elif src.startswith('/docs/'):
                # Absolute path from root, e.g., /docs/hidden-classes/drawing-one.svg
                # V8 images are at /_img/docs/..., so convert /docs/ to /_img/docs/
                absolute_path = f"{base_url}{src.replace('/docs/', '/_img/docs/')}"
            elif src.startswith('_img/'):
                # Relative path starting with _img/, e.g., _img/docs/hidden-classes/drawing-one.svg
                absolute_path = f"{base_url}/{src}"
            elif src.startswith('docs/'):
                # Relative path starting with docs/, e.g., docs/hidden-classes/drawing-one.svg
                absolute_path = f"{base_url}/_img/{src}"
            else:
                # Other relative paths - assume they're relative to _img/docs/
                # This handles cases like "hidden-classes/drawing-one.svg"
                absolute_path = f"{base_url}/_img/docs/{src}"
            
            return f'src="{absolute_path}"'
        
        # Replace img src attributes
        pattern = r'src="([^"]+)"'
        html_content = re.sub(pattern, replace_img_src, html_content)
        
        return html_content


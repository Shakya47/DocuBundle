"""Image URL handling for documentation sources"""
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import unquote


class ImageHandler:
    """Handles image URL processing for different documentation sources"""
    
    def __init__(self, config):
        self.config = config
        self.base_path = None
        self.path_args = config.get('image_path_args', '')
        self.change_img_url = config.get('change_img_url', False)
    
    def get_image_base_url(self, use_default=None):
        """Get the base URL for images, with optional dynamic detection"""
        if use_default is None:
            use_default = self.config.get('use_default_url', False)
        
        # If image URL changing is disabled, return None
        if not self.change_img_url:
            return None
        
        # If base URL is explicitly set in config, use it
        known_base_url = self.config.get('image_base_url')
        if known_base_url and use_default:
            print(f"Using configured base URL: {known_base_url}")
            return known_base_url
        
        # Try dynamic detection if URL is provided
        detection_url = self.config.get('image_detection_url')
        if detection_url and not use_default:
            try:
                return self._detect_image_base_url(detection_url)
            except Exception as e:
                print(f"Error detecting base URL: {e}")
                if known_base_url:
                    print(f"Using configured base URL: {known_base_url}")
                    return known_base_url
        
        # Fallback to configured URL
        if known_base_url:
            return known_base_url
        
        return None
    
    def _detect_image_base_url(self, url):
        """Dynamically detect the base URL for images from online documentation"""
        print(f"Analyzing documentation at {url} to find base URL...")
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        img_tags = soup.find_all('img')
        print(f"Found {len(img_tags)} image tags in online documentation")
        
        # Look for image URLs containing '/docs/'
        docs_urls = []
        for img in img_tags:
            src = img.get('src')
            if src and ("/docs/" in src or "%2Fdocs%2F" in src):
                if src.startswith('/_next/image'):
                    # Construct full URL if relative
                    base_domain = '/'.join(url.split('/')[:3])
                    src = base_domain + src
                docs_urls.append(unquote(src))
        
        print(f"Found {len(docs_urls)} image URLs containing '/docs/'")
        
        # Extract base URL
        for url in docs_urls:
            parts = url.split('/docs/')
            if len(parts) >= 2:
                base_url = parts[0]
                print(f"Found matching base URL: {base_url}")
                return base_url
        
        raise ValueError("Could not detect base URL from online documentation")
    
    def process_image_paths(self, md_content):
        """Replace relative image paths with absolute URLs"""
        if not self.change_img_url or not self.base_path:
            return md_content
        
        # Pattern to find image tags with src attributes
        pattern = r'src(?:Light|Dark)?="(.*?)"'
        
        def replace(match):
            relative_path = match.group(1)
            absolute_path = f'{self.base_path}{relative_path}{self.path_args}'
            return f'src="{absolute_path}"'
        
        return re.sub(pattern, replace, md_content)
    
    def initialize(self, use_default=None):
        """Initialize the image handler with base URL"""
        self.base_path = self.get_image_base_url(use_default)
        return self.base_path is not None


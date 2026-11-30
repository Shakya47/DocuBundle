"""Next.js documentation adapter"""
from src.adapters.base_adapter import BaseAdapter


class NextJSAdapter(BaseAdapter):
    """Adapter for Next.js documentation"""
    
    def __init__(self, config, doc_key='nextjs'):
        super().__init__(config, doc_key)
    
    def initialize_image_handler(self):
        """Initialize image handler with Next.js specific settings"""
        use_default = self.config.get('use_default_url', False)
        self.image_handler.initialize(use_default=use_default)


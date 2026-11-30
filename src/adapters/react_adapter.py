"""React documentation adapter"""
from src.adapters.base_adapter import BaseAdapter


class ReactAdapter(BaseAdapter):
    """Adapter for React documentation"""
    
    def __init__(self, config, doc_key='react'):
        super().__init__(config, doc_key)


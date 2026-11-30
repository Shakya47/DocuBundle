"""Angular documentation adapter"""
from src.adapters.base_adapter import BaseAdapter


class AngularAdapter(BaseAdapter):
    """Adapter for Angular documentation"""
    
    def __init__(self, config, doc_key='angular'):
        super().__init__(config, doc_key)


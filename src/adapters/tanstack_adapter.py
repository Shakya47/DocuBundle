"""TanStack Query documentation adapter"""
from src.adapters.base_adapter import BaseAdapter


class TanStackAdapter(BaseAdapter):
    """Adapter for TanStack Query documentation"""
    
    def __init__(self, config, doc_key='tanstack'):
        super().__init__(config, doc_key)


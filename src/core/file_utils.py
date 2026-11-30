"""File utility functions"""
import os

try:
    import chardet
    CHARDET_AVAILABLE = True
except ImportError:
    CHARDET_AVAILABLE = False


def detect_encoding(file_path):
    """Detect the encoding of a file"""
    if not CHARDET_AVAILABLE:
        return None
    
    try:
        with open(file_path, 'rb') as f:
            raw_data = f.read(10000)  # Read first 10KB for detection
            result = chardet.detect(raw_data)
            return result.get('encoding', None)
    except Exception:
        return None


def read_file_with_encoding(file_path, default_encoding='utf-8'):
    """Read a file with automatic encoding detection and fallback"""
    # Try common encodings in order
    encodings_to_try = [
        default_encoding,
        'utf-8',
        'utf-8-sig',  # UTF-8 with BOM
        'latin-1',
        'iso-8859-1',
        'cp1252',  # Windows-1252
        'gbk',  # Chinese
        'shift_jis',  # Japanese
    ]
    
    # Try to detect encoding first
    try:
        detected = detect_encoding(file_path)
        if detected and detected.lower() not in [e.lower() for e in encodings_to_try]:
            encodings_to_try.insert(1, detected)
    except Exception:
        pass
    
    # Try each encoding
    for encoding in encodings_to_try:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read(), encoding
        except (UnicodeDecodeError, LookupError):
            continue
    
    # If all else fails, try with error handling
    try:
        with open(file_path, 'r', encoding=default_encoding, errors='replace') as f:
            return f.read(), default_encoding
    except Exception:
        # Last resort: read as binary and decode with errors='replace'
        with open(file_path, 'rb') as f:
            content = f.read().decode(default_encoding, errors='replace')
            return content, default_encoding


def get_files_sorted(root_dir):
    """Get all files sorted with index files prioritized"""
    all_files = []
    
    for root, _, files in os.walk(root_dir):
        for file in files:
            full_path = os.path.join(root, file)
            
            # Prioritize 'index.mdx' or 'index.md' within the same folder
            modified_basename = '!!!' + file if file in ['index.mdx', 'index.md'] else file
            sort_key = os.path.join(root, modified_basename)
            
            all_files.append((full_path, sort_key))
    
    # Sort based on modified basename
    all_files.sort(key=lambda x: x[1])
    
    return [full_path for full_path, _ in all_files]


def is_file_open(file_path):
    """Check if a file is currently open in another process"""
    if not os.path.exists(file_path):
        return False
    
    try:
        with open(file_path, 'a'):
            pass
        return False
    except PermissionError:
        return True


"""Base adapter for documentation processing"""
import os
import re
from packaging import version
from pathlib import Path

from src.core.image_handler import ImageHandler
from src.core.markdown_processor import MarkdownProcessor
from src.core.git_handler import GitHandler
from src.core.file_utils import read_file_with_encoding
from src.core.file_utils import get_files_sorted
from src.core.markdown_links import rewrite_relative_links


class BaseAdapter:
    """Base class for documentation adapters"""
    
    def __init__(self, config, doc_key):
        self.config = config
        self.doc_key = doc_key
        self.image_handler = ImageHandler(config)
        self.markdown_processor = MarkdownProcessor()
        self.repo_dir = f"{doc_key}-docs"
        
    def get_repo_dir(self):
        """Get the repository directory name"""
        return self.repo_dir
    
    def clone_repository(self):
        """Clone the documentation repository"""
        repo_url = self.config['repo_url']
        branch = self.config['branch']
        docs_dir = self.config['docs_dir']
        
        print("--------------------------------------------------------")
        print(f"Cloning {self.config['name']} repository...")
        GitHandler.clone_repo(repo_url, branch, docs_dir, self.repo_dir)
    
    def initialize_image_handler(self):
        """Initialize image handler if needed"""
        if self.config.get('change_img_url', False):
            self.image_handler.initialize()
    
    def process_files(self):
        """Process all documentation files and generate HTML"""
        docs_dir = self.config['docs_dir']
        docs_dir_full_path = os.path.join(self.repo_dir, docs_dir)
        
        if not os.path.exists(docs_dir_full_path):
            raise FileNotFoundError(
                f"Documentation directory not found: {docs_dir_full_path}\n"
                "Please ensure the repository was cloned successfully."
            )
        
        files_to_process = get_files_sorted(docs_dir_full_path)
        return self._process_files_to_html(files_to_process, docs_dir)

    def get_markdown_content(self):
        """Read all documentation source files into one Markdown document"""
        docs_dir_full_path = os.path.join(self.repo_dir, self.config['docs_dir'])
        if not os.path.exists(docs_dir_full_path):
            raise FileNotFoundError(
                f"Documentation directory not found: {docs_dir_full_path}\n"
                "Please ensure the repository was cloned successfully."
            )

        sections = []
        for file_path in get_files_sorted(docs_dir_full_path):
            if Path(file_path).suffix.lower() not in ('.md', '.mdx'):
                continue
            md_content, _ = read_file_with_encoding(file_path)
            sections.append(
                rewrite_relative_links(
                    md_content, file_path, self.repo_dir, self.config
                ).rstrip()
            )

        return "\n\n".join(sections)
    
    def _process_files_to_html(self, files, docs_dir):
        """Convert markdown files to HTML"""
        toc = ""
        html_all_pages_content = ""
        
        # Load styles
        styles_path = Path(__file__).parent.parent.parent / "styles.css"
        styles_content = ""
        if styles_path.exists():
            with open(styles_path, 'r', encoding='utf-8') as f:
                styles_content = f.read()
        
        html_header = f"""
        <html>
        <head>
            <style>
                {styles_content}
            </style>
        </head>
        <body>
        """
        
        numbering = [0]
        
        for index, file_path in enumerate(files):
            data = {}
            # Read file with encoding detection and fallback
            try:
                md_content, encoding = read_file_with_encoding(file_path)
            except Exception as e:
                print(f"Warning: Could not read file {file_path}: {e}")
                print(f"Skipping this file...")
                continue
            
            # Process image paths if needed
            if self.config.get('change_img_url', False):
                md_content = self.image_handler.process_image_paths(md_content)
            
            # Process code blocks
            md_content = self.markdown_processor.preprocess_code_blocks(md_content)
            
            # Parse frontmatter
            frontmatter, md_content = self.markdown_processor.parse_frontmatter(md_content)
            
            if frontmatter:
                # Preprocess frontmatter
                frontmatter, html_tags = self.markdown_processor.preprocess_frontmatter(frontmatter)
                
                # Parse YAML
                data = self.markdown_processor.safe_load_frontmatter(frontmatter)
                if data is not None:
                    data = self.markdown_processor.restore_html_tags(data, html_tags)
                    
                    # Calculate depth and TOC
                    rel_path = os.path.relpath(file_path, os.path.join(self.repo_dir, docs_dir))
                    depth = rel_path.count(os.sep)
                    file_basename = os.path.basename(file_path)
                    
                    if file_basename.startswith("index.") and depth > 0:
                        depth -= 1
                    
                    indent = '&nbsp;' * 5 * depth
                    
                    # Numbering
                    while len(numbering) <= depth:
                        numbering.append(0)
                    
                    numbering[depth] += 1 if index > 0 else 0
                    
                    for i in range(depth + 1, len(numbering)):
                        numbering[i] = 0
                    
                    toc_numbering = f"{'.'.join(map(str, numbering[:depth + 1]))}"
                    toc_title = data.get('title', os.path.splitext(file_basename)[0].title())
                    toc_full_title = f"{toc_numbering} - {toc_title}" if index > 0 else f"{toc_title}"
                    toc += f"{indent}<a href='#{toc_full_title}'>{toc_full_title}</a><br/>"
                    
                    # Generate page content
                    html_page_content = f"""
                    <h1>{toc_full_title}</h1>
                    <div class="doc-path"><p>Documentation path: {file_path.replace(chr(92),'/').replace('.mdx', '').replace('.md', '').replace(self.repo_dir + '/' + docs_dir,'')}</p></div>
                    <p><strong>Description:</strong> {data.get('description', 'No description')}</p>
                    """
                    
                    source = data.get('source')
                    if source:
                        if isinstance(source, dict):
                            html_page_content += f"""
                        <p><strong>Refer to:</strong> "{source}"</p>
                            """
                        elif isinstance(source, str):
                            html_page_content += f"""
                        <p><strong>Refer to:</strong> "{source}"</p>
                            """
                        elif isinstance(source, list):
                            html_page_content += f"""
                        <p><strong>Refer to:</strong> {', '.join([str(s) for s in source])}</p>
                            """
                    
                    related = data.get('related')
                    if related:
                        html_page_content += """
                        <div style="margin-left:20px;">
                            <p><strong>Related:</strong></p>
                        """
                        # Handle related as dictionary
                        if isinstance(related, dict):
                            html_page_content += f"""
                            <p><strong>Title:</strong> {related.get('title', 'Related')}</p>
                            <p><strong>Related Description:</strong> {related.get('description', 'No related description')}</p>
                            """
                            links = related.get('links', [])
                            if links:
                                html_page_content += """
                            <p><strong>Links:</strong></p>
                            <ul>
                            """
                                html_page_content += ''.join([f'<li>{link}</li>' for link in links])
                                html_page_content += """
                            </ul>
                            """
                        # Handle related as list
                        elif isinstance(related, list):
                            html_page_content += """
                            <ul>
                            """
                            for item in related:
                                if isinstance(item, dict):
                                    title = item.get('title', '')
                                    url = item.get('url', item.get('link', ''))
                                    if title and url:
                                        html_page_content += f'<li><a href="{url}">{title}</a></li>'
                                    elif title:
                                        html_page_content += f'<li>{title}</li>'
                                    elif url:
                                        html_page_content += f'<li><a href="{url}">{url}</a></li>'
                                elif isinstance(item, str):
                                    html_page_content += f'<li>{item}</li>'
                            html_page_content += """
                            </ul>
                            """
                        # Handle related as string
                        elif isinstance(related, str):
                            html_page_content += f'<p>{related}</p>'
                        
                        html_page_content += """
                        </div>
                        """
                    html_page_content += '</br>'
                else:
                    html_page_content = ""
            else:
                html_page_content = ""
            
            # Convert markdown to HTML
            if not (data and data.get('source', {})):
                html_page_content += self.markdown_processor.convert_to_html(md_content)
            
            html_all_pages_content += html_page_content
            
            # Add page break
            if index < len(files) - 1:
                html_all_pages_content += '<div class="page-break"></div>'
        
        # Add TOC
        toc_html = f"""<div style="padding-bottom: 10px"><div style="padding-bottom: 20px"><h1>Table of Contents</h1></div>{toc}</div><div style="page-break-before: always;">"""
        html_all_content = toc_html + html_all_pages_content
        
        # Finalize HTML
        html_all_pages_content = html_header + html_all_pages_content + "</body></html>"
        toc_html = html_header + toc_html + "</body></html>"
        html_all_content = html_header + html_all_content + "</body></html>"
        
        return html_all_content, toc_html, html_all_pages_content
    
    def find_latest_version(self, html_content):
        """Find the latest version in HTML content"""
        version_pattern = self.config.get('version_pattern', r"v(\d+\.\d+\.\d+)")
        pattern = re.compile(version_pattern)
        versions = pattern.findall(html_content)
        unique_versions = sorted(set(versions), key=lambda v: version.parse(v), reverse=True)
        return unique_versions[0] if unique_versions else None
    
    def get_output_filename(self, html_content):
        """Generate output filename based on version"""
        latest_version = self.find_latest_version(html_content)
        doc_name = self.config['name'].replace(' ', '_')
        
        if latest_version:
            from datetime import datetime
            return f"{doc_name}_Docs_v{latest_version}_{datetime.now().strftime('%Y-%m-%d')}.pdf"
        else:
            from datetime import datetime
            return f"{doc_name}_Documentation_{datetime.now().strftime('%Y-%m-%d')}.pdf"
    
    def get_project_title(self, html_content):
        """Generate project title based on version"""
        latest_version = self.find_latest_version(html_content)
        doc_name = self.config['name']
        
        if latest_version:
            return f"{doc_name} Documentation v{latest_version}"
        else:
            return f"{doc_name} Documentation"


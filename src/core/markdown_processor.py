"""Markdown processing utilities"""
import re
import html
import yaml
import markdown


class MarkdownProcessor:
    """Processes markdown content with various transformations"""
    
    @staticmethod
    def preprocess_code_blocks(md_content):
        """Process extended code blocks with filename and language attributes"""
        pattern = r'```(\w+)?\s+filename="([^"]+)"((?:\s+[\w\{\}\d\,\-]+)*)\n(.*?)```'
        
        def replace(match):
            language = match.group(1) if match.group(1) else ''
            filename = match.group(2)
            attributes = match.group(3) or ''
            code_block = match.group(4)
            
            header = f'<div class="code-header"><i>{filename} ({language})</i>'
            if attributes.strip():
                header += f' <span class="code-attributes">{attributes.strip()}</span>'
            header += '</div>'
            
            return f'{header}\n```{language}\n{code_block}\n```'
        
        return re.sub(pattern, replace, md_content, flags=re.DOTALL)
    
    @staticmethod
    def parse_frontmatter(md_content):
        """Parse YAML frontmatter from markdown content"""
        lines = md_content.split('\n')
        if lines[0].strip() == '---':
            try:
                end_of_frontmatter = lines.index('---', 1)
                frontmatter = '\n'.join(lines[1:end_of_frontmatter])
                content = '\n'.join(lines[end_of_frontmatter + 1:])
                return frontmatter, content
            except ValueError:
                # No closing --- found
                return None, md_content
        return None, md_content
    
    @staticmethod
    def preprocess_frontmatter(frontmatter):
        """Replace HTML tags in frontmatter with placeholders"""
        html_tags = {}
        
        def replace_tag(match):
            tag = match.group(0)
            placeholder = f"HTML_TAG_{len(html_tags)}"
            html_tags[placeholder] = tag
            return placeholder
        
        modified_frontmatter = re.sub(r'<[^>]+>', replace_tag, frontmatter)
        return modified_frontmatter, html_tags
    
    @staticmethod
    def safe_load_frontmatter(frontmatter_content):
        """Safely load YAML frontmatter"""
        try:
            return yaml.safe_load(frontmatter_content)
        except yaml.YAMLError:
            return None
    
    @staticmethod
    def restore_html_tags(parsed_data, html_tags):
        """Restore HTML tags in parsed frontmatter data"""
        if isinstance(parsed_data, dict):
            for key, value in parsed_data.items():
                if isinstance(value, str):
                    for placeholder, tag in html_tags.items():
                        value = value.replace(placeholder, tag)
                    value = html.escape(value)
                    parsed_data[key] = value
        return parsed_data
    
    @staticmethod
    def convert_to_html(md_content, escape_code_blocks=True):
        """Convert markdown to HTML with proper escaping"""
        if escape_code_blocks:
            # Escape HTML in code blocks
            code_block_pattern = re.compile(r'```.*?```', re.DOTALL)
            
            def escape_code_block(match):
                code_block = match.group(0)
                escaped_content = re.sub(r'<', '&lt;', code_block)
                escaped_content = re.sub(r'>', '&gt;', escaped_content)
                return escaped_content
            
            md_content = code_block_pattern.sub(escape_code_block, md_content)
        
        # Convert to HTML with extended features
        return markdown.markdown(
            md_content,
            extensions=[
                'fenced_code',
                'codehilite',
                'tables',
                'footnotes',
                'toc',
                'abbr',
                'attr_list',
                'def_list',
                'smarty',
                'admonition'
            ]
        )


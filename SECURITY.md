# Security Policy

## Supported Versions

We release patches for security vulnerabilities. Which versions are eligible for receiving such patches depends on the CVSS v3.0 Rating:

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |

## Reporting a Vulnerability

If you discover a security vulnerability, please send an email to [shakya47@users.noreply.github.com]. Please include:

- A description of the vulnerability
- Steps to reproduce the issue
- Potential impact
- Suggested fix (if any)

We will acknowledge receipt of your report within 48 hours and provide a more detailed response within 7 days.

## Security Best Practices

When using this tool:

1. **Verify Repository Sources**: Only use trusted documentation repositories
2. **Review Generated PDFs**: Check generated PDFs before sharing
3. **Keep Dependencies Updated**: Regularly update Python packages
4. **Network Security**: Be cautious when the tool accesses external resources

## Known Security Considerations

- The tool clones external Git repositories - ensure you trust the source
- The tool may download images from external URLs - verify image sources
- Generated PDFs may contain external links - review before distribution


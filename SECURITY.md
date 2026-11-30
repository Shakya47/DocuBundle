# Security

## Reporting a vulnerability

Please report security issues privately. Use [GitHub's private vulnerability reporting](https://github.com/Shakya47/DocuBundle/security/advisories/new) if it is enabled for this repository. If it is unavailable, contact the maintainer through [GitHub](https://github.com/Shakya47) before sharing technical details publicly.

Do not include credentials, access tokens, or private user data in reports or issue comments.

## Security considerations

DocuBundle clones configured Git repositories, reads their documentation files, and may retrieve remote images. PDF generation uses `wkhtmltopdf`. Only export sources you trust, keep dependencies current, and review generated files before redistributing them.

Security fixes are made against the latest published release or, when no release is available, the `main` branch.

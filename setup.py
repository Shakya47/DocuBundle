"""Setup configuration for DocuBundle"""
from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

# Read requirements
requirements_file = Path(__file__).parent / "requirements.txt"
requirements = []
if requirements_file.exists():
    requirements = [
        line.strip()
        for line in requirements_file.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    ]

setup(
    name="docubundle",
    version="1.0.0",
    author="Shakya47",
    author_email="shakya47@users.noreply.github.com",
    description="Export documentation from various sources to PDF, HTML, and Markdown",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/shakya47/docs-downloader",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Documentation",
        "Topic :: Software Development :: Documentation",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.7",
    install_requires=requirements,
    extras_require={
        "mcp": ["mcp>=1.0.0,<2.0.0"],
    },
    entry_points={
        "console_scripts": [
            "docubundle=src.cli.export_cli:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["config/*.json", "*.css"],
    },
)


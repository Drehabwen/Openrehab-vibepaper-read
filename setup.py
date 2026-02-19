
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="pdf2md-workflow",
    version="0.1.0",
    packages=find_packages(),
    description="A componentized PDF to Markdown conversion workflow",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Drehabwen",
    author_email="drehabwen@example.com",
    url="https://github.com/Drehabwen/Openrehab-vibepaper-read",
    project_urls={
        "Bug Tracker": "https://github.com/Drehabwen/Openrehab-vibepaper-read/issues",
        "Documentation": "https://github.com/Drehabwen/Openrehab-vibepaper-read#readme",
        "Source Code": "https://github.com/Drehabwen/Openrehab-vibepaper-read",
    },
    license="MIT",
    python_requires=">=3.8",
    install_requires=[
        "PyMuPDF>=1.23.0",
        "pdfplumber>=0.10.0",
        "PyYAML>=6.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "black>=23.0",
            "flake8>=6.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "pdf2md = pdf2md_workflow.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Topic :: Text Processing",
        "Topic :: Scientific/Engineering",
    ],
    keywords=["pdf", "markdown", "conversion", "academic", "papers"],
)


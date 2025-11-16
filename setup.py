"""Setup configuration for TinyCoin."""

from setuptools import setup, find_packages

setup(
    name="tinycoin",
    version="0.1.0",
    description="Educational blockchain implementation in Python",
    author="TinyCoin Project",
    packages=find_packages(),
    python_requires=">=3.11",
    install_requires=[
        "ecdsa==0.18.0",
        "flask==3.0.0",
        "pytest==7.4.0",
        "pytest-cov==4.1.0",
    ],
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Education",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
)

from pathlib import Path

from setuptools import find_namespace_packages, setup


README = Path(__file__).with_name("README.md").read_text(encoding="utf-8")


setup(
    name="cli-anything-touchdesigner",
    version="0.1.0",
    description="CLI-Anything harness for controlling TouchDesigner through its Python API.",
    long_description=README,
    long_description_content_type="text/markdown",
    license="MIT",
    packages=find_namespace_packages(include=["cli_anything.*"]),
    include_package_data=True,
    package_data={"cli_anything.touchdesigner": ["skills/*.md", "utils/td_remote_bootstrap.py"]},
    install_requires=["click>=8.0"],
    entry_points={
        "console_scripts": [
            "cli-anything-touchdesigner=cli_anything.touchdesigner.touchdesigner_cli:cli",
        ],
    },
    python_requires=">=3.10",
)

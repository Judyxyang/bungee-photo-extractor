from setuptools import setup, find_packages

setup(
    name="bungee-photo-extractor",
    version="0.1.0",
    description="AI-powered bungee jump photo extractor and album generator",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "yt-dlp>=2024.1.0",
        "opencv-python>=4.8.0",
        "deepface>=0.0.90",
        "tf-keras>=2.16.0",
        "mediapipe>=0.10.0",
        "reportlab>=4.0.0",
        "Pillow>=10.0.0",
        "numpy>=1.24.0",
        "requests>=2.28.0",
    ],
    entry_points={
        "console_scripts": [
            "bungee-extract=main:main",
        ],
    },
)

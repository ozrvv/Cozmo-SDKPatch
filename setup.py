from setuptools import setup


setup(
    name="ozcozmo",
    version="1.0.0",
    packages=["ozcozmo"],
    entry_points={"console_scripts": ["ozcozmo=ozcozmo.cli:main"]},
)

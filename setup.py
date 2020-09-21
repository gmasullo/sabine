import setuptools
import sabine

with open("README.md", "r") as fh:
    long_description = fh.read()

setuptools.setup(
    name="sabine",
    version=sabine.__version__,
    author="gmasullo",
    author_email="gianni.masullo@gmail.com",
    description="A toy lexer/parser generator",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/gmasullo/sabine",
    # packages=setuptools.find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    entry_points={
        'console_scripts': [
            'sabine=sabine.BanksGenerator:do_work',
        ],
    },
    packages=['sabine', 'sabine/BanksBackends', 'sabine/BanksRunTime'],
    include_package_data=True
)

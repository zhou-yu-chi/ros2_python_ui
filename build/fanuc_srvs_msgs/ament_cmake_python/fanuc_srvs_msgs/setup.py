from setuptools import find_packages
from setuptools import setup

setup(
    name='fanuc_srvs_msgs',
    version='0.0.0',
    packages=find_packages(
        include=('fanuc_srvs_msgs', 'fanuc_srvs_msgs.*')),
)

********************
Library Installation
********************

To install this library via the `pip` package manager, simply run
``pip install streamdeck`` from a terminal. If you wish to connect to devices
over the network, additionally run ``pip install streamdeck[network]`` to
install the optional network dependencies.

The included examples require the PIL fork `pillow`, although it can be
swapped out if desired by the user application for any other image manipulation
library. This can also be installed with `pip` via ``pip install pillow``.

=====================
Library Backend Setup
=====================

The library core is structured so that it can use one of (potentially) several
alternative backends for the actual low level device communications. You will
need to install the dependencies appropriate to your chosen backend for the
library to work correctly.

**Backends:**

.. toctree::
    :glob:
    :maxdepth: 1

    backend_libusb_hidapi.rst
    backend_network.rst

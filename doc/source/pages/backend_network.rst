---------------
Network Backend
---------------

This is the network backend, for use with the StreamDeck Network Dock. This
handles automatic device discovery (via zeroconf/avahi/mDNS).

For this backend to work, ensure that your devices are on the same local
network as the device using this library, and that mDNS traffic between devices
on that network is allowed.

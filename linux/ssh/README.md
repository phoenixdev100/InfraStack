# SSH hardening

`sshd_config.hardening.conf` - drop-in for `/etc/ssh/sshd_config.d/`.

Key settings: no root login, no password auth, MaxAuthTries 3,
LoginGraceTime 30, AllowUsers restricted, X11 forwarding off.

Always keep a break-glass console/IPMI path before disabling password auth.

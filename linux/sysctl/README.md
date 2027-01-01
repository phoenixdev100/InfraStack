# sysctl hardening

`90-pib-hardening.conf` - kernel network/security parameters. Deploy via
Ansible `common` role or manually to `/etc/sysctl.d/`.

Covers: rp_filter, SYN cookies, redirect hardening, ASLR, protected
hardlinks/symlinks, martian logging.

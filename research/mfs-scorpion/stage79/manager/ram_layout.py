"""Source-storage addresses in fixed RAM2. Local overlay runs at #4000."""
ADDR=dict(copy_base=0xb000,shared_base=0xb3d0,menu_base=0xb520,helper_base=0xb558,extra_base=0xb7e0,active_base=0xb900,overlay_limit=0xbfd0)
assert sorted(ADDR.values())==list(ADDR.values())

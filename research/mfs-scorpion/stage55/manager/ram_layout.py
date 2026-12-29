"""Source-storage addresses in fixed RAM2. Local overlay runs at #4000."""
ADDR=dict(copy_base=0xb000,shared_base=0xb400,menu_base=0xb530,helper_base=0xb568,extra_base=0xb800,overlay_limit=0xbfd0)
assert sorted(ADDR.values())==list(ADDR.values())

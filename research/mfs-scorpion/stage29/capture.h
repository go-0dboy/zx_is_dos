/* Little-endian native capture, local use only. */
typedef struct {
 unsigned kind,a,f,bc,de,hl,ix,iy,sp,ret,table,list,end,dda7,f67d;
 unsigned post_a,post_f,post_bc,post_de,post_hl,post_sp,steps,glyphs,flags;
 unsigned char ix_before[16],ix_after[16],iy_before[64],iy_after[64],list_bytes[16],table_bytes[16],chars[64],attrs[64];
 unsigned char screen_before[6912],screen_after[6912],font[2048];
} LineCapture;

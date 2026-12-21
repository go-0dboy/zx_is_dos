/* Local emulator capture, little-endian 32-bit unsigned. */
typedef struct {
 unsigned a,f,bc,de,hl,ix,iy,sp;
 unsigned post_a,post_f,post_bc,post_de,post_hl,post_sp,steps,glyphs,renderer_flags;
 unsigned char ix_before[16],ix_after[16],iy_before[64],iy_after[64],saved_before[14],saved_after[14];
 unsigned char screen_before[6912],screen_after[6912],font[2048];
} FrameCapture;

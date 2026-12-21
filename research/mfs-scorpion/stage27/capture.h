/* Metadata for emulator-only capture of ROM2 glyph calls. No ROM bytes here. */
typedef struct {
 unsigned a,f,bc,de,hl,ix,iy,sp,ret,font;
 unsigned post_a,post_f,post_bc,post_de,post_hl,steps;
 unsigned char ix_before[16],ix_after[16],iy_before[16],iy_after[16];
 unsigned char screen_before[6912],screen_after[6912],font_bytes[2048];
} GlyphCapture;

/* Loaded into OpenJK by play.sh: asks SDL for a window with the real pixels of a Retina display.
   Build: clang -arch arm64 -dynamiclib -undefined dynamic_lookup -o hidpi.dylib hidpi.c */
#include <stdint.h>
extern void *SDL_CreateWindow( const char *title, int x, int y, int w, int h, uint32_t flags );
static void *dv_CreateWindow( const char *title, int x, int y, int w, int h, uint32_t flags )
{
	return SDL_CreateWindow( title, x, y, w, h, flags | 0x2000u /* SDL_WINDOW_ALLOW_HIGHDPI */ );
}
__attribute__(( used, section( "__DATA,__interpose" ) )) static struct { const void *to, *from; } dv_interpose = { (const void *)dv_CreateWindow, (const void *)SDL_CreateWindow };

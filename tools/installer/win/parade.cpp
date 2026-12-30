// Makes the figures of Empire Day out of the player's own Jedi Academy, for Windows. The same steps and numbers as ../parade.swift, which does it on the Mac: change both.
// Reads assets0 to assets3.pk3, writes one dv_parade.pk3. Nothing of it is ever passed on.
// PARADE_MAIN: a program of its own for tests on the Mac: parade <folder with assets0-3> <dv_parade.pk3>
#include "parade.h"
#include <algorithm>
#include <cctype>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <functional>
#include <map>
#include <set>
#include <stdexcept>
#include <vector>
#define STB_IMAGE_IMPLEMENTATION
#define STBI_ONLY_JPEG
#define STBI_ONLY_PNG
#define STBI_ONLY_TGA
#include "stb/stb_image.h"
#define STB_IMAGE_WRITE_IMPLEMENTATION
#include "stb/stb_image_write.h"

namespace fs = std::filesystem;
typedef std::string Bytes;
typedef std::vector<int> Ints;
static const double PI = 3.14159265358979323846;
[[noreturn]] static void fail( const std::string &s ) { throw std::runtime_error( s ); }

struct V3 { double x = 0, y = 0, z = 0; };
static V3 operator+( V3 a, V3 b ) { return { a.x+b.x, a.y+b.y, a.z+b.z }; }
static V3 operator-( V3 a, V3 b ) { return { a.x-b.x, a.y-b.y, a.z-b.z }; }
static V3 operator*( V3 a, double k ) { return { a.x*k, a.y*k, a.z*k }; }
static V3 operator*( V3 a, V3 b ) { return { a.x*b.x, a.y*b.y, a.z*b.z }; }
static V3 operator/( V3 a, double k ) { return { a.x/k, a.y/k, a.z/k }; }
static double dot( V3 a, V3 b ) { return a.x*b.x+a.y*b.y+a.z*b.z; }
static double len( V3 a ) { return std::sqrt( dot( a, a ) ); }
static V3 unit( V3 a ) { return a/len( a ); }
static V3 cross( V3 a, V3 b ) { return { a.y*b.z-a.z*b.y, a.z*b.x-a.x*b.z, a.x*b.y-a.y*b.x }; }
struct V2 { double x = 0, y = 0; };
struct M4 { double m[4][4] = {}; };
static M4 operator*( const M4 &a, const M4 &b ) { M4 r; for ( int i = 0; i < 4; i++ ) for ( int j = 0; j < 4; j++ ) for ( int k = 0; k < 4; k++ ) r.m[i][j] += a.m[i][k]*b.m[k][j]; return r; }

// ---- reading and writing pk3 (zip)

static int u16( const Bytes &d, size_t o ) { return (uint8_t)d.at( o ) | (uint8_t)d.at( o+1 ) << 8; }
static uint32_t u32( const Bytes &d, size_t o ) { return (uint32_t)u16( d, o ) | (uint32_t)u16( d, o+2 ) << 16; }
static int i32( const Bytes &d, size_t o ) { return (int32_t)u32( d, o ); }
static double f32( const Bytes &d, size_t o ) { uint32_t u = u32( d, o ); float f; memcpy( &f, &u, 4 ); return f; }
static std::string name64( const Bytes &d, size_t o ) { std::string s = d.substr( o, 64 ); return s.substr( 0, s.find( '\0' ) ); }
static std::string lower( std::string s ) { for ( char &c : s ) c = (char)tolower( (unsigned char)c ); return s; }

struct Pak
{
	struct At { uint32_t o, packed, size; int method; };
	mutable std::ifstream f; std::map<std::string, At> at;
	Bytes part( uint64_t o, size_t n ) const { Bytes b( n, 0 ); f.clear(); f.seekg( (std::streamoff)o ); f.read( &b[0], (std::streamsize)n ); if ( (size_t)f.gcount() != n ) fail( "a pk3 file is not complete" ); return b; }
	explicit Pak( const fs::path &p ) : f( p, std::ios::binary )
	{
		const uint64_t all = f ? (uint64_t)fs::file_size( p ) : 0;
		if ( all < 22 ) fail( p.filename().string() + " is not a pk3 file" );
		const size_t n = (size_t)std::min<uint64_t>( all, 66000 );
		const Bytes	end = part( all-n, n );
		const size_t e = end.rfind( "PK\x05\x06" );
		if ( e == Bytes::npos ) fail( p.filename().string() + " is not a pk3 file" );
		const Bytes dir = part( u32( end, e+16 ), u32( end, e+12 ) );
		size_t o = 0;
		for ( int i = u16( end, e+10 ); i > 0; i-- )
		{
			const int l = u16( dir, o+28 );
			at[lower( dir.substr( o+46, l ) )] = { u32( dir, o+42 ), u32( dir, o+20 ), u32( dir, o+24 ), u16( dir, o+10 ) };
			o += 46+l+u16( dir, o+30 )+u16( dir, o+32 );
		}
	}
	bool read( const std::string &n, Bytes &out ) const
	{
		auto it = at.find( n ); if ( it == at.end() ) return false;
		const At &a = it->second; const Bytes h = part( a.o, 30 ), raw = part( (uint64_t)a.o+30+u16( h, 26 )+u16( h, 28 ), a.packed );
		if ( !a.method ) { out = raw; return true; }
		out.assign( a.size, 0 );
		return stbi_zlib_decode_noheader_buffer( &out[0], (int)a.size, raw.data(), (int)raw.size() ) == (int)a.size;
	}
};
struct Paks
{
	std::vector<std::unique_ptr<Pak>> all;
	explicit Paks( const fs::path &dir ) { for ( int i : { 3, 2, 1, 0 } ) all.emplace_back( new Pak( dir / ( "assets"+std::to_string( i )+".pk3" ) ) ); }
	bool find( const std::string &n, Bytes &d ) const { for ( auto &p : all ) if ( p->read( lower( n ), d ) ) return true; return false; }
	Bytes read( const std::string &n ) const { Bytes d; if ( !find( n, d ) ) fail( "Jedi Academy has no file "+n ); return d; }
};
struct Out
{
	Bytes d;
	void i( std::initializer_list<int64_t> v ) { for ( int64_t x : v ) for ( int k = 0; k < 4; k++ ) d += (char)( ( (uint64_t)x >> ( 8*k ) ) & 255 ); }
	void s( std::initializer_list<int64_t> v ) { for ( int64_t x : v ) for ( int k = 0; k < 2; k++ ) d += (char)( ( (uint64_t)x >> ( 8*k ) ) & 255 ); }
	void f( std::initializer_list<double> v ) { for ( double x : v ) { float g = (float)x; uint32_t u; memcpy( &u, &g, 4 ); i( { u } ); } }
	void text( std::string t, size_t n ) { t.resize( std::min( t.size(), n-1 ) ); t.resize( n, 0 ); d += t; }
};
typedef std::vector<std::pair<std::string, Bytes>> Files;
static void writePak( const Files &files, const fs::path &to )
{
	uint32_t table[256]; for ( uint32_t i = 0; i < 256; i++ ) { uint32_t c = i; for ( int k = 0; k < 8; k++ ) c = c & 1 ? 0xedb88320u ^ ( c >> 1 ) : c >> 1; table[i] = c; }
	Out o, dir;
	for ( auto &e : files )
	{
		uint32_t c = ~0u; for ( unsigned char b : e.second ) c = table[( c^b ) & 255] ^ ( c >> 8 );
		const int64_t crc = (uint32_t)~c, n = (int64_t)e.first.size(), z = (int64_t)e.second.size(), at = (int64_t)o.d.size();
		o.i( { 0x04034b50 } ); o.s( { 10, 0, 0, 0, 0x21 } ); o.i( { crc, z, z } ); o.s( { n, 0 } ); o.d += e.first; o.d += e.second;
		dir.i( { 0x02014b50 } ); dir.s( { 10, 10, 0, 0, 0, 0x21 } ); dir.i( { crc, z, z } ); dir.s( { n, 0, 0, 0, 0 } ); dir.i( { 0, at } ); dir.d += e.first;
	}
	const int64_t at = (int64_t)o.d.size(), n = (int64_t)files.size(); o.d += dir.d; o.i( { 0x06054b50 } ); o.s( { 0, 0, n, n } ); o.i( { (int64_t)dir.d.size(), at } ); o.s( { 0 } );
	fs::path part = to; part += ".new";          // only a complete file gets the real name
	{ std::ofstream f( part, std::ios::binary ); f.write( o.d.data(), (std::streamsize)o.d.size() ); f.close(); if ( !f ) fail( "dv_parade.pk3 could not be written" ); }
	fs::rename( part, to );
}

// ---- skeleton and figures of the game

static std::vector<std::string> lines( const Bytes &d ) { std::vector<std::string> r; std::string l; for ( char c : d ) { if ( c == '\n' || c == '\r' ) { if ( !l.empty() ) r.push_back( l ); l.clear(); } else l += c; } if ( !l.empty() ) r.push_back( l ); return r; }
static bool number( const std::string &s, int &n ) { char *e; n = (int)strtol( s.c_str(), &e, 10 ); return !s.empty() && !*e; }

struct Skeleton
{
	Bytes d; int frames, count, pool; Ints parent; std::map<std::string, std::pair<int, int>> seq;
	explicit Skeleton( const Paks &p ) : d( p.read( "models/players/_humanoid/_humanoid.gla" ) )
	{
		frames = i32( d, 80 ); count = i32( d, 84 ); pool = i32( d, 88 );
		for ( int i = 0; i < count; i++ ) parent.push_back( i32( d, 100+i32( d, 100+4*i )+68 ) );
		for ( auto &l : lines( p.read( "models/players/_humanoid/animation.cfg" ) ) )
		{
			std::vector<std::string> w; std::string x; for ( char c : l+" " ) { if ( c == ' ' || c == '\t' ) { if ( !x.empty() ) w.push_back( x ); x.clear(); } else x += c; }
			int a, b; if ( w.size() > 2 && !w[0].compare( 0, 5, "BOTH_" ) && number( w[1], a ) && number( w[2], b ) ) seq[w[0]] = { a, b };
		}
	}
	std::pair<int, int> find( const std::string &n ) const { auto i = seq.find( n ); if ( i == seq.end() || i->second.second < 1 ) fail( "the movement "+n+" is missing" ); return i->second; }
	std::vector<M4> bones( int frame ) const
	{
		std::vector<M4> own( count ), done( count ); std::vector<char> has( count, 0 );
		for ( int b = 0; b < count; b++ )
		{
			const size_t o = frames+( (size_t)frame*count+b )*3, q = pool+14*(size_t)( u16( d, o ) | (uint8_t)d.at( o+2 ) << 16 );
			double c[7]; for ( int k = 0; k < 7; k++ ) c[k] = u16( d, q+2*k );
			const double w = c[0]/16383-2, x = c[1]/16383-2, y = c[2]/16383-2, z = c[3]/16383-2;
			const double r[4][4] = { { 1-2*( y*y+z*z ), 2*( x*y-w*z ), 2*( x*z+w*y ), c[4]/64-512 }, { 2*( x*y+w*z ), 1-2*( x*x+z*z ), 2*( y*z-w*x ), c[5]/64-512 }, { 2*( x*z-w*y ), 2*( y*z+w*x ), 1-2*( x*x+y*y ), c[6]/64-512 }, { 0, 0, 0, 1 } };
			memcpy( own[b].m, r, sizeof( r ) );
		}
		std::function<M4( int )> world = [&]( int b ) -> M4 { if ( !has[b] ) { done[b] = parent[b] >= 0 ? world( parent[b] )*own[b] : own[b]; has[b] = 1; } return done[b]; };
		for ( int b = 0; b < count; b++ ) world( b );
		return done;
	}
};
struct Mesh { std::vector<V3> V, N; std::vector<V2> UV; std::vector<Ints> T; std::vector<std::string> tx; std::vector<Ints> B; std::vector<std::vector<double>> W; };
struct Range { int a = 0, b = 0; };
struct Figure
{
	Mesh m; Range left, right;
	Figure( const Paks &p, const std::string &who, const std::string &skin )
	{
		const Bytes d = p.read( "models/players/"+who+"/model.glm" ); const int lods = i32( d, 144 ), ns = i32( d, 152 ); std::map<std::string, std::string> sk; std::vector<std::string> names;
		for ( auto &l : lines( lower( p.read( "models/players/"+who+"/model_"+skin+".skin" ) ) ) )
		{
			auto trim = []( std::string s ) { const size_t a = s.find_first_not_of( " \t" ), b = s.find_last_not_of( " \t" ); return a == std::string::npos ? std::string() : s.substr( a, b-a+1 ); };
			const size_t c = l.find( ',' ); if ( c != std::string::npos ) { const std::string r = l.substr( c+1 ); sk[trim( l.substr( 0, c ) )] = trim( r.substr( 0, r.find( ',' ) ) ); }
		}
		for ( int i = 0; i < ns; i++ ) names.push_back( lower( name64( d, 164+i32( d, 164+4*i ) ) ) );
		int o = i32( d, 148 ); for ( int i = 0; i < std::min( 3, lods-1 ); i++ ) o += i32( d, o );          // the simplest version of the figure
		for ( int i = 0; i < ns; i++ )
		{
			const int a = o+4+i32( d, o+4+4*i ), nv = i32( d, a+12 ), ov = i32( d, a+16 ), nt = i32( d, a+20 ), ot = i32( d, a+24 ), oref = i32( d, a+32 ), n0 = (int)m.V.size();
			const std::string n = names.at( i32( d, a+4 ) ), t = sk.count( n ) ? sk[n] : "*off";
			if ( n[0] == '*' || n.find( "_cap_" ) != std::string::npos || t == "*off" || n.find( "augment" ) != std::string::npos ) continue;
			const size_t dotAt = t.rfind( '.' ); const std::string tex = dotAt == std::string::npos || t.find( '/', dotAt ) != std::string::npos ? t : t.substr( 0, dotAt );
			for ( int k = 0; k < nv; k++ )
			{
				const int q = a+ov+32*k; const uint32_t u = u32( d, q+24 ); const int c = (int)( u >> 30 )+1; Ints b( 4, 0 ); std::vector<double> w( 4, 0 ); double sum = 0;
				for ( int j = 0; j < c; j++ ) { b[j] = i32( d, a+oref+4*( ( u >> ( 5*j ) ) & 31 ) ); w[j] = j == c-1 ? 1-sum : (double)( (uint8_t)d.at( q+28+j ) | ( ( u >> ( 12+2*j ) ) & 0x300 ) )/1023; sum += w[j]; }
				m.N.push_back( { f32( d, q ), f32( d, q+4 ), f32( d, q+8 ) } ); m.V.push_back( { f32( d, q+12 ), f32( d, q+16 ), f32( d, q+20 ) } ); m.B.push_back( b ); m.W.push_back( w );
			}
			for ( int k = 0; k < nv; k++ ) m.UV.push_back( { f32( d, a+ov+32*nv+8*k ), f32( d, a+ov+32*nv+8*k+4 ) } );
			for ( int k = 0; k < nt; k++ ) { m.T.push_back( { n0+i32( d, a+ot+12*k ), n0+i32( d, a+ot+12*k+4 ), n0+i32( d, a+ot+12*k+8 ) } ); m.tx.push_back( tex ); }
			if ( n == "l_hand" ) left = { n0, n0+nv }; if ( n == "r_hand" ) right = { n0, n0+nv };
		}
		if ( m.V.empty() || left.a == left.b || right.a == right.b ) fail( "the figure "+who+" looks different from what we know" );
	}
};
struct Posed { std::vector<V3> V, N; };
// into the pose of one moment, and turned: the figures look along -y, our models along +x
static Posed pose( const Mesh &m, const std::vector<M4> &M )
{
	Posed r;
	for ( size_t i = 0; i < m.V.size(); i++ )
	{
		M4 a; for ( int j = 0; j < 4; j++ ) if ( m.W[i][j] != 0 ) for ( int x = 0; x < 4; x++ ) for ( int y = 0; y < 4; y++ ) a.m[x][y] += m.W[i][j]*M.at( m.B[i][j] ).m[x][y];
		auto mul = [&]( V3 v, double w ) { double c[3]; for ( int x = 0; x < 3; x++ ) c[x] = a.m[x][0]*v.x+a.m[x][1]*v.y+a.m[x][2]*v.z+a.m[x][3]*w; return V3{ c[0], c[1], c[2] }; };
		const V3 p = mul( m.V[i], 1 ), n = mul( m.N[i], 0 );
		r.V.push_back( { -p.y, p.x, p.z } ); r.N.push_back( V3{ -n.y, n.x, n.z }/std::max( len( n ), 1e-9 ) );
	}
	return r;
}
// corners at the same place become one
static Mesh welded( const Mesh &f )
{
	Mesh o; std::map<std::string, int> key; Ints same( f.V.size() );
	for ( size_t i = 0; i < f.V.size(); i++ ) { same[i] = (int)i; for ( size_t k = 0; k < i; k++ ) if ( len( f.V[k]-f.V[i] ) < 0.02 ) { same[i] = (int)k; break; } }
	for ( size_t i = 0; i < f.T.size(); i++ )
	{
		const Ints &t = f.T[i]; const int a = same[t[0]], b = same[t[1]], c = same[t[2]]; if ( a == b || b == c || a == c ) continue;
		Ints n;
		for ( int v : t )
		{
			const int s = same[v]; const std::string k = std::to_string( s )+" "+std::to_string( (int)std::round( f.UV[v].x*1000 ) )+" "+std::to_string( (int)std::round( f.UV[v].y*1000 ) )+" "+f.tx[i];
			auto it = key.find( k ); if ( it != key.end() ) { n.push_back( it->second ); continue; }
			n.push_back( key[k] = (int)o.V.size() ); o.V.push_back( f.V[s] ); o.N.push_back( f.N[s] ); o.UV.push_back( f.UV[v] ); o.B.push_back( f.B[s] ); o.W.push_back( f.W[s] );
		}
		o.T.push_back( n ); o.tx.push_back( f.tx[i] );
	}
	return o;
}
static double percentile( std::vector<double> s, double p ) { std::sort( s.begin(), s.end() ); const double x = (double)( s.size()-1 )*p/100; const size_t i = (size_t)x; return i+1 < s.size() ? s[i]+( s[i+1]-s[i] )*( x-(double)i ) : s[i]; }
// a figure made of boxes for the distance: every box follows the bones of the part it stands for; colours come from a palette
static Mesh blocky( const Mesh &f, bool small )
{
	struct Box { V3 c, h; int colour, front; };
	double hz = -1e9; for ( V3 v : f.V ) hz = std::max( hz, v.z ); std::vector<Box> boxes; Mesh o;
	auto part = [&]( int colour, V3 shrink, int front, const std::function<bool( V3 )> &sel )
	{
		std::vector<double> x, y, z; for ( V3 v : f.V ) if ( sel( v ) ) { x.push_back( v.x ); y.push_back( v.y ); z.push_back( v.z ); } if ( x.empty() ) return;
		const V3 lo = { percentile( x, 4 ), percentile( y, 4 ), percentile( z, 4 ) }, hi = { percentile( x, 96 ), percentile( y, 96 ), percentile( z, 96 ) };
		boxes.push_back( { ( lo+hi )/2, ( hi-lo )/2*shrink, colour, front } );
	};
	const V3 one = { 1, 1, 1 };
	part( 0, { 0.84, 0.84, 0.9 }, 3, [&]( V3 v ) { return v.z > hz*0.865; } ); part( 1, one, -1, [&]( V3 v ) { return v.z > hz*0.60 && v.z < hz*0.86 && std::abs( v.x ) < hz*0.115; } ); part( 2, one, -1, [&]( V3 v ) { return v.z > hz*0.47 && v.z < hz*0.60 && std::abs( v.x ) < hz*0.12; } );
	for ( double s : { -1.0, 1.0 } ) { part( 1, one, -1, [&]( V3 v ) { return v.z < hz*0.27 && v.x*s > 0; } ); part( 1, one, -1, [&]( V3 v ) { return v.z < hz*0.50 && v.z > hz*0.24 && v.x*s > 0.5; } ); }
	if ( !small ) for ( double s : { -1.0, 1.0 } ) { part( 1, one, -1, [&]( V3 v ) { return v.x*s > hz*0.13 && v.x*s < hz*0.24 && v.z > hz*0.6; } ); part( 1, one, -1, [&]( V3 v ) { return v.x*s >= hz*0.22 && v.z > hz*0.6; } ); }
	const V3 corner[8] = { { -1, -1, -1 }, { 1, -1, -1 }, { 1, 1, -1 }, { -1, 1, -1 }, { -1, -1, 1 }, { 1, -1, 1 }, { 1, 1, 1 }, { -1, 1, 1 } };
	const struct { int c[4]; V3 n; } sides[5] = { { { 0, 1, 5, 4 }, { 0, -1, 0 } }, { { 1, 2, 6, 5 }, { 1, 0, 0 } }, { { 2, 3, 7, 6 }, { 0, 1, 0 } }, { { 3, 0, 4, 7 }, { -1, 0, 0 } }, { { 4, 5, 6, 7 }, { 0, 0, 1 } } };
	for ( const Box &x : boxes )
	{
		size_t near_ = 0; double best = 1e18; for ( size_t i = 0; i < f.V.size(); i++ ) { const V3 q = f.V[i]-x.c; if ( dot( q, q ) < best ) { best = dot( q, q ); near_ = i; } }
		for ( int k = 0; k < 5; k++ )
		{
			const int b = (int)o.V.size();
			for ( int i : sides[k].c ) { o.V.push_back( x.c+x.h*corner[i] ); o.N.push_back( sides[k].n ); o.UV.push_back( { ( k == 0 && x.front >= 0 ? x.front : x.colour )*0.25+0.125, 0.5 } ); o.B.push_back( f.B[near_] ); o.W.push_back( f.W[near_] ); }
			o.T.push_back( { b, b+2, b+1 } ); o.T.push_back( { b, b+3, b+2 } ); o.tx.push_back( "pal" ); o.tx.push_back( "pal" );
		}
	}
	return o;
}

// ---- models as the engine reads them (md3)

struct Part { std::string name; std::vector<std::vector<V3>> V, N; std::vector<V2> UV; std::vector<Ints> T; };          // V[frame][corner]
static Bytes md3( const std::string &file, const std::vector<Part> &parts )
{
	struct Piece { const Part *p; Ints ids; std::vector<Ints> T; }; std::vector<Piece> S; const int nf = (int)parts.at( 0 ).V.size();
	for ( const Part &p : parts )          // at most 950 corners and 1900 triangles in one piece
	{
		Piece cur{ &p, {}, {} }; std::map<int, int> at; auto flush = [&] { if ( !cur.T.empty() ) S.push_back( cur ); cur = { &p, {}, {} }; at.clear(); };
		for ( const Ints &t : p.T )
		{
			int fresh = 0; for ( int v : t ) fresh += !at.count( v ); if ( (int)cur.ids.size()+fresh > 950 || cur.T.size() >= 1900 ) flush();
			Ints n; for ( int v : t ) { if ( !at.count( v ) ) { at[v] = (int)cur.ids.size(); cur.ids.push_back( v ); } n.push_back( at[v] ); } cur.T.push_back( n );
		}
		flush();
	}
	if ( S.size() > 32 ) fail( file+" has too many pieces" );
	Out body;
	for ( size_t i = 0; i < S.size(); i++ )
	{
		const Part &p = *S[i].p; const int64_t nv = (int64_t)S[i].ids.size(), nt = (int64_t)S[i].T.size(), b = 108+68, c = b+12*nt, e = c+8*nv;
		body.d += "IDP3"; body.text( "s"+std::to_string( i ), 64 ); body.i( { 0, nf, 1, nv, nt, b, 108, c, e, e+8*nv*nf } ); body.text( "models/map_objects/em/"+p.name, 64 ); body.i( { 0 } );
		for ( const Ints &t : S[i].T ) body.i( { t[0], t[1], t[2] } );
		for ( int v : S[i].ids ) body.f( { p.UV[v].x, p.UV[v].y } );
		for ( int f = 0; f < nf; f++ ) for ( int v : S[i].ids )
		{
			const V3 q = p.V[f][v]*64, n = p.N[f][v]; if ( !( std::max( { std::abs( q.x ), std::abs( q.y ), std::abs( q.z ) } ) < 32700 ) ) fail( file+" is too large" );
			const int la = (int)std::round( std::acos( std::min( 1.0, std::max( -1.0, n.z ) ) )*255/( 2*PI ) ) & 255, lo = (int)std::round( std::atan2( n.y, n.x )*255/( 2*PI ) ) & 255;
			body.s( { (int64_t)std::round( q.x ), (int64_t)std::round( q.y ), (int64_t)std::round( q.z ), lo | la << 8 } );
		}
	}
	Out h; const int64_t o = 108+56*nf;
	h.d += "IDP3"; h.i( { 15 } ); h.text( file, 64 ); h.i( { 0, nf, 0, (int64_t)S.size(), 0, 108, o, o, o+(int64_t)body.d.size() } );
	for ( int f = 0; f < nf; f++ )
	{
		V3 lo = { 1e9, 1e9, 1e9 }, hi = { -1e9, -1e9, -1e9 }; double r = 0;
		for ( const Piece &s : S ) for ( int v : s.ids ) { const V3 q = s.p->V[f][v]; lo = { std::min( lo.x, q.x ), std::min( lo.y, q.y ), std::min( lo.z, q.z ) }; hi = { std::max( hi.x, q.x ), std::max( hi.y, q.y ), std::max( hi.z, q.z ) }; r = std::max( r, len( q ) ); }
		h.f( { lo.x, lo.y, lo.z, hi.x, hi.y, hi.z, 0, 0, 0, r } ); h.text( "f", 16 );
	}
	return h.d+body.d;
}
struct Dice          // the same numbers on every computer
{
	uint64_t s;
	double next() { s += 0x9e3779b97f4a7c15ull; uint64_t z = s; z = ( z ^ ( z >> 30 ) )*0xbf58476d1ce4e5b9ull; z = ( z ^ ( z >> 27 ) )*0x94d049bb133111ebull; return (double)( ( z ^ ( z >> 31 ) ) >> 11 )/(double)( 1ull << 53 ); }
	double normal( double sigma ) { const double a = std::max( next(), 1e-12 ), b = next(); return sigma*std::sqrt( -2*std::log( a ) )*std::cos( 2*PI*b ); }
};
typedef std::map<std::string, std::string> Names;
// 40 people, five rows of eight, with their walk recorded in. detail 0: the figure itself, 1 and 2: made of boxes
static Bytes block( const std::string &name, const Skeleton &sk, const Figure &f, const std::string &walk, int nf, int detail, bool rifle, const Names &names )
{
	const auto sq = sk.find( walk ); const Mesh m = detail ? blocky( f.m, detail == 2 ) : welded( f.m ); std::vector<std::vector<V3>> PV, PN; std::vector<V3> hands; double low = 1e9;
	for ( int i = 0; i < nf; i++ )
	{
		const auto M = sk.bones( sq.first+(int)std::round( (double)( i*sq.second )/nf ) % sq.second ); const Posed p = pose( m, M ), all = pose( f.m, M );
		auto middle = [&]( Range r ) { V3 s; for ( int k = r.a; k < r.b; k++ ) s = s+all.V[k]; return s/( r.b-r.a ); };
		hands.push_back( ( middle( f.left )+middle( f.right ) )/2 ); PV.push_back( p.V ); PN.push_back( p.N ); for ( V3 v : p.V ) low = std::min( low, v.z );
	}
	for ( int i = 0; i < nf; i++ ) { for ( V3 &v : PV[i] ) v.z -= low; hands[i].z -= low; }
	std::vector<Part> parts; Dice r{ 3 };
	auto into = [&]( const std::string &t ) -> Part & { for ( Part &p : parts ) if ( p.name == t ) return p; parts.push_back( { t, std::vector<std::vector<V3>>( nf ), std::vector<std::vector<V3>>( nf ), {}, {} } ); return parts.back(); };
	auto triangles = []( Part &p, const std::vector<Ints> &T, int b ) { for ( const Ints &t : T ) p.T.push_back( { t[0]+b, t[1]+b, t[2]+b } ); };
	std::vector<std::vector<V3>> gun; const V3 a = unit( { 0.10, 0.62, 0.78 } ), b = unit( cross( a, { 1, 0, 0 } ) ), c = cross( a, b );          // a simple rifle across the chest
	const double shape[2][4] = { { -9, 11, 0.9, 1.7 }, { 11, 19, 0.45, 0.45 } }, edge[4][2] = { { -1, -1 }, { 1, -1 }, { 1, 1 }, { -1, 1 } };
	for ( int k = 0; rifle && k < ( detail ? 1 : 2 ); k++ ) { std::vector<V3> g; for ( int l = 0; l < 2; l++ ) for ( auto &e : edge ) g.push_back( a*shape[k][l]+b*shape[k][2]*e[0]+c*shape[k][3]*e[1] ); gun.push_back( g ); }
	const std::vector<Ints> gunT = { { 0, 1, 5 }, { 0, 5, 4 }, { 1, 2, 6 }, { 1, 6, 5 }, { 2, 3, 7 }, { 2, 7, 6 }, { 3, 0, 4 }, { 3, 4, 7 }, { 4, 5, 6 }, { 4, 6, 7 } };
	struct Split { std::string t; Ints ids; std::vector<Ints> T; }; std::vector<Split> split;
	for ( const std::string &t : std::set<std::string>( m.tx.begin(), m.tx.end() ) )
	{
		Split s{ names.at( t ), {}, {} }; std::map<int, int> at;
		for ( size_t i = 0; i < m.T.size(); i++ ) if ( m.tx[i] == t ) { Ints n; for ( int v : m.T[i] ) { if ( !at.count( v ) ) { at[v] = (int)s.ids.size(); s.ids.push_back( v ); } n.push_back( at[v] ); } s.T.push_back( n ); }
		split.push_back( s );
	}
	for ( int i = 0; i < 5; i++ ) for ( int j = 0; j < 8; j++ )
	{
		const double ox = 92-i*46.0+r.normal( 0.8 ), oy = ( j-3.5 )*40+r.normal( 0.8 ), y = r.normal( 1.6 )*PI/180, k = 0.985+0.03*r.next(), cs = std::cos( y )*k, sn = std::sin( y )*k; const V3 off = { ox, oy, 0 };
		auto turn = [&]( V3 p ) { return V3{ cs*p.x-sn*p.y, sn*p.x+cs*p.y, k*p.z }; };
		for ( const Split &s : split )
		{
			Part &p = into( s.t ); const int base = (int)p.UV.size();
			for ( int q = 0; q < nf; q++ ) for ( int v : s.ids ) { p.V[q].push_back( turn( PV[q][v] )+off ); p.N[q].push_back( unit( turn( PN[q][v] ) ) ); }
			for ( int v : s.ids ) p.UV.push_back( m.UV[v] ); triangles( p, s.T, base );
		}
		for ( const auto &g : gun )
		{
			V3 mid; for ( V3 v : g ) mid = mid+v; mid = mid/8; Part &p = into( "gun" ); const int base = (int)p.UV.size();
			for ( int q = 0; q < nf; q++ ) for ( V3 v : g ) { p.V[q].push_back( turn( v+hands[q]+V3{ 3.2, 0, 1 } )+off ); p.N[q].push_back( unit( v-mid ) ); }
			for ( int v = 0; v < 8; v++ ) p.UV.push_back( { 0.5, 0.5 } ); triangles( p, gunT, base );
		}
	}
	return md3( name+".md3", parts );
}

// ---- the open car of the Grand Moff

typedef std::vector<V3> Line;
static V3 middle( const Line &P ) { V3 s; for ( V3 v : P ) s = s+v; return s/(double)P.size(); }
struct Bag
{
	Line V, N; std::vector<Ints> T; int colour;
	explicit Bag( int c ) : colour( c ) {}
	void poly( const Line &P ) { const V3 n = cross( P[1]-P[0], P[2]-P[0] ); const double l = std::max( len( n ), 1e-9 ); const int b = (int)V.size(); for ( V3 v : P ) { V.push_back( v ); N.push_back( n/l ); } for ( int k = 1; k < (int)P.size()-1; k++ ) T.push_back( { b, b+k, b+k+1 } ); }
	void loft( const Line &A, const Line &B, bool first = true, bool last = true )
	{
		const size_t n = A.size(); const V3 c = ( middle( A )+middle( B ) )/2;
		auto out = [&]( Line P ) { if ( !( dot( cross( P[1]-P[0], P[2]-P[0] ), middle( P )-c ) > 0 ) ) std::reverse( P.begin(), P.end() ); return P; };
		for ( size_t i = 0; i < n; i++ ) { const size_t j = ( i+1 ) % n; poly( out( { A[i], A[j], B[j], B[i] } ) ); }
		if ( first ) poly( out( A ) ); if ( last ) poly( out( B ) );
	}
};
static Line ring( double x, double y, double z, double r, char axis, int n )
{
	Line L; for ( int i = 0; i < n; i++ ) { const double t = 2*PI*i/n, a = r*std::cos( t ), b = r*std::sin( t ); L.push_back( V3{ x, y, z }+( axis == 'y' ? V3{ a, 0, b } : axis == 'x' ? V3{ 0, a, b } : V3{ a, b, 0 } ) ); } return L;
}
static Line slice( double x, double w, double z0, double z1, double c, double y = 0 ) { return { { x, -w+c+y, z0 }, { x, w-c+y, z0 }, { x, w+y, z0+c }, { x, w+y, z1-c }, { x, w-c+y, z1 }, { x, -w+c+y, z1 }, { x, -w+y, z1-c }, { x, -w+y, z0+c } }; }
static Part car()
{
	Bag black( 0 ), grey( 1 ), chrome( 2 ), red( 3 ), bright( 4 ), dark( 5 );
	const Line secs[6] = { slice( -128, 34, 26, 44, 5 ), slice( -110, 46, 15, 50, 8 ), slice( -30, 48, 14, 48, 8 ), slice( 40, 47, 14, 46, 8 ), slice( 100, 40, 16, 40, 8 ), slice( 134, 24, 21, 32, 4 ) };
	for ( int i = 0; i < 5; i++ ) black.loft( secs[i], secs[i+1], i == 0, i == 4 );
	for ( double s : { -1.0, 1.0 } )
	{
		black.loft( slice( -120, 8, 12, 40, 4, s*50 ), slice( -40, 8, 10, 34, 4, s*50 ) ); black.loft( slice( 52, 9, 10, 32, 4, s*47 ), slice( 128, 6, 15, 25, 3, s*36 ) );
		chrome.loft( slice( -108, 1.4, 34, 37, 0.4, s*48.5 ), slice( 60, 1.4, 32, 35, 0.4, s*48.5 ) ); chrome.loft( ring( 62, s*30, 40, 1.1, 'z', 6 ), ring( 62, s*30, 82, 0.8, 'z', 6 ) );
		bright.loft( { { 60, s*30, 60 }, { 60, s*30.8, 60 }, { 60, s*30.8, 81 }, { 60, s*30, 81 } }, { { 26, s*32, 63 }, { 26, s*32.8, 63 }, { 26, s*32.8, 80 }, { 26, s*32, 80 } } );          // pennants
		grey.loft( ring( -133, s*22, 32, 8, 'x', 10 ), ring( -118, s*22, 32, 9, 'x', 10 ) );
	}
	dark.loft( slice( -104, 40, 47, 51, 2 ), slice( 6, 40, 47, 51, 2 ) ); dark.loft( slice( 14, 34, 45, 49, 2 ), slice( 54, 32, 44, 48, 2 ) );
	const double walls[3][4] = { { -108, -104, 44, 70 }, { 6, 10, 42, 62 }, { 56, 60, 34, 60 } }; for ( auto &w : walls ) black.loft( slice( w[0], w[2], 44, w[3], 3 ), slice( w[1], w[2], 44, w[3], 3 ) );
	for ( double s : { -1.0, 1.0 } ) black.loft( slice( -106, 2.4, 44, 62, 0.5, s*42 ), slice( 8, 2.4, 44, 60, 0.5, s*42 ) );
	chrome.loft( ring( -22, -26, 84, 1.3, 'y', 6 ), ring( -22, 26, 84, 1.3, 'y', 6 ) ); for ( double y : { -26.0, 0.0, 26.0 } ) chrome.loft( ring( -22, y, 50, 1.2, 'z', 6 ), ring( -22, y, 84, 1.2, 'z', 6 ) );
	for ( double y : { -25.0, 25.0 } )          // two guards in red cloaks
	{
		const double cloak[5][2] = { { 50, 14 }, { 72, 10.5 }, { 92, 11.5 }, { 102, 10 }, { 106, 5 } }, helmet[5][2] = { { 103, 6.4 }, { 112, 6.6 }, { 117, 5.6 }, { 120, 3 }, { 121.5, 0.6 } };
		for ( int k = 0; k < 2; k++ ) { auto &h = k ? helmet : cloak; for ( int i = 0; i < 4; i++ ) ( k ? bright : red ).loft( ring( -86, y, h[i][0], h[i][1], 'z', 12 ), ring( -86, y, h[i+1][0], h[i+1][1], 'z', 12 ), false, false ); }
		dark.loft( { { -79.2, y-3.6, 111 }, { -79.2, y+3.6, 111 }, { -79.2, y+3.6, 113.4 }, { -79.2, y-3.6, 113.4 } }, { { -81, y-4, 111 }, { -81, y+4, 111 }, { -81, y+4, 113.4 }, { -81, y-4, 113.4 } } );
		const double st = y+( y > 0 ? 9 : -9 ); chrome.loft( ring( -74, st, 50, 0.9, 'z', 6 ), ring( -74, st, 138, 0.7, 'z', 6 ) );
	}
	Part p{ "car_pal", { {} }, { {} }, {}, {} };
	for ( const Bag *b : { &black, &grey, &chrome, &red, &bright, &dark } )
	{
		const int o = (int)p.UV.size(); const double u = ( b->colour+0.5 )/8; p.V[0].insert( p.V[0].end(), b->V.begin(), b->V.end() ); p.N[0].insert( p.N[0].end(), b->N.begin(), b->N.end() );
		p.UV.insert( p.UV.end(), b->V.size(), V2{ u, u } ); for ( const Ints &t : b->T ) p.T.push_back( { t[0]+o, t[1]+o, t[2]+o } );
	}
	return p;
}
// one person in some moments of a movement, the feet of the first at this place
static std::vector<Part> person( const Skeleton &sk, const Figure &f, const std::string &what, const std::vector<double> &moments, V3 at, const Names &names )
{
	const auto sq = sk.find( what ); const Mesh m = welded( f.m ); std::vector<Posed> P; for ( double k : moments ) P.push_back( pose( m, sk.bones( sq.first+std::min( sq.second-1, (int)( k*sq.second ) ) ) ) );
	double low = 1e9; for ( V3 v : P[0].V ) low = std::min( low, v.z ); for ( Posed &p : P ) for ( V3 &v : p.V ) v = v+at-V3{ 0, 0, low };
	std::vector<Part> r;
	for ( const std::string &t : std::set<std::string>( m.tx.begin(), m.tx.end() ) )
	{
		Part p{ names.at( t ), {}, {}, m.UV, {} }; for ( const Posed &q : P ) { p.V.push_back( q.V ); p.N.push_back( q.N ); }
		for ( size_t i = 0; i < m.T.size(); i++ ) if ( m.tx[i] == t ) p.T.push_back( m.T[i] ); r.push_back( p );
	}
	return r;
}

// ---- pictures

typedef std::vector<uint8_t> Pixels;
static Bytes jpg( int w, int h, const Pixels &rgb )
{
	Bytes b; if ( !stbi_write_jpg_to_func( []( void *c, void *d, int n ) { ( (Bytes *)c )->append( (const char *)d, n ); }, &b, w, h, 3, rgb.data(), 93 ) ) fail( "a picture could not be written" ); return b;
}
static Bytes palette( const std::vector<Ints> &c ) { Pixels p; for ( int y = 0; y < 16; y++ ) for ( const Ints &k : c ) for ( int x = 0; x < 16; x++ ) for ( int v : k ) p.push_back( (uint8_t)v ); return jpg( (int)c.size()*16, 16, p ); }
static Pixels picture( const Paks &p, const std::string &name, int &w, int &h )
{
	for ( const char *e : { ".jpg", ".png", ".tga" } )
	{
		Bytes d; int n; if ( !p.find( name+e, d ) ) continue;
		if ( stbi_uc *q = stbi_load_from_memory( (const stbi_uc *)d.data(), (int)d.size(), &w, &h, &n, 3 ) ) { Pixels r( q, q+(size_t)w*h*3 ); stbi_image_free( q ); return r; }
	}
	fail( "Jedi Academy has no picture "+name );
}
// white dress uniform: the only light figure in the column, so that one finds him
static Bytes white( int w, int h, const Pixels &rgb )
{
	std::vector<double> l; for ( size_t i = 0; i < rgb.size(); i += 3 ) l.push_back( ( rgb[i]+rgb[i+1]+rgb[i+2] )/765.0 ); const double top = std::max( percentile( l, 90 ), 0.05 );
	Pixels o; for ( double v : l ) for ( double k : { 0.93, 0.94, 0.90 } ) o.push_back( (uint8_t)( ( 0.66+0.34*std::min( 1.0, v/top ) )*k*255+0.5 ) ); return jpg( w, h, o );
}

void makeParade( const fs::path &dir, const fs::path &file )
{
	const Paks p( dir ); const Skeleton sk( p ); const std::string em = "models/map_objects/em/"; Files out;
	const Figure trooper( p, "stormtrooper", "default" ), officer( p, "imperial", "default" ), moff( p, "imperial", "commander" );
	auto last = []( const std::string &t ) { return t.substr( t.rfind( '/' )+1 ); };
	const Names tr = { { "models/players/stormtrooper/torso_legs", "tr_body" }, { "models/players/stormtrooper/helmet", "tr_head" }, { "models/players/stormtrooper/armor", "tr_arm" }, { "pal", "troop_pal" } };
	Names of = { { "pal", "officer_pal" } }, mo; for ( auto &t : officer.m.tx ) of[t] = "of_"+last( t ); for ( auto &t : moff.m.tx ) mo[t] = "mo_"+last( t );
	for ( auto &t : trooper.m.tx ) if ( !tr.count( t ) ) fail( "the trooper looks different from what we know" );
	for ( int i = 0; i < 3; i++ )
	{
		const std::string n = std::to_string( i );
		out.push_back( { em+"troop"+n+".md3", block( "troop"+n, sk, trooper, "BOTH_WALK2", 12, i, true, tr ) } );
		out.push_back( { em+"officer"+n+".md3", block( "officer"+n, sk, officer, "BOTH_WALK1", 13, i, false, of ) } );
	}
	out.push_back( { em+"troop_pal.jpg", palette( { { 214, 218, 222 }, { 196, 200, 205 }, { 92, 95, 100 }, { 38, 40, 44 } } ) } ); out.push_back( { em+"officer_pal.jpg", palette( { { 58, 58, 60 }, { 40, 41, 43 }, { 30, 30, 32 }, { 150, 118, 98 } } ) } );
	std::vector<Part> c = { car() }; for ( Part &q : person( sk, officer, "BOTH_STAND1", { 0 }, { 34, 0, 14 }, of ) ) c.push_back( q );          // the driver, half hidden in the car
	out.push_back( { em+"car.md3", md3( "car.md3", c ) } );
	std::vector<double> stand, fall; for ( int i = 0; i < 12; i++ ) stand.push_back( i/12.0 ); for ( int i = 0; i < 20; i++ ) fall.push_back( i/19.0 );
	auto M = person( sk, moff, "BOTH_STAND1", stand, { -44, 0, 51 }, mo ); const auto D = person( sk, moff, "BOTH_DEATH1", fall, { -44, 0, 51 }, mo );
	for ( size_t i = 0; i < M.size(); i++ ) { M[i].V.insert( M[i].V.end(), D[i].V.begin(), D[i].V.end() ); M[i].N.insert( M[i].N.end(), D[i].N.begin(), D[i].N.end() ); }
	out.push_back( { em+"moff.md3", md3( "moff.md3", M ) } );
	for ( auto &e : mo )
	{
		const std::string &t = e.first; int w, h; const Pixels rgb = picture( p, t, w, h ); const bool light = t.find( "torso" ) != std::string::npos || t.find( "legs" ) != std::string::npos || ( t.size() > 7 && !t.compare( t.size()-7, 7, "bl_head" ) );
		out.push_back( { em+e.second+".jpg", light ? white( w, h, rgb ) : jpg( w, h, rgb ) } );
	}
	writePak( out, file );
}

#ifdef PARADE_MAIN
#include <iostream>
int main( int n, char **a )
{
	if ( n != 3 ) return 2;
	try { makeParade( a[1], a[2] ); } catch ( const std::exception &e ) { std::cerr << e.what() << "\n"; return 1; }
}
#endif

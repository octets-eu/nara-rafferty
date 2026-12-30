// Starts the game on Windows. The first time it looks for the bought Jedi Academy (or asks for the folder), takes its four files over and makes the figures of the parade; later it goes straight into the game.
// Everything it writes lies in %LOCALAPPDATA%\Nara Rafferty (NARA_HOME for tests): original\base (the four files), home (settings, checkpoints), logs. The folder of the program itself is only read.
// --find prints which folder it would take (into the file named after it), -debug shows the page "Workshop". The Mac has launcher.swift
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <shellapi.h>
#include <shlobj.h>
#include <shobjidl.h>
#include <cwctype>
#include <ctime>
#include <fstream>
#include <functional>
#include <set>
#include <stdexcept>
#include <vector>
#include "parade.h"

#ifndef RRF_SUBKEY_WOW6464KEY          // missing in the headers of our compiler
#define RRF_SUBKEY_WOW6464KEY 0x00010000
#define RRF_SUBKEY_WOW6432KEY 0x00020000
#endif

namespace fs = std::filesystem;
typedef std::wstring W;
static const W	title = L"Nara Rafferty";
static const wchar_t *needed[4] = { L"assets0.pk3", L"assets1.pk3", L"assets2.pk3", L"assets3.pk3" };

static W wide( const std::string &s ) { W w( MultiByteToWideChar( CP_UTF8, 0, s.data(), (int)s.size(), NULL, 0 ), 0 ); MultiByteToWideChar( CP_UTF8, 0, s.data(), (int)s.size(), &w[0], (int)w.size() ); return w; }
static std::string narrow( const W &w ) { std::string s( WideCharToMultiByte( CP_UTF8, 0, w.data(), (int)w.size(), NULL, 0, NULL, NULL ), 0 ); WideCharToMultiByte( CP_UTF8, 0, w.data(), (int)w.size(), &s[0], (int)s.size(), NULL, NULL ); return s; }
static W env( const wchar_t *n ) { wchar_t b[2048]; const DWORD l = GetEnvironmentVariableW( n, b, 2048 ); return l && l < 2048 ? W( b, l ) : W(); }
static bool there( const fs::path &p ) { std::error_code e; return fs::exists( p, e ); }
static uint64_t size( const fs::path &p ) { std::error_code e; const auto n = fs::file_size( p, e ); return e ? 0 : n; }
static bool isPack( const fs::path &p ) { std::ifstream f( p, std::ios::binary ); char c[2] = {}; f.read( c, 2 ); return f && c[0] == 'P' && c[1] == 'K'; }
static bool complete( const fs::path &d ) { for ( auto n : needed ) if ( !isPack( d / n ) ) return false; return size( d / needed[0] ) > 400000000; }
static bool jedi( const W &s ) { W n; for ( wchar_t c : s ) if ( iswalpha( c ) ) n += towlower( c ); return n.find( L"jediacademy" ) != W::npos; }
static std::vector<fs::path> inside( const fs::path &d ) { std::vector<fs::path> r; std::error_code e; for ( fs::directory_iterator i( d, fs::directory_options::skip_permission_denied, e ), z; !e && i != z; i.increment( e ) ) { std::error_code f; if ( i->is_directory( f ) ) r.push_back( i->path() ); } return r; }

// the folder with the four files: this one or one below it
static fs::path search( const fs::path &top, int depth = 5 )
{
	if ( complete( top ) ) return top;
	if ( depth > 0 ) for ( auto &d : inside( top ) ) { const fs::path f = search( d, depth-1 ); if ( !f.empty() ) return f; }
	return {};
}
static W value( HKEY root, const W &key, const wchar_t *name, DWORD view )
{
	wchar_t b[2048]; DWORD n = sizeof( b );
	return RegGetValueW( root, key.c_str(), name, RRF_RT_REG_SZ | view, NULL, b, &n ) == ERROR_SUCCESS ? W( b ) : W();
}
static void keys( HKEY root, const W &key, DWORD view, const std::function<void( const W & )> &each )
{
	HKEY h; if ( RegOpenKeyExW( root, key.c_str(), 0, KEY_READ | view, &h ) != ERROR_SUCCESS ) return;
	wchar_t b[512]; for ( DWORD i = 0, n = 512; RegEnumKeyExW( h, i, b, &n, NULL, NULL, NULL, NULL ) != ERROR_NO_MORE_ITEMS; i++, n = 512 ) each( key+L"\\"+b );
	RegCloseKey( h );
}
// what Steam, GOG and the disc have noted in Windows, then the usual folders of every disk
static fs::path look()
{
	std::vector<fs::path> steam, places;
	const struct { HKEY root; DWORD get, open; } views[] = { { HKEY_CURRENT_USER, RRF_SUBKEY_WOW6464KEY, KEY_WOW64_64KEY }, { HKEY_LOCAL_MACHINE, RRF_SUBKEY_WOW6432KEY, KEY_WOW64_32KEY }, { HKEY_LOCAL_MACHINE, RRF_SUBKEY_WOW6464KEY, KEY_WOW64_64KEY } };
	for ( auto &v : views )
	{
		for ( auto n : { L"SteamPath", L"InstallPath" } ) { const W s = value( v.root, L"SOFTWARE\\Valve\\Steam", n, v.get ); if ( !s.empty() ) steam.push_back( s ); }
		keys( v.root, L"SOFTWARE\\GOG.com\\Games", v.open, [&]( const W &k ) { if ( jedi( value( v.root, k, L"gameName", v.get ) ) ) places.push_back( value( v.root, k, L"path", v.get ) ); } );
		keys( v.root, L"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall", v.open, [&]( const W &k ) { if ( jedi( value( v.root, k, L"DisplayName", v.get ) ) ) places.push_back( value( v.root, k, L"InstallLocation", v.get ) ); } );
	}
	for ( size_t i = 0, n = steam.size(); i < n; i++ )          // Steam's folders on other disks
	{
		std::ifstream f( steam[i] / L"steamapps\\libraryfolders.vdf" ); std::string l;
		while ( std::getline( f, l ) )
		{
			const size_t p = l.find( "\"path\"" ); if ( p == std::string::npos ) continue;
			const size_t a = l.find( '"', p+6 ), b = l.rfind( '"' ); if ( a == std::string::npos || b <= a ) continue;
			std::string s; for ( size_t k = a+1; k < b; k++ ) { if ( l[k] == '\\' && k+1 < b ) k++; s += l[k]; } steam.push_back( wide( s ) );
		}
	}
	for ( auto &s : steam ) places.push_back( s / L"steamapps\\common\\Jedi Academy" );
	const DWORD disks = GetLogicalDrives();
	for ( int i = 0; i < 26; i++ )
	{
		const W d = W( 1, L'A'+i )+L":\\"; if ( !( disks >> i & 1 ) || GetDriveTypeW( d.c_str() ) != DRIVE_FIXED ) continue;
		for ( auto s : { L"Program Files (x86)\\Steam", L"Steam", L"SteamLibrary", L"Games\\Steam", L"Games\\SteamLibrary" } ) places.push_back( fs::path( d ) / s / L"steamapps\\common\\Jedi Academy" );
		for ( auto s : { L"", L"GOG Games", L"Games", L"Program Files (x86)", L"Program Files", L"Program Files (x86)\\LucasArts", L"Program Files\\LucasArts", L"LucasArts", L"Program Files (x86)\\GOG Galaxy\\Games", L"Program Files (x86)\\GOG.com", L"Games\\Heroic" } )
			for ( auto &q : inside( fs::path( d ) / s ) ) if ( jedi( q.filename().wstring() ) ) places.push_back( q );
	}
	for ( auto &p : places ) if ( p.has_relative_path() && there( p ) ) { const fs::path f = search( p ); if ( !f.empty() ) return f; }
	return {};
}
static int tell( const W &text, UINT how = MB_OK | MB_ICONINFORMATION ) { return MessageBoxW( NULL, text.c_str(), title.c_str(), how | MB_SETFOREGROUND ); }
static fs::path ask()
{
	fs::path r; IFileOpenDialog *d = NULL;
	if ( FAILED( CoCreateInstance( CLSID_FileOpenDialog, NULL, CLSCTX_INPROC_SERVER, IID_PPV_ARGS( &d ) ) ) ) return r;
	DWORD o = 0; d->GetOptions( &o ); d->SetOptions( o | FOS_PICKFOLDERS | FOS_FORCEFILESYSTEM ); d->SetTitle( L"The folder with assets0.pk3 to assets3.pk3" );
	IShellItem *i = NULL; PWSTR s = NULL;
	if ( SUCCEEDED( d->Show( NULL ) ) && SUCCEEDED( d->GetResult( &i ) ) ) { if ( SUCCEEDED( i->GetDisplayName( SIGDN_FILESYSPATH, &s ) ) ) { r = s; CoTaskMemFree( s ); } i->Release(); }
	d->Release(); return r;
}
static bool firstDisc( const fs::path &top, int depth = 5 )          // the disc without the update 1.01 has only three files; assets5 would be Jedi Outcast
{
	if ( isPack( top / needed[1] ) && isPack( top / needed[2] ) && !there( top / needed[3] ) && !there( top / L"assets5.pk3" ) ) return true;
	if ( depth > 0 ) for ( auto &d : inside( top ) ) if ( firstDisc( d, depth-1 ) ) return true;
	return false;
}
// on the same disk the files get a second name (a hard link: no room, nothing changes), else they are copied
struct Copying { IProgressDialog *box; uint64_t before, all; };
static DWORD CALLBACK step( LARGE_INTEGER, LARGE_INTEGER done, LARGE_INTEGER, LARGE_INTEGER, DWORD, DWORD, HANDLE, HANDLE, LPVOID p )
{
	Copying *c = (Copying *)p; if ( !c->box ) return PROGRESS_CONTINUE;
	c->box->SetProgress64( c->before+done.QuadPart, c->all ); return c->box->HasUserCancelled() ? PROGRESS_CANCEL : PROGRESS_CONTINUE;
}
static void take( const fs::path &from, const fs::path &to )
{
	const fs::path part = to.parent_path() / L"original.part" / L"base"; fs::remove_all( part.parent_path() ); fs::create_directories( part );          // only a complete copy gets the real name
	Copying c{ NULL, 0, 0 }; for ( auto n : needed ) c.all += size( from / n );
	std::string bad; bool stopped = false;
	for ( auto n : needed )
	{
		if ( !CreateHardLinkW( ( part / n ).c_str(), fs::canonical( from / n ).c_str(), NULL ) )
		{
			if ( !c.box && SUCCEEDED( CoCreateInstance( CLSID_ProgressDialog, NULL, CLSCTX_INPROC_SERVER, IID_IProgressDialog, (void **)&c.box ) ) ) { c.box->SetTitle( title.c_str() ); c.box->SetLine( 1, L"Copying the files of Jedi Academy ...", FALSE, NULL ); c.box->StartProgressDialog( NULL, NULL, PROGDLG_AUTOTIME | PROGDLG_NOMINIMIZE, NULL ); }
			if ( !CopyFileExW( ( from / n ).c_str(), ( part / n ).c_str(), step, &c, NULL, 0 ) ) { const DWORD e = GetLastError(); stopped = e == ERROR_REQUEST_ABORTED; bad = std::system_category().message( (int)e ); break; }
		}
		c.before += size( from / n );
	}
	if ( c.box ) { c.box->StopProgressDialog(); c.box->Release(); }
	if ( bad.empty() && !complete( part ) ) bad = "The files are not complete.";
	if ( !bad.empty() ) { std::error_code e; fs::remove_all( part.parent_path(), e ); throw std::runtime_error( stopped ? "Stopped." : bad ); }
	fs::remove_all( to ); fs::rename( part.parent_path(), to );
}
static std::string stampOf( const fs::path &p ) { std::ifstream f( p ); std::string s; f >> s; return s; }
static void figures( const fs::path &base, const fs::path &logs )          // without them the other chapters still work
{
	if ( there( base / L"dv_parade.pk3" ) && stampOf( base / L"parade-version.txt" ) == PARADE_VERSION ) return;
	std::ofstream note( logs / L"parade.txt" ); const ULONGLONG t = GetTickCount64();
	try { makeParade( base, base / L"dv_parade.pk3" ); std::ofstream( base / L"parade-version.txt" ) << PARADE_VERSION; note << "figures of the parade made in " << ( GetTickCount64()-t )/1000.0 << " s\n"; }
	catch ( const std::exception &e ) { note << "The figures of the parade could not be made: " << e.what() << "\n"; }
}
static void quote( W &line, const W &a )          // as Windows programs take it apart again
{
	line += L" \""; int back = 0;
	for ( wchar_t c : a ) { if ( c == L'\\' ) back++; else { if ( c == L'"' ) line.append( back+1, L'\\' ); back = 0; } line += c; }
	line.append( back, L'\\' ); line += L'"';
}
static void play( const fs::path &app, const fs::path &data, const std::vector<W> &more, bool debug )
{
	wchar_t when[32]; const time_t now = time( NULL ); wcsftime( when, 32, L"%Y-%m-%d_%H-%M-%S", localtime( &now ) );
	const W		log = ( data / L"logs" / when ).generic_wstring();
	const int	w = GetSystemMetrics( SM_CXSCREEN ), h = GetSystemMetrics( SM_CYSCREEN );
	std::vector<std::pair<W, W>> set = { { L"fs_basepath", app.generic_wstring() }, { L"fs_cdpath", ( data / L"original" ).generic_wstring() }, { L"fs_homepath", ( data / L"home" ).generic_wstring() },
		{ L"r_fullscreen", L"1" }, { L"r_mode", L"-1" }, { L"r_customwidth", std::to_wstring( w ) }, { L"r_customheight", std::to_wstring( h ) }, { L"cg_fovAspectAdjust", L"1" }, { L"r_ext_multisample", h > 1600 ? L"4" : L"8" },
		{ L"r_ignorehwgamma", L"1" },          // else Windows makes the whole screen brighter, and it looks different from the Mac
		{ L"r_primitives", L"2" }, { L"cg_shadows", L"3" }, { L"r_DynamicGlow", L"1" }, { L"r_DynamicGlowWidth", L"960" }, { L"r_DynamicGlowHeight", L"540" }, { L"r_ext_compress_textures", L"0" }, { L"cg_thirdPerson", L"0" }, { L"sv_cheats", L"1" },
		{ L"dv_log", log+L".log" }, { L"cg_hudFiles", L"ui/jahud.txt" }, { L"com_bootlogo", L"0" }, { L"ui_menuFiles", debug ? L"ui/menus_debug.txt" : L"ui/menus.txt" }, { L"dv_debug", debug ? L"1" : L"0" }, { L"dv_version", L"Version " NARA_VERSION L" for Windows" } };
	if ( debug ) set.push_back( { L"cg_drawFPS", L"1" } );
	const W exe = ( app / L"openjk_sp.x86_64.exe" ).wstring(); W line = L"\""+exe+L"\"";
	for ( auto &s : set ) { line += L" +set "+s.first; quote( line, s.second ); }
	for ( auto &a : more ) quote( line, a );
	SECURITY_ATTRIBUTES sa = { sizeof( sa ), NULL, TRUE };
	const HANDLE out = CreateFileW( ( log+L".messages.txt" ).c_str(), GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE, &sa, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL );
	STARTUPINFOW si = {}; si.cb = sizeof( si ); if ( out != INVALID_HANDLE_VALUE ) { si.dwFlags = STARTF_USESTDHANDLES; si.hStdOutput = si.hStdError = out; }
	PROCESS_INFORMATION pi = {};
	if ( !CreateProcessW( exe.c_str(), &line[0], NULL, NULL, TRUE, 0, NULL, app.c_str(), &si, &pi ) ) throw std::runtime_error( "openjk_sp.x86_64.exe: "+std::system_category().message( (int)GetLastError() ) );
	AllowSetForegroundWindow( pi.dwProcessId ); CloseHandle( pi.hThread ); CloseHandle( pi.hProcess );
}

int WINAPI wWinMain( HINSTANCE, HINSTANCE, PWSTR, int )
{
	(void)CoInitializeEx( NULL, COINIT_APARTMENTTHREADED | COINIT_DISABLE_OLE1DDE );
	wchar_t b[2048]; GetModuleFileNameW( NULL, b, 2048 ); const fs::path app = fs::path( b ).parent_path();
	std::vector<W> args; int n = 0; LPWSTR *v = CommandLineToArgvW( GetCommandLineW(), &n ); bool debug = NARA_DEBUG;
	for ( int i = 1; i < n; i++ ) if ( W( v[i] ) == L"-debug" ) debug = true; else args.push_back( v[i] );
	if ( args.size() > 1 && args[0] == L"--find" ) { std::ofstream( fs::path( args[1] ) ) << narrow( look().wstring() ) << "\n"; return 0; }
	try
	{
		if ( !there( app / L"openjk_sp.x86_64.exe" ) || !there( app / L"base" ) ) { tell( L"Unpack the whole zip file first (right mouse button, \"Extract All\"), then start Nara Rafferty in the new folder.", MB_OK | MB_ICONWARNING ); return 1; }
		fs::path data = env( L"NARA_HOME" );
		if ( data.empty() ) { PWSTR s = NULL; if ( FAILED( SHGetKnownFolderPath( FOLDERID_LocalAppData, 0, NULL, &s ) ) ) throw std::runtime_error( "Windows does not name the folder for settings." ); data = fs::path( s ) / title; CoTaskMemFree( s ); }
		const fs::path original = data / L"original", base = original / L"base"; fs::create_directories( data / L"logs" ); fs::create_directories( data / L"home\\base" );
		for ( fs::path found = complete( base ) ? base : look(); !complete( base ); )
		{
			if ( found.empty() )
			{
				if ( tell( L"Where is your Jedi Academy?\n\nThis game needs four files of Star Wars Jedi Knight: Jedi Academy, which you have to own:\n\nassets0.pk3, assets1.pk3, assets2.pk3, assets3.pk3\n\nChoose the folder that holds them. Nothing is changed there. This is asked only once.", MB_OKCANCEL | MB_ICONQUESTION ) != IDOK ) return 0;
				const fs::path u = ask(); if ( u.empty() ) continue; found = search( u );
				if ( found.empty() ) { tell( firstDisc( u ) ? L"This is Jedi Academy without assets3.pk3, as it came on the first discs. The official update 1.01 brings that file. Install the update, then choose the folder again." : L"In this folder and the folders inside it assets0.pk3 to assets3.pk3 are missing or not complete. They must be the files of the original game.", MB_OK | MB_ICONWARNING ); continue; }
			}
			try { take( found, original ); } catch ( const std::exception &e ) { found.clear(); if ( tell( L"The files could not be taken over.\n\n"+wide( e.what() ), MB_RETRYCANCEL | MB_ICONWARNING ) != IDRETRY ) return 1; }
		}
		figures( base, data / L"logs" );
		const fs::path cfg = data / L"home\\base\\openjk_sp.cfg"; if ( !there( cfg ) ) fs::copy_file( app / L"first.cfg", cfg );
		play( app, data, args, debug );
	}
	catch ( const std::exception &e ) { tell( L"The game cannot start.\n\n"+wide( e.what() ), MB_OK | MB_ICONERROR ); return 1; }
	return 0;
}

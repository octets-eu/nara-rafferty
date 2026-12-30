// Compiled together with parade.swift (make_installer.sh puts both into one file).
// Starts the game. The first time it asks for the folder with the four files of Jedi Academy and copies them; later it goes straight into the game.
// Everything it writes lies in ~/Library/Application Support/Nara Rafferty (NARA_HOME for tests): original (the copied files), game (links to the app and the copies), home (settings, checkpoints), logs
import AppKit
import UniformTypeIdentifiers

let fm = FileManager.default
let env = ProcessInfo.processInfo.environment
// -debug: page "Workshop" in the book, pictures per second. While we test, the app does it by itself (NaraDebug in Info.plist)
let debug = CommandLine.arguments.contains("-debug") || Bundle.main.object(forInfoDictionaryKey: "NaraDebug") as? Bool == true
let version = Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String ?? ""
let args = CommandLine.arguments.dropFirst().filter { $0 != "-debug" }
let exe = Bundle.main.executableURL!.resolvingSymlinksInPath()
let macos = exe.deletingLastPathComponent()
let ours = macos.deletingLastPathComponent().appendingPathComponent("Resources/base")
let support = env["NARA_HOME"].map { URL(fileURLWithPath: $0) } ?? fm.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0].appendingPathComponent("Nara Rafferty")
let original = support.appendingPathComponent("original")
let needed = ["assets0.pk3", "assets1.pk3", "assets2.pk3", "assets3.pk3"]
let parade = "dv_parade.pk3"          // figures of Empire Day, made here out of the player's own files (parade.swift)

func size(_ u: URL) -> Int { return (try? fm.attributesOfItem(atPath: u.resolvingSymlinksInPath().path)[.size] as? Int) ?? 0 }
func isPack(_ u: URL) -> Bool {
	guard let f = try? FileHandle(forReadingFrom: u) else { return false }
	defer { try? f.close() }
	return f.readData(ofLength: 2) == Data([0x50, 0x4b])
}
func complete(_ dir: URL) -> Bool { return needed.allSatisfy { isPack(dir.appendingPathComponent($0)) } && size(dir.appendingPathComponent("assets0.pk3")) > 400_000_000 }

// the folder with the four files: this one or one below it
func search(_ top: URL, depth: Int = 8, skip: Set<String> = []) -> URL? {
	if complete(top) { return top }
	guard let e = fm.enumerator(at: top, includingPropertiesForKeys: nil, options: [], errorHandler: { _, _ in true }) else { return nil }
	for case let u as URL in e {
		if e.level > depth || (e.level == 1 && skip.contains(u.lastPathComponent.lowercased())) { e.skipDescendants(); continue }
		if u.lastPathComponent.lowercased() == "assets0.pk3" && complete(u.deletingLastPathComponent()) { return u.deletingLastPathComponent() }
	}
	return nil
}

// every place where the editions of the shops usually lie: Steam (Mac or Windows files, also on other disks), GOG and the disc (installed in CrossOver, Wine or Heroic), App Store; at last whatever Spotlight knows
// NARA_LOOK: a folder that stands for the home folder and holds Applications, for tests
func look() -> URL? {
	let test = env["NARA_LOOK"].map { URL(fileURLWithPath: $0) }
	let user = test ?? fm.homeDirectoryForCurrentUser, lib = user.appendingPathComponent("Library/Application Support")
	func inside(_ u: URL) -> [URL] { return ((try? fm.contentsOfDirectory(at: u, includingPropertiesForKeys: nil)) ?? []).sorted { $0.path < $1.path } }
	func jedi(_ u: URL) -> Bool { let n = u.lastPathComponent.lowercased().filter { $0.isLetter }; return n.contains("jediacademy") }          // the name of the app has a colon or not, spaces, dashes
	func first(_ all: [URL], _ depth: Int = 8, skip: Set<String> = []) -> URL? { for u in all { if let f = search(u, depth: depth, skip: skip) { return f } }; return nil }
	// Steam for the Mac, with the folders on other disks that it has noted
	var steam = [lib.appendingPathComponent("Steam")]
	if let t = try? String(contentsOf: steam[0].appendingPathComponent("steamapps/libraryfolders.vdf"), encoding: .utf8) {
		for l in t.split(separator: "\n") { let q = l.components(separatedBy: "\""); if q.count > 4, q[1] == "path" { steam.append(URL(fileURLWithPath: q[3])) } }
	}
	if let f = first(steam.map { $0.appendingPathComponent("steamapps/common/Jedi Academy") }) { return f }
	// apps, also one folder deeper
	let apps = [user.appendingPathComponent("Applications")] + (test == nil ? [URL(fileURLWithPath: "/Applications")] : [])
	let direct = apps.flatMap(inside), deeper = direct.filter { $0.pathExtension != "app" && $0.hasDirectoryPath }.flatMap(inside)
	if let f = first((direct + deeper).filter(jedi)) { return f }
	// the Windows disks of CrossOver and Wine: first the usual folder of Steam, then everything but Windows itself
	let drives = (inside(lib.appendingPathComponent("CrossOver/Bottles")) + [user.appendingPathComponent(".wine")] + inside(user.appendingPathComponent("Games/Heroic/Prefixes"))).map { $0.appendingPathComponent("drive_c") }
	if let f = first(drives.map { $0.appendingPathComponent("Program Files (x86)/Steam/steamapps/common/Jedi Academy") }) { return f }
	if let f = first(drives, 10, skip: ["windows", "users", "programdata"]) { return f }
	if let f = first([user.appendingPathComponent("Games"), user.appendingPathComponent("GOG Games")]) { return f }
	if test != nil { return nil }
	for p in output(URL(fileURLWithPath: "/usr/bin/mdfind"), ["kMDItemFSName == 'assets0.pk3'c"]).split(separator: "\n") {
		let d = URL(fileURLWithPath: String(p)).deletingLastPathComponent()
		if !d.path.contains("/.Trash/"), complete(d) { return d }
	}
	return nil
}

// real pixels of the main display, without the strip beside the notch. In a process of its own, so that this one can still turn into the game
if args.first == "--screen" {
	guard let s = NSScreen.screens.first else { exit(1) }
	let id = s.deviceDescription[NSDeviceDescriptionKey("NSScreenNumber")] as! CGDirectDisplayID, k = s.backingScaleFactor
	var notch: CGFloat = 0
	if #available(macOS 12.0, *) { notch = s.safeAreaInsets.top }
	// the built-in display with every pixel; a large one outside as big as it looks (2560 x 1440 for 5K), smoothed more: four times the pixels would be too slow
	let inside = CGDisplayIsBuiltin(id) != 0, q = inside ? k : 1
	print(inside ? "builtin" : "external", Int(s.frame.width * q), Int((s.frame.height - notch) * q), q > 1 ? 1 : 0)
	exit(0)
}

func output(_ tool: URL, _ a: [String]) -> String {
	let p = Process(), o = Pipe()
	p.executableURL = tool; p.arguments = a; p.standardOutput = o; p.standardError = FileHandle.nullDevice
	guard (try? p.run()) != nil else { return "" }
	let d = o.fileHandleForReading.readDataToEndOfFile(); p.waitUntilExit()
	return String(decoding: d, as: UTF8.self).trimmingCharacters(in: .whitespacesAndNewlines)
}

// says which folder the first start would take, for tests and for help: "Nara Rafferty" --find
if args.first == "--find" { print(look()?.path ?? "not found"); exit(0) }

// the figures of the parade, once for every version of parade.swift; without them the other chapters still work
func makeFigures() {
	let file = original.appendingPathComponent(parade), stamp = original.appendingPathComponent("parade-version.txt")
	if fm.fileExists(atPath: file.path), (try? String(contentsOf: stamp, encoding: .utf8)) == paradeVersion { return }
	let note = support.appendingPathComponent("logs/parade.txt")
	try? fm.createDirectory(at: note.deletingLastPathComponent(), withIntermediateDirectories: true)
	do {
		let began = Date(); try makeParade(from: original, to: file); try paradeVersion.write(to: stamp, atomically: true, encoding: .utf8)
		try? String(format: "figures of the parade made in %.1f s\n", Date().timeIntervalSince(began)).write(to: note, atomically: true, encoding: .utf8)
	} catch { try? ("The figures of the parade could not be made: " + error.localizedDescription + "\n").write(to: note, atomically: true, encoding: .utf8) }
}

// one folder as the engine wants it: links to our files and to the four of the original
func prepare() throws {
	let base = support.appendingPathComponent("game/base"), home = support.appendingPathComponent("home/base")
	for d in [base, home, support.appendingPathComponent("logs")] { try fm.createDirectory(at: d, withIntermediateDirectories: true) }
	for n in try fm.contentsOfDirectory(atPath: base.path) {
		let p = base.appendingPathComponent(n).path
		if (try? fm.destinationOfSymbolicLink(atPath: p)) != nil { try fm.removeItem(atPath: p) }          // only links are ever removed
	}
	for (dir, names) in [(ours, try fm.contentsOfDirectory(atPath: ours.path)), (original, needed + [parade])] {
		for n in names where !n.hasPrefix(".") && fm.fileExists(atPath: dir.appendingPathComponent(n).path) { try fm.createSymbolicLink(at: base.appendingPathComponent(n), withDestinationURL: dir.appendingPathComponent(n)) }
	}
	let cfg = home.appendingPathComponent("openjk_sp.cfg")
	if !fm.fileExists(atPath: cfg.path) { try fm.copyItem(at: ours.deletingLastPathComponent().appendingPathComponent("first.cfg"), to: cfg) }
}

func play() -> Never {
	let s = output(exe, ["--screen"]).split(separator: " ").map(String.init)
	let screen = s.count == 4 ? s : ["external", "1920", "1080", "0"]
	let f = DateFormatter(); f.locale = Locale(identifier: "en_US_POSIX"); f.dateFormat = "yyyy-MM-dd_HH-mm-ss"
	let log = support.appendingPathComponent("logs/" + f.string(from: Date())).path
	if screen[3] == "1" { setenv("DYLD_INSERT_LIBRARIES", macos.appendingPathComponent("hidpi.dylib").path, 1) }
	let out = open(log + ".messages.txt", O_WRONLY | O_CREAT | O_TRUNC, 0o644)
	if out >= 0 { dup2(out, 1); dup2(out, 2) }
	let game = support.appendingPathComponent("game").path
	_ = chdir(game)
	var set = ["fs_basepath": game, "fs_homepath": support.appendingPathComponent("home").path, "r_fullscreen": "1", "r_mode": "-1", "r_customwidth": screen[1], "r_customheight": screen[2], "cg_fovAspectAdjust": "1", "r_ext_multisample": screen[0] == "builtin" ? "2" : "8",
		"r_primitives": "2", "cg_shadows": "3", "r_DynamicGlow": "1", "r_DynamicGlowWidth": "960", "r_DynamicGlowHeight": "540", "r_ext_compress_textures": "0", "cg_thirdPerson": "0", "sv_cheats": "1", "dv_log": log + ".log", "cg_hudFiles": "ui/jahud.txt", "com_bootlogo": "0",
		"ui_menuFiles": debug ? "ui/menus_debug.txt" : "ui/menus.txt", "dv_debug": debug ? "1" : "0", "dv_version": "Version " + version]
	if debug { set["cg_drawFPS"] = "1" }
	let engine = macos.appendingPathComponent("openjk_sp.arm64").path
	var a = [engine, "-ApplePressAndHoldEnabled", "NO"]
	for (k, v) in set.sorted(by: { $0.key < $1.key }) { a += ["+set", k, v] }
	a += args
	var c: [UnsafeMutablePointer<CChar>?] = a.map { strdup($0) }; c.append(nil)
	execv(engine, &c)
	exit(1)
}

func tell(_ title: String, _ text: String, _ buttons: [String]) -> Int {
	let a = NSAlert(); a.messageText = title; a.informativeText = text
	for b in buttons { a.addButton(withTitle: b) }
	NSApp.activate(ignoringOtherApps: true)
	return a.runModal().rawValue - NSApplication.ModalResponse.alertFirstButtonReturn.rawValue
}

// copies in the background, a small window shows how far it is
func copy(from dir: URL) throws {
	let names = needed
	let total = names.reduce(0) { $0 + size(dir.appendingPathComponent($1)) }
	let w = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 420, height: 90), styleMask: [.titled], backing: .buffered, defer: false)
	w.title = "Nara Rafferty"; w.isReleasedWhenClosed = false
	let t = NSTextField(labelWithString: "Copying the files of Jedi Academy ..."); t.frame = NSRect(x: 20, y: 52, width: 380, height: 20)
	let bar = NSProgressIndicator(frame: NSRect(x: 20, y: 22, width: 380, height: 20)); bar.isIndeterminate = false; bar.maxValue = Double(max(1, total))
	w.contentView!.addSubview(t); w.contentView!.addSubview(bar); w.center(); w.makeKeyAndOrderFront(nil)
	let part = support.appendingPathComponent("original.part")          // only a complete copy gets the real name
	try? fm.removeItem(at: part); try fm.createDirectory(at: part, withIntermediateDirectories: true)
	var failed: Error?, done = false
	DispatchQueue.global().async {
		do { for n in names { try fm.copyItem(at: dir.appendingPathComponent(n).resolvingSymlinksInPath(), to: part.appendingPathComponent(n)) } } catch { failed = error }
		DispatchQueue.main.async { done = true }
	}
	while !done {
		RunLoop.current.run(mode: .default, before: Date(timeIntervalSinceNow: 0.1))
		bar.doubleValue = Double(names.reduce(0) { $0 + size(part.appendingPathComponent($1)) })
	}
	w.close()
	if let e = failed { try? fm.removeItem(at: part); throw e }
	try? fm.removeItem(at: original); try fm.moveItem(at: part, to: original)
}

if complete(original) {
	do { makeFigures(); try prepare(); play() } catch { NSApplication.shared.setActivationPolicy(.regular); _ = tell("The game cannot start", error.localizedDescription, ["Close"]); exit(1) }
}

// --- the first start
let app = NSApplication.shared
app.setActivationPolicy(.regular); app.finishLaunching()
var found = env["NARA_ORIGINAL"].map { search(URL(fileURLWithPath: $0)) } ?? look()
while true {
	if found == nil {
		if tell("Where is your Jedi Academy?", "This game needs four files of Star Wars Jedi Knight: Jedi Academy, which you have to own:\n\nassets0.pk3, assets1.pk3, assets2.pk3, assets3.pk3\n\nChoose the folder that holds them. They are copied (about 1.2 GB), nothing is changed there. This is asked only once.", ["Choose Folder", "Quit"]) != 0 { exit(0) }
		let p = NSOpenPanel(); p.canChooseDirectories = true; p.canChooseFiles = false; p.allowsMultipleSelection = false; p.prompt = "Choose"; p.message = "The folder with assets0.pk3 to assets3.pk3"
		guard p.runModal() == .OK, let u = p.url else { continue }
		found = search(u)
		if found == nil, let e = fm.enumerator(at: u, includingPropertiesForKeys: nil), e.lazy.compactMap({ $0 as? URL }).contains(where: { let d = $0.deletingLastPathComponent(); return $0.lastPathComponent.lowercased() == "assets2.pk3" && isPack(d.appendingPathComponent("assets1.pk3")) && !fm.fileExists(atPath: d.appendingPathComponent("assets3.pk3").path) && !fm.fileExists(atPath: d.appendingPathComponent("assets5.pk3").path) }) {
			_ = tell("The update 1.01 is missing", "This is Jedi Academy without assets3.pk3, as it came on the first discs. The official update 1.01 brings that file. Install the update, then choose the folder again.", ["Try again"]); continue
		}
		if found == nil { _ = tell("The four files are not there", "In \"" + u.lastPathComponent + "\" and the folders inside it assets0.pk3 to assets3.pk3 are missing or not complete. They must be the files of the original game.", ["Try again"]); continue }
	}
	do { try copy(from: found!); break } catch { found = nil; if tell("Copying did not work", error.localizedDescription, ["Try again", "Quit"]) != 0 { exit(1) } }
}
// a fresh start: this process has windows, the game wants to begin without
let p = Process(); p.executableURL = URL(fileURLWithPath: "/usr/bin/open")
var o = ["-n"]; for k in ["NARA_HOME"] { if let v = env[k] { o += ["--env", k + "=" + v] } }
let again = args + (CommandLine.arguments.contains("-debug") ? ["-debug"] : [])
p.arguments = o + [macos.deletingLastPathComponent().deletingLastPathComponent().path] + (again.isEmpty ? [] : ["--args"] + again)
try? p.run(); p.waitUntilExit()
exit(0)

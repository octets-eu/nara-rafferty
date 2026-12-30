// Makes the figures of Empire Day out of the player's own Jedi Academy: blocks of 40 marching troopers and officers, the driver, the Grand Moff.
// Reads assets0 to assets3.pk3, writes one dv_parade.pk3. Nothing of it is ever passed on: every Mac makes its own.
// Used by the app at the first start (launcher.swift) and by setup.sh. The walkers and their picture are our own and lie in the project (tools/empire/make_parade.py).
import Foundation
import CoreGraphics
import ImageIO
import Compression
import simd

let paradeVersion = "1"          // a new number makes every Mac build the figures again
typealias V3 = SIMD3<Double>
struct ParadeError: LocalizedError { let text: String; var errorDescription: String? { return text } }

// ---- reading and writing pk3 (zip)

final class Pak {
	let d: Data; var at: [String: (Int, Int, Int, Int)] = [:]
	func u16(_ o: Int) -> Int { return Int(d[o]) | Int(d[o+1]) << 8 }
	func u32(_ o: Int) -> Int { return u16(o) | u16(o+2) << 16 }
	init(_ url: URL) throws {
		d = try Data(contentsOf: url, options: .alwaysMapped)
		var e = d.count - 22
		while e >= 0 && u32(e) != 0x06054b50 { e -= 1 }
		guard e >= 0 else { throw ParadeError(text: url.lastPathComponent + " is not a pk3 file") }
		var o = u32(e+16)
		for _ in 0..<u16(e+10) {
			let n = u16(o+28), name = String(decoding: d[o+46..<o+46+n], as: UTF8.self).lowercased()
			at[name] = (u32(o+42), u16(o+10), u32(o+20), u32(o+24)); o += 46 + n + u16(o+30) + u16(o+32)
		}
	}
	func read(_ name: String) -> Data? {
		guard let (o, method, packed, size) = at[name] else { return nil }
		let s = o + 30 + u16(o+26) + u16(o+28), raw = d.subdata(in: s..<s+packed)
		if method == 0 { return raw }
		var out = Data(count: size)
		let n = out.withUnsafeMutableBytes { a in raw.withUnsafeBytes { b in compression_decode_buffer(a.bindMemory(to: UInt8.self).baseAddress!, size, b.bindMemory(to: UInt8.self).baseAddress!, packed, nil, COMPRESSION_ZLIB) } }
		return n == size ? out : nil
	}
}
final class Paks {
	let all: [Pak]
	init(_ dir: URL) throws { all = try [3, 2, 1, 0].map { try Pak(dir.appendingPathComponent("assets\($0).pk3")) } }
	func read(_ name: String) throws -> Data {
		for p in all { if let d = p.read(name.lowercased()) { return d } }
		throw ParadeError(text: "Jedi Academy has no file " + name)
	}
}
struct Out {
	var d = Data()
	mutating func i32(_ v: Int...) { for x in v { withUnsafeBytes(of: Int32(truncatingIfNeeded: x).littleEndian) { d.append(contentsOf: $0) } } }
	mutating func u16(_ v: Int...) { for x in v { withUnsafeBytes(of: UInt16(truncatingIfNeeded: x).littleEndian) { d.append(contentsOf: $0) } } }
	mutating func f32(_ v: Double...) { for x in v { withUnsafeBytes(of: Float(x).bitPattern.littleEndian) { d.append(contentsOf: $0) } } }
	mutating func text(_ s: String, _ n: Int) { var b = Array(s.utf8.prefix(n-1)); b += [UInt8](repeating: 0, count: n-b.count); d.append(contentsOf: b) }
}
func writePak(_ files: [(String, Data)], to url: URL) throws {
	let table: [UInt32] = (0..<256).map { i in (0..<8).reduce(UInt32(i)) { c, _ in c & 1 == 1 ? 0xedb88320 ^ (c >> 1) : c >> 1 } }
	var o = Out(), dir = Out()
	for (name, d) in files {
		let crc = Int(~d.reduce(~UInt32(0)) { table[Int(($0 ^ UInt32($1)) & 255)] ^ ($0 >> 8) }), n = name.utf8.count, at = o.d.count
		o.i32(0x04034b50); o.u16(10, 0, 0, 0, 0x21); o.i32(crc, d.count, d.count); o.u16(n, 0); o.d.append(contentsOf: name.utf8); o.d.append(d)
		dir.i32(0x02014b50); dir.u16(10, 10, 0, 0, 0, 0x21); dir.i32(crc, d.count, d.count); dir.u16(n, 0, 0, 0, 0); dir.i32(0, at); dir.d.append(contentsOf: name.utf8)
	}
	let at = o.d.count; o.d.append(dir.d); o.i32(0x06054b50); o.u16(0, 0, files.count, files.count); o.i32(dir.d.count, at); o.u16(0)
	try o.d.write(to: url, options: .atomic)
}

// ---- skeleton and figures of the game

extension Data {
	func i(_ o: Int) -> Int { return Int(Int32(bitPattern: UInt32(self[o]) | UInt32(self[o+1]) << 8 | UInt32(self[o+2]) << 16 | UInt32(self[o+3]) << 24)) }
	func f(_ o: Int) -> Double { return Double(Float(bitPattern: UInt32(truncatingIfNeeded: i(o)))) }
	func s(_ o: Int) -> Int { return Int(self[o]) | Int(self[o+1]) << 8 }
	func name(_ o: Int) -> String { return String(decoding: self[o..<o+64].prefix { $0 != 0 }, as: UTF8.self) }
}
final class Skeleton {
	let d: Data, frames: Int, count: Int, pool: Int; var parent: [Int] = [], seq: [String: (Int, Int)] = [:]
	init(_ p: Paks) throws {
		d = try p.read("models/players/_humanoid/_humanoid.gla"); frames = d.i(80); count = d.i(84); pool = d.i(88)
		for i in 0..<count { parent.append(d.i(100 + d.i(100+4*i) + 68)) }
		for l in String(decoding: try p.read("models/players/_humanoid/animation.cfg"), as: UTF8.self).split(whereSeparator: { $0.isNewline }) {
			let w = l.split(whereSeparator: { $0 == " " || $0 == "\t" })
			if w.count > 2, w[0].hasPrefix("BOTH_"), let a = Int(w[1]), let b = Int(w[2]) { seq[String(w[0])] = (a, b) }
		}
	}
	func bones(_ frame: Int) -> [simd_double4x4] {
		var own: [simd_double4x4] = []
		for b in 0..<count {
			let o = frames + (frame*count + b)*3, q = pool + 14*(Int(d[o]) | Int(d[o+1]) << 8 | Int(d[o+2]) << 16), c = (0..<7).map { Double(d.s(q+2*$0)) }
			let w = c[0]/16383-2, x = c[1]/16383-2, y = c[2]/16383-2, z = c[3]/16383-2
			own.append(simd_double4x4(rows: [SIMD4(1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y), c[4]/64-512), SIMD4(2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x), c[5]/64-512), SIMD4(2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y), c[6]/64-512), SIMD4(0, 0, 0, 1)]))
		}
		var done = [simd_double4x4?](repeating: nil, count: count)
		func world(_ b: Int) -> simd_double4x4 { if let m = done[b] { return m }; let m = parent[b] >= 0 ? world(parent[b])*own[b] : own[b]; done[b] = m; return m }
		return (0..<count).map(world)
	}
}
struct Mesh { var V: [V3] = [], N: [V3] = [], UV: [SIMD2<Double>] = [], T: [[Int]] = [], tx: [String] = [], B: [[Int]] = [], W: [[Double]] = [] }
final class Figure {
	var m = Mesh(), left = 0..<0, right = 0..<0
	init(_ p: Paks, _ who: String, _ skin: String) throws {
		let d = try p.read("models/players/\(who)/model.glm"), lods = d.i(144), ns = d.i(152); var sk: [String: String] = [:], names: [String] = []
		for l in String(decoding: try p.read("models/players/\(who)/model_\(skin).skin"), as: UTF8.self).lowercased().split(whereSeparator: { $0.isNewline }) {
			let w = l.split(separator: ",", omittingEmptySubsequences: false).map { $0.trimmingCharacters(in: .whitespaces) }; if w.count > 1 { sk[w[0]] = w[1] }
		}
		for i in 0..<ns { names.append(d.name(164 + d.i(164+4*i)).lowercased()) }
		var o = d.i(148); for _ in 0..<min(3, lods-1) { o += d.i(o) }          // the simplest version of the figure
		for i in 0..<ns {
			let a = o + 4 + d.i(o+4+4*i), n = names[d.i(a+4)], nv = d.i(a+12), ov = d.i(a+16), nt = d.i(a+20), ot = d.i(a+24), nr = d.i(a+28), or = d.i(a+32), t = sk[n] ?? "*off"
			if n.hasPrefix("*") || n.contains("_cap_") || t == "*off" || n.contains("augment") { continue }
			let ref = (0..<nr).map { d.i(a+or+4*$0) }, n0 = m.V.count, tex = (t as NSString).deletingPathExtension
			for k in 0..<nv {
				let q = a+ov+32*k, u = UInt32(truncatingIfNeeded: d.i(q+24)), c = Int(u >> 30)+1; var b = [0, 0, 0, 0], w = [0.0, 0, 0, 0], sum = 0.0
				for j in 0..<c { b[j] = ref[Int((u >> UInt32(5*j)) & 31)]; w[j] = j == c-1 ? 1-sum : Double(UInt32(d[q+28+j]) | ((u >> UInt32(12+2*j)) & 0x300))/1023; sum += w[j] }
				m.N.append(V3(d.f(q), d.f(q+4), d.f(q+8))); m.V.append(V3(d.f(q+12), d.f(q+16), d.f(q+20))); m.B.append(b); m.W.append(w)
			}
			for k in 0..<nv { let q = a+ov+32*nv+8*k; m.UV.append(SIMD2(d.f(q), d.f(q+4))) }
			for k in 0..<nt { m.T.append((0..<3).map { n0 + d.i(a+ot+12*k+4*$0) }); m.tx.append(tex) }
			if n == "l_hand" { left = n0..<n0+nv }; if n == "r_hand" { right = n0..<n0+nv }
		}
		if m.V.isEmpty || left.isEmpty || right.isEmpty { throw ParadeError(text: "the figure \(who) looks different from what we know") }
	}
}
// into the pose of one moment, and turned: the figures look along -y, our models along +x
func pose(_ m: Mesh, _ M: [simd_double4x4]) -> ([V3], [V3]) {
	var P: [V3] = [], Q: [V3] = []
	for i in 0..<m.V.count {
		var a = simd_double4x4(0); for j in 0..<4 where m.W[i][j] != 0 { a += m.W[i][j]*M[m.B[i][j]] }
		let p = a*SIMD4(m.V[i], 1), n = a*SIMD4(m.N[i], 0), l = max((n.x*n.x+n.y*n.y+n.z*n.z).squareRoot(), 1e-9)
		P.append(V3(-p.y, p.x, p.z)); Q.append(V3(-n.y, n.x, n.z)/l)
	}
	return (P, Q)
}
// corners at the same place become one
func welded(_ f: Mesh) -> Mesh {
	var o = Mesh(), key: [String: Int] = [:]; let same = f.V.indices.map { i in f.V[0..<i].firstIndex { simd_length($0-f.V[i]) < 0.02 } ?? i }
	for (t, tx) in zip(f.T, f.tx) {
		let r = t.map { same[$0] }; if r[0] == r[1] || r[1] == r[2] || r[0] == r[2] { continue }
		o.T.append(t.map { v in
			let k = "\(same[v]) \(Int((f.UV[v].x*1000).rounded())) \(Int((f.UV[v].y*1000).rounded())) \(tx)"; if let n = key[k] { return n }
			let s = same[v]; key[k] = o.V.count; o.V.append(f.V[s]); o.N.append(f.N[s]); o.UV.append(f.UV[v]); o.B.append(f.B[s]); o.W.append(f.W[s]); return o.V.count-1
		}); o.tx.append(tx)
	}
	return o
}
func percentile(_ a: [Double], _ p: Double) -> Double { let s = a.sorted(), x = Double(s.count-1)*p/100, i = Int(x); return i+1 < s.count ? s[i] + (s[i+1]-s[i])*(x-Double(i)) : s[i] }
// a figure made of boxes for the distance: every box follows the bones of the part it stands for; colours come from a palette
func blocky(_ f: Mesh, small: Bool) -> Mesh {
	let hz = f.V.map { $0.z }.max()!; var boxes: [(V3, V3, Int, Int?)] = [], o = Mesh()
	func part(_ colour: Int, _ shrink: V3 = V3(1, 1, 1), front: Int? = nil, _ sel: (V3) -> Bool) {
		let p = f.V.filter(sel); if p.isEmpty { return }
		let lo = V3(percentile(p.map { $0.x }, 4), percentile(p.map { $0.y }, 4), percentile(p.map { $0.z }, 4)), hi = V3(percentile(p.map { $0.x }, 96), percentile(p.map { $0.y }, 96), percentile(p.map { $0.z }, 96))
		boxes.append(((lo+hi)/2, (hi-lo)/2*shrink, colour, front))
	}
	part(0, V3(0.84, 0.84, 0.9), front: 3) { $0.z > hz*0.865 }; part(1) { $0.z > hz*0.60 && $0.z < hz*0.86 && abs($0.x) < hz*0.115 }; part(2) { $0.z > hz*0.47 && $0.z < hz*0.60 && abs($0.x) < hz*0.12 }
	for s in [-1.0, 1] { part(1) { $0.z < hz*0.27 && $0.x*s > 0 }; part(1) { $0.z < hz*0.50 && $0.z > hz*0.24 && $0.x*s > 0.5 } }
	if !small { for s in [-1.0, 1] { part(1) { $0.x*s > hz*0.13 && $0.x*s < hz*0.24 && $0.z > hz*0.6 }; part(1) { $0.x*s >= hz*0.22 && $0.z > hz*0.6 } } }
	let corner = [V3(-1, -1, -1), V3(1, -1, -1), V3(1, 1, -1), V3(-1, 1, -1), V3(-1, -1, 1), V3(1, -1, 1), V3(1, 1, 1), V3(-1, 1, 1)]
	let sides: [([Int], V3)] = [([0, 1, 5, 4], V3(0, -1, 0)), ([1, 2, 6, 5], V3(1, 0, 0)), ([2, 3, 7, 6], V3(0, 1, 0)), ([3, 0, 4, 7], V3(-1, 0, 0)), ([4, 5, 6, 7], V3(0, 0, 1))]
	for (c, h, colour, front) in boxes {
		let near = f.V.indices.min { simd_length_squared(f.V[$0]-c) < simd_length_squared(f.V[$1]-c) }!
		for (k, side) in sides.enumerated() {
			let b = o.V.count
			for i in side.0 { o.V.append(c+h*corner[i]); o.N.append(side.1); o.UV.append(SIMD2(Double(k == 0 ? front ?? colour : colour)*0.25+0.125, 0.5)); o.B.append(f.B[near]); o.W.append(f.W[near]) }
			o.T += [[b, b+2, b+1], [b, b+3, b+2]]; o.tx += ["pal", "pal"]
		}
	}
	return o
}

// ---- models as the engine reads them (md3)

struct Part { var name: String, V: [[V3]], N: [[V3]], UV: [SIMD2<Double>], T: [[Int]] }          // V[frame][corner]
func md3(_ file: String, _ parts: [Part]) throws -> Data {
	var S: [(String, Part, [Int], [[Int]])] = []; let nf = parts[0].V.count
	for p in parts {          // at most 950 corners and 1900 triangles in one piece
		var cur: [[Int]] = [], ids: [Int] = [], at: [Int: Int] = [:]
		func flush() { if !cur.isEmpty { S.append((p.name, p, ids, cur)) }; cur = []; ids = []; at = [:] }
		for t in p.T {
			if ids.count + t.filter({ at[$0] == nil }).count > 950 || cur.count >= 1900 { flush() }
			cur.append(t.map { v in if let k = at[v] { return k }; at[v] = ids.count; ids.append(v); return ids.count-1 })
		}
		flush()
	}
	guard S.count <= 32 else { throw ParadeError(text: "\(file) has too many pieces") }
	var body = Out()
	for (i, (name, p, ids, T)) in S.enumerated() {
		let nv = ids.count, b = 108+68, c = b+12*T.count, e = c+8*nv
		body.d.append(contentsOf: "IDP3".utf8); body.text("s\(i)", 64); body.i32(0, nf, 1, nv, T.count, b, 108, c, e, e+8*nv*nf); body.text("models/map_objects/em/"+name, 64); body.i32(0)
		for t in T { body.i32(t[0], t[1], t[2]) }
		for v in ids { body.f32(p.UV[v].x, p.UV[v].y) }
		for f in 0..<nf { for v in ids {
			let q = p.V[f][v]*64, n = p.N[f][v]; guard max(abs(q.x), abs(q.y), abs(q.z)) < 32700 else { throw ParadeError(text: "\(file) is too large") }
			let la = Int((acos(min(1, max(-1, n.z)))*255/(2*Double.pi)).rounded()) & 255, lo = Int((atan2(n.y, n.x)*255/(2*Double.pi)).rounded()) & 255
			body.u16(Int(q.x.rounded()), Int(q.y.rounded()), Int(q.z.rounded()), lo | la << 8)
		} }
	}
	var h = Out(); let o = 108+56*nf
	h.d.append(contentsOf: "IDP3".utf8); h.i32(15); h.text(file, 64); h.i32(0, nf, 0, S.count, 0, 108, o, o, o+body.d.count)
	for f in 0..<nf {
		var lo = V3(repeating: 1e9), hi = V3(repeating: -1e9), r = 0.0
		for (_, p, ids, _) in S { for v in ids { let q = p.V[f][v]; lo = simd_min(lo, q); hi = simd_max(hi, q); r = max(r, simd_length(q)) } }
		h.f32(lo.x, lo.y, lo.z, hi.x, hi.y, hi.z, 0, 0, 0, r); h.text("f", 16)
	}
	return h.d + body.d
}
struct Dice {          // the same numbers on every Mac
	var s: UInt64
	mutating func next() -> Double { s &+= 0x9e3779b97f4a7c15; var z = s; z = (z ^ (z >> 30)) &* 0xbf58476d1ce4e5b9; z = (z ^ (z >> 27)) &* 0x94d049bb133111eb; return Double((z ^ (z >> 31)) >> 11)/Double(1 << 53) }
	mutating func normal(_ sigma: Double) -> Double { let a = max(next(), 1e-12), b = next(); return sigma*(-2*log(a)).squareRoot()*cos(2*Double.pi*b) }
}
// 40 people, five rows of eight, with their walk recorded in. detail 0: the figure itself, 1 and 2: made of boxes
func block(_ name: String, _ sk: Skeleton, _ f: Figure, _ walk: String, frames nf: Int, detail: Int, rifle: Bool, names: [String: String]) throws -> Data {
	guard let (s0, sn) = sk.seq[walk] else { throw ParadeError(text: "the movement \(walk) is missing") }
	let m = detail == 0 ? welded(f.m) : blocky(f.m, small: detail == 2); var PV: [[V3]] = [], PN: [[V3]] = [], hands: [V3] = []
	for i in 0..<nf {
		let M = sk.bones(s0 + Int((Double(i*sn)/Double(nf)).rounded()) % sn), (p, n) = pose(m, M), all = pose(f.m, M).0
		func middle(_ r: Range<Int>) -> V3 { return all[r].reduce(V3(), +)/Double(r.count) }
		hands.append((middle(f.left)+middle(f.right))/2); PV.append(p); PN.append(n)
	}
	let low = PV.joined().map { $0.z }.min()!; for i in 0..<nf { for k in PV[i].indices { PV[i][k].z -= low }; hands[i].z -= low }
	var parts: [String: Part] = [:], order: [String] = [], r = Dice(s: 3)
	func put(_ t: String, _ V: [[V3]], _ N: [[V3]], _ UV: [SIMD2<Double>], _ T: [[Int]]) {
		if parts[t] == nil { parts[t] = Part(name: t, V: [[V3]](repeating: [], count: nf), N: [[V3]](repeating: [], count: nf), UV: [], T: []); order.append(t) }
		let b = parts[t]!.UV.count; for i in 0..<nf { parts[t]!.V[i] += V[i]; parts[t]!.N[i] += N[i] }; parts[t]!.UV += UV; parts[t]!.T += T.map { $0.map { $0+b } }
	}
	var gun: [[V3]] = []; let a = simd_normalize(V3(0.10, 0.62, 0.78)), b = simd_normalize(simd_cross(a, V3(1, 0, 0))), c = simd_cross(a, b)          // a simple rifle across the chest
	if rifle { for (l0, l1, w, h) in [(-9.0, 11.0, 0.9, 1.7), (11, 19, 0.45, 0.45)].prefix(detail == 0 ? 2 : 1) { gun.append([l0, l1].flatMap { l in [(-1.0, -1.0), (1, -1), (1, 1), (-1, 1)].map { a*l + b*w*$0.0 + c*h*$0.1 } }) } }
	let gunT = [[0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7], [4, 5, 6], [4, 6, 7]]
	let split: [(String, [Int], [[Int]])] = Set(m.tx).sorted().map { t in
		var ids: [Int] = [], at: [Int: Int] = [:]; let T = zip(m.T, m.tx).filter { $0.1 == t }.map { $0.0.map { v -> Int in if let k = at[v] { return k }; at[v] = ids.count; ids.append(v); return ids.count-1 } }; return (names[t]!, ids, T)
	}
	for i in 0..<5 { for j in 0..<8 {
		let off = V3(92-Double(i)*46+r.normal(0.8), (Double(j)-3.5)*40+r.normal(0.8), 0), y = r.normal(1.6)*Double.pi/180, k = 0.985+0.03*r.next(), cs = cos(y)*k, sn = sin(y)*k
		func turn(_ p: V3) -> V3 { return V3(cs*p.x-sn*p.y, sn*p.x+cs*p.y, k*p.z) }
		for (t, ids, T) in split { put(t, PV.map { q in ids.map { turn(q[$0])+off } }, PN.map { q in ids.map { simd_normalize(turn(q[$0])) } }, ids.map { m.UV[$0] }, T) }
		for g in gun { let mid = g.reduce(V3(), +)/8; put("gun", hands.map { h in g.map { turn($0+h+V3(3.2, 0, 1))+off } }, hands.map { _ in g.map { simd_normalize($0-mid) } }, [SIMD2<Double>](repeating: SIMD2(0.5, 0.5), count: 8), gunT) }
	} }
	return try md3(name+".md3", order.map { parts[$0]! })
}

// ---- the open car of the Grand Moff

final class Bag {
	var V: [V3] = [], N: [V3] = [], T: [[Int]] = []; let colour: Int
	init(_ c: Int) { colour = c }
	func poly(_ P: [V3]) { let n = simd_cross(P[1]-P[0], P[2]-P[0]), l = max(simd_length(n), 1e-9), b = V.count; V += P; N += P.map { _ in n/l }; for k in 1..<P.count-1 { T.append([b, b+k, b+k+1]) } }
	func loft(_ A: [V3], _ B: [V3], _ first: Bool = true, _ last: Bool = true) {
		let n = A.count, c = (A.reduce(V3(), +)+B.reduce(V3(), +))/Double(2*n)
		func out(_ P: [V3]) -> [V3] { return simd_dot(simd_cross(P[1]-P[0], P[2]-P[0]), P.reduce(V3(), +)/Double(P.count)-c) > 0 ? P : P.reversed() }
		for i in 0..<n { let j = (i+1) % n; poly(out([A[i], A[j], B[j], B[i]])) }
		if first { poly(out(A)) }; if last { poly(out(B)) }
	}
}
func ring(_ x: Double, _ y: Double, _ z: Double, _ r: Double, _ axis: Character, _ n: Int) -> [V3] {
	return (0..<n).map { let t = 2*Double.pi*Double($0)/Double(n), a = r*cos(t), b = r*sin(t); return V3(x, y, z) + (axis == "y" ? V3(a, 0, b) : axis == "x" ? V3(0, a, b) : V3(a, b, 0)) }
}
func slice(_ x: Double, _ w: Double, _ z0: Double, _ z1: Double, _ c: Double, at y: Double = 0) -> [V3] {
	return [(-w+c, z0), (w-c, z0), (w, z0+c), (w, z1-c), (w-c, z1), (-w+c, z1), (-w, z1-c), (-w, z0+c)].map { V3(x, $0.0+y, $0.1) }
}
func car() -> Part {
	let black = Bag(0), grey = Bag(1), chrome = Bag(2), red = Bag(3), bright = Bag(4), dark = Bag(5)
	let secs = [slice(-128, 34, 26, 44, 5), slice(-110, 46, 15, 50, 8), slice(-30, 48, 14, 48, 8), slice(40, 47, 14, 46, 8), slice(100, 40, 16, 40, 8), slice(134, 24, 21, 32, 4)]
	for i in 0..<5 { black.loft(secs[i], secs[i+1], i == 0, i == 4) }
	for s in [-1.0, 1] {
		black.loft(slice(-120, 8, 12, 40, 4, at: s*50), slice(-40, 8, 10, 34, 4, at: s*50)); black.loft(slice(52, 9, 10, 32, 4, at: s*47), slice(128, 6, 15, 25, 3, at: s*36))
		chrome.loft(slice(-108, 1.4, 34, 37, 0.4, at: s*48.5), slice(60, 1.4, 32, 35, 0.4, at: s*48.5)); chrome.loft(ring(62, s*30, 40, 1.1, "z", 6), ring(62, s*30, 82, 0.8, "z", 6))
		bright.loft([V3(60, s*30, 60), V3(60, s*30.8, 60), V3(60, s*30.8, 81), V3(60, s*30, 81)], [V3(26, s*32, 63), V3(26, s*32.8, 63), V3(26, s*32.8, 80), V3(26, s*32, 80)])          // pennants
		grey.loft(ring(-133, s*22, 32, 8, "x", 10), ring(-118, s*22, 32, 9, "x", 10))
	}
	dark.loft(slice(-104, 40, 47, 51, 2), slice(6, 40, 47, 51, 2)); dark.loft(slice(14, 34, 45, 49, 2), slice(54, 32, 44, 48, 2))
	for (x0, x1, w, z) in [(-108.0, -104.0, 44.0, 70.0), (6, 10, 42, 62), (56, 60, 34, 60)] { black.loft(slice(x0, w, 44, z, 3), slice(x1, w, 44, z, 3)) }
	for s in [-1.0, 1] { black.loft(slice(-106, 2.4, 44, 62, 0.5, at: s*42), slice(8, 2.4, 44, 60, 0.5, at: s*42)) }
	chrome.loft(ring(-22, -26, 84, 1.3, "y", 6), ring(-22, 26, 84, 1.3, "y", 6)); for y in [-26.0, 0, 26] { chrome.loft(ring(-22, y, 50, 1.2, "z", 6), ring(-22, y, 84, 1.2, "z", 6)) }
	for y in [-25.0, 25] {          // two guards in red cloaks
		let cloak = [(50.0, 14.0), (72, 10.5), (92, 11.5), (102, 10), (106, 5)], helmet = [(103.0, 6.4), (112, 6.6), (117, 5.6), (120, 3), (121.5, 0.6)]
		for (bag, shape) in [(red, cloak), (bright, helmet)] { for i in 0..<4 { bag.loft(ring(-86, y, shape[i].0, shape[i].1, "z", 12), ring(-86, y, shape[i+1].0, shape[i+1].1, "z", 12), false, false) } }
		dark.loft([V3(-79.2, y-3.6, 111), V3(-79.2, y+3.6, 111), V3(-79.2, y+3.6, 113.4), V3(-79.2, y-3.6, 113.4)], [V3(-81, y-4, 111), V3(-81, y+4, 111), V3(-81, y+4, 113.4), V3(-81, y-4, 113.4)])
		let st = y + (y > 0 ? 9 : -9); chrome.loft(ring(-74, st, 50, 0.9, "z", 6), ring(-74, st, 138, 0.7, "z", 6))
	}
	var p = Part(name: "car_pal", V: [[]], N: [[]], UV: [], T: [])
	for b in [black, grey, chrome, red, bright, dark] { let o = p.UV.count; p.V[0] += b.V; p.N[0] += b.N; p.UV += b.V.map { _ in SIMD2((Double(b.colour)+0.5)/8, (Double(b.colour)+0.5)/8) }; p.T += b.T.map { $0.map { $0+o } } }
	return p
}
// one person in some moments of a movement, the feet of the first at this place
func person(_ sk: Skeleton, _ f: Figure, _ what: String, _ moments: [Double], at: V3, names: [String: String]) throws -> [Part] {
	guard let (s0, sn) = sk.seq[what] else { throw ParadeError(text: "the movement \(what) is missing") }
	let m = welded(f.m); var P = moments.map { pose(m, sk.bones(s0+min(sn-1, Int($0*Double(sn))))) }; let low = P[0].0.map { $0.z }.min()!
	for i in P.indices { for k in P[i].0.indices { P[i].0[k] += at-V3(0, 0, low) } }
	return Set(m.tx).sorted().map { t in Part(name: names[t]!, V: P.map { $0.0 }, N: P.map { $0.1 }, UV: m.UV, T: zip(m.T, m.tx).filter { $0.1 == t }.map { $0.0 }) }
}

// ---- pictures

func jpg(_ w: Int, _ h: Int, _ rgb: [UInt8]) throws -> Data {
	var px = [UInt8](repeating: 255, count: w*h*4); for i in 0..<w*h { for k in 0..<3 { px[4*i+k] = rgb[3*i+k] } }
	let out = NSMutableData(), space = CGColorSpace(name: CGColorSpace.sRGB)!
	guard let prov = CGDataProvider(data: Data(px) as CFData), let img = CGImage(width: w, height: h, bitsPerComponent: 8, bitsPerPixel: 32, bytesPerRow: w*4, space: space, bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.noneSkipLast.rawValue), provider: prov, decode: nil, shouldInterpolate: false, intent: .defaultIntent),
		let d = CGImageDestinationCreateWithData(out, "public.jpeg" as CFString, 1, nil) else { throw ParadeError(text: "a picture could not be written") }
	CGImageDestinationAddImage(d, img, [kCGImageDestinationLossyCompressionQuality: 0.93] as CFDictionary); CGImageDestinationFinalize(d); return out as Data
}
func palette(_ c: [[Int]]) throws -> Data { var px: [UInt8] = []; for _ in 0..<16 { for k in c { for _ in 0..<16 { px += k.map { UInt8($0) } } } }; return try jpg(c.count*16, 16, px) }
func picture(_ p: Paks, _ name: String) throws -> (Int, Int, [UInt8]) {
	for e in [".jpg", ".png", ".tga"] {
		guard let d = try? p.read(name+e), let s = CGImageSourceCreateWithData(d as CFData, nil), let i = CGImageSourceCreateImageAtIndex(s, 0, nil) else { continue }
		var px = [UInt8](repeating: 0, count: i.width*i.height*4)
		// without the transparency: it would darken the colours
		let plain = i.alphaInfo == .none ? i : i.copy(colorSpace: i.colorSpace ?? CGColorSpaceCreateDeviceRGB()) ?? i
		let ok = px.withUnsafeMutableBytes { b -> Bool in
			guard let c = CGContext(data: b.baseAddress, width: i.width, height: i.height, bitsPerComponent: 8, bytesPerRow: i.width*4, space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else { return false }
			c.draw(plain, in: CGRect(x: 0, y: 0, width: i.width, height: i.height)); return true
		}
		if ok { var rgb: [UInt8] = []; rgb.reserveCapacity(i.width*i.height*3); for k in 0..<i.width*i.height { rgb += px[4*k..<4*k+3] }; return (i.width, i.height, rgb) }
	}
	throw ParadeError(text: "Jedi Academy has no picture " + name)
}
// white dress uniform: the only light figure in the column, so that one finds him
func white(_ w: Int, _ h: Int, _ rgb: [UInt8]) throws -> Data {
	let l = (0..<w*h).map { (Double(rgb[3*$0])+Double(rgb[3*$0+1])+Double(rgb[3*$0+2]))/765 }, top = max(percentile(l, 90), 0.05)
	return try jpg(w, h, l.flatMap { v in [0.93, 0.94, 0.90].map { UInt8((0.66+0.34*min(1, v/top))*$0*255+0.5) } })
}

func makeParade(from dir: URL, to file: URL) throws {
	let p = try Paks(dir), sk = try Skeleton(p), em = "models/map_objects/em/"; var out: [(String, Data)] = []
	let trooper = try Figure(p, "stormtrooper", "default"), officer = try Figure(p, "imperial", "default"), moff = try Figure(p, "imperial", "commander")
	let last = { (t: String) in String(t.split(separator: "/").last!) }
	let tr = ["models/players/stormtrooper/torso_legs": "tr_body", "models/players/stormtrooper/helmet": "tr_head", "models/players/stormtrooper/armor": "tr_arm", "pal": "troop_pal"]
	var of = ["pal": "officer_pal"], mo: [String: String] = [:]; for t in officer.m.tx { of[t] = "of_"+last(t) }; for t in moff.m.tx { mo[t] = "mo_"+last(t) }
	guard Set(trooper.m.tx).isSubset(of: Set(tr.keys)) else { throw ParadeError(text: "the trooper looks different from what we know") }
	for i in 0..<3 {
		out.append((em+"troop\(i).md3", try block("troop\(i)", sk, trooper, "BOTH_WALK2", frames: 12, detail: i, rifle: true, names: tr)))
		out.append((em+"officer\(i).md3", try block("officer\(i)", sk, officer, "BOTH_WALK1", frames: 13, detail: i, rifle: false, names: of)))
	}
	out.append((em+"troop_pal.jpg", try palette([[214, 218, 222], [196, 200, 205], [92, 95, 100], [38, 40, 44]]))); out.append((em+"officer_pal.jpg", try palette([[58, 58, 60], [40, 41, 43], [30, 30, 32], [150, 118, 98]])))
	out.append((em+"car.md3", try md3("car.md3", [car()] + person(sk, officer, "BOTH_STAND1", [0], at: V3(34, 0, 14), names: of))))          // the driver, half hidden in the car
	var M = try person(sk, moff, "BOTH_STAND1", (0..<12).map { Double($0)/12 }, at: V3(-44, 0, 51), names: mo); let D = try person(sk, moff, "BOTH_DEATH1", (0..<20).map { Double($0)/19 }, at: V3(-44, 0, 51), names: mo)
	for i in M.indices { M[i].V += D[i].V; M[i].N += D[i].N }
	out.append((em+"moff.md3", try md3("moff.md3", M)))
	for (t, k) in mo.sorted(by: { $0.key < $1.key }) {
		let (w, h, rgb) = try picture(p, t); out.append((em+k+".jpg", try t.contains("torso") || t.contains("legs") || t.hasSuffix("bl_head") ? white(w, h, rgb) : jpg(w, h, rgb)))
	}
	try writePak(out, to: file)
}

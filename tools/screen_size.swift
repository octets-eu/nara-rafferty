// Prints "builtin|external width height" of the main display: real pixels, without the strip beside the notch
// Build: swiftc -O -o screen_size screen_size.swift
import AppKit
guard let s = NSScreen.screens.first else { exit(1) }
let id = s.deviceDescription[NSDeviceDescriptionKey("NSScreenNumber")] as! CGDirectDisplayID
let k = s.backingScaleFactor
print(CGDisplayIsBuiltin(id) != 0 ? "builtin" : "external", Int(s.frame.width * k), Int((s.frame.height - s.safeAreaInsets.top) * k))

// Math Notes for macOS: native window wrapping WebKit (Safari's rendering engine).
// Bundles the built web app inside Resources/web and serves it over the custom
// mathnotes://app/math-notes/ scheme — full offline support without file:// quirks.
// Requests to .../math-notes/api/science/... are forwarded to the optional Science
// backend (default http://127.0.0.1:8472, configurable via MATH_NOTES_SCIENCE_URL
// or UserDefaults key "scienceServerURL"). Everything except Science works offline.
// Notes are persisted in the app's own WebKit localStorage, separate from browsers.
//
// Automated self-test flags:
//   --selftest <dir>                  Runs with an ephemeral data store (does not touch
//                                     saved notes): verifies page load, formula parsing
//                                     and plotting, theme switching, Science proxy,
//                                     Edit copy/paste, and menus -> report.json + PNGs.
//   --selftest-store write|read <dir> Verifies localStorage persistence across launches
//                                     using an isolated test key that is cleaned up.
import Cocoa
import WebKit

let defaultScienceURL = URL(string: "http://127.0.0.1:8472")!
let basePath = "/math-notes/"
let startURL = URL(string: "mathnotes://app/math-notes/")!
let testKey = "math-notes.mac-app-selftest"

func resolveScienceBaseURL() -> URL {
    let candidates = [
        ProcessInfo.processInfo.environment["MATH_NOTES_SCIENCE_URL"],
        UserDefaults.standard.string(forKey: "scienceServerURL"),
    ]
    for raw in candidates {
        guard let trimmed = raw?.trimmingCharacters(in: .whitespacesAndNewlines), !trimmed.isEmpty,
              let url = URL(string: trimmed), let scheme = url.scheme?.lowercased(),
              scheme == "http" || scheme == "https", url.host != nil else { continue }
        return url
    }
    return defaultScienceURL
}

var logURL = FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent("Library/Logs/MathNotes.log")
func logLine(_ s: String) {
    let line = "\(Date()) \(s)\n"
    if let h = try? FileHandle(forWritingTo: logURL) {
        h.seekToEndOfFile()
        h.write(Data(line.utf8))
        try? h.close()
    } else {
        try? line.write(to: logURL, atomically: true, encoding: .utf8)
    }
}

// Page backgrounds (styles.css light & dark --background) prevent a white flash on launch.
let lightBackground = NSColor(srgbRed: 0xf3 / 255.0, green: 0xf3 / 255.0, blue: 0xf1 / 255.0, alpha: 1)
let darkBackground = NSColor(srgbRed: 0x15 / 255.0, green: 0x16 / 255.0, blue: 0x18 / 255.0, alpha: 1)
let pageBackground = NSColor(name: nil) { ap in
    ap.bestMatch(from: [.darkAqua, .aqua]) == .darkAqua ? darkBackground : lightBackground
}

func readAll(_ stream: InputStream) -> Data {
    stream.open()
    defer { stream.close() }
    var data = Data()
    var buf = [UInt8](repeating: 0, count: 65536)
    while true {
        let n = stream.read(&buf, maxLength: buf.count)
        if n <= 0 { break }
        data.append(buf, count: n)
    }
    return data
}

/// Encodes a Swift string as a safe JavaScript string literal via JSON serialization.
func jsLiteral(_ s: String) -> String {
    guard let d = try? JSONSerialization.data(withJSONObject: [s]), let a = String(data: d, encoding: .utf8) else { return "\"\"" }
    return String(a.dropFirst().dropLast())
}

// Serves mathnotes://app/math-notes/... from Resources/web and proxies .../api/science/... to the Science backend.
final class Files: NSObject, WKURLSchemeHandler {
    let root: URL
    let scienceBaseURL: URL
    var missing: [String] = []
    var forwarded: [String] = []
    private var live: [ObjectIdentifier: URLSessionDataTask] = [:]
    private lazy var session: URLSession = {
        let c = URLSessionConfiguration.ephemeral
        c.timeoutIntervalForRequest = 300
        c.timeoutIntervalForResource = 600
        return URLSession(configuration: c)
    }()
    static let types = ["html": "text/html; charset=utf-8", "js": "text/javascript; charset=utf-8",
                        "mjs": "text/javascript; charset=utf-8", "css": "text/css; charset=utf-8",
                        "json": "application/json; charset=utf-8", "map": "application/json; charset=utf-8",
                        "txt": "text/plain; charset=utf-8", "md": "text/plain; charset=utf-8",
                        "png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "webp": "image/webp",
                        "gif": "image/gif", "svg": "image/svg+xml", "ico": "image/x-icon",
                        "woff2": "font/woff2", "woff": "font/woff", "ttf": "font/ttf", "otf": "font/otf",
                        "wasm": "application/wasm", "webmanifest": "application/manifest+json"]

    init(root: URL, scienceBaseURL: URL) {
        self.root = root.standardizedFileURL
        self.scienceBaseURL = scienceBaseURL
    }

    func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
        guard let url = task.request.url, let parts = URLComponents(url: url, resolvingAgainstBaseURL: false) else { return }
        let path = parts.path
        if path.hasPrefix(basePath + "api/") { forward(task, url: url, parts: parts); return }
        guard path == "/math-notes" || path.hasPrefix(basePath) else { notFound(task, url: url, path: path); return }
        var rel = path == "/math-notes" ? "" : String(path.dropFirst(basePath.count))
        if rel.isEmpty || rel.hasSuffix("/") { rel += "index.html" }
        let file = root.appendingPathComponent(rel).standardizedFileURL
        guard file.path.hasPrefix(root.path + "/"), let data = try? Data(contentsOf: file) else {
            notFound(task, url: url, path: path); return
        }
        let type = Files.types[file.pathExtension.lowercased()] ?? "application/octet-stream"
        respond(task, url: url, status: 200, type: type, data: data)
    }

    // Cancel active network tasks if the page aborts the request (for example when closing Science).
    func webView(_ webView: WKWebView, stop task: WKURLSchemeTask) {
        live.removeValue(forKey: ObjectIdentifier(task))?.cancel()
    }

    func notFound(_ task: WKURLSchemeTask, url: URL, path: String) {
        missing.append(path)
        logLine("missing file: \(path)")
        respond(task, url: url, status: 404, type: "text/plain; charset=utf-8", data: Data("Not found".utf8))
    }

    func respond(_ task: WKURLSchemeTask, url: URL, status: Int, type: String, data: Data) {
        let r = HTTPURLResponse(url: url, statusCode: status, httpVersion: "HTTP/1.1",
                                headerFields: ["Content-Type": type, "Content-Length": String(data.count), "Cache-Control": "no-cache"])!
        task.didReceive(r)
        task.didReceive(data)
        task.didFinish()
    }

    // Forwards .../math-notes/api/science/<endpoint> to <scienceBaseURL>/<endpoint>.
    func forward(_ task: WKURLSchemeTask, url: URL, parts: URLComponents) {
        guard var target = URLComponents(url: scienceBaseURL, resolvingAgainstBaseURL: false) else {
            notFound(task, url: url, path: parts.path); return
        }
        let sciencePrefix = basePath + "api/science/"
        let apiPrefix = basePath + "api/"
        let incoming = parts.percentEncodedPath
        let rel: String
        if incoming.hasPrefix(sciencePrefix) {
            rel = String(incoming.dropFirst(sciencePrefix.count))
        } else if incoming.hasPrefix(apiPrefix) {
            rel = String(incoming.dropFirst(apiPrefix.count))
        } else {
            rel = incoming
        }
        let baseEncoded = target.percentEncodedPath.hasSuffix("/")
            ? String(target.percentEncodedPath.dropLast())
            : target.percentEncodedPath
        target.percentEncodedPath = baseEncoded + "/" + rel
        target.percentEncodedQuery = parts.percentEncodedQuery
        guard let targetURL = target.url else { notFound(task, url: url, path: parts.path); return }
        var req = URLRequest(url: targetURL)
        let method = task.request.httpMethod ?? "GET"
        req.httpMethod = method
        for h in ["Content-Type", "Accept"] {
            if let v = task.request.value(forHTTPHeaderField: h) { req.setValue(v, forHTTPHeaderField: h) }
        }
        var body = task.request.httpBody
        if body == nil, let stream = task.request.httpBodyStream { body = readAll(stream) }
        if let b = body, !b.isEmpty { req.httpBody = b }
        let label = "\(method) \(parts.path)" + ((body?.isEmpty == false) ? " (\(body!.count) bytes)" : "")
        let id = ObjectIdentifier(task)
        let job = session.dataTask(with: req) { data, response, error in
            DispatchQueue.main.async {
                guard self.live.removeValue(forKey: id) != nil else { return }
                if let http = response as? HTTPURLResponse {
                    let type = http.value(forHTTPHeaderField: "Content-Type") ?? "application/octet-stream"
                    self.forwarded.append("\(label) -> \(http.statusCode)")
                    self.respond(task, url: url, status: http.statusCode, type: type, data: data ?? Data())
                } else {
                    let why = error?.localizedDescription ?? "no response"
                    self.forwarded.append("\(label) -> unreachable: \(why)")
                    logLine("Science: cannot reach server (\(self.scienceBaseURL.absoluteString)): \(why)")
                    let text = "Cannot reach the Science server (\(self.scienceBaseURL.absoluteString)): \(why). Start the local server-science backend or configure MATH_NOTES_SCIENCE_URL."
                    let json = (try? JSONSerialization.data(withJSONObject: ["error": text])) ?? Data(text.utf8)
                    self.respond(task, url: url, status: 503, type: "application/json; charset=utf-8", data: json)
                }
            }
        }
        live[id] = job
        job.resume()
    }
}

final class App: NSObject, NSApplicationDelegate, WKNavigationDelegate, WKUIDelegate, WKScriptMessageHandler {
    var window: NSWindow!
    var web: WKWebView!
    var files: Files!
    var pageLog: [String] = []
    var pageTheme = ""
    var testDir: URL?
    var storeMode: String?
    var report: [String: Any] = [:]
    var finished = false
    var loadWaiters: [CheckedContinuation<Void, Never>] = []

    func applicationDidFinishLaunching(_ n: Notification) {
        let args = CommandLine.arguments
        if let i = args.firstIndex(of: "--selftest"), i + 1 < args.count { testDir = URL(fileURLWithPath: args[i + 1]) }
        if let i = args.firstIndex(of: "--selftest-store"), i + 2 < args.count {
            storeMode = args[i + 1]
            testDir = URL(fileURLWithPath: args[i + 2])
        }
        let testing = testDir != nil
        if let dir = testDir {
            try? FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
            logURL = dir.appendingPathComponent("app.log")
        }
        NSWindow.allowsAutomaticWindowTabbing = false
        let res = Bundle.main.resourceURL!.appendingPathComponent("web")
        let scienceURL = resolveScienceBaseURL()
        let cfg = WKWebViewConfiguration()
        // Main self-test runs in a non-persistent store so user notes remain untouched.
        cfg.websiteDataStore = (testing && storeMode == nil) ? .nonPersistent() : .default()
        files = Files(root: res, scienceBaseURL: scienceURL)
        cfg.setURLSchemeHandler(files, forURLScheme: "mathnotes")
        cfg.userContentController.add(self, name: "mnlog")
        cfg.userContentController.add(self, name: "mntheme")
        // Capture page errors and missing assets into the log and self-test report.
        let errorsHook = """
        (function () {
          const post = t => { try { window.webkit.messageHandlers.mnlog.postMessage(String(t)); } catch (e) {} };
          addEventListener('error', e => {
            if (e.message) post('error: ' + e.message + ' @' + (e.filename || '') + ':' + (e.lineno || 0));
            else post('failed to load: ' + ((e.target && (e.target.src || e.target.href)) || '?'));
          }, true);
          addEventListener('unhandledrejection', e => post('unhandled rejection: ' + ((e.reason && e.reason.message) || e.reason)));
          const ce = console.error.bind(console);
          console.error = (...a) => { post('console.error: ' + a.join(' ')); ce(...a); };
        })();
        """
        cfg.userContentController.addUserScript(WKUserScript(source: errorsHook, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        // Mirror the page's light/dark theme attribute onto the native window title bar.
        let themeHook = """
        (function () {
          let last = '';
          const send = () => {
            const el = document.querySelector('[data-theme]');
            const t = el ? el.getAttribute('data-theme') : '';
            if (t && t !== last) { last = t; try { window.webkit.messageHandlers.mntheme.postMessage(t); } catch (e) {} }
          };
          new MutationObserver(send).observe(document.documentElement,
            { subtree: true, childList: true, attributes: true, attributeFilter: ['data-theme'] });
          send();
        })();
        """
        cfg.userContentController.addUserScript(WKUserScript(source: themeHook, injectionTime: .atDocumentEnd, forMainFrameOnly: true))

        let screen = NSScreen.main?.visibleFrame ?? NSRect(x: 0, y: 0, width: 1440, height: 900)
        let w = min(1320, screen.width - 80), h = min(860, screen.height - 60)
        let rect = NSRect(x: screen.midX - w / 2, y: screen.midY - h / 2, width: w, height: h)
        window = NSWindow(contentRect: rect, styleMask: [.titled, .closable, .miniaturizable, .resizable],
                          backing: .buffered, defer: false)
        window.title = testing ? "Math Notes — Self-Test" : "Math Notes"
        window.backgroundColor = pageBackground
        window.collectionBehavior = [.fullScreenPrimary]
        window.minSize = NSSize(width: 640, height: 440)
        window.isReleasedWhenClosed = false
        if !testing { window.setFrameAutosaveName("MathNotesWindow") }
        web = WKWebView(frame: window.contentView!.bounds, configuration: cfg)
        web.autoresizingMask = [.width, .height]
        web.navigationDelegate = self
        web.uiDelegate = self
        web.setValue(false, forKey: "drawsBackground")
        if #available(macOS 13.3, *) { web.isInspectable = true }
        if !testing {
            let z = UserDefaults.standard.double(forKey: "pageZoom")
            if z >= 0.5 && z <= 3 { web.pageZoom = z }
        }
        window.contentView!.addSubview(web)
        buildMenu()
        logLine("launch\(testing ? " (selftest)" : ""), web: \(res.path), science: \(scienceURL.absoluteString)")
        if let dir = testDir {
            window.orderFrontRegardless()  // render without stealing keyboard focus
            DispatchQueue.main.asyncAfter(deadline: .now() + 240) {
                if !self.finished { self.report["result"] = "self-test timed out (240s)"; self.finish(dir, "report.json", ok: false, code: 2) }
            }
            Task { @MainActor in
                if let mode = self.storeMode { await self.storeTest(mode, dir) } else { await self.selftest(dir) }
            }
        } else {
            window.makeKeyAndOrderFront(nil)
            window.makeFirstResponder(web)
            if #available(macOS 14.0, *) { NSApp.activate() } else { NSApp.activate(ignoringOtherApps: true) }
            web.load(URLRequest(url: startURL))
        }
    }

    func menuItem(_ title: String, _ action: Selector?, _ key: String,
                  _ mods: NSEvent.ModifierFlags = [.command], target: AnyObject? = nil) -> NSMenuItem {
        let it = NSMenuItem(title: title, action: action, keyEquivalent: key)
        it.keyEquivalentModifierMask = mods
        it.target = target
        return it
    }

    func buildMenu() {
        let appMenu = NSMenu(title: "Math Notes")
        appMenu.addItem(menuItem("About Math Notes", #selector(NSApplication.orderFrontStandardAboutPanel(_:)), ""))
        appMenu.addItem(.separator())
        appMenu.addItem(menuItem("Hide Math Notes", #selector(NSApplication.hide(_:)), "h"))
        appMenu.addItem(menuItem("Hide Others", #selector(NSApplication.hideOtherApplications(_:)), "h", [.command, .option]))
        appMenu.addItem(menuItem("Show All", #selector(NSApplication.unhideAllApplications(_:)), ""))
        appMenu.addItem(.separator())
        appMenu.addItem(menuItem("Quit Math Notes", #selector(NSApplication.terminate(_:)), "q"))

        let edit = NSMenu(title: "Edit")
        edit.addItem(menuItem("Undo", Selector(("undo:")), "z"))
        edit.addItem(menuItem("Redo", Selector(("redo:")), "z", [.command, .shift]))
        edit.addItem(.separator())
        edit.addItem(menuItem("Cut", #selector(NSText.cut(_:)), "x"))
        edit.addItem(menuItem("Copy", #selector(NSText.copy(_:)), "c"))
        edit.addItem(menuItem("Paste", #selector(NSText.paste(_:)), "v"))
        edit.addItem(menuItem("Select All", #selector(NSText.selectAll(_:)), "a"))

        let view = NSMenu(title: "View")
        view.addItem(menuItem("Actual Size", #selector(App.zoomReset(_:)), "0", target: self))
        view.addItem(menuItem("Zoom In", #selector(App.zoomIn(_:)), "=", target: self))
        let plus = menuItem("Zoom In", #selector(App.zoomIn(_:)), "+", target: self)
        plus.isHidden = true
        plus.allowsKeyEquivalentWhenHidden = true
        view.addItem(plus)
        view.addItem(menuItem("Zoom Out", #selector(App.zoomOut(_:)), "-", target: self))
        view.addItem(.separator())
        view.addItem(menuItem("Enter Full Screen", #selector(NSWindow.toggleFullScreen(_:)), "f", [.command, .control]))

        let win = NSMenu(title: "Window")
        win.addItem(menuItem("Minimize", #selector(NSWindow.performMiniaturize(_:)), "m"))
        win.addItem(menuItem("Zoom", #selector(NSWindow.performZoom(_:)), ""))
        win.addItem(.separator())
        win.addItem(menuItem("Close", #selector(NSWindow.performClose(_:)), "w"))

        let main = NSMenu()
        for m in [appMenu, edit, view, win] {
            let top = NSMenuItem(title: m.title, action: nil, keyEquivalent: "")
            top.submenu = m
            main.addItem(top)
        }
        NSApp.mainMenu = main
        NSApp.windowsMenu = win
    }

    // Page zoom: Cmd+= / Cmd+- / Cmd+0, persisted across launches.
    @objc func zoomIn(_ sender: Any?) { setZoom(web.pageZoom * 1.1) }
    @objc func zoomOut(_ sender: Any?) { setZoom(web.pageZoom / 1.1) }
    @objc func zoomReset(_ sender: Any?) { setZoom(1) }
    func setZoom(_ z: CGFloat) {
        let v = min(3, max(0.5, (z * 100).rounded() / 100))
        web.pageZoom = v
        if testDir == nil { UserDefaults.standard.set(Double(v), forKey: "pageZoom") }
    }

    func userContentController(_ c: WKUserContentController, didReceive m: WKScriptMessage) {
        let t = (m.body as? String) ?? "\(m.body)"
        if m.name == "mntheme" {
            pageTheme = t
            window.appearance = NSAppearance(named: t == "dark" ? .darkAqua : .aqua)
            return
        }
        pageLog.append(t)
        logLine(t)
    }

    func applicationShouldTerminateAfterLastWindowClosed(_ a: NSApplication) -> Bool { true }

    func finishLoad() { let w = loadWaiters; loadWaiters = []; w.forEach { $0.resume() } }
    func webView(_ w: WKWebView, didFinish nav: WKNavigation!) { finishLoad() }
    func webView(_ w: WKWebView, didFail nav: WKNavigation!, withError e: Error) {
        pageLog.append("load error: \(e.localizedDescription)"); logLine("load error: \(e)"); finishLoad()
    }
    func webView(_ w: WKWebView, didFailProvisionalNavigation nav: WKNavigation!, withError e: Error) {
        pageLog.append("load error: \(e.localizedDescription)"); logLine("load error: \(e)"); finishLoad()
    }
    // Reload the app automatically if the WebKit content process terminates unexpectedly.
    func webViewWebContentProcessDidTerminate(_ w: WKWebView) {
        pageLog.append("web content process terminated"); logLine("web content process terminated — reloading")
        if testDir == nil { w.load(URLRequest(url: startURL)) }
    }

    // Open external http/https/mailto links in the user's default browser.
    func webView(_ w: WKWebView, decidePolicyFor action: WKNavigationAction,
                 decisionHandler: @escaping @MainActor @Sendable (WKNavigationActionPolicy) -> Void) {
        if let u = action.request.url, let s = u.scheme?.lowercased(), ["http", "https", "mailto"].contains(s),
           action.targetFrame?.isMainFrame ?? true || action.navigationType == .linkActivated {
            NSWorkspace.shared.open(u)
            decisionHandler(.cancel)
            return
        }
        decisionHandler(.allow)
    }
    func webView(_ w: WKWebView, createWebViewWith c: WKWebViewConfiguration, for action: WKNavigationAction,
                 windowFeatures f: WKWindowFeatures) -> WKWebView? {
        if let u = action.request.url, ["http", "https", "mailto"].contains(u.scheme?.lowercased() ?? "") { NSWorkspace.shared.open(u) }
        return nil
    }
    func webView(_ w: WKWebView, runJavaScriptAlertPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo,
                 completionHandler: @escaping @MainActor @Sendable () -> Void) {
        let a = NSAlert()
        a.messageText = message
        a.addButton(withTitle: "OK")
        a.beginSheetModal(for: window) { _ in completionHandler() }
    }
    func webView(_ w: WKWebView, runJavaScriptConfirmPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo,
                 completionHandler: @escaping @MainActor @Sendable (Bool) -> Void) {
        let a = NSAlert()
        a.messageText = message
        a.addButton(withTitle: "OK")
        a.addButton(withTitle: "Cancel")
        a.beginSheetModal(for: window) { r in completionHandler(r == .alertFirstButtonReturn) }
    }

    // ---------------------------------------------------------------- self-test
    func load(_ url: URL) async {
        await withCheckedContinuation { (c: CheckedContinuation<Void, Never>) in
            loadWaiters.append(c)
            web.load(URLRequest(url: url))
        }
    }

    func js(_ code: String) async -> Any? {
        await withCheckedContinuation { (c: CheckedContinuation<Any?, Never>) in
            web.evaluateJavaScript(code) { r, e in
                if let e = e { self.pageLog.append("selftest js error: \(e.localizedDescription)") }
                c.resume(returning: r)
            }
        }
    }

    func jsAsync(_ body: String) async -> Any? {
        await withCheckedContinuation { (c: CheckedContinuation<Any?, Never>) in
            web.callAsyncJavaScript(body, arguments: [:], in: nil, in: .page) { res in
                switch res {
                case .success(let v): c.resume(returning: v)
                case .failure(let e): self.pageLog.append("selftest async error: \(e.localizedDescription)"); c.resume(returning: nil)
                }
            }
        }
    }

    func waitFor(_ cond: String, _ timeout: Double) async -> Bool {
        let t0 = Date()
        while Date().timeIntervalSince(t0) < timeout {
            if let ok = await js("(function () { try { return !!(\(cond)); } catch (e) { return false; } })()") as? Bool, ok { return true }
            try? await Task.sleep(nanoseconds: 250_000_000)
        }
        return false
    }

    func pause(_ seconds: Double) async { try? await Task.sleep(nanoseconds: UInt64(seconds * 1_000_000_000)) }

    func shot(_ url: URL) async -> String {
        await withCheckedContinuation { (c: CheckedContinuation<String, Never>) in
            let cfg = WKSnapshotConfiguration()
            cfg.afterScreenUpdates = true
            web.takeSnapshot(with: cfg) { img, err in
                guard let img = img, let tiff = img.tiffRepresentation, let rep = NSBitmapImageRep(data: tiff),
                      let png = rep.representation(using: .png, properties: [:]) else {
                    c.resume(returning: "snapshot failed: \(String(describing: err))"); return
                }
                do { try png.write(to: url); c.resume(returning: "\(rep.pixelsWide)x\(rep.pixelsHigh)") }
                catch { c.resume(returning: "write failed: \(error.localizedDescription)") }
            }
        }
    }

    func parsed(_ v: Any?) -> Any {
        guard let s = v as? String, let d = s.data(using: .utf8), let o = try? JSONSerialization.jsonObject(with: d) else { return v ?? NSNull() }
        return o
    }

    /// Sets the formula textarea value and dispatches a standard input event for React.
    func setInputJS(_ text: String) -> String {
        """
        (function () {
          const ta = document.querySelector('textarea.formula-input');
          if (!ta) return 'missing textarea';
          const set = Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set;
          set.call(ta, \(jsLiteral(text)));
          ta.dispatchEvent(new Event('input', { bubbles: true }));
          return ta.value;
        })()
        """
    }

    func click(_ selector: String) async -> Bool {
        (await js("(function () { const b = document.querySelector(\(jsLiteral(selector))); if (b) b.click(); return !!b; })()") as? Bool) ?? false
    }

    let legendJS = "JSON.stringify({ labels: [...document.querySelectorAll('.formula-legend-item')].map(e => e.textContent.trim()), "
        + "paths: document.querySelectorAll('.math-canvas path').length, "
        + "theme: (document.querySelector('[data-theme]') || { getAttribute: () => '' }).getAttribute('data-theme') })"

    func finish(_ dir: URL, _ name: String, ok: Bool, code: Int32? = nil) {
        if finished { return }
        finished = true
        report["page_errors"] = pageLog
        report["missing_files"] = files.missing
        report["science_forwarded"] = files.forwarded
        if report["result"] == nil { report["result"] = ok ? "ok" : "failed" }
        if let d = try? JSONSerialization.data(withJSONObject: report, options: [.prettyPrinted, .sortedKeys]) {
            try? d.write(to: dir.appendingPathComponent(name))
        }
        logLine("selftest \(name): \(report["result"] ?? "")")
        exit(code ?? (ok ? 0 : 1))
    }

    func selftest(_ dir: URL) async {
        try? FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        var checks: [String: Bool] = [:]
        var shots: [String: String] = [:]
        report["window"] = "\(Int(web.bounds.width))x\(Int(web.bounds.height)) pt"

        // 1. Page loaded: formula editor is mounted.
        await load(startURL)
        checks["page loaded"] = await waitFor("document.querySelector('textarea.formula-input')", 30)

        // 2. Formulas -> plot: two curves and their legend entries render.
        _ = await js(setInputJS("y = x^2 - 3\ny = sin(x)"))
        checks["formulas parsed"] = await waitFor("document.querySelectorAll('.formula-legend-item').length >= 2", 15)
        await pause(0.4)
        report["plot"] = parsed(await js(legendJS))
        shots["01_formulas.png"] = await shot(dir.appendingPathComponent("01_formulas.png"))

        // 3. Theme toggle: page toggles theme and native window appearance follows.
        let themeBefore = pageTheme
        let themeButton = "button[aria-label=\"Switch to dark theme\"], button[aria-label=\"Switch to light theme\"]"
        _ = await click(themeButton)
        _ = await waitFor("(document.querySelector('[data-theme]') || { getAttribute: () => '' }).getAttribute('data-theme') !== \(jsLiteral(themeBefore))", 5)
        await pause(0.5)
        let windowDark = window.effectiveAppearance.bestMatch(from: [.darkAqua, .aqua]) == .darkAqua
        report["theme"] = ["before": themeBefore, "after": pageTheme, "window_dark": windowDark]
        checks["theme switched and window followed"] = !themeBefore.isEmpty && !pageTheme.isEmpty && pageTheme != themeBefore
            && windowDark == (pageTheme == "dark")
        shots["02_other_theme.png"] = await shot(dir.appendingPathComponent("02_other_theme.png"))
        _ = await click(themeButton)
        await pause(0.3)

        // 4. Science proxy: fetch /health and run one method inside the Science workbench.
        report["science_health"] = parsed(await jsAsync("""
            const r = await fetch('api/science/health', { headers: { Accept: 'application/json' } });
            const t = await r.text();
            let n = -1;
            try { n = (JSON.parse(t).capabilities || []).length; } catch (e) {}
            return JSON.stringify({ status: r.status, methods: n });
            """))
        let health = report["science_health"] as? [String: Any]
        checks["Science: server responded"] = (health?["status"] as? Int) == 200 && ((health?["methods"] as? Int) ?? 0) > 0
        _ = await click("button[aria-label=\"Open Science\"]")
        checks["Science: view and methods loaded"] = await waitFor(
            "document.querySelector('.science-page-grid') && document.querySelectorAll('select[aria-label=\"Science method\"] option').length > 0", 30)
        _ = await click(".science-run")
        _ = await waitFor("((document.querySelector('.science-result') || {}).textContent || '').trim().startsWith('{')", 90)
        let run = parsed(await js("""
            (function () {
              const t = (document.querySelector('.science-result') || {}).textContent || '';
              const sel = document.querySelector('select[aria-label="Science method"]');
              let o = null;
              try { o = JSON.parse(t); } catch (e) {}
              return JSON.stringify({ method: sel ? sel.value : '', ok: o ? o.ok : null, status: o ? o.status : null, preview: t.slice(0, 300) });
            })()
            """))
        report["science_run"] = run
        checks["Science: method computed"] = ((run as? [String: Any])?["ok"] as? Bool) == true
        shots["03_science.png"] = await shot(dir.appendingPathComponent("03_science.png"))

        // 5. Edit menu: copy and paste in the formula editor, preserving the system clipboard.
        _ = await click(".science-back")
        _ = await waitFor("document.querySelector('textarea.formula-input')", 10)
        let clip = await clipboardTest()
        report["edit"] = clip
        checks["Edit: copy"] = (clip["copied"] as? Bool) == true
        checks["Edit: paste"] = (clip["pasted"] as? Bool) == true
        checks["clipboard restored"] = (clip["clipboard_restored"] as? Bool) == true
        shots["04_after_paste.png"] = await shot(dir.appendingPathComponent("04_after_paste.png"))

        // 6. Menu summary and WebKit engine info.
        report["menus"] = (NSApp.mainMenu?.items ?? []).map { top -> [String: Any] in
            [top.submenu?.title ?? top.title: (top.submenu?.items ?? []).filter { !$0.isSeparatorItem && !$0.isHidden }
                .map { $0.title + ($0.keyEquivalent.isEmpty ? "" : " [\($0.keyEquivalentModifierMask.contains(.shift) ? "Shift+" : "")Cmd+\($0.keyEquivalent)]") }]
        }
        report["engine"] = (await js("navigator.userAgent")) as? String ?? "?"
        checks["window snapshots"] = !shots.values.contains { !$0.contains("x") }
        checks["no page errors"] = pageLog.isEmpty
        checks["all files found"] = files.missing.isEmpty
        report["snapshots"] = shots
        report["checks"] = checks
        finish(dir, "report.json", ok: !checks.values.contains(false))
    }

    func clipboardTest() async -> [String: Any] {
        let pb = NSPasteboard.general
        let saved: [[(NSPasteboard.PasteboardType, Data)]] = (pb.pasteboardItems ?? []).map { item in
            item.types.compactMap { t in item.data(forType: t).map { (t, $0) } }
        }
        var out: [String: Any] = [:]
        let text = (await js("""
            (function () { const ta = document.querySelector('textarea.formula-input'); ta.focus(); ta.select(); return ta.value; })()
            """)) as? String ?? ""
        window.makeFirstResponder(web)
        pb.clearContents()
        out["copy_action_accepted"] = NSApp.sendAction(#selector(NSText.copy(_:)), to: web, from: nil)
        await pause(0.5)
        let copied = pb.string(forType: .string) ?? ""
        out["copied"] = !text.isEmpty && copied == text
        pb.clearContents()
        pb.setString("\ny = 2", forType: .string)
        _ = await js("""
            (function () { const ta = document.querySelector('textarea.formula-input'); ta.focus(); ta.setSelectionRange(ta.value.length, ta.value.length); return 'ok'; })()
            """)
        out["paste_action_accepted"] = NSApp.sendAction(#selector(NSText.paste(_:)), to: web, from: nil)
        await pause(0.8)
        let after = (await js("document.querySelector('textarea.formula-input').value")) as? String ?? ""
        out["pasted"] = after.hasSuffix("y = 2")
        out["legend_items_after_paste"] = ((await js("document.querySelectorAll('.formula-legend-item').length")) as? Int) ?? -1
        pb.clearContents()
        let items = saved.map { pairs -> NSPasteboardItem in
            let it = NSPasteboardItem()
            for (t, d) in pairs { it.setData(d, forType: t) }
            return it
        }
        if !items.isEmpty { pb.writeObjects(items) }
        out["clipboard_restored"] = (pb.pasteboardItems?.count ?? 0) == saved.count
        return out
    }

    // Persistence test across launches: "write" saves a random key and quits;
    // "read" verifies the key survived and removes it cleanly.
    func storeTest(_ mode: String, _ dir: URL) async {
        try? FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        let tokenFile = dir.appendingPathComponent("store_token.txt")
        await load(startURL)
        let ready = await waitFor("document.querySelector('textarea.formula-input')", 30)
        report["mode"] = mode
        report["page_loaded"] = ready
        if mode == "write" {
            let token = UUID().uuidString
            _ = await js("localStorage.setItem(\(jsLiteral(testKey)), \(jsLiteral(token))); 'ok'")
            try? token.write(to: tokenFile, atomically: true, encoding: .utf8)
            report["wrote"] = token
            if let d = try? JSONSerialization.data(withJSONObject: report, options: [.prettyPrinted, .sortedKeys]) {
                try? d.write(to: dir.appendingPathComponent("store_write.json"))
            }
            finished = true
            logLine("store selftest: wrote key and terminating")
            NSApp.terminate(nil)
        } else {
            let expected = ((try? String(contentsOf: tokenFile, encoding: .utf8)) ?? "").trimmingCharacters(in: .whitespacesAndNewlines)
            let got = (await js("localStorage.getItem(\(jsLiteral(testKey)))")) as? String ?? ""
            report["expected"] = expected
            report["read"] = got
            _ = await js("localStorage.removeItem(\(jsLiteral(testKey))); 'ok'")
            await pause(1.5)
            let ok = ready && !expected.isEmpty && got == expected
            report["result"] = ok ? "persisted across launches" : "did not persist across launches"
            finish(dir, "store_read.json", ok: ok)
        }
    }
}

let app = NSApplication.shared
let delegate = App()
app.delegate = delegate
let testing = CommandLine.arguments.contains("--selftest") || CommandLine.arguments.contains("--selftest-store")
app.setActivationPolicy(testing ? .accessory : .regular)
app.run()

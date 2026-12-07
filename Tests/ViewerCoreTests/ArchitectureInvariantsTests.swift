import Foundation
import XCTest
@testable import ViewerCore

final class ArchitectureInvariantsTests: XCTestCase {
    func testPinnedServerVersionAndHashRemainStable() {
        XCTAssertEqual(DependencyResolver.supportedServerVersion, "3.3.3")
        XCTAssertEqual(DependencyResolver.supportedServerSHA256, "7e70323ba7f259649dd4acce97ac4fefbae8102b2c6d91e2e7be613fd5354be0")
    }

    func testControlIsRestrictedToMainDisplayZeroOnly() {
        XCTAssertTrue(ScrcpyControlProtocol.allowsControl(displayID: 0))
        for displayID in [-100, -1, 1, 2, 17, 999] {
            XCTAssertFalse(ScrcpyControlProtocol.allowsControl(displayID: displayID))
        }
    }

    func testCaptureMirrorExclusionOnlyMatchesGenericScrcpyShellDisplay() {
        let ownMirror = AndroidDisplay(serial: "fixture", displayID: 19, name: "scrcpy", uniqueID: "virtual:1",
                                       owner: "com.android.shell", width: 1080, height: 2400, state: "ON")
        let thirdPartyScrcpy = AndroidDisplay(serial: "fixture", displayID: 20, name: "scrcpy-like", uniqueID: "virtual:2",
                                              owner: "com.example.viewer", width: 1080, height: 2400, state: "ON")
        XCTAssertTrue(ownMirror.isCaptureMirror)
        XCTAssertFalse(thirdPartyScrcpy.isCaptureMirror)
    }

    func testControlMessagesExcludePowerOrAppLaunchOpcodes() {
        let touch = ScrcpyControlProtocol.Touch(action: .down, x: 1, y: 1, width: 10, height: 10,
                                                pressure: 1, buttons: 0, actionButton: 0)
        let allowed: Set<UInt8> = [0, 1, 2, 3, 8, 9]
        let packets: [Data?] = [
            ScrcpyControlProtocol.key(action: .down, keyCode: 3, repeatCount: 0, metaState: 0),
            ScrcpyControlProtocol.text("a"),
            ScrcpyControlProtocol.touch(touch),
            ScrcpyControlProtocol.scroll(x: 1, y: 1, width: 10, height: 10, horizontal: 0, vertical: 1, buttons: 0),
            ScrcpyControlProtocol.requestClipboard(.copy),
            ScrcpyControlProtocol.clipboard("a", paste: false, sequence: 1),
        ]
        for packet in packets {
            if let first = packet?.first {
                XCTAssertTrue(allowed.contains(first))
            }
        }
    }
}

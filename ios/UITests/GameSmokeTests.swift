import XCTest

final class GameSmokeTests: XCTestCase {
    private func tapVisible(_ element: XCUIElement, in app: XCUIApplication, file: StaticString = #filePath, line: UInt = #line) {
        guard element.waitForExistence(timeout: 25) else {
            XCTFail("Missing control: \(element)\n\(app.debugDescription)", file: file, line: line)
            return
        }
        for _ in 0..<8 {
            if element.isHittable { break }
            app.swipeUp()
        }
        XCTAssertTrue(element.isHittable, file: file, line: line)
        if element.isHittable { element.tap() }
    }

    func testOfflineTitleAndFarmSave() throws {
        continueAfterFailure = false
        let app = XCUIApplication()
        XCUIDevice.shared.orientation = .landscapeLeft
        app.launch()
        let play = app.buttons.matching(NSPredicate(format: "label CONTAINS %@", "Magsimula")).firstMatch
        let farm = app.buttons.matching(NSPredicate(format: "label BEGINSWITH %@", "Farm & pantry")).firstMatch
        let feed = app.buttons["Feed"].firstMatch
        let progress = app.staticTexts.matching(NSPredicate(format: "label CONTAINS %@", "handfuls")).firstMatch
        tapVisible(play, in: app)
        tapVisible(farm, in: app)
        XCTAssertTrue(progress.waitForExistence(timeout: 20))
        let initial = progress.label
        XCTAssertTrue(feed.waitForExistence(timeout: 20))
        if feed.isEnabled {
            tapVisible(feed, in: app)
        } else {
            let egg = app.buttons["Collect eggs"].firstMatch
            XCTAssertTrue(egg.isEnabled)
            tapVisible(egg, in: app)
        }
        let changed = NSPredicate(format: "label != %@", initial)
        expectation(for: changed, evaluatedWith: progress)
        waitForExpectations(timeout: 10)
        let prior = progress.label
        app.terminate()
        app.launch()
        tapVisible(play, in: app)
        tapVisible(farm, in: app)
        XCTAssertTrue(progress.waitForExistence(timeout: 20))
        XCTAssertEqual(progress.label, prior)
    }
}

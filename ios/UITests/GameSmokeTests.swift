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

    private func openRecipeMap(_ play: XCUIElement, farm: XCUIElement, in app: XCUIApplication) {
        guard play.waitForExistence(timeout: 90) else {
            let screenshot = XCTAttachment(screenshot: app.screenshot())
            screenshot.name = "Missing title after launch"
            screenshot.lifetime = .keepAlways
            add(screenshot)
            XCTFail("Offline title not found after launch. State: \(app.state.rawValue)\n\(app.debugDescription)")
            return
        }
        for _ in 0..<3 {
            if farm.exists { return }
            if play.exists {
                // Tap a real visible button, with coordinate fallback if the simulator
                // did not deliver the initial accessibility tap.
                if play.isHittable { play.tap() }
                if farm.waitForExistence(timeout: 8) { return }
                if play.exists { play.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5)).tap() }
                if farm.waitForExistence(timeout: 8) { return }
            }
        }
        XCTAssertTrue(farm.exists, "Play did not transition to the recipe map")
    }

    private func openFarm(_ farm: XCUIElement, progress: XCUIElement, in app: XCUIApplication, file: StaticString = #filePath, line: UInt = #line) {
        for _ in 0..<3 {
            if progress.exists { return }
            guard farm.waitForExistence(timeout: 8) else { break }
            for _ in 0..<4 {
                if farm.isHittable { break }
                app.swipeUp()
            }
            if farm.isHittable { farm.tap() }
            if progress.waitForExistence(timeout: 4) { return }
            // Accessibility may report a visible element before the WebView has settled.
            // Only retry if the actual recipe-map button remains, never bypass the farm UI.
            if farm.exists && farm.isHittable {
                farm.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5)).tap()
            }
            if progress.waitForExistence(timeout: 5) { return }
        }
        let screenshot = XCTAttachment(screenshot: app.screenshot())
        screenshot.name = "Farm navigation did not transition"
        screenshot.lifetime = .keepAlways
        add(screenshot)
        XCTFail("Farm progress not found after tapping Farm & pantry.\n\(app.debugDescription)", file: file, line: line)
    }

    func testOfflineTitleAndFarmSave() throws {
        continueAfterFailure = false
        let app = XCUIApplication()
        XCUIDevice.shared.orientation = .landscapeLeft
        app.launch()
        let play = app.buttons["Magsimula · Play"].firstMatch
        let farm = app.buttons.matching(NSPredicate(format: "label BEGINSWITH %@", "Farm & pantry")).firstMatch
        let feed = app.buttons["Feed"].firstMatch
        let progress = app.staticTexts.matching(NSPredicate(format: "label CONTAINS %@", "handfuls")).firstMatch
        openRecipeMap(play, farm: farm, in: app)
        openFarm(farm, progress: progress, in: app)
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
        openRecipeMap(play, farm: farm, in: app)
        openFarm(farm, progress: progress, in: app)
        XCTAssertTrue(progress.waitForExistence(timeout: 20))
        XCTAssertEqual(progress.label, prior)
    }
}

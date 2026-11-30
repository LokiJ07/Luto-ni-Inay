import XCTest

final class GameSmokeTests: XCTestCase {
    func testOfflineTitleAndFarmSave() throws {
        let app = XCUIApplication()
        XCUIDevice.shared.orientation = .landscapeLeft
        app.launch()
        let play = app.buttons.containing(NSPredicate(format: "label CONTAINS %@", "Magsimula")).firstMatch
        XCTAssertTrue(play.waitForExistence(timeout: 30))
        play.tap()
        let farm = app.buttons.containing(NSPredicate(format: "label CONTAINS %@", "Farm & pantry")).firstMatch
        XCTAssertTrue(farm.waitForExistence(timeout: 15))
        if !farm.isHittable { app.swipeUp() }
        farm.tap()
        let feed = app.buttons["Feed"]
        XCTAssertTrue(feed.waitForExistence(timeout: 10))
        if !feed.isHittable { app.swipeUp() }
        if feed.isEnabled { feed.tap() }
        let progress = app.staticTexts.containing(NSPredicate(format: "label CONTAINS %@", "handfuls")).firstMatch
        XCTAssertTrue(progress.waitForExistence(timeout: 10))
        let prior = progress.label
        app.terminate()
        app.launch()
        XCTAssertTrue(play.waitForExistence(timeout: 30))
        play.tap()
        XCTAssertTrue(farm.waitForExistence(timeout: 15))
        if !farm.isHittable { app.swipeUp() }
        farm.tap()
        XCTAssertTrue(progress.waitForExistence(timeout: 10))
        XCTAssertEqual(progress.label, prior)
    }
}

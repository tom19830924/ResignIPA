// swift-tools-version: 6.0
import PackageDescription

let package = Package(
    name: "ResignIPA",
    platforms: [.macOS(.v14)],
    products: [
        .library(name: "ResignKit", targets: ["ResignKit"]),
        .executable(name: "resign-ipa", targets: ["ResignIPACLI"]),
    ],
    dependencies: [
        .package(url: "https://github.com/weichsel/ZIPFoundation.git", from: "0.9.21"),
        .package(url: "https://github.com/apple/swift-argument-parser.git", from: "1.5.0"),
    ],
    targets: [
        .target(
            name: "ResignKit",
            dependencies: [.product(name: "ZIPFoundation", package: "ZIPFoundation")]
        ),
        .executableTarget(
            name: "ResignIPACLI",
            dependencies: [
                "ResignKit",
                .product(name: "ArgumentParser", package: "swift-argument-parser"),
            ]
        ),
        .testTarget(
            name: "ResignKitTests",
            dependencies: ["ResignKit"]
        ),
    ]
)
